#!/usr/bin/env python3
"""
JSON & Contract Validator for PixelMart (Phase 4)
Validates LLM/provider outputs against prompts/Interface_Contracts.md
and docs/Complaint_Taxonomy.md.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

APPROVED_TAXONOMY: dict[str, set[str]] = {
    "Delivery & Logistics": {
        "Late Delivery",
        "Delayed Dispatch",
        "Missing Package",
        "Damaged Delivery",
        "Tracking Not Updated",
        "Delivery Partner Behaviour",
        "Failed Delivery",
        "Incorrect Delivery Address",
    },
    "Product Quality & Accuracy": {
        "Defective / Non-Functional Item",
        "Wrong Item / Variant Received",
        "Missing Parts / Accessories",
        "Counterfeit / Poor Quality",
        "Not as Described",
    },
    "Payment, Pricing & Refunds": {
        "Refund Delay / Not Received",
        "Duplicate Charge / Payment Failure",
        "Discount / Sale Price Discrepancy",
        "Billing / Hidden Charges",
    },
    "Customer Support & Return Experience": {
        "Unresponsive / Unhelpful Support",
        "Return / Exchange Pickup Delay",
        "Unfair Return Rejection",
        "Cancellation / Portal Friction",
    },
}

VALID_SENTIMENTS = {"Negative", "Neutral", "Positive"}

UNSUPPORTED_PROMISE_RE = re.compile(
    r"(refund will be credited|guaranteed delivery by|free replacement shipped|instant refund|₹\s*\d+\s*voucher|full compensation guaranteed)",
    re.I,
)
REPLY_PII_RE = re.compile(r"(PM-ORD-\d+|[\w.+-]+@[\w-]+\.[\w.-]+|\b[6-9]\d{9}\b)")


@dataclass
class ValidationResult:
    is_valid: bool
    data: dict | None
    errors: list[str]


def parse_json_response(raw_text: str) -> tuple[dict | None, str | None]:
    """Parse JSON strictly after stripping optional markdown code fences."""
    cleaned = raw_text.strip()
    fence_match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, flags=re.S | re.I)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    try:
        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            return None, "Top-level JSON must be an object."
        return parsed, None
    except json.JSONDecodeError as exc:
        return None, f"Malformed JSON: {exc}"


def validate_stage_output(
    stage: str,
    raw_text: str,
    expected_review_id: str | None = None,
) -> ValidationResult:
    """Validate provider output against the contract for the given stage."""
    data, err = parse_json_response(raw_text)
    if err or data is None:
        return ValidationResult(False, None, [err or "Unknown JSON parse error"])

    errors: list[str] = []

    if expected_review_id is not None and data.get("review_id") != expected_review_id:
        errors.append(
            f"review_id mismatch: expected '{expected_review_id}', got '{data.get('review_id')}'"
        )

    if stage == "cleaning":
        for field in ("review_id", "cleaned_text", "requires_human_review"):
            if field not in data:
                errors.append(f"Missing required field '{field}'")
        if "cleaned_text" in data and not isinstance(data["cleaned_text"], str):
            errors.append("'cleaned_text' must be a string")
        if "requires_human_review" in data and not isinstance(data["requires_human_review"], bool):
            errors.append("'requires_human_review' must be a boolean")

    elif stage == "classification":
        for field in ("review_id", "classifications", "requires_human_review"):
            if field not in data:
                errors.append(f"Missing required field '{field}'")
        if "requires_human_review" in data and not isinstance(data["requires_human_review"], bool):
            errors.append("'requires_human_review' must be a boolean")
        clfs = data.get("classifications")
        if not isinstance(clfs, list) or len(clfs) == 0:
            errors.append("'classifications' must be a non-empty list")
        else:
            has_unclear = False
            for idx, item in enumerate(clfs):
                if not isinstance(item, dict):
                    errors.append(f"classifications[{idx}] must be an object")
                    continue
                cat = item.get("category")
                sub = item.get("subcategory")
                conf = item.get("confidence")
                if cat == "NO_COMPLAINT":
                    if sub != "None":
                        errors.append(f"classifications[{idx}] NO_COMPLAINT must have subcategory 'None'")
                elif cat == "OTHER_OR_UNCLEAR":
                    has_unclear = True
                    if sub != "Insufficient Evidence":
                        errors.append(f"classifications[{idx}] OTHER_OR_UNCLEAR must have subcategory 'Insufficient Evidence'")
                elif cat in APPROVED_TAXONOMY:
                    if sub not in APPROVED_TAXONOMY[cat]:
                        errors.append(f"classifications[{idx}] invalid subcategory '{sub}' for '{cat}'")
                else:
                    errors.append(f"classifications[{idx}] invalid category '{cat}'")

                if not isinstance(item.get("evidence_text"), str) or not item["evidence_text"].strip():
                    errors.append(f"classifications[{idx}] missing non-empty 'evidence_text'")
                if not isinstance(conf, (int, float)) or not (0.0 <= float(conf) <= 1.0):
                    errors.append(f"classifications[{idx}] confidence must be in [0, 1]")
            if has_unclear and data.get("requires_human_review") is not True:
                errors.append("OTHER_OR_UNCLEAR must propagate requires_human_review=true")

    elif stage == "extraction":
        for field in ("review_id", "extracted_complaints", "requires_human_review"):
            if field not in data:
                errors.append(f"Missing required field '{field}'")
        if "requires_human_review" in data and not isinstance(data["requires_human_review"], bool):
            errors.append("'requires_human_review' must be a boolean")
        exts = data.get("extracted_complaints")
        if not isinstance(exts, list):
            errors.append("'extracted_complaints' must be a list")
        else:
            for idx, item in enumerate(exts):
                if not isinstance(item, dict):
                    errors.append(f"extracted_complaints[{idx}] must be an object")
                    continue
                cat = item.get("category")
                sub = item.get("subcategory")
                if cat == "OTHER_OR_UNCLEAR":
                    if data.get("requires_human_review") is not True:
                        errors.append("OTHER_OR_UNCLEAR in extraction must set requires_human_review=true")
                elif cat in APPROVED_TAXONOMY:
                    if sub not in APPROVED_TAXONOMY[cat]:
                        errors.append(f"extracted_complaints[{idx}] invalid subcategory '{sub}'")
                else:
                    errors.append(f"extracted_complaints[{idx}] invalid category '{cat}'")
                if item.get("sentiment") not in VALID_SENTIMENTS:
                    errors.append(f"extracted_complaints[{idx}] invalid sentiment '{item.get('sentiment')}'")
                for bfield in ("is_delivery_complaint", "is_sale_week"):
                    if not isinstance(item.get(bfield), bool):
                        errors.append(f"extracted_complaints[{idx}] '{bfield}' must be boolean")

    elif stage == "counting":
        for field in ("counts", "total_unique_delivery_reviews", "data_quality_flags"):
            if field not in data:
                errors.append(f"Missing required field '{field}'")

    elif stage == "ranking":
        for field in ("ranked_complaints", "data_limitations"):
            if field not in data:
                errors.append(f"Missing required field '{field}'")

    elif stage == "reply":
        for field in (
            "review_id",
            "reply_draft",
            "tone",
            "complaint_addressed",
            "suggested_next_step",
            "requires_human_approval",
            "approval_reason",
        ):
            if field not in data:
                errors.append(f"Missing required field '{field}'")
        if data.get("requires_human_approval") is not True:
            errors.append("'requires_human_approval' MUST be true on all reply drafts")
        draft_text = str(data.get("reply_draft", ""))
        if UNSUPPORTED_PROMISE_RE.search(draft_text):
            errors.append("'reply_draft' contains an unsupported refund, replacement, delivery, or compensation promise")
        if REPLY_PII_RE.search(draft_text):
            errors.append("'reply_draft' contains unmasked PII or order ID")

    else:
        errors.append(f"Unknown validation stage: {stage}")

    return ValidationResult(len(errors) == 0, data if not errors else None, errors)

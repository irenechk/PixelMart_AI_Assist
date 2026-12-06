#!/usr/bin/env python3
"""
LLM Provider Interface for PixelMart (Phase 4)
Separates prompt execution from pipeline logic.

Supports:
  - MockLLMProvider: Local demonstration mode (no API key required; clearly labelled).
  - OpenAIProvider / GeminiProvider: Optional live API integrations via env vars.
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from abc import ABC, abstractmethod
from dataclasses import dataclass

from json_validator import APPROVED_TAXONOMY


@dataclass
class ProviderResponse:
    raw_text: str
    provider: str
    execution_mode: str
    model: str


class LLMProvider(ABC):
    provider_name: str
    execution_mode: str
    model_name: str

    @abstractmethod
    def generate(self, stage: str, prompt_text: str, context: dict | None = None) -> ProviderResponse:
        """Execute a rendered prompt and return a ProviderResponse."""


class MockLLMProvider(LLMProvider):
    """
    Clearly labelled local demonstration/mock provider.
    Uses deterministic regex/keyword rules to simulate structured JSON responses
    matching prompts/Interface_Contracts.md without calling any external API.
    """

    provider_name = "mock"
    execution_mode = "mock_demonstration"
    model_name = "deterministic-local-demo-v1"

    # Pattern bank aligned with Phase 1 taxonomy for local demonstration
    _PATTERNS: list[tuple[str, str, str, list[str]]] = [
        ("Delivery & Logistics", "Late Delivery", "Order delivered past promised date", [
            r"after the promised delivery date", r"delayed by almost a week",
            r"reached me four days late", r"took nine full days",
        ]),
        ("Delivery & Logistics", "Delayed Dispatch", "Seller/warehouse dispatch delay", [
            r"pack and dispatch the order", r"stayed in 'Confirmed' status",
            r"Dispatch from the Hyderabad fulfilment centre",
        ]),
        ("Delivery & Logistics", "Missing Package", "Package marked delivered or lost in transit", [
            r"marked my parcel as delivered.*nothing was received", r"lost in transit",
            r"neither I nor my security guard got the parcel",
        ]),
        ("Delivery & Logistics", "Damaged Delivery", "Outer box or transit packaging damaged", [
            r"outer shipping carton was soaked", r"delivery box arrived torn open",
            r"cardboard box was smashed",
        ]),
        ("Delivery & Logistics", "Tracking Not Updated", "Tracking status frozen or missing updates", [
            r"Tracking has been stuck", r"shows 'Label Created'",
            r"no live tracking scans",
        ]),
        ("Delivery & Logistics", "Delivery Partner Behaviour", "Rude or unprofessional delivery partner", [
            r"delivery executive spoke very rudely", r"courier guy shouted at me",
            r"delivery agent demanded extra cash",
        ]),
        ("Delivery & Logistics", "Failed Delivery", "Failed or repeatedly rescheduled delivery", [
            r"marked 'customer unavailable' twice", r"rescheduled three days in a row",
            r"delivery attempt failed at 9 PM",
        ]),
        ("Delivery & Logistics", "Incorrect Delivery Address", "Delivered to wrong flat, street, or person", [
            r"dropped my parcel at the wrong flat", r"delivered to an entirely different street",
            r"handed it to the wrong recipient",
        ]),
        ("Product Quality & Accuracy", "Defective / Non-Functional Item", "Product defective or failed out of box", [
            r"did not power on at all", r"motor started making a loud grinding noise",
            r"fails to charge",
        ]),
        ("Product Quality & Accuracy", "Wrong Item / Variant Received", "Wrong size, color, model, or brand received", [
            r"ordered a medium navy blue kurta", r"wired mouse inside",
            r"completely different brand of flask",
        ]),
        ("Product Quality & Accuracy", "Missing Parts / Accessories", "Missing accessories or parts in sealed box", [
            r"missing the USB charging cable", r"Two attachment jars.*not inside",
            r"mounting screws and wall bracket were absent",
        ]),
        ("Product Quality & Accuracy", "Counterfeit / Poor Quality", "Poor quality or suspected counterfeit product", [
            r"cheap counterfeit material", r"looks like a duplicate copy",
            r"weird chemical smell and looked like a fake",
        ]),
        ("Product Quality & Accuracy", "Not as Described", "Product differs from listing specifications", [
            r"actual capacity is much smaller", r"look nothing like the photos",
            r"turned out to be coated plastic",
        ]),
        ("Payment, Pricing & Refunds", "Refund Delay / Not Received", "Refund delayed after return or cancellation", [
            r"refund is still pending", r"money has not been credited back",
            r"refund initiated ten days back",
        ]),
        ("Payment, Pricing & Refunds", "Duplicate Charge / Payment Failure", "Double debit or failed payment debit", [
            r"UPI debited the amount twice", r"Money was deducted.*no order was created",
            r"charged twice for a single order",
        ]),
        ("Payment, Pricing & Refunds", "Discount / Sale Price Discrepancy", "Promised sale discount or coupon missing", [
            r"15% bank discount.*not applied", r"promo coupon showed valid.*full MRP",
            r"sale price jumped up",
        ]),
        ("Payment, Pricing & Refunds", "Billing / Hidden Charges", "Unexpected fee or invoice mismatch", [
            r"unexpected ₹99 platform handling fee", r"GST invoice amount does not match",
            r"extra convenience fee",
        ]),
        ("Customer Support & Return Experience", "Unresponsive / Unhelpful Support", "Scripted, slow, or closed support tickets", [
            r"pasted scripted replies", r"support ticket was closed automatically",
            r"Waited 40 minutes on the helpline",
        ]),
        ("Customer Support & Return Experience", "Return / Exchange Pickup Delay", "Return or exchange pickup missed/delayed", [
            r"no pickup agent has come to collect", r"Exchange pickup has been rescheduled four times",
            r"reverse pickup executive to show up",
        ]),
        ("Customer Support & Return Experience", "Unfair Return Rejection", "Valid return or exchange unfairly rejected", [
            r"rejected my valid return request", r"denied an exchange for the wrong size",
        ]),
        ("Customer Support & Return Experience", "Cancellation / Portal Friction", "App/portal errors on cancel or return", [
            r"cancel button in the app kept throwing an error", r"return portal keeps crashing",
        ]),
    ]

    _POSITIVE_HINTS = (
        "super smooth shopping experience",
        "very happy with this purchase",
        "great value for money",
        "reached right on time",
        "delivered the",
        "quick dispatch and courteous delivery",
        "works okay",
        "arrived as promised",
        "packaging was fine",
        "average experience overall",
    )

    def generate(self, stage: str, prompt_text: str, context: dict | None = None) -> ProviderResponse:
        ctx = context or {}
        if stage == "cleaning":
            payload = self._mock_cleaning(ctx)
        elif stage == "classification":
            payload = self._mock_classification(ctx)
        elif stage == "extraction":
            payload = self._mock_extraction(ctx)
        elif stage == "counting":
            payload = self._mock_counting(ctx)
        elif stage == "ranking":
            payload = self._mock_ranking(ctx)
        elif stage == "reply":
            payload = self._mock_reply(ctx)
        else:
            raise ValueError(f"Unsupported stage for MockLLMProvider: {stage}")

        return ProviderResponse(
            raw_text=json.dumps(payload, ensure_ascii=False),
            provider=self.provider_name,
            execution_mode=self.execution_mode,
            model=self.model_name,
        )

    def _mock_cleaning(self, ctx: dict) -> dict:
        review_id = ctx["review_id"]
        text = ctx["review_text"]
        actions: list[str] = []
        detected: list[dict] = []

        # Mask order IDs
        if re.search(r"\bPM-ORD-\d+\b", text):
            text = re.sub(r"\bPM-ORD-\d+\b", "[ORDER_ID]", text)
            actions.append("Masked order ID with [ORDER_ID]")
            detected.append({"type": "ORDER_ID", "original_span_masked": True})

        # Mask emails
        if re.search(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", text):
            text = re.sub(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", "[EMAIL]", text)
            actions.append("Masked email address with [EMAIL]")
            detected.append({"type": "EMAIL", "original_span_masked": True})

        # Mask 10-digit Indian phone numbers
        if re.search(r"\b[6-9]\d{9}\b", text):
            text = re.sub(r"\b[6-9]\d{9}\b", "[PHONE]", text)
            actions.append("Masked phone number with [PHONE]")
            detected.append({"type": "PHONE", "original_span_masked": True})

        # Mask introduced fictional names
        name_patterns = [
            r"(?<=My name is )[A-Z][a-z]+ [A-Z][a-z]+",
            r"(?<=for )[A-Z][a-z]+ [A-Z][a-z]+(?= in )",
            r"(?<=I am )[A-Z][a-z]+ [A-Z][a-z]+",
            r"(?<=Contact )[A-Z][a-z]+ [A-Z][a-z]+",
        ]
        for pat in name_patterns:
            if re.search(pat, text):
                text = re.sub(pat, "[NAME]", text)
                actions.append("Masked customer name with [NAME]")
                detected.append({"type": "NAME", "original_span_masked": True})

        # Flag uncertain cases if suspicious digit sequences remain
        uncertain = bool(re.search(r"\b\d{6,}\b", text))
        return {
            "review_id": review_id,
            "cleaned_text": text,
            "detected_sensitive_information": detected,
            "anonymisation_actions": actions,
            "information_preserved": "Product names, Hyderabad localities, and complaint details preserved.",
            "requires_human_review": uncertain,
            "review_notes": "Flagged remaining long digit sequence for human check." if uncertain else "Mock regex cleaning complete.",
        }

    def _mock_classification(self, ctx: dict) -> dict:
        review_id = ctx["review_id"]
        text = ctx["cleaned_text"]
        classifications: list[dict] = []

        for cat, sub, desc, pats in self._PATTERNS:
            for pat in pats:
                m = re.search(pat, text, flags=re.I)
                if m:
                    # Extract full sentence containing the match as verbatim evidence
                    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
                    ev = next((s.strip() for s in sentences if re.search(pat, s, flags=re.I)), m.group(0))
                    if not any(c["category"] == cat and c["subcategory"] == sub for c in classifications):
                        classifications.append(
                            {
                                "category": cat,
                                "subcategory": sub,
                                "evidence_text": ev,
                                "confidence": 0.92,
                                "classification_reason": f"Matched complaint indicator for {sub}.",
                            }
                        )
                    break

        if classifications:
            return {"review_id": review_id, "classifications": classifications, "requires_human_review": False}

        lower = text.lower()
        if any(h in lower for h in self._POSITIVE_HINTS):
            first_sent = re.split(r"(?<=[.!?])\s+", text.strip())[0]
            return {
                "review_id": review_id,
                "classifications": [
                    {
                        "category": "NO_COMPLAINT",
                        "subcategory": "None",
                        "evidence_text": first_sent,
                        "confidence": 0.95,
                        "classification_reason": "Positive or neutral feedback without a valid complaint.",
                    }
                ],
                "requires_human_review": False,
            }

        return {
            "review_id": review_id,
            "classifications": [
                {
                    "category": "OTHER_OR_UNCLEAR",
                    "subcategory": "Insufficient Evidence",
                    "evidence_text": text.strip(),
                    "confidence": 0.45,
                    "classification_reason": "Dissatisfaction or ambiguity lacks specific category evidence.",
                }
            ],
            "requires_human_review": True,
        }

    def _mock_extraction(self, ctx: dict) -> dict:
        review_id = ctx["review_id"]
        text = ctx["cleaned_text"]
        clf = ctx["classification_result"]
        meta = ctx["review_metadata"]
        is_sale = bool(meta.get("is_sale_week", False))
        extracted: list[dict] = []

        for item in clf.get("classifications", []):
            cat = item["category"]
            if cat == "NO_COMPLAINT":
                continue
            sub = item["subcategory"]
            lower = text.lower()
            outcome = "Not explicitly stated"
            if "replacement" in lower:
                outcome = "Replacement"
            elif "refund" in lower:
                outcome = "Refund"

            extracted.append(
                {
                    "complaint_description": f"{sub} reported in review {review_id}.",
                    "category": cat,
                    "subcategory": sub,
                    "evidence_text": item["evidence_text"],
                    "customer_concern": f"Customer impacted by {sub.lower()}.",
                    "expected_outcome": outcome,
                    "sentiment": "Negative",
                    "is_delivery_complaint": (cat == "Delivery & Logistics"),
                    "is_sale_week": is_sale,
                }
            )

        return {
            "review_id": review_id,
            "extracted_complaints": extracted,
            "extraction_notes": "Mock structured extraction completed." if extracted else "No complaint present.",
            "requires_human_review": bool(clf.get("requires_human_review", False)),
        }

    def _mock_counting(self, ctx: dict) -> dict:
        records = ctx.get("extracted_complaints", [])
        grouped: dict[tuple[str, str], dict] = {}
        unique_delivery: set[str] = set()
        delivery_records = 0

        for r in records:
            cat = r["category"]
            if cat not in APPROVED_TAXONOMY:
                continue
            key = (cat, r["subcategory"])
            if key not in grouped:
                grouped[key] = {
                    "category": cat,
                    "subcategory": r["subcategory"],
                    "complaint_record_count": 0,
                    "unique_reviews": set(),
                    "sale_reviews": set(),
                    "normal_reviews": set(),
                }
            grouped[key]["complaint_record_count"] += 1
            grouped[key]["unique_reviews"].add(r["review_id"])
            if r.get("is_sale_week"):
                grouped[key]["sale_reviews"].add(r["review_id"])
            else:
                grouped[key]["normal_reviews"].add(r["review_id"])
            if r.get("is_delivery_complaint"):
                delivery_records += 1
                unique_delivery.add(r["review_id"])

        counts = [
            {
                "category": v["category"],
                "subcategory": v["subcategory"],
                "complaint_record_count": v["complaint_record_count"],
                "unique_review_count": len(v["unique_reviews"]),
                "sale_week_unique_review_count": len(v["sale_reviews"]),
                "normal_week_unique_review_count": len(v["normal_reviews"]),
                "counting_notes": "Mock AI pre-verification count deduplicated by review_id.",
            }
            for v in sorted(grouped.values(), key=lambda x: (-len(x["unique_reviews"]), x["category"], x["subcategory"]))
        ]
        return {
            "counts": counts,
            "total_delivery_complaint_records": delivery_records,
            "total_unique_delivery_reviews": len(unique_delivery),
            "data_quality_flags": [],
        }

    def _mock_ranking(self, ctx: dict) -> dict:
        rows = ctx.get("verified_counts", [])
        totals = ctx.get("total_reviews", {})
        sale_total = max(1, int(totals.get("total_sale_week_reviews", 1)))
        norm_total = max(1, int(totals.get("total_normal_week_reviews", 1)))

        sorted_rows = sorted(
            rows,
            key=lambda x: (-int(x["unique_review_count"]), x["category"], x["subcategory"]),
        )
        ranked = []
        for idx, row in enumerate(sorted_rows, start=1):
            sr = round(int(row["sale_week_unique_review_count"]) / sale_total, 4)
            nr = round(int(row["normal_week_unique_review_count"]) / norm_total, 4)
            if nr > 0:
                pct: float | str = round(((sr - nr) / nr) * 100.0, 2)
                interp = f"Sale-week rate {sr:.1%} vs normal-week rate {nr:.1%} ({pct:+.1f}% change)."
            else:
                pct = "Undefined (normal_week_rate is 0)"
                interp = f"Normal-week rate is 0; absolute sale-week rate difference is +{sr:.1%}."
            ranked.append(
                {
                    "rank": idx,
                    "category": row["category"],
                    "subcategory": row["subcategory"],
                    "unique_review_count": int(row["unique_review_count"]),
                    "sale_week_rate": sr,
                    "normal_week_rate": nr,
                    "percentage_change": pct,
                    "interpretation": interp,
                }
            )
        return {
            "ranked_complaints": ranked,
            "data_limitations": "Derived from synthetic test dataset in mock demonstration mode; not actual PixelMart production metrics.",
        }

    def _mock_reply(self, ctx: dict) -> dict:
        review_id = ctx["review_id"]
        vc = ctx["verified_complaint"]
        cat = vc.get("category", "General")
        sub = vc.get("subcategory", "Issue")
        if cat == "OTHER_OR_UNCLEAR":
            draft = (
                "Thank you for contacting PixelMart. We are sorry to hear your experience did not meet expectations. "
                "Please share your order details via our in-app Help Centre so a support specialist can review your case and assist you."
            )
            reason = "Unclear complaint requires human agent review before sending."
        elif cat == "Delivery & Logistics":
            draft = (
                f"Thank you for sharing your feedback with PixelMart. We sincerely apologise for the {sub.lower()} issue you experienced with your order. "
                "We have flagged this for our logistics team—please reach out via the in-app Help Centre so an agent can check your shipment details and assist."
            )
            reason = "Human agent must verify internal courier tracking before sending."
        elif cat == "Payment, Pricing & Refunds":
            draft = (
                f"We apologise for the inconvenience regarding your {sub.lower()} concern on PixelMart. "
                "Please share your order reference in the in-app Help Centre so our payments team can verify the transaction status and update you."
            )
            reason = "Human agent must verify payment gateway/refund status and avoid unconfirmed refund dates."
        else:
            draft = (
                f"We are sorry for the trouble caused by {sub.lower()} on your recent PixelMart order. "
                "Please contact our support team via the Orders section in the app so a specialist can review your case and guide you on the next steps."
            )
            reason = "Mandatory human approval before publishing reply."

        return {
            "review_id": review_id,
            "reply_draft": draft,
            "tone": "Empathetic, polite, and policy-safe",
            "complaint_addressed": f"{cat} — {sub}",
            "suggested_next_step": "Direct customer to PixelMart in-app Help Centre for verified order follow-up.",
            "requires_human_approval": True,
            "approval_reason": reason,
        }


class OpenAIProvider(LLMProvider):
    """Optional live OpenAI Chat Completions provider using OPENAI_API_KEY env var."""

    provider_name = "openai"
    execution_mode = "live_api"

    def __init__(self, model_name: str | None = None, timeout: int = 30, max_retries: int = 2) -> None:
        self.api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY environment variable is not set.")
        self.model_name = model_name or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        self.timeout = timeout
        self.max_retries = max_retries

    def generate(self, stage: str, prompt_text: str, context: dict | None = None) -> ProviderResponse:
        url = "https://api.openai.com/v1/chat/completions"
        body = json.dumps(
            {
                "model": self.model_name,
                "messages": [{"role": "user", "content": prompt_text}],
                "temperature": 0.0,
            }
        ).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        last_err: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                req = urllib.request.Request(url, data=body, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                content = data["choices"][0]["message"]["content"]
                return ProviderResponse(content, self.provider_name, self.execution_mode, self.model_name)
            except (urllib.error.HTTPError, urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
                last_err = exc
                time.sleep(2 ** attempt)
        raise RuntimeError(f"OpenAI API call failed after retries: {type(last_err).__name__}")


class GeminiProvider(LLMProvider):
    """Optional live Gemini API provider using GEMINI_API_KEY env var."""

    provider_name = "gemini"
    execution_mode = "live_api"

    def __init__(self, model_name: str | None = None, timeout: int = 30, max_retries: int = 2) -> None:
        self.api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY environment variable is not set.")
        self.model_name = model_name or os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
        self.timeout = timeout
        self.max_retries = max_retries

    def generate(self, stage: str, prompt_text: str, context: dict | None = None) -> ProviderResponse:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"
        body = json.dumps({"contents": [{"parts": [{"text": prompt_text}]}]}).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        last_err: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                req = urllib.request.Request(url, data=body, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                content = data["candidates"][0]["content"]["parts"][0]["text"]
                return ProviderResponse(content, self.provider_name, self.execution_mode, self.model_name)
            except (urllib.error.HTTPError, urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
                last_err = exc
                time.sleep(2 ** attempt)
        raise RuntimeError(f"Gemini API call failed after retries: {type(last_err).__name__}")


def get_provider(provider_name: str | None = None) -> LLMProvider:
    """Return configured LLMProvider; defaults safely to MockLLMProvider."""
    selected = (provider_name or os.environ.get("PIXELMART_LLM_PROVIDER", "mock")).strip().lower()
    if selected == "mock":
        return MockLLMProvider()
    if selected == "openai":
        return OpenAIProvider()
    if selected == "gemini":
        return GeminiProvider()
    raise ValueError(f"Unknown provider '{selected}'. Expected 'mock', 'openai', or 'gemini'.")

#!/usr/bin/env python3
"""
Phase 8.2 Iteration 1 (v1.1) & Iteration 2 (v1.2) Validators and Mock Demonstration Runner.
Does not modify v1.0 prompts, taxonomy, datasets, or Phase 1–8.1 evidence.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from json_validator import ValidationResult, parse_json_response, validate_stage_output
from llm_provider import MockLLMProvider

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PROMPTS_VERSIONS_DIR = BASE_DIR / "prompts" / "versions"

PII_LEAK_RE = re.compile(r"(PM-ORD-\d+|[\w.+-]+@[\w-]+\.[\w.-]+|\b[6-9]\d{9}\b)")


def validate_v1_1_output(raw_text: str, expected_review_id: str) -> ValidationResult:
    """
    Validate Iteration 1 (v1.1) single-request three-stage JSON output:
    - All 3 keys ('cleaning', 'classification', 'extraction') present
    - Exact review_id preserved across all 3 stages
    - Valid v1.0 schema, categories/subcategories, and PII masking
    - Verbatim evidence quotes exist inside that review's own cleaned_text
    - Human-review flag propagated from cleaning/classification to extraction
    """
    data, err = parse_json_response(raw_text)
    if err or data is None:
        return ValidationResult(False, None, [err or "Malformed JSON"])

    errors: list[str] = []
    for key in ("cleaning", "classification", "extraction"):
        if key not in data or not isinstance(data[key], dict):
            errors.append(f"Missing or invalid '{key}' object")
    if errors:
        return ValidationResult(False, None, errors)

    for stage_key in ("cleaning", "classification", "extraction"):
        sub_res = validate_stage_output(
            stage_key,
            json.dumps(data[stage_key]),
            expected_review_id=expected_review_id,
        )
        if not sub_res.is_valid:
            errors.extend(f"{stage_key}: {e}" for e in sub_res.errors)

    cleaned_text = str(data["cleaning"].get("cleaned_text", ""))
    if PII_LEAK_RE.search(cleaned_text):
        errors.append("cleaning: unmasked PII pattern detected in cleaned_text")

    for idx, item in enumerate(data["classification"].get("classifications", [])):
        ev = str(item.get("evidence_text", ""))
        if ev and ev not in cleaned_text:
            errors.append(f"classification[{idx}]: evidence_text not found verbatim in cleaned_text")

    for idx, item in enumerate(data["extraction"].get("extracted_complaints", [])):
        ev = str(item.get("evidence_text", ""))
        if ev and ev not in cleaned_text:
            errors.append(f"extraction[{idx}]: evidence_text not found verbatim in cleaned_text")

    if (
        data["cleaning"].get("requires_human_review") is True
        or data["classification"].get("requires_human_review") is True
    ) and data["extraction"].get("requires_human_review") is not True:
        errors.append("extraction: must propagate requires_human_review=true from cleaning/classification")

    return ValidationResult(len(errors) == 0, data if not errors else None, errors)


def validate_v1_2_batch_output(raw_text: str, expected_review_ids: list[str]) -> ValidationResult:
    """
    Validate Iteration 2 (v1.2) multi-review batch JSON output:
    - 'batch_results' list and 'missing_or_malformed_reviews' list present
    - No silent omissions (every expected_review_id accounted for)
    - No duplicate review_ids
    - Strict cross-review isolation (each item's evidence must appear in its own cleaned_text)
    """
    if len(expected_review_ids) > 5:
        return ValidationResult(False, None, ["Batch size exceeds maximum of 5 reviews"])

    data, err = parse_json_response(raw_text)
    if err or data is None:
        return ValidationResult(False, None, [err or "Malformed JSON"])

    errors: list[str] = []
    if not isinstance(data.get("batch_results"), list):
        errors.append("Missing or invalid 'batch_results' list")
    if not isinstance(data.get("missing_or_malformed_reviews"), list):
        errors.append("Missing or invalid 'missing_or_malformed_reviews' list")
    if errors:
        return ValidationResult(False, None, errors)

    seen_ids: list[str] = []
    for idx, entry in enumerate(data["batch_results"]):
        if not isinstance(entry, dict) or not isinstance(entry.get("review_id"), str):
            errors.append(f"batch_results[{idx}] missing string 'review_id'")
            continue
        rid = entry["review_id"]
        if rid in seen_ids:
            errors.append(f"Duplicate review_id '{rid}' in batch_results")
        seen_ids.append(rid)
        if rid not in expected_review_ids:
            errors.append(f"Unexpected review_id '{rid}' not in expected batch")
            continue

        item_res = validate_v1_1_output(
            json.dumps(
                {
                    "cleaning": entry.get("cleaning"),
                    "classification": entry.get("classification"),
                    "extraction": entry.get("extraction"),
                }
            ),
            expected_review_id=rid,
        )
        if not item_res.is_valid:
            errors.extend(f"{rid}: {e}" for e in item_res.errors)

    missing_reported = {
        m.get("review_id")
        for m in data["missing_or_malformed_reviews"]
        if isinstance(m, dict) and isinstance(m.get("review_id"), str)
    }
    silently_omitted = [rid for rid in expected_review_ids if rid not in seen_ids and rid not in missing_reported]
    if silently_omitted:
        errors.append(f"Silently omitted review_ids: {silently_omitted}")

    return ValidationResult(len(errors) == 0, data if not errors else None, errors)


def run_mock_demo_on_five() -> tuple[list[dict], dict]:
    """
    Run local MockLLMProvider demonstration for v1.1 and v1.2 on the 5 Phase 8.1 reviews.
    Clearly labelled Mock Demonstration (NOT live Gemini execution).
    """
    target_ids = ["PM-REV-0002", "PM-REV-0003", "PM-REV-0007", "PM-REV-0009", "PM-REV-0010"]
    with (DATA_DIR / "tool_comparison_test.csv").open("r", encoding="utf-8") as f:
        rev_map = {r["review_id"]: r for r in csv.DictReader(f)}

    provider = MockLLMProvider()
    v1_1_outputs: list[dict] = []
    for rid in target_ids:
        r = rev_map[rid]
        c_raw = provider.generate("cleaning", "", {"review_id": rid, "review_text": r["review_text"]}).raw_text
        c_obj = json.loads(c_raw)
        clf_raw = provider.generate("classification", "", {"review_id": rid, "cleaned_text": c_obj["cleaned_text"]}).raw_text
        clf_obj = json.loads(clf_raw)
        ext_raw = provider.generate(
            "extraction",
            "",
            {
                "review_id": rid,
                "cleaned_text": c_obj["cleaned_text"],
                "classification_result": clf_obj,
                "review_metadata": {"review_date": r["review_date"], "is_sale_week": r["is_sale_week"] == "True"},
            },
        ).raw_text
        ext_obj = json.loads(ext_raw)
        combined = {"cleaning": c_obj, "classification": clf_obj, "extraction": ext_obj}
        res = validate_v1_1_output(json.dumps(combined), expected_review_id=rid)
        assert res.is_valid, f"Mock v1.1 validation failed for {rid}: {res.errors}"
        v1_1_outputs.append({"review_id": rid, **combined})

    v1_2_batch = {"batch_results": v1_1_outputs, "missing_or_malformed_reviews": []}
    batch_res = validate_v1_2_batch_output(json.dumps(v1_2_batch), expected_review_ids=target_ids)
    assert batch_res.is_valid, f"Mock v1.2 validation failed: {batch_res.errors}"
    return v1_1_outputs, v1_2_batch


if __name__ == "__main__":
    v11, v12 = run_mock_demo_on_five()
    print(f"Mock Demonstration PASS: v1.1 validated {len(v11)}/5 reviews; v1.2 batch validated {len(v12['batch_results'])}/5 reviews.")

#!/usr/bin/env python3
"""
Unit Tests for Phase 8.2 Controlled Improvement Iterations (v1.1 & v1.2)
Tests three-stage completeness, review_id preservation, taxonomy validity,
PII masking, verbatim evidence, multi-review isolation, missing review detection,
human-review flag preservation, and invalid JSON handling.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from phase8_2_iterations import (
    run_mock_demo_on_five,
    validate_v1_1_output,
    validate_v1_2_batch_output,
)


def make_valid_v1_1(rid: str = "PM-REV-T1", text: str = "The package arrived five days late.", hr: bool = False) -> dict:
    return {
        "cleaning": {
            "review_id": rid,
            "cleaned_text": text,
            "detected_sensitive_information": [],
            "anonymisation_actions": [],
            "information_preserved": "Complaint preserved.",
            "requires_human_review": hr,
            "review_notes": "Clean",
        },
        "classification": {
            "review_id": rid,
            "classifications": [
                {
                    "category": "Delivery & Logistics",
                    "subcategory": "Late Delivery",
                    "evidence_text": text,
                    "confidence": 0.95,
                    "classification_reason": "Late arrival.",
                }
            ],
            "requires_human_review": hr,
        },
        "extraction": {
            "review_id": rid,
            "extracted_complaints": [
                {
                    "complaint_description": "Late delivery",
                    "category": "Delivery & Logistics",
                    "subcategory": "Late Delivery",
                    "evidence_text": text,
                    "customer_concern": "Delayed parcel",
                    "expected_outcome": "Not explicitly stated",
                    "sentiment": "Negative",
                    "is_delivery_complaint": True,
                    "is_sale_week": True,
                }
            ],
            "extraction_notes": "Extracted",
            "requires_human_review": hr,
        },
    }


class TestPhase82Iterations(unittest.TestCase):
    def test_01_three_stage_completeness(self) -> None:
        incomplete = {"cleaning": make_valid_v1_1()["cleaning"], "classification": make_valid_v1_1()["classification"]}
        res = validate_v1_1_output(json.dumps(incomplete), expected_review_id="PM-REV-T1")
        self.assertFalse(res.is_valid)
        self.assertTrue(any("extraction" in e for e in res.errors))

    def test_02_review_id_preservation(self) -> None:
        bad = make_valid_v1_1(rid="PM-REV-T1")
        bad["extraction"]["review_id"] = "PM-REV-WRONG"
        res = validate_v1_1_output(json.dumps(bad), expected_review_id="PM-REV-T1")
        self.assertFalse(res.is_valid)

    def test_03_category_and_subcategory_validity(self) -> None:
        bad = make_valid_v1_1()
        bad["classification"]["classifications"][0]["category"] = "Invented Category"
        res = validate_v1_1_output(json.dumps(bad), expected_review_id="PM-REV-T1")
        self.assertFalse(res.is_valid)

    def test_04_pii_masking_enforced(self) -> None:
        bad = make_valid_v1_1(text="My order PM-ORD-50014 arrived late.")
        res = validate_v1_1_output(json.dumps(bad), expected_review_id="PM-REV-T1")
        self.assertFalse(res.is_valid)
        self.assertTrue(any("pii" in e.lower() for e in res.errors))

    def test_05_evidence_quotation_preservation(self) -> None:
        bad = make_valid_v1_1(text="The package arrived five days late.")
        bad["classification"]["classifications"][0]["evidence_text"] = "Quoted text from another review"
        res = validate_v1_1_output(json.dumps(bad), expected_review_id="PM-REV-T1")
        self.assertFalse(res.is_valid)

    def test_06_multi_review_isolation(self) -> None:
        r1 = make_valid_v1_1(rid="PM-REV-1", text="Late delivery in Madhapur.")
        r2 = make_valid_v1_1(rid="PM-REV-2", text="Damaged box in Uppal.")
        # Cross-contaminate r2 evidence with r1 text
        r2["classification"]["classifications"][0]["evidence_text"] = "Late delivery in Madhapur."
        batch = {"batch_results": [{"review_id": "PM-REV-1", **r1}, {"review_id": "PM-REV-2", **r2}], "missing_or_malformed_reviews": []}
        res = validate_v1_2_batch_output(json.dumps(batch), expected_review_ids=["PM-REV-1", "PM-REV-2"])
        self.assertFalse(res.is_valid)

    def test_07_missing_review_detection(self) -> None:
        r1 = make_valid_v1_1(rid="PM-REV-1")
        batch = {"batch_results": [{"review_id": "PM-REV-1", **r1}], "missing_or_malformed_reviews": []}
        res = validate_v1_2_batch_output(json.dumps(batch), expected_review_ids=["PM-REV-1", "PM-REV-2"])
        self.assertFalse(res.is_valid)
        self.assertTrue(any("Silently omitted" in e for e in res.errors))

    def test_08_human_review_flag_preservation(self) -> None:
        bad = make_valid_v1_1(hr=True)
        bad["extraction"]["requires_human_review"] = False
        res = validate_v1_1_output(json.dumps(bad), expected_review_id="PM-REV-T1")
        self.assertFalse(res.is_valid)

    def test_09_invalid_json_and_mock_demo_five(self) -> None:
        self.assertFalse(validate_v1_1_output("{invalid json", "PM-REV-T1").is_valid)
        self.assertFalse(validate_v1_2_batch_output("{invalid json", ["PM-REV-1"]).is_valid)
        v11, v12 = run_mock_demo_on_five()
        self.assertEqual(len(v11), 5)
        self.assertEqual(len(v12["batch_results"]), 5)


if __name__ == "__main__":
    unittest.main()

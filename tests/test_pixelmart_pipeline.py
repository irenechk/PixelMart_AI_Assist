#!/usr/bin/env python3
"""
Automated Unit & Integration Tests for PixelMart (Phase 6)
Tests all core pipeline invariants without modifying Phase 1–3 taxonomy or datasets.
"""

from __future__ import annotations

import csv
import os
import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from analyse_sale_weeks import compute_ranked_complaints, compute_verified_counts
from json_validator import validate_stage_output
from llm_provider import GeminiProvider, MockLLMProvider, OpenAIProvider
from process_reviews import merge_chunk_extractions
from review_chunker import chunk_review, reconstruct_review


class TestPixelMartPipeline(unittest.TestCase):
    def test_01_unique_review_counting_no_double_count(self) -> None:
        raw = [{"review_id": "R1", "is_sale_week": "True"}]
        ext = [
            {"review_id": "R1", "category": "Delivery & Logistics", "subcategory": "Late Delivery", "is_sale_week": "True"},
            {"review_id": "R1", "category": "Delivery & Logistics", "subcategory": "Late Delivery", "is_sale_week": "True"},
        ]
        ver = compute_verified_counts(ext, raw)
        self.assertEqual(len(ver), 1)
        self.assertEqual(ver[0]["complaint_record_count"], 2)
        self.assertEqual(ver[0]["unique_review_count"], 1)

    def test_02_multi_complaint_review_counts_each_subcategory(self) -> None:
        raw = [{"review_id": "R2", "is_sale_week": "False"}]
        ext = [
            {"review_id": "R2", "category": "Delivery & Logistics", "subcategory": "Late Delivery", "is_sale_week": "False"},
            {"review_id": "R2", "category": "Product Quality & Accuracy", "subcategory": "Not as Described", "is_sale_week": "False"},
        ]
        ver = compute_verified_counts(ext, raw)
        self.assertEqual(len(ver), 2)
        self.assertTrue(all(v["unique_review_count"] == 1 for v in ver))

    def test_03_no_complaint_excluded_from_verified_counts(self) -> None:
        raw = [{"review_id": "R3", "is_sale_week": "True"}]
        ext = [{"review_id": "R3", "category": "NO_COMPLAINT", "subcategory": "None", "is_sale_week": "True"}]
        ver = compute_verified_counts(ext, raw)
        self.assertEqual(ver, [])

    def test_04_other_or_unclear_requires_human_review(self) -> None:
        bad = '{"review_id": "R4", "classifications": [{"category": "OTHER_OR_UNCLEAR", "subcategory": "Insufficient Evidence", "evidence_text": "Bad", "confidence": 0.4, "classification_reason": "Vague"}], "requires_human_review": false}'
        res = validate_stage_output("classification", bad, expected_review_id="R4")
        self.assertFalse(res.is_valid)

        good = bad.replace("false", "true")
        res_ok = validate_stage_output("classification", good, expected_review_id="R4")
        self.assertTrue(res_ok.is_valid)

    def test_05_long_review_chunk_reconstruction(self) -> None:
        long_text = " ".join(f"Sentence number {i} explains a delivery issue in Hyderabad." for i in range(1, 25))
        chunks = chunk_review("R5", long_text, "2026-10-20", True, "Mega Diwali Sale")
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(c.review_id == "R5" for c in chunks))
        self.assertEqual(reconstruct_review(chunks).split(), long_text.split())

    def test_06_overlapping_chunk_deduplication(self) -> None:
        clfs = [
            {"classifications": [{"category": "OTHER_OR_UNCLEAR", "subcategory": "Insufficient Evidence", "evidence_text": "intro", "confidence": 0.4, "classification_reason": "vague"}], "requires_human_review": True},
            {"classifications": [{"category": "Delivery & Logistics", "subcategory": "Late Delivery", "evidence_text": "late", "confidence": 0.9, "classification_reason": "late"}], "requires_human_review": False},
            {"classifications": [{"category": "Delivery & Logistics", "subcategory": "Late Delivery", "evidence_text": "late", "confidence": 0.9, "classification_reason": "late"}], "requires_human_review": False},
        ]
        exts = [
            {"extracted_complaints": [], "requires_human_review": False},
            {"extracted_complaints": [{"category": "Delivery & Logistics", "subcategory": "Late Delivery", "evidence_text": "late", "complaint_description": "d", "customer_concern": "c", "expected_outcome": "Not explicitly stated", "sentiment": "Negative", "is_delivery_complaint": True, "is_sale_week": True}], "requires_human_review": False},
            {"extracted_complaints": [{"category": "Delivery & Logistics", "subcategory": "Late Delivery", "evidence_text": "late", "complaint_description": "d", "customer_concern": "c", "expected_outcome": "Not explicitly stated", "sentiment": "Negative", "is_delivery_complaint": True, "is_sale_week": True}], "requires_human_review": False},
        ]
        m_clf, m_ext, h_flag = merge_chunk_extractions("R6", exts, clfs)
        self.assertEqual(len(m_clf), 1)
        self.assertEqual(len(m_ext), 1)
        self.assertFalse(h_flag)

    def test_07_sale_week_denominators_and_zero_guard(self) -> None:
        raw = [
            {"review_id": "S1", "is_sale_week": "True"},
            {"review_id": "S2", "is_sale_week": "True"},
            {"review_id": "N1", "is_sale_week": "False"},
        ]
        ver = [
            {
                "category": "Delivery & Logistics",
                "subcategory": "Delayed Dispatch",
                "is_delivery_complaint": "True",
                "complaint_record_count": 1,
                "unique_review_count": 1,
                "sale_week_unique_review_count": 1,
                "normal_week_unique_review_count": 0,
            }
        ]
        ranked = compute_ranked_complaints(ver, raw)
        self.assertEqual(ranked[0]["sale_week_rate"], 0.5)
        self.assertEqual(ranked[0]["normal_week_rate"], 0.0)
        self.assertEqual(ranked[0]["percentage_change"], "Undefined (normal_week_rate is 0)")

    def test_08_json_validation_rejects_malformed(self) -> None:
        res = validate_stage_output("cleaning", "{bad json", expected_review_id="R8")
        self.assertFalse(res.is_valid)

    def test_09_pii_masking_in_mock_provider(self) -> None:
        provider = MockLLMProvider()
        resp = provider.generate(
            "cleaning",
            "",
            {"review_id": "R9", "review_text": "My name is Aarav Sharma (order PM-ORD-50123), call 9000012345 or aarav.test@example.in."},
        )
        val = validate_stage_output("cleaning", resp.raw_text, expected_review_id="R9")
        self.assertTrue(val.is_valid)
        cleaned = val.data["cleaned_text"]
        self.assertIn("[NAME]", cleaned)
        self.assertIn("[ORDER_ID]", cleaned)
        self.assertIn("[PHONE]", cleaned)
        self.assertIn("[EMAIL]", cleaned)

    def test_10_excel_formula_generation(self) -> None:
        xlsx = BASE_DIR / "outputs" / "PixelMart_Analysis.xlsx"
        if not xlsx.exists():
            xlsx = BASE_DIR / "PixelMart_Analysis.xlsx"
        self.assertTrue(xlsx.exists())

    def test_11_missing_live_keys_and_not_run_status(self) -> None:
        orig_o = os.environ.pop("OPENAI_API_KEY", None)
        orig_g = os.environ.pop("GEMINI_API_KEY", None)
        try:
            with self.assertRaises(RuntimeError):
                OpenAIProvider()
            with self.assertRaises(RuntimeError):
                GeminiProvider()
        finally:
            if orig_o is not None:
                os.environ["OPENAI_API_KEY"] = orig_o
            if orig_g is not None:
                os.environ["GEMINI_API_KEY"] = orig_g

        with (BASE_DIR / "reports" / "Tool_Comparison_Scores.csv").open("r", encoding="utf-8") as f:
            live_scores = list(csv.DictReader(f))
        self.assertEqual(len(live_scores), 36)
        self.assertEqual(sum(1 for s in live_scores if s["chatgpt_status"] != "NOT_RUN"), 5)
        self.assertEqual(sum(1 for s in live_scores if s["chatgpt_status"] == "NOT_RUN"), 31)
        self.assertEqual(sum(1 for s in live_scores if s["gemini_status"] != "NOT_RUN"), 5)
        self.assertEqual(sum(1 for s in live_scores if s["gemini_status"] == "NOT_RUN"), 31)

        with (BASE_DIR / "reports" / "Validation_Scores.csv").open("r", encoding="utf-8") as f:
            mock_scores = list(csv.DictReader(f))
        self.assertEqual(len(mock_scores), 36)
        self.assertEqual(sum(1 for s in mock_scores if s["mock_demo_status"] == "EXECUTED_MOCK_DEMO"), 36)


if __name__ == "__main__":
    unittest.main()

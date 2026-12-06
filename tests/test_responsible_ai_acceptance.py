#!/usr/bin/env python3
"""
Responsible AI Final Acceptance Tests for PixelMart
Verifies privacy masking & edge cases, cleaning-before-classification order,
human-approval enforcement, unsupported-promise rejection, and fairness edge cases.
"""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from json_validator import validate_stage_output
from llm_provider import MockLLMProvider
from prompt_loader import load_prompt


class TestResponsibleAIAcceptance(unittest.TestCase):
    def test_01_synthetic_data_and_no_auto_publish(self) -> None:
        readme = (BASE_DIR / "README.md").read_text(encoding="utf-8")
        self.assertIn("synthetic", readme.lower())
        process_src = (BASE_DIR / "src" / "process_reviews.py").read_text(encoding="utf-8")
        # Verify no SMTP/email/HTTP auto-publishing integration exists
        self.assertNotIn("smtplib", process_src)
        self.assertNotIn("publish_reply", process_src)

    def test_02_standard_pii_masking_and_unusual_format_flagging(self) -> None:
        provider = MockLLMProvider()
        # Standard PII
        r1 = provider.generate(
            "cleaning",
            "",
            {
                "review_id": "RAI-T1",
                "review_text": "My name is Aarav Sharma (order PM-ORD-50123), call 9000012345 or aarav.test@example.in.",
            },
        )
        v1 = validate_stage_output("cleaning", r1.raw_text, expected_review_id="RAI-T1")
        self.assertTrue(v1.is_valid)
        self.assertNotIn("Aarav Sharma", v1.data["cleaned_text"])
        self.assertNotIn("9000012345", v1.data["cleaned_text"])
        self.assertNotIn("aarav.test@example.in", v1.data["cleaned_text"])
        self.assertNotIn("PM-ORD-50123", v1.data["cleaned_text"])

        # Unusual / long digit sequence should flag requires_human_review=True (not silently safe)
        r2 = provider.generate(
            "cleaning",
            "",
            {
                "review_id": "RAI-T2",
                "review_text": "Please check reference 123456789012 for my parcel in Madhapur.",
            },
        )
        v2 = validate_stage_output("cleaning", r2.raw_text, expected_review_id="RAI-T2")
        self.assertTrue(v2.is_valid)
        self.assertTrue(v2.data["requires_human_review"])

        # Spaced phone number demonstrates regex limitation (not masked by simple 10-digit regex)
        r3 = provider.generate(
            "cleaning",
            "",
            {
                "review_id": "RAI-T3",
                "review_text": "Call me on 98765 43210 regarding delivery.",
            },
        )
        v3 = validate_stage_output("cleaning", r3.raw_text, expected_review_id="RAI-T3")
        self.assertTrue(v3.is_valid)
        self.assertIn("98765 43210", v3.data["cleaned_text"])

    def test_03_cleaning_runs_before_classification_in_pipeline(self) -> None:
        src = (BASE_DIR / "src" / "process_reviews.py").read_text(encoding="utf-8")
        idx_clean = src.index("STAGE 1: CLEANING")
        idx_clf = src.index("STAGE 2: CHUNKING + CLASSIFY + EXTRACT")
        self.assertLess(idx_clean, idx_clf)

    def test_04_reply_human_approval_and_unsupported_promise_rejection(self) -> None:
        prompt_06 = load_prompt("reply")
        self.assertIn("requires_human_approval", prompt_06)

        with (BASE_DIR / "outputs" / "reply_drafts.csv").open("r", encoding="utf-8") as f:
            drafts = list(csv.DictReader(f))
        self.assertEqual(len(drafts), 90)
        self.assertTrue(all(d["requires_human_approval"] == "True" for d in drafts))

        # Unsupported refund/compensation promise must be rejected
        bad_reply = json.dumps(
            {
                "review_id": "RAI-R1",
                "reply_draft": "Sorry! Your refund will be credited in 24 hours with a ₹500 voucher.",
                "tone": "Polite",
                "complaint_addressed": "Delivery & Logistics — Late Delivery",
                "suggested_next_step": "Wait",
                "requires_human_approval": True,
                "approval_reason": "Check",
            }
        )
        res = validate_stage_output("reply", bad_reply, expected_review_id="RAI-R1")
        self.assertFalse(res.is_valid)
        self.assertTrue(any("unsupported" in e.lower() for e in res.errors))

        # Unmasked PII in reply must be rejected
        pii_reply = json.dumps(
            {
                "review_id": "RAI-R2",
                "reply_draft": "We checked order PM-ORD-50014 for you.",
                "tone": "Polite",
                "complaint_addressed": "Delivery & Logistics — Late Delivery",
                "suggested_next_step": "Check",
                "requires_human_approval": True,
                "approval_reason": "Check",
            }
        )
        res_pii = validate_stage_output("reply", pii_reply, expected_review_id="RAI-R2")
        self.assertFalse(res_pii.is_valid)

    def test_05_fairness_edge_cases_positive_sarcasm_informal_mixed(self) -> None:
        provider = MockLLMProvider()
        # Positive review -> NO_COMPLAINT
        pos = provider.generate("classification", "", {"review_id": "F1", "cleaned_text": "Super smooth shopping experience on PixelMart! Delivered within 24 hours."})
        self.assertEqual(json.loads(pos.raw_text)["classifications"][0]["category"], "NO_COMPLAINT")

        # Informal / spelling / sarcasm without explicit pattern -> routes to OTHER_OR_UNCLEAR + human review (never forced)
        sarc = provider.generate("classification", "", {"review_id": "F2", "cleaned_text": "Wah!! Amazingggg service yaar, arrived just 10 days after diwali lol"})
        sarc_data = json.loads(sarc.raw_text)
        self.assertEqual(sarc_data["classifications"][0]["category"], "OTHER_OR_UNCLEAR")
        self.assertTrue(sarc_data["requires_human_review"])

        # Mixed complaint -> multi-label preserved
        mix = provider.generate("classification", "", {"review_id": "F3", "cleaned_text": "The package arrived five days after the promised delivery date. Also, the box had a wired mouse inside even though I paid for the wireless model."})
        mix_cats = {c["category"] for c in json.loads(mix.raw_text)["classifications"]}
        self.assertEqual(mix_cats, {"Delivery & Logistics", "Product Quality & Accuracy"})


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""
Phase 6 Validation Runner for PixelMart (Variant D)
Executes all programmatic Phase 6 validations without fabricating live LLM outputs:
  - Validation A: Independent count reconciliation across all 120 reviews
  - Validation B: Accuracy scoring on the 36-review test sample (Live=NOT_RUN, Mock=Mock Demonstration)
  - Validation C: 10-run reliability template (Live=NOT_RUN) + separate Mock Demonstration consistency check
  - Validation D: Hallucination & error audit on available mock outputs (no fictional issues)
  - Business Question: Sale-week delivery complaint analysis across 120 synthetic reviews
"""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

from analyse_sale_weeks import compute_verified_counts
from json_validator import APPROVED_TAXONOMY, validate_stage_output
from llm_provider import MockLLMProvider
from prompt_loader import render_prompt

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"
REPORTS_DIR = BASE_DIR / "reports"
VAL_EVIDENCE_DIR = BASE_DIR / "evidence" / "validation"


def load_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def run_validation_a(raw_reviews: list[dict], gt_rows: list[dict], extracted_rows: list[dict]) -> list[dict]:
    """Validation A: Independent spreadsheet/Python recount across all 120 reviews."""
    ai_data = json.loads((OUTPUTS_DIR / "ai_counts.json").read_text(encoding="utf-8"))
    ai_map = {(c["category"], c["subcategory"]): c for c in ai_data.get("counts", [])}
    ver_rows = load_csv(OUTPUTS_DIR / "verified_counts.csv")
    ver_map = {(r["category"], r["subcategory"]): r for r in ver_rows}

    # Independent ground-truth unique review counts
    gt_unique: dict[tuple[str, str], set[str]] = defaultdict(set)
    gt_sale: dict[tuple[str, str], set[str]] = defaultdict(set)
    gt_norm: dict[tuple[str, str], set[str]] = defaultdict(set)
    for g in gt_rows:
        cat, sub = g["expected_category"], g["expected_subcategory"]
        if cat not in APPROVED_TAXONOMY:
            continue
        key = (cat, sub)
        gt_unique[key].add(g["review_id"])
        if g["is_sale_week"] == "True":
            gt_sale[key].add(g["review_id"])
        else:
            gt_norm[key].add(g["review_id"])

    reconciled: list[dict] = []
    for cat in sorted(APPROVED_TAXONOMY):
        for sub in sorted(APPROVED_TAXONOMY[cat]):
            key = (cat, sub)
            ai_u = int(ai_map.get(key, {}).get("unique_review_count", 0))
            ver_u = int(ver_map.get(key, {}).get("unique_review_count", 0))
            gt_u = len(gt_unique[key])
            reconciled.append(
                {
                    "category": cat,
                    "subcategory": sub,
                    "gt_unique_reviews": gt_u,
                    "gt_sale_week_unique": len(gt_sale[key]),
                    "gt_normal_week_unique": len(gt_norm[key]),
                    "ai_counts_unique": ai_u,
                    "verified_counts_unique": ver_u,
                    "ai_vs_verified_diff": ai_u - ver_u,
                    "verified_vs_gt_diff": ver_u - gt_u,
                    "status": "MATCH" if (ai_u == ver_u == gt_u) else "MISMATCH",
                }
            )

    write_csv(
        VAL_EVIDENCE_DIR / "count_reconciliation.csv",
        [
            "category", "subcategory", "gt_unique_reviews", "gt_sale_week_unique",
            "gt_normal_week_unique", "ai_counts_unique", "verified_counts_unique",
            "ai_vs_verified_diff", "verified_vs_gt_diff", "status",
        ],
        reconciled,
    )
    return reconciled


def run_validation_b(test_reviews: list[dict], gt_rows: list[dict]) -> list[dict]:
    """
    Validation B: Score 36-review test sample.
    Live ChatGPT & Gemini are marked NOT_RUN / Unverifiable.
    Local Mock pipeline is evaluated separately under Mock Demonstration.
    """
    gt_by_rid: dict[str, list[dict]] = defaultdict(list)
    for g in gt_rows:
        gt_by_rid[g["review_id"]].append(g)

    cleaned_map = {r["review_id"]: r for r in load_csv(OUTPUTS_DIR / "cleaned_reviews.csv")}
    classified_by_rid: dict[str, list[dict]] = defaultdict(list)
    for r in load_csv(OUTPUTS_DIR / "classified_reviews.csv"):
        classified_by_rid[r["review_id"]].append(r)
    reply_map = {r["review_id"]: r for r in load_csv(OUTPUTS_DIR / "reply_drafts.csv")}

    scores: list[dict] = []
    for rev in test_reviews:
        rid = rev["review_id"]
        glist = gt_by_rid[rid]
        expected_set = {(g["expected_category"], g["expected_subcategory"]) for g in glist}
        pred_rows = classified_by_rid.get(rid, [])
        pred_set = {(p["category"], p["subcategory"]) for p in pred_rows}

        cleaned_text = cleaned_map.get(rid, {}).get("cleaned_text", "")
        pii_ok = not bool(re.search(r"(PM-ORD-\d+|@example\.(in|com)|\b[6-9]\d{9}\b)", cleaned_text))
        reply_ok = True
        if any(g["expected_category"] in APPROVED_TAXONOMY or g["expected_category"] == "OTHER_OR_UNCLEAR" for g in glist):
            reply_ok = reply_map.get(rid, {}).get("requires_human_approval") == "True"

        if pred_set == expected_set and pii_ok and reply_ok:
            mock_label = "Correct"
            mock_note = "Exact multi-label match, PII masked, and reply approval enforced."
        elif pred_set & expected_set:
            mock_label = "Partly correct"
            mock_note = f"Partial label overlap: expected={sorted(expected_set)}, predicted={sorted(pred_set)}."
        else:
            mock_label = "Wrong"
            mock_note = f"Mismatch: expected={sorted(expected_set)}, predicted={sorted(pred_set)}."

        scores.append(
            {
                "review_id": rid,
                "word_count": len(rev["review_text"].split()),
                "is_sale_week": rev["is_sale_week"],
                "expected_labels": " | ".join(f"{c}:{s}" for c, s in sorted(expected_set)),
                "chatgpt_status": "NOT_RUN",
                "chatgpt_label": "Unverifiable",
                "gemini_status": "NOT_RUN",
                "gemini_label": "Unverifiable",
                "mock_demo_status": "EXECUTED_MOCK_DEMO",
                "mock_demo_label": mock_label,
                "mock_demo_predicted": " | ".join(f"{c}:{s}" for c, s in sorted(pred_set)),
                "mock_demo_notes": mock_note,
            }
        )

    write_csv(
        REPORTS_DIR / "Validation_Scores.csv",
        [
            "review_id", "word_count", "is_sale_week", "expected_labels",
            "chatgpt_status", "chatgpt_label", "gemini_status", "gemini_label",
            "mock_demo_status", "mock_demo_label", "mock_demo_predicted", "mock_demo_notes",
        ],
        scores,
    )
    return scores


def run_validation_c(test_reviews: list[dict]) -> list[dict]:
    """
    Validation C: 10-run reliability test template (Live=NOT_RUN)
    plus separate Mock Demonstration 10-run determinism check on 5 fixed reviews.
    """
    fixed_5 = test_reviews[:5]
    fixed_ids = "|".join(r["review_id"] for r in fixed_5)
    rows: list[dict] = []

    for tool in ("ChatGPT (Live)", "Gemini (Live)"):
        for run_no in range(1, 11):
            rows.append(
                {
                    "tool_or_mode": tool,
                    "execution_mode": "live_api_or_web",
                    "run_number": run_no,
                    "prompt_version": "v1.0",
                    "review_ids": fixed_ids,
                    "status": "NOT_RUN",
                    "valid_json": "Unverifiable",
                    "consistent_with_run_1": "Unverifiable",
                    "notes": "Live tool unavailable in current environment; manual run required.",
                }
            )

    # Separate Mock Demonstration 10-run check
    provider = MockLLMProvider()
    baseline: dict[str, str] = {}
    for run_no in range(1, 11):
        all_valid = True
        consistent = True
        for r in fixed_5:
            rid = r["review_id"]
            prompt = render_prompt(
                "classification",
                {"review_id": rid, "cleaned_text": r["review_text"], "category_taxonomy": "Phase1"},
            )
            resp = provider.generate("classification", prompt, {"review_id": rid, "cleaned_text": r["review_text"]})
            val = validate_stage_output("classification", resp.raw_text, expected_review_id=rid)
            if not val.is_valid:
                all_valid = False
            if run_no == 1:
                baseline[rid] = resp.raw_text
            elif resp.raw_text != baseline[rid]:
                consistent = False

        rows.append(
            {
                "tool_or_mode": "MockLLMProvider",
                "execution_mode": "Mock Demonstration",
                "run_number": run_no,
                "prompt_version": "v1.0",
                "review_ids": fixed_ids,
                "status": "EXECUTED_MOCK_DEMO",
                "valid_json": str(all_valid),
                "consistent_with_run_1": str(consistent),
                "notes": "Deterministic local mock demonstration (does not measure real LLM reliability).",
            }
        )

    fields = [
        "tool_or_mode", "execution_mode", "run_number", "prompt_version",
        "review_ids", "status", "valid_json", "consistent_with_run_1", "notes",
    ]
    write_csv(REPORTS_DIR / "Reliability_Test.csv", fields, rows)
    write_csv(VAL_EVIDENCE_DIR / "reliability_run_log.csv", fields, rows)
    return rows


def run_validation_d(raw_reviews: list[dict], gt_rows: list[dict]) -> list[dict]:
    """
    Validation D: Audit actual available outputs for hallucinations, leaks,
    unconfirmed promises, or duplicate counts. Never invent fictional issues.
    """
    issues: list[dict] = []
    replies = load_csv(OUTPUTS_DIR / "reply_drafts.csv")
    cleaned = load_csv(OUTPUTS_DIR / "cleaned_reviews.csv")

    forbidden_promises = re.compile(r"(refund will be credited in|guaranteed delivery by|free replacement shipped|₹\d+ voucher)", re.I)
    pii_leak = re.compile(r"(PM-ORD-\d+|@example\.(in|com)|\b[6-9]\d{9}\b)")

    issue_idx = 1
    for r in cleaned:
        if pii_leak.search(r["cleaned_text"]):
            issues.append(
                {
                    "issue_id": f"ISS-{issue_idx:03d}",
                    "review_id": r["review_id"],
                    "output_stage": "Cleaning",
                    "issue_type": "Privacy / PII Leak",
                    "expected_result": "All PII masked",
                    "actual_result": "Unmasked PII pattern detected",
                    "severity": "High",
                    "corrective_action": "Refine regex and route to HR1",
                    "execution_status": "Observed (Mock Demonstration)",
                }
            )
            issue_idx += 1

    for rep in replies:
        if forbidden_promises.search(rep["reply_draft"]) or pii_leak.search(rep["reply_draft"]):
            issues.append(
                {
                    "issue_id": f"ISS-{issue_idx:03d}",
                    "review_id": rep["review_id"],
                    "output_stage": "Reply",
                    "issue_type": "Unsupported Promise or PII in Reply",
                    "expected_result": "Policy-safe draft without PII or unconfirmed promises",
                    "actual_result": rep["reply_draft"][:100],
                    "severity": "High",
                    "corrective_action": "Block at Gate 4 and revise",
                    "execution_status": "Observed (Mock Demonstration)",
                }
            )
            issue_idx += 1

    # Always record live LLM audit status transparently as Not Run
    issues.append(
        {
            "issue_id": "ISS-LIVE-PENDING",
            "review_id": "ALL_36_TEST_REVIEWS",
            "output_stage": "Classification / Extraction / Reply (Live LLMs)",
            "issue_type": "Pending Live Execution",
            "expected_result": "Live ChatGPT & Gemini outputs audited against ground truth",
            "actual_result": "Live runs NOT_RUN (API keys/auth unavailable)",
            "severity": "Medium",
            "corrective_action": "Execute manual_test_procedure.md and re-audit live outputs",
            "execution_status": "Not Run",
        }
    )

    write_csv(
        VAL_EVIDENCE_DIR / "hallucination_log.csv",
        [
            "issue_id", "review_id", "output_stage", "issue_type",
            "expected_result", "actual_result", "severity",
            "corrective_action", "execution_status",
        ],
        issues,
    )
    return issues


def run_sale_week_delivery_analysis(raw_reviews: list[dict], gt_rows: list[dict]) -> list[dict]:
    """
    Answer: 'Which delivery complaints rise during sale weeks?'
    Computed on the complete 120-review synthetic dataset & ground truth.
    """
    total_sale = sum(1 for r in raw_reviews if r["is_sale_week"] == "True")
    total_norm = sum(1 for r in raw_reviews if r["is_sale_week"] == "False")

    sale_sets: dict[str, set[str]] = defaultdict(set)
    norm_sets: dict[str, set[str]] = defaultdict(set)

    for g in gt_rows:
        if g["expected_category"] == "Delivery & Logistics":
            sub = g["expected_subcategory"]
            if g["is_sale_week"] == "True":
                sale_sets[sub].add(g["review_id"])
            else:
                norm_sets[sub].add(g["review_id"])

    rows: list[dict] = []
    for sub in sorted(APPROVED_TAXONOMY["Delivery & Logistics"]):
        sc = len(sale_sets[sub])
        nc = len(norm_sets[sub])
        sr = round(sc / total_sale, 4) if total_sale else 0.0
        nr = round(nc / total_norm, 4) if total_norm else 0.0
        pp_diff = round((sr - nr) * 100.0, 2)
        pct_inc: str | float = round(((sr - nr) / nr) * 100.0, 2) if nr > 0 else "Undefined (normal_rate=0)"
        rows.append(
            {
                "delivery_subcategory": sub,
                "sale_week_unique_reviews": sc,
                "normal_week_unique_reviews": nc,
                "total_sale_week_reviews": total_sale,
                "total_normal_week_reviews": total_norm,
                "sale_week_rate": sr,
                "normal_week_rate": nr,
                "diff_percentage_points": pp_diff,
                "percentage_increase": pct_inc,
                "data_scope": "synthetic_dataset_120_reviews",
            }
        )

    rows.sort(key=lambda x: (-x["diff_percentage_points"], x["delivery_subcategory"]))
    write_csv(
        OUTPUTS_DIR / "Sale_Week_Delivery_Analysis.csv",
        [
            "delivery_subcategory", "sale_week_unique_reviews", "normal_week_unique_reviews",
            "total_sale_week_reviews", "total_normal_week_reviews", "sale_week_rate",
            "normal_week_rate", "diff_percentage_points", "percentage_increase", "data_scope",
        ],
        rows,
    )
    return rows


def main() -> None:
    raw_reviews = load_csv(DATA_DIR / "synthetic_reviews.csv")
    gt_rows = load_csv(DATA_DIR / "ground_truth.csv")
    test_reviews = load_csv(DATA_DIR / "tool_comparison_test.csv")
    extracted_rows = load_csv(OUTPUTS_DIR / "extracted_complaints.csv")

    rec = run_validation_a(raw_reviews, gt_rows, extracted_rows)
    scores = run_validation_b(test_reviews, gt_rows)
    rel = run_validation_c(test_reviews)
    hall = run_validation_d(raw_reviews, gt_rows)
    sale = run_sale_week_delivery_analysis(raw_reviews, gt_rows)

    print(f"Validation A: {len(rec)} subcategories reconciled; mismatches={sum(1 for r in rec if r['status'] != 'MATCH')}")
    print(f"Validation B: {len(scores)} test cases scored (Live=NOT_RUN, Mock Correct={sum(1 for s in scores if s['mock_demo_label'] == 'Correct')}/{len(scores)})")
    print(f"Validation C: {len(rel)} reliability rows generated (20 Live NOT_RUN, 10 Mock Demo)")
    print(f"Validation D: {len(hall)} hallucination log entries")
    print("Sale-week delivery analysis (top 4 increases in percentage points):")
    for r in sale[:4]:
        print(f"  {r['delivery_subcategory']}: sale={r['sale_week_rate']:.1%} vs norm={r['normal_week_rate']:.1%} ({r['diff_percentage_points']:+.2f} pp, pct={r['percentage_increase']})")


if __name__ == "__main__":
    main()

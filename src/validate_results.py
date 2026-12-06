#!/usr/bin/env python3
"""
Pipeline Output & Ground-Truth Validator for PixelMart (Phase 4)
Verifies all generated CSV/JSONL outputs against Phase 1 taxonomy,
Phase 3 contracts, and Phase 2 ground truth.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from json_validator import APPROVED_TAXONOMY
from review_chunker import ReviewChunk, reconstruct_review

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"


def validate_outputs() -> bool:
    with (DATA_DIR / "synthetic_reviews.csv").open("r", encoding="utf-8") as f:
        raw_reviews = list(csv.DictReader(f))
    with (DATA_DIR / "ground_truth.csv").open("r", encoding="utf-8") as f:
        gt_rows = list(csv.DictReader(f))
    with (OUTPUTS_DIR / "cleaned_reviews.csv").open("r", encoding="utf-8") as f:
        cleaned = list(csv.DictReader(f))
    with (OUTPUTS_DIR / "classified_reviews.csv").open("r", encoding="utf-8") as f:
        classified = list(csv.DictReader(f))
    with (OUTPUTS_DIR / "extracted_complaints.csv").open("r", encoding="utf-8") as f:
        extracted = list(csv.DictReader(f))
    with (OUTPUTS_DIR / "verified_counts.csv").open("r", encoding="utf-8") as f:
        verified = list(csv.DictReader(f))
    with (OUTPUTS_DIR / "reply_drafts.csv").open("r", encoding="utf-8") as f:
        replies = list(csv.DictReader(f))

    chunk_lines = (OUTPUTS_DIR / "chunk_results.jsonl").read_text(encoding="utf-8").splitlines()
    chunk_objs = [json.loads(line) for line in chunk_lines if line.strip()]

    checks: list[tuple[str, bool, str]] = []

    checks.append(("120 cleaned reviews match 120 raw reviews", len(cleaned) == len(raw_reviews) == 120, f"cleaned={len(cleaned)}"))

    leaked_pii = [
        r["review_id"]
        for r in cleaned
        if re.search(r"(PM-ORD-\d+|@example\.(in|com)|\b[6-9]\d{9}\b)", r["cleaned_text"])
    ]
    checks.append(("Zero unmasked order IDs, emails, or phones in cleaned_reviews.csv", len(leaked_pii) == 0, f"leaked={leaked_pii}"))

    # Verify chunk_results.jsonl reconstructs all reviews without losing text
    chunks_by_rid: dict[str, list[ReviewChunk]] = {}
    for obj in chunk_objs:
        chunks_by_rid.setdefault(obj["review_id"], []).append(
            ReviewChunk(
                review_id=obj["review_id"],
                chunk_id=obj["chunk_id"],
                chunk_index=obj["chunk_index"],
                total_chunks=obj["total_chunks"],
                chunk_text=obj["chunk_text"],
                overlap_context=obj["overlap_context"],
                review_date=obj["review_date"],
                is_sale_week=obj["is_sale_week"],
                sale_event=obj["sale_event"],
            )
        )
    recon_ok = all(
        reconstruct_review(chunks_by_rid[r["review_id"]]).split() == r["cleaned_text"].split()
        for r in cleaned
        if r["review_id"] in chunks_by_rid
    )
    checks.append(("Chunk reconstruction preserves all cleaned words", recon_ok, f"chunk_records={len(chunk_objs)}"))

    valid_cats = set(APPROVED_TAXONOMY.keys()) | {"NO_COMPLAINT", "OTHER_OR_UNCLEAR"}
    cats_ok = all(r["category"] in valid_cats for r in classified)
    checks.append(("All classified categories belong to Phase 1 taxonomy or conventions", cats_ok, f"rows={len(classified)}"))

    counts_ok = all(
        int(r["unique_review_count"]) <= 120 and r["count_source"] == "programmatic_verified"
        for r in verified
    )
    checks.append(("Verified counts <= 120 and labelled programmatic_verified", counts_ok, f"subcategories={len(verified)}"))

    replies_ok = len(replies) > 0 and all(r["requires_human_approval"] == "True" for r in replies)
    checks.append(("100% of reply drafts require human approval", replies_ok, f"drafts={len(replies)}"))

    # Ground-truth comparison (mock demonstration vs. synthetic ground truth)
    gt_pairs = {(g["review_id"], g["expected_category"], g["expected_subcategory"]) for g in gt_rows if g["expected_category"] in APPROVED_TAXONOMY}
    pred_pairs = {(e["review_id"], e["category"], e["subcategory"]) for e in extracted if e["category"] in APPROVED_TAXONOMY}
    tp = len(gt_pairs & pred_pairs)
    precision = tp / len(pred_pairs) if pred_pairs else 0.0
    recall = tp / len(gt_pairs) if gt_pairs else 0.0

    print("=== PHASE 4 OUTPUT VALIDATION ===")
    all_pass = True
    for label, ok, detail in checks:
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_pass = False
        print(f"[{status}] {label} — {detail}")

    print("\n=== MOCK DEMONSTRATION VS. SYNTHETIC GROUND TRUTH ===")
    print(f"Ground-truth complaint pairs: {len(gt_pairs)}")
    print(f"Extracted complaint pairs:    {len(pred_pairs)}")
    print(f"Exact-match TP:               {tp}")
    print(f"Precision / Recall:           {precision:.2%} / {recall:.2%}")
    return all_pass


if __name__ == "__main__":
    ok = validate_outputs()
    if not ok:
        raise SystemExit("Phase 4 validation failed.")

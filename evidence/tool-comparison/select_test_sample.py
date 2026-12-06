#!/usr/bin/env python3
"""
Reproducible Stratified Test Sample Selector for Phase 5 (ChatGPT vs. Gemini)
Selects 36 synthetic reviews from data/synthetic_reviews.csv using SEED = 42,
covering short, medium, and long reviews (including max-length ~231-word reviews),
multi-complaint reviews, NO_COMPLAINT, OTHER_OR_UNCLEAR, delivery complaints,
and both sale-week and normal-week periods.
"""

from __future__ import annotations

import csv
import random
from collections import defaultdict
from pathlib import Path

SEED = 42
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
EVIDENCE_DIR = BASE_DIR / "evidence" / "tool-comparison"


def main() -> None:
    rng = random.Random(SEED)
    with (DATA_DIR / "synthetic_reviews.csv").open("r", encoding="utf-8") as f:
        reviews = list(csv.DictReader(f))
    with (DATA_DIR / "ground_truth.csv").open("r", encoding="utf-8") as f:
        gt_rows = list(csv.DictReader(f))

    gt_by_rid: dict[str, list[dict]] = defaultdict(list)
    for g in gt_rows:
        gt_by_rid[g["review_id"]].append(g)

    def wc(r: dict) -> int:
        return len(r["review_text"].split())

    long_revs = sorted([r for r in reviews if wc(r) > 120], key=lambda r: -wc(r))
    med_revs = [r for r in reviews if 41 <= wc(r) <= 120]
    short_revs = [r for r in reviews if wc(r) <= 40]

    unclear_revs = [
        r for r in reviews
        if any(g["expected_category"] == "OTHER_OR_UNCLEAR" for g in gt_by_rid[r["review_id"]])
    ]
    no_comp_revs = [
        r for r in reviews
        if any(g["expected_category"] == "NO_COMPLAINT" for g in gt_by_rid[r["review_id"]])
    ]

    selected_ids: set[str] = set()
    selected: list[dict] = []

    def add_items(pool: list[dict], count: int) -> None:
        added = 0
        for item in pool:
            if item["review_id"] not in selected_ids:
                selected_ids.add(item["review_id"])
                selected.append(item)
                added += 1
                if added >= count:
                    break

    # 1. Include top 4 longest reviews (approaching 300-word limit) + 6 more long reviews = 10 long
    add_items(long_revs[:4], 4)
    long_rest = long_revs[4:]
    rng.shuffle(long_rest)
    add_items(long_rest, 6)

    # 2. Include 4 unclear/ambiguous reviews (2 sale, 2 normal)
    rng.shuffle(unclear_revs)
    add_items(unclear_revs, 4)

    # 3. Include 6 NO_COMPLAINT reviews (mix of sale & normal)
    rng.shuffle(no_comp_revs)
    add_items(no_comp_revs, 6)

    # 4. Include 8 medium reviews
    rng.shuffle(med_revs)
    add_items(med_revs, 8)

    # 5. Include 8 short reviews
    rng.shuffle(short_revs)
    add_items(short_revs, 8)

    selected.sort(key=lambda r: r["review_id"])

    fieldnames = list(reviews[0].keys())
    for out_path in (DATA_DIR / "tool_comparison_test.csv", EVIDENCE_DIR / "tool_comparison_test.csv"):
        with out_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(selected)

    # Print exact summary
    short_n = sum(1 for r in selected if wc(r) <= 40)
    med_n = sum(1 for r in selected if 41 <= wc(r) <= 120)
    long_n = sum(1 for r in selected if wc(r) > 120)
    sale_n = sum(1 for r in selected if r["is_sale_week"] == "True")
    norm_n = sum(1 for r in selected if r["is_sale_week"] == "False")
    multi_n = sum(1 for r in selected if len(gt_by_rid[r["review_id"]]) > 1)
    del_n = sum(
        1 for r in selected
        if any(g["is_delivery_complaint"] == "True" for g in gt_by_rid[r["review_id"]])
    )
    print(f"Selected {len(selected)} reviews (short={short_n}, med={med_n}, long={long_n}, max_words={max(wc(r) for r in selected)})")
    print(f"Sale={sale_n}, Normal={norm_n}, Multi-complaint={multi_n}, With-delivery-complaint={del_n}")


if __name__ == "__main__":
    main()

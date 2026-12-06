#!/usr/bin/env python3
"""
Programmatic Counting, Ranking, and Sale-Week Analysis for PixelMart (Phase 4)
Independently computes verified counts and sale-week vs. normal-week rates
from extracted complaints and raw review metadata.

Note: All outputs are explicitly labelled as derived from synthetic data.
"""

from __future__ import annotations

import csv
from pathlib import Path

from json_validator import APPROVED_TAXONOMY

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"


def compute_verified_counts(
    extracted_rows: list[dict],
    raw_reviews: list[dict],
) -> list[dict]:
    """
    Independently count complaint records and unique reviews by (category, subcategory).
    Guarantees a review_id is counted at most once per (category, subcategory),
    even if split into multiple chunks or mentioned multiple times.
    """
    sale_lookup = {r["review_id"]: (r["is_sale_week"] == "True") for r in raw_reviews}
    grouped: dict[tuple[str, str], dict] = {}

    for row in extracted_rows:
        cat = row["category"]
        sub = row["subcategory"]
        if cat not in APPROVED_TAXONOMY:
            continue
        rid = row["review_id"]
        is_sale = sale_lookup.get(rid, row.get("is_sale_week") == "True")
        key = (cat, sub)
        if key not in grouped:
            grouped[key] = {
                "category": cat,
                "subcategory": sub,
                "is_delivery_complaint": (cat == "Delivery & Logistics"),
                "complaint_record_count": 0,
                "unique_reviews": set(),
                "sale_reviews": set(),
                "normal_reviews": set(),
            }
        grouped[key]["complaint_record_count"] += 1
        grouped[key]["unique_reviews"].add(rid)
        if is_sale:
            grouped[key]["sale_reviews"].add(rid)
        else:
            grouped[key]["normal_reviews"].add(rid)

    verified: list[dict] = []
    for item in sorted(
        grouped.values(),
        key=lambda x: (-len(x["unique_reviews"]), x["category"], x["subcategory"]),
    ):
        verified.append(
            {
                "category": item["category"],
                "subcategory": item["subcategory"],
                "is_delivery_complaint": str(item["is_delivery_complaint"]),
                "complaint_record_count": item["complaint_record_count"],
                "unique_review_count": len(item["unique_reviews"]),
                "sale_week_unique_review_count": len(item["sale_reviews"]),
                "normal_week_unique_review_count": len(item["normal_reviews"]),
                "count_source": "programmatic_verified",
            }
        )
    return verified


def compute_ranked_complaints(
    verified_counts: list[dict],
    raw_reviews: list[dict],
) -> list[dict]:
    """Rank complaints by unique_review_count and compare sale-week vs. normal-week rates."""
    total_sale = sum(1 for r in raw_reviews if r["is_sale_week"] == "True")
    total_normal = sum(1 for r in raw_reviews if r["is_sale_week"] == "False")

    sorted_rows = sorted(
        verified_counts,
        key=lambda x: (-int(x["unique_review_count"]), x["category"], x["subcategory"]),
    )

    ranked: list[dict] = []
    for idx, row in enumerate(sorted_rows, start=1):
        sale_cnt = int(row["sale_week_unique_review_count"])
        norm_cnt = int(row["normal_week_unique_review_count"])
        sale_rate = round(sale_cnt / total_sale, 4) if total_sale > 0 else 0.0
        norm_rate = round(norm_cnt / total_normal, 4) if total_normal > 0 else 0.0
        abs_diff = round(sale_rate - norm_rate, 4)

        if norm_rate > 0:
            pct_change: str | float = round(((sale_rate - norm_rate) / norm_rate) * 100.0, 2)
            interp = (
                f"Sale-week rate {sale_rate:.1%} vs. normal-week rate {norm_rate:.1%} "
                f"({pct_change:+.1f}% change; abs diff {abs_diff:+.4f})."
            )
        else:
            pct_change = "Undefined (normal_week_rate is 0)"
            interp = (
                f"Normal-week rate is 0; percentage change undefined. "
                f"Absolute rate difference is {abs_diff:+.4f} ({sale_rate:.1%} in sale weeks)."
            )

        ranked.append(
            {
                "rank": idx,
                "category": row["category"],
                "subcategory": row["subcategory"],
                "is_delivery_complaint": row["is_delivery_complaint"],
                "unique_review_count": int(row["unique_review_count"]),
                "sale_week_unique_review_count": sale_cnt,
                "normal_week_unique_review_count": norm_cnt,
                "total_sale_week_reviews": total_sale,
                "total_normal_week_reviews": total_normal,
                "sale_week_rate": sale_rate,
                "normal_week_rate": norm_rate,
                "percentage_change": pct_change,
                "absolute_rate_difference": abs_diff,
                "interpretation": interp,
                "data_scope": "synthetic_test_data",
            }
        )
    return ranked


def run_analysis() -> tuple[list[dict], list[dict]]:
    """Load CSVs from disk, compute verified counts & rankings, and write outputs."""
    with (DATA_DIR / "synthetic_reviews.csv").open("r", encoding="utf-8") as f:
        raw_reviews = list(csv.DictReader(f))
    with (OUTPUTS_DIR / "extracted_complaints.csv").open("r", encoding="utf-8") as f:
        extracted_rows = list(csv.DictReader(f))

    verified = compute_verified_counts(extracted_rows, raw_reviews)
    ranked = compute_ranked_complaints(verified, raw_reviews)

    verified_fields = [
        "category", "subcategory", "is_delivery_complaint",
        "complaint_record_count", "unique_review_count",
        "sale_week_unique_review_count", "normal_week_unique_review_count",
        "count_source",
    ]
    with (OUTPUTS_DIR / "verified_counts.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=verified_fields)
        w.writeheader()
        w.writerows(verified)

    ranked_fields = [
        "rank", "category", "subcategory", "is_delivery_complaint",
        "unique_review_count", "sale_week_unique_review_count",
        "normal_week_unique_review_count", "total_sale_week_reviews",
        "total_normal_week_reviews", "sale_week_rate", "normal_week_rate",
        "percentage_change", "absolute_rate_difference", "interpretation", "data_scope",
    ]
    with (OUTPUTS_DIR / "ranked_complaints.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ranked_fields)
        w.writeheader()
        w.writerows(ranked)

    return verified, ranked


if __name__ == "__main__":
    verified, ranked = run_analysis()
    print(f"Verified counts written: {len(verified)} subcategories")
    print("Top 5 ranked complaints (synthetic data):")
    for row in ranked[:5]:
        print(
            f"  #{row['rank']} {row['category']} -> {row['subcategory']} | "
            f"unique={row['unique_review_count']} | sale={row['sale_week_rate']:.1%} vs norm={row['normal_week_rate']:.1%}"
        )

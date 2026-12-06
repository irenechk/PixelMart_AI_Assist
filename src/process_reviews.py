#!/usr/bin/env python3
"""
Main Batch Processing Pipeline for PixelMart (Phase 4)
Executes Stages 1–4 using the Phase 3 prompt library, sentence-aware chunking,
JSON contract validation, independent programmatic counting, and reply drafting.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
from pathlib import Path

from analyse_sale_weeks import run_analysis
from json_validator import APPROVED_TAXONOMY, validate_stage_output
from llm_provider import LLMProvider, get_provider
from prompt_loader import render_prompt
from review_chunker import chunk_review

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"

TAXONOMY_TEXT = json.dumps(
    {k: sorted(v) for k, v in APPROVED_TAXONOMY.items()},
    indent=2,
)
BRAND_TONE = (
    "Polite, empathetic, concise, accountable without blaming the customer, "
    "and never promising unconfirmed refunds, compensation, or delivery dates."
)


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def merge_chunk_extractions(
    review_id: str,
    chunk_extractions: list[dict],
    chunk_classifications: list[dict],
) -> tuple[list[dict], list[dict], bool]:
    """
    Merge chunk-level classifications and extractions for one review_id.
    Deduplicates by (review_id, category, subcategory) while preserving distinct complaints.
    """
    merged_clf: dict[tuple[str, str], dict] = {}
    merged_ext: dict[tuple[str, str], dict] = {}
    human_flag = any(c.get("requires_human_review", False) for c in chunk_classifications) or any(
        e.get("requires_human_review", False) for e in chunk_extractions
    )

    for clf_res in chunk_classifications:
        for item in clf_res.get("classifications", []):
            key = (item["category"], item["subcategory"])
            if key not in merged_clf:
                merged_clf[key] = item

    # If valid complaints exist, drop chunk-level NO_COMPLAINT / OTHER_OR_UNCLEAR filler entries
    has_real_complaint = any(k[0] in APPROVED_TAXONOMY for k in merged_clf)
    if has_real_complaint:
        merged_clf = {
            k: v for k, v in merged_clf.items() if k[0] not in ("NO_COMPLAINT", "OTHER_OR_UNCLEAR")
        }
        human_flag = any(
            c.get("requires_human_review", False)
            and not all(item.get("category") == "OTHER_OR_UNCLEAR" for item in c.get("classifications", []))
            for c in chunk_classifications
        )

    for ext_res in chunk_extractions:
        for item in ext_res.get("extracted_complaints", []):
            if has_real_complaint and item["category"] == "OTHER_OR_UNCLEAR":
                continue
            key = (item["category"], item["subcategory"])
            if key not in merged_ext:
                merged_ext[key] = item

    return list(merged_clf.values()), list(merged_ext.values()), human_flag


def run_pipeline(batch_size: int = 25, provider_name: str | None = None) -> dict:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    provider: LLMProvider = get_provider(provider_name)

    with (DATA_DIR / "synthetic_reviews.csv").open("r", encoding="utf-8") as f:
        raw_reviews = list(csv.DictReader(f))

    cleaned_rows: list[dict] = []
    chunk_jsonl_records: list[dict] = []
    classified_rows: list[dict] = []
    extracted_rows: list[dict] = []
    reply_rows: list[dict] = []
    log_rows: list[dict] = []
    failed_reviews: list[str] = []

    def log(rid: str, stage: str, status: str, details: str = "") -> None:
        log_rows.append(
            {
                "timestamp": now_iso(),
                "review_id": rid,
                "stage": stage,
                "provider": provider.provider_name,
                "execution_mode": provider.execution_mode,
                "status": status,
                "details": details,
            }
        )

    total = len(raw_reviews)
    for start in range(0, total, batch_size):
        batch = raw_reviews[start : start + batch_size]
        batch_num = (start // batch_size) + 1
        print(f"Processing batch {batch_num} ({start + 1}..{start + len(batch)} of {total})...")

        for rev in batch:
            rid = rev["review_id"]
            is_sale = rev["is_sale_week"] == "True"
            meta = {
                "review_date": rev["review_date"],
                "is_sale_week": is_sale,
                "sale_event": rev["sale_event"],
            }

            # ---------------- STAGE 1: CLEANING ----------------
            clean_prompt = render_prompt(
                "cleaning",
                {
                    "review_id": rid,
                    "review_text": rev["review_text"],
                    "review_date": rev["review_date"],
                },
            )
            clean_resp = provider.generate(
                "cleaning",
                clean_prompt,
                {"review_id": rid, "review_text": rev["review_text"]},
            )
            clean_val = validate_stage_output("cleaning", clean_resp.raw_text, expected_review_id=rid)
            if not clean_val.is_valid or clean_val.data is None:
                failed_reviews.append(rid)
                log(rid, "stage_1_cleaning", "FAILED", "; ".join(clean_val.errors))
                continue

            clean_data = clean_val.data
            cleaned_text = clean_data["cleaned_text"]
            cleaned_rows.append(
                {
                    "review_id": rid,
                    "review_date": rev["review_date"],
                    "is_sale_week": rev["is_sale_week"],
                    "sale_event": rev["sale_event"],
                    "word_count": len(cleaned_text.split()),
                    "cleaned_text": cleaned_text,
                    "anonymisation_actions": " | ".join(clean_data.get("anonymisation_actions", [])),
                    "requires_human_review": str(clean_data["requires_human_review"]),
                }
            )
            log(
                rid,
                "stage_1_cleaning",
                "FLAGGED_HUMAN_REVIEW" if clean_data["requires_human_review"] else "PASS",
                clean_data.get("review_notes", ""),
            )

            # ---------------- STAGE 2: CHUNKING + CLASSIFY + EXTRACT ----------------
            chunks = chunk_review(
                review_id=rid,
                review_text=cleaned_text,
                review_date=rev["review_date"],
                is_sale_week=is_sale,
                sale_event=rev["sale_event"],
            )
            chunk_clfs: list[dict] = []
            chunk_exts: list[dict] = []
            stage2_failed = False

            for ch in chunks:
                clf_prompt = render_prompt(
                    "classification",
                    {
                        "review_id": rid,
                        "cleaned_text": ch.chunk_text,
                        "category_taxonomy": TAXONOMY_TEXT,
                    },
                )
                clf_resp = provider.generate(
                    "classification",
                    clf_prompt,
                    {"review_id": rid, "cleaned_text": ch.chunk_text},
                )
                clf_val = validate_stage_output("classification", clf_resp.raw_text, expected_review_id=rid)
                if not clf_val.is_valid or clf_val.data is None:
                    stage2_failed = True
                    log(rid, "stage_2_classification", "FAILED", f"{ch.chunk_id}: {'; '.join(clf_val.errors)}")
                    break

                ext_prompt = render_prompt(
                    "extraction",
                    {
                        "review_id": rid,
                        "cleaned_text": ch.chunk_text,
                        "classification_result": json.dumps(clf_val.data),
                        "review_metadata": json.dumps(meta),
                    },
                )
                ext_resp = provider.generate(
                    "extraction",
                    ext_prompt,
                    {
                        "review_id": rid,
                        "cleaned_text": ch.chunk_text,
                        "classification_result": clf_val.data,
                        "review_metadata": meta,
                    },
                )
                ext_val = validate_stage_output("extraction", ext_resp.raw_text, expected_review_id=rid)
                if not ext_val.is_valid or ext_val.data is None:
                    stage2_failed = True
                    log(rid, "stage_2_extraction", "FAILED", f"{ch.chunk_id}: {'; '.join(ext_val.errors)}")
                    break

                chunk_clfs.append(clf_val.data)
                chunk_exts.append(ext_val.data)
                chunk_jsonl_records.append(
                    {
                        **ch.to_dict(),
                        "classification": clf_val.data,
                        "extraction": ext_val.data,
                    }
                )

            if stage2_failed:
                failed_reviews.append(rid)
                continue

            merged_clfs, merged_exts, human_flag = merge_chunk_extractions(rid, chunk_exts, chunk_clfs)
            human_flag = human_flag or bool(clean_data["requires_human_review"])

            for item in merged_clfs:
                classified_rows.append(
                    {
                        "review_id": rid,
                        "category": item["category"],
                        "subcategory": item["subcategory"],
                        "evidence_text": item["evidence_text"],
                        "confidence": item["confidence"],
                        "classification_reason": item["classification_reason"],
                        "total_chunks": len(chunks),
                        "requires_human_review": str(human_flag),
                    }
                )

            for item in merged_exts:
                extracted_rows.append(
                    {
                        "review_id": rid,
                        "complaint_description": item["complaint_description"],
                        "category": item["category"],
                        "subcategory": item["subcategory"],
                        "evidence_text": item["evidence_text"],
                        "customer_concern": item["customer_concern"],
                        "expected_outcome": item["expected_outcome"],
                        "sentiment": item["sentiment"],
                        "is_delivery_complaint": str(item["is_delivery_complaint"]),
                        "is_sale_week": str(item["is_sale_week"]),
                        "requires_human_review": str(human_flag),
                    }
                )

            log(
                rid,
                "stage_2_merge",
                "FLAGGED_HUMAN_REVIEW" if human_flag else "PASS",
                f"chunks={len(chunks)}, complaints={len(merged_exts)}",
            )

    # Write intermediate Stage 1 & 2 files (idempotent overwrite)
    write_csv(
        OUTPUTS_DIR / "cleaned_reviews.csv",
        [
            "review_id", "review_date", "is_sale_week", "sale_event",
            "word_count", "cleaned_text", "anonymisation_actions", "requires_human_review",
        ],
        cleaned_rows,
    )
    with (OUTPUTS_DIR / "chunk_results.jsonl").open("w", encoding="utf-8") as f:
        for rec in chunk_jsonl_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    write_csv(
        OUTPUTS_DIR / "classified_reviews.csv",
        [
            "review_id", "category", "subcategory", "evidence_text",
            "confidence", "classification_reason", "total_chunks", "requires_human_review",
        ],
        classified_rows,
    )
    write_csv(
        OUTPUTS_DIR / "extracted_complaints.csv",
        [
            "review_id", "complaint_description", "category", "subcategory",
            "evidence_text", "customer_concern", "expected_outcome", "sentiment",
            "is_delivery_complaint", "is_sale_week", "requires_human_review",
        ],
        extracted_rows,
    )

    # ---------------- STAGE 3: AI COUNTING + INDEPENDENT VERIFICATION ----------------
    count_prompt = render_prompt(
        "counting",
        {
            "extracted_complaints": f"{len(extracted_rows)} records",
            "review_metadata": f"{len(raw_reviews)} reviews",
            "category_taxonomy": TAXONOMY_TEXT,
        },
    )
    ai_count_resp = provider.generate(
        "counting",
        count_prompt,
        {
            "extracted_complaints": [
                {
                    **row,
                    "is_delivery_complaint": row["is_delivery_complaint"] == "True",
                    "is_sale_week": row["is_sale_week"] == "True",
                }
                for row in extracted_rows
            ]
        },
    )
    ai_count_val = validate_stage_output("counting", ai_count_resp.raw_text)
    if ai_count_val.is_valid and ai_count_val.data is not None:
        with (OUTPUTS_DIR / "ai_counts.json").open("w", encoding="utf-8") as f:
            json.dump(ai_count_val.data, f, indent=2)
        log("ALL", "stage_3_ai_counting", "PASS", "AI pre-verification counts generated.")
    else:
        log("ALL", "stage_3_ai_counting", "FAILED", "; ".join(ai_count_val.errors))

    verified_counts, ranked_complaints = run_analysis()
    log("ALL", "stage_3_programmatic_verify", "PASS", f"Verified {len(verified_counts)} subcategories.")

    # ---------------- STAGE 4: REPLY DRAFTING ----------------
    cleaned_map = {r["review_id"]: r["cleaned_text"] for r in cleaned_rows}
    complaints_by_rid: dict[str, list[dict]] = {}
    for row in extracted_rows:
        complaints_by_rid.setdefault(row["review_id"], []).append(row)

    for rid, comp_list in complaints_by_rid.items():
        primary = comp_list[0]
        reply_prompt = render_prompt(
            "reply",
            {
                "review_id": rid,
                "cleaned_review": cleaned_map.get(rid, ""),
                "verified_complaint": json.dumps(primary),
                "available_order_information": "Order ID masked; internal tracking pending agent check.",
                "brand_tone": BRAND_TONE,
            },
        )
        reply_resp = provider.generate(
            "reply",
            reply_prompt,
            {
                "review_id": rid,
                "cleaned_review": cleaned_map.get(rid, ""),
                "verified_complaint": primary,
            },
        )
        reply_val = validate_stage_output("reply", reply_resp.raw_text, expected_review_id=rid)
        if not reply_val.is_valid or reply_val.data is None:
            failed_reviews.append(rid)
            log(rid, "stage_4_reply", "FAILED", "; ".join(reply_val.errors))
            continue

        rdata = reply_val.data
        reply_rows.append(
            {
                "review_id": rid,
                "complaint_addressed": rdata["complaint_addressed"],
                "reply_draft": rdata["reply_draft"],
                "tone": rdata["tone"],
                "suggested_next_step": rdata["suggested_next_step"],
                "requires_human_approval": str(rdata["requires_human_approval"]),
                "approval_reason": rdata["approval_reason"],
            }
        )
        log(rid, "stage_4_reply", "PENDING_HUMAN_APPROVAL", rdata["approval_reason"])

    write_csv(
        OUTPUTS_DIR / "reply_drafts.csv",
        [
            "review_id", "complaint_addressed", "reply_draft", "tone",
            "suggested_next_step", "requires_human_approval", "approval_reason",
        ],
        reply_rows,
    )
    write_csv(
        OUTPUTS_DIR / "processing_log.csv",
        ["timestamp", "review_id", "stage", "provider", "execution_mode", "status", "details"],
        log_rows,
    )

    return {
        "total_reviews": total,
        "cleaned": len(cleaned_rows),
        "chunks": len(chunk_jsonl_records),
        "extracted_complaints": len(extracted_rows),
        "reply_drafts": len(reply_rows),
        "failed_reviews": len(failed_reviews),
        "ranked_top": ranked_complaints[:3],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run PixelMart Phase 4 review processing pipeline.")
    parser.add_argument("--batch-size", type=int, default=25, help="Number of reviews per batch.")
    parser.add_argument("--provider", type=str, default=None, help="LLM provider: mock | openai | gemini")
    args = parser.parse_args()

    summary = run_pipeline(batch_size=args.batch_size, provider_name=args.provider)
    print("\n=== PIPELINE EXECUTION SUMMARY ===")
    for k, v in summary.items():
        if k != "ranked_top":
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()

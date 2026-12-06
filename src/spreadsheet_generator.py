#!/usr/bin/env python3
"""
Excel Workbook Generator for PixelMart (Phase 4)
Creates PixelMart_Analysis.xlsx with all 11 required sheets,
live Excel formulas (COUNTIF/COUNTIFS, rates, percentage change),
frozen headers, filters, and clear separation between AI counts and
formula-driven counts.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"
REPORTS_DIR = BASE_DIR / "reports"
VAL_EVIDENCE_DIR = BASE_DIR / "evidence" / "validation"
WORKBOOK_PATH = BASE_DIR / "PixelMart_Analysis.xlsx"
OUTPUT_WORKBOOK_PATH = OUTPUTS_DIR / "PixelMart_Analysis.xlsx"

HEADER_FILL = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)


def load_csv(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open("r", encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)
    if not rows:
        return [], []
    return rows[0], rows[1:]


def style_sheet(ws, max_col: int, max_row: int) -> None:
    ws.freeze_panes = "A2"
    if max_row >= 1 and max_col >= 1:
        ws.auto_filter.ref = f"A1:{get_column_letter(max_col)}{max_row}"
    for col_idx in range(1, max_col + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        max_len = max(
            (len(str(ws.cell(row=r, column=col_idx).value or "")) for r in range(1, min(max_row, 50) + 1)),
            default=12,
        )
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max(max_len + 4, 14), 52)


def add_csv_sheet(wb: Workbook, title: str, csv_path: Path) -> int:
    ws = wb.create_sheet(title=title)
    headers, rows = load_csv(csv_path)
    if headers:
        ws.append(headers)
    for row in rows:
        ws.append(row)
    style_sheet(ws, len(headers), len(rows) + 1)
    return len(rows)


def build_workbook() -> Path:
    wb = Workbook()
    # Remove default sheet
    wb.remove(wb.active)

    # 1. Raw_Reviews
    raw_count = add_csv_sheet(wb, "Raw_Reviews", DATA_DIR / "synthetic_reviews.csv")
    # 2. Cleaned_Reviews
    cleaned_count = add_csv_sheet(wb, "Cleaned_Reviews", OUTPUTS_DIR / "cleaned_reviews.csv")

    # 3. Chunk_Results
    ws_chunk = wb.create_sheet(title="Chunk_Results")
    chunk_headers = [
        "review_id", "chunk_id", "chunk_index", "total_chunks",
        "is_sale_week", "sale_event", "chunk_text", "overlap_context",
    ]
    ws_chunk.append(chunk_headers)
    chunk_lines = (OUTPUTS_DIR / "chunk_results.jsonl").read_text(encoding="utf-8").splitlines()
    chunk_rows_written = 0
    for line in chunk_lines:
        if not line.strip():
            continue
        obj = json.loads(line)
        ws_chunk.append([
            obj["review_id"], obj["chunk_id"], obj["chunk_index"], obj["total_chunks"],
            str(obj["is_sale_week"]), obj["sale_event"], obj["chunk_text"], obj["overlap_context"],
        ])
        chunk_rows_written += 1
    style_sheet(ws_chunk, len(chunk_headers), chunk_rows_written + 1)

    # 4. Classified_Reviews
    add_csv_sheet(wb, "Classified_Reviews", OUTPUTS_DIR / "classified_reviews.csv")
    # 5. Complaint_Extraction
    ext_count = add_csv_sheet(wb, "Complaint_Extraction", OUTPUTS_DIR / "extracted_complaints.csv")

    # 6. AI_Counts (kept strictly separate from formula-driven Verified_Counts)
    ws_ai = wb.create_sheet(title="AI_Counts")
    ai_headers = [
        "category", "subcategory", "complaint_record_count",
        "unique_review_count", "sale_week_unique_review_count",
        "normal_week_unique_review_count", "counting_notes", "source",
    ]
    ws_ai.append(ai_headers)
    ai_json_path = OUTPUTS_DIR / "ai_counts.json"
    ai_rows = []
    if ai_json_path.exists():
        ai_data = json.loads(ai_json_path.read_text(encoding="utf-8"))
        ai_rows = ai_data.get("counts", [])
    for item in ai_rows:
        ws_ai.append([
            item["category"], item["subcategory"], item["complaint_record_count"],
            item["unique_review_count"], item["sale_week_unique_review_count"],
            item["normal_week_unique_review_count"], item.get("counting_notes", ""),
            "AI_Prompt_04",
        ])
    style_sheet(ws_ai, len(ai_headers), len(ai_rows) + 1)

    # 7. Verified_Counts (Formula-driven against Complaint_Extraction)
    ws_ver = wb.create_sheet(title="Verified_Counts")
    ver_headers = [
        "category", "subcategory", "is_delivery_complaint",
        "formula_unique_review_count", "formula_sale_week_count",
        "formula_normal_week_count", "python_verified_unique_count",
        "ai_vs_formula_diff",
    ]
    ws_ver.append(ver_headers)
    _, ver_csv_rows = load_csv(OUTPUTS_DIR / "verified_counts.csv")
    ext_last_row = ext_count + 1
    raw_last_row = raw_count + 1

    # Note: Complaint_Extraction columns: C=category, D=subcategory, J=is_sale_week
    # Because Complaint_Extraction is already deduplicated per (review_id, category, subcategory),
    # COUNTIFS on Complaint_Extraction counts unique reviews per subcategory!
    for idx, vrow in enumerate(ver_csv_rows, start=2):
        cat, sub, is_del, _, py_unique, _, _, _ = vrow
        f_unique = f'=COUNTIFS(Complaint_Extraction!$C$2:$C${ext_last_row},A{idx},Complaint_Extraction!$D$2:$D${ext_last_row},B{idx})'
        f_sale = f'=COUNTIFS(Complaint_Extraction!$C$2:$C${ext_last_row},A{idx},Complaint_Extraction!$D$2:$D${ext_last_row},B{idx},Complaint_Extraction!$J$2:$J${ext_last_row},"True")'
        f_norm = f'=COUNTIFS(Complaint_Extraction!$C$2:$C${ext_last_row},A{idx},Complaint_Extraction!$D$2:$D${ext_last_row},B{idx},Complaint_Extraction!$J$2:$J${ext_last_row},"False")'
        f_diff = f"=D{idx}-G{idx}"
        ws_ver.append([cat, sub, is_del, f_unique, f_sale, f_norm, int(py_unique), f_diff])
    style_sheet(ws_ver, len(ver_headers), len(ver_csv_rows) + 1)

    # 8. Ranked_Complaints (Formula-driven rates & % change)
    ws_rank = wb.create_sheet(title="Ranked_Complaints")
    rank_headers = [
        "rank", "category", "subcategory", "is_delivery_complaint",
        "unique_review_count", "sale_week_rate", "normal_week_rate",
        "absolute_rate_difference", "percentage_change", "data_scope",
    ]
    ws_rank.append(rank_headers)
    _, rank_csv_rows = load_csv(OUTPUTS_DIR / "ranked_complaints.csv")
    # Raw_Reviews column I is is_sale_week
    total_sale_formula = f'COUNTIF(Raw_Reviews!$I$2:$I${raw_last_row},"True")'
    total_norm_formula = f'COUNTIF(Raw_Reviews!$I$2:$I${raw_last_row},"False")'

    # Map (cat, sub) -> row in Verified_Counts
    ver_row_map = {(r[0], r[1]): i for i, r in enumerate(ver_csv_rows, start=2)}
    for idx, rrow in enumerate(rank_csv_rows, start=2):
        rank_num, cat, sub, is_del = int(rrow[0]), rrow[1], rrow[2], rrow[3]
        v_r = ver_row_map[(cat, sub)]
        f_u = f"=Verified_Counts!D{v_r}"
        f_sr = f"=Verified_Counts!E{v_r}/{total_sale_formula}"
        f_nr = f"=Verified_Counts!F{v_r}/{total_norm_formula}"
        f_diff = f"=F{idx}-G{idx}"
        f_pct = f'=IF(G{idx}>0,((F{idx}-G{idx})/G{idx})*100,"Undefined (normal_week_rate=0)")'
        ws_rank.append([rank_num, cat, sub, is_del, f_u, f_sr, f_nr, f_diff, f_pct, "synthetic_test_data"])
    style_sheet(ws_rank, len(rank_headers), len(rank_csv_rows) + 1)

    # 9. Reply_Drafts
    reply_count = add_csv_sheet(wb, "Reply_Drafts", OUTPUTS_DIR / "reply_drafts.csv")
    # 10. Validation_Log
    log_count = add_csv_sheet(wb, "Validation_Log", OUTPUTS_DIR / "processing_log.csv")

    # 11. Processing_Summary
    ws_sum = wb.create_sheet(title="Processing_Summary")
    ws_sum.append(["Metric / Note", "Value / Explanation"])
    summary_rows = [
        ("Dataset Scope", "Synthetic test data only (120 reviews); not actual PixelMart records."),
        ("Total Raw Reviews", f"=COUNTA(Raw_Reviews!A2:A{raw_last_row})"),
        ("Total Sale-Week Reviews", f'={total_sale_formula}'),
        ("Total Normal-Week Reviews", f'={total_norm_formula}'),
        ("Total Cleaned Reviews", cleaned_count),
        ("Total Chunks Processed", chunk_rows_written),
        ("Total Extracted Complaints", ext_count),
        ("Total Reply Drafts (Pending Approval)", reply_count),
        ("Total Log Entries", log_count),
        ("Formula Recalculation Note", "openpyxl writes Excel formulas without evaluating them. Open PixelMart_Analysis.xlsx in Microsoft Excel or LibreOffice Calc to recalculate and verify formula cells."),
        ("AI vs. Verified Separation", "AI_Counts stores raw Prompt 04 JSON counts; Verified_Counts uses Excel COUNTIFS formulas and Python programmatic counts independently."),
    ]
    for k, v in summary_rows:
        ws_sum.append([k, v])
    style_sheet(ws_sum, 2, len(summary_rows) + 1)
    ws_sum.column_dimensions["A"].width = 36
    ws_sum.column_dimensions["B"].width = 85

    # 12–16. Phase 6 Validation Dashboard Sheets (added if CSVs exist)
    phase6_sheets = [
        ("Independent_Count_Validation", VAL_EVIDENCE_DIR / "count_reconciliation.csv"),
        ("Accuracy_Scores", REPORTS_DIR / "Validation_Scores.csv"),
        ("Reliability_Test", REPORTS_DIR / "Reliability_Test.csv"),
        ("Hallucination_Log", VAL_EVIDENCE_DIR / "hallucination_log.csv"),
        ("Sale_Week_Analysis", OUTPUTS_DIR / "Sale_Week_Delivery_Analysis.csv"),
    ]
    for sheet_name, csv_path in phase6_sheets:
        if csv_path.exists():
            add_csv_sheet(wb, sheet_name, csv_path)

    wb.save(WORKBOOK_PATH)
    wb.save(OUTPUT_WORKBOOK_PATH)
    return OUTPUT_WORKBOOK_PATH


if __name__ == "__main__":
    out = build_workbook()
    print(f"Workbook created: {out}")

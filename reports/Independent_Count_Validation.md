# Validation A — Independent Spreadsheet & Programmatic Count Reconciliation

**Scope:** Complete **120 unique reviews** (`data/synthetic_reviews.csv` and `data/ground_truth.csv`)  
**Evidence Table:** [evidence/validation/count_reconciliation.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/validation/count_reconciliation.csv)  
**Workbook Sheet:** `Verified_Counts` & `Independent_Count_Validation` in [outputs/PixelMart_Analysis.xlsx](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/outputs/PixelMart_Analysis.xlsx)

---

## 1. Reconciliation Summary

- **Unique Reviews Independently Checked:** **120** (`59` sale-week, `61` normal-week).
- **Exclusions Verified:**
  - `NO_COMPLAINT` (`30` reviews) is **not** counted in any of the 4 complaint categories.
  - `OTHER_OR_UNCLEAR` (`8` reviews) is kept separate from the 4 main complaint categories.
- **Chunk & Multi-Label Handling:** Long reviews (`30` reviews split into `79` chunks across the `169` total chunk records) and multi-complaint reviews (`41` reviews) were deduplicated by `(review_id, category, subcategory)` so no `review_id` is counted twice within the same subcategory.
- **Reconciliation Result:** Across all **21 subcategories** in the 4 main categories, `ai_counts.json` (`AI_Counts`), `verified_counts.csv` (`Verified_Counts`), and independent Python ground-truth counts matched with **0 mismatches** (`ai_vs_verified_diff = 0`, `verified_vs_gt_diff = 0`).

---

## 2. Excel Formula Recalculation Note

`src/spreadsheet_generator.py` uses `openpyxl` to write transparent Excel `COUNTIFS` and `COUNTIF` formulas into `Verified_Counts` and `Ranked_Complaints`. Because `openpyxl` does not evaluate formula values on save, open [outputs/PixelMart_Analysis.xlsx](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/outputs/PixelMart_Analysis.xlsx) in Microsoft Excel or LibreOffice Calc to recalculate and visually inspect the formula cells.

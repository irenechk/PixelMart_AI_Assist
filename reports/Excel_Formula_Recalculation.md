# Excel Formula Recalculation Evidence

**Project:** PixelMart — Customer Review Insight and Reply Assistant (Case Study No. 64, Variant D)  
**Verification date:** 2026-12-05  
**Workbook:** `outputs/PixelMart_Analysis.xlsx`

## Procedure

1. Opened the existing workbook with LibreOffice Calc in headless mode.
2. Saved the workbook as an `.xlsx` file to force formula calculation and cache the results.
3. Reopened the recalculated workbook twice: once to inspect formulas and once to inspect stored calculated values.
4. Compared the formula results in `Verified_Counts` against an independent Python aggregation of `Complaint_Extraction`.

## Results

| Check | Result |
|---|---:|
| Sheets preserved | 16 / 16 |
| Formula cells found | 192 |
| Formula cells with cached calculated values | 192 / 192 |
| Formula cells with blank cached values | 0 |
| Formula error values | 0 |
| Subcategory rows checked | 21 |
| Formula vs independent Python count mismatches | 0 |
| `ai_vs_formula_diff` values | 0 for all 21 rows |
| Independent count validation statuses | 21 / 21 `MATCH` |

The `COUNTIFS` formulas count matching complaint rows. The current `Complaint_Extraction` sheet contains no duplicate `(review_id, category, subcategory)` combinations, so these formula results equal unique-review counts for this dataset.

## Conclusion

**PASS — Excel formula recalculation and verification completed.**

All 16 worksheets are preserved, all 192 formulas have saved calculated values, and all 21 formula-based subcategory counts match the independent Python recount.

This verifies the workbook calculations for the supplied synthetic dataset. It does not validate live ChatGPT or Gemini outputs; those tests remain separate and pending.

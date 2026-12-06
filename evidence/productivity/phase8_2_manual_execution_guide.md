# Phase 8.2 Manual Gemini Execution Guide (`v1.1` & `v1.2`)

Because `GEMINI_API_KEY` is `UNSET` in this environment, follow these exact steps to execute Iteration 1 (`v1.1`) and Iteration 2 (`v1.2`) in Google Gemini on the 5-review sample (`PM-REV-0002`, `0003`, `0007`, `0009`, `0010`) and record genuine timings.

---

## Step 1: Iteration 1 (`v1.1` — 1 Request per Review, 5 Requests Total)
1. Open [prompts/versions/07_single_request_chain_v1.1.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/versions/07_single_request_chain_v1.1.txt).
2. For each of the 5 reviews in `data/tool_comparison_test.csv` (`PM-REV-0002`, `0003`, `0007`, `0009`, `0010`), start a **new Gemini chat**, paste the `v1.1` prompt with `{review_id}`, `{review_date}`, `{review_metadata}`, `{review_text}`, and `{category_taxonomy}` filled in.
3. **Stopwatch:** Time from clicking Submit to receiving the complete JSON response (`processing_time_seconds`). Separately time your verification of the output (`human_verification_time_seconds`).
4. Save raw JSON outputs, model label displayed, and any deviations in [evidence/productivity/phase8_2_iteration1_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/phase8_2_iteration1_log.csv).

## Step 2: Iteration 2 (`v1.2` — 1 Request for All 5 Reviews)
1. Open [prompts/versions/08_multi_review_batch_v1.2.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/versions/08_multi_review_batch_v1.2.txt).
2. Start a **new Gemini chat** and paste the `v1.2` prompt with `{category_taxonomy}` and the following delimited `{review_batch}` (all 5 reviews from `data/tool_comparison_test.csv`):
   - `--- REVIEW 1 ---` (`PM-REV-0002`, `2026-10-20`, `{"review_date":"2026-10-20","is_sale_week":true}`)
   - `--- REVIEW 2 ---` (`PM-REV-0003`, `2026-10-21`, `{"review_date":"2026-10-21","is_sale_week":true}`)
   - `--- REVIEW 3 ---` (`PM-REV-0007`, `2026-10-19`, `{"review_date":"2026-10-19","is_sale_week":true}`)
   - `--- REVIEW 4 ---` (`PM-REV-0009`, `2026-09-05`, `{"review_date":"2026-09-05","is_sale_week":false}`)
   - `--- REVIEW 5 ---` (`PM-REV-0010`, `2026-09-10`, `{"review_date":"2026-09-10","is_sale_week":true}`)
3. **Stopwatch:** Record `batch_processing_time_seconds` and `human_verification_time_seconds` in [evidence/productivity/phase8_2_iteration2_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/phase8_2_iteration2_log.csv).

## Step 3: Validate & Update Comparison
Run `python3 src/phase8_2_iterations.py` (or `validate_v1_1_output` / `validate_v1_2_batch_output`) on your saved JSON outputs and update [evidence/productivity/phase8_2_comparison.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/phase8_2_comparison.csv) and `reports/Phase_8_2_Comparison.md`.

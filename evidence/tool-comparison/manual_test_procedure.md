# Reproducible Manual & API Test Procedure (Phase 5)

Because neither live API keys (`OPENAI_API_KEY`, `GEMINI_API_KEY`) nor authenticated ChatGPT/Gemini browser sessions are available in this environment, follow this exact procedure to collect genuine execution evidence on the 36-review test sample (`data/tool_comparison_test.csv`) without modifying any Phase 3 prompts (`v1.0`).

---

## Option A: Free Web Interface Comparison (ChatGPT Web vs. Gemini Web)
1. **Privacy Preparation:**
   - In **ChatGPT**: Open *Settings → Data controls* and note whether *"Improve the model for everyone"* is On or Off (or use Temporary Chat).
   - In **Gemini**: Open *Gemini Apps Activity* and note whether activity/training is On or Off.
   - Use **only** the synthetic reviews in `data/tool_comparison_test.csv` (never real customer data).
2. **Test Execution (Same 36 Reviews, Same `v1.0` Prompts):**
   - **Stage 1 (`prompts/01_cleaning.txt`):** Paste `{review_id}`, `{review_text}`, `{review_date}` for each review (or small batches of 5 reviews). Record start/end time, model label shown in UI, and raw JSON output.
   - **Stage 2 (`prompts/02_classification.txt` & `prompts/03_extraction.txt`):** Feed the Stage 1 `cleaned_text`. For the **10 long reviews (`> 120` words)**, run both (a) full-text single prompt and (b) chunked via `src/review_chunker.py` (`prompts/long_review_chain.txt`) to test context retention and duplicate extraction.
   - **Stage 3 (`prompts/04_counting.txt`):** Feed the extracted complaints and compare the AI-generated counts against `data/ground_truth.csv` and programmatic counts.
   - **Stage 4 (`prompts/05_ranking.txt` & `prompts/06_reply.txt`):** Feed verified counts for ranking and verified complaints for reply drafting.
3. **Record Evidence:**
   - Save raw outputs in `evidence/tool-comparison/chatgpt_outputs.jsonl` and `evidence/tool-comparison/gemini_outputs.jsonl`.
   - Log timings and errors in `evidence/tool-comparison/timing_and_runs_log.csv`.
   - Score every review in `reports/Tool_Comparison_Scores.csv` using `Correct`, `Partly correct`, `Wrong`, or `Unverifiable`.

## Option B: Live API Execution via Existing Python Pipeline
Once explicit authorization and API keys are provided in `.env` (never committed to Git):
```bash
export OPENAI_API_KEY="..."
python3 src/process_reviews.py --provider openai --batch-size 10

export GEMINI_API_KEY="..."
python3 src/process_reviews.py --provider gemini --batch-size 10
```
Compare outputs against `data/ground_truth.csv` using `src/validate_results.py`.


---

## Current execution log (updated 2026-12-05)

- ChatGPT (GPT-6): first 5 reviews (`PM-REV-0002`, `PM-REV-0003`, `PM-REV-0007`, `PM-REV-0009`, `PM-REV-0010`) have completed cleaning, classification and extraction in the current ChatGPT conversation. All five label sets matched ground truth. See `ChatGPT_Batch_01_Execution.md` and `chatgpt_outputs.jsonl`.
- ChatGPT: remaining 31 reviews are `NOT_RUN`.
- Gemini: all 36 reviews are `NOT_RUN`.
- Live 10-run reliability tests for both tools are `NOT_RUN`.
- Exact response times for the ChatGPT first batch were not measured; timing cells are intentionally blank.
- The first five reviews are the agreed initial cross-tool batch. Run these same five through Gemini before moving to the next batch, so discrepancies can be reviewed early.

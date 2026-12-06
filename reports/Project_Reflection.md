# Project Reflection — PixelMart AI Assistant (Phase 8.3)

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Scope:** Honest reflection across Phases 1–8.2, strictly separating synthetic dataset metrics, local `MockLLMProvider` results, manual human baseline timings, and live ChatGPT/Gemini results.

---

## 1. What Worked Well

1. **Modular Prompt Chain & Interface Contracts:** Decomposing the workflow into 6 single-purpose prompts (`prompts/01_cleaning.txt`–`06_reply.txt`) with strict JSON schemas (`src/json_validator.py`) prevented instruction drift and made every stage independently testable (`25/25` unit tests passing).
2. **Deterministic Spreadsheet Recounting (Stage 3):** Using Excel `COUNTIFS`/`COUNTIF` formulas in `PixelMart_Analysis.xlsx` (`192/192` recalculated cached values, `0` errors) guaranteed 100% arithmetic agreement (`21/21 MATCH`) with independent Python counts.
3. **Controlled Improvement Iterations (`v1.0` → `v1.1` → `v1.2`):** On the 5-review live Gemini test (`PM-REV-0002`, `0003`, `0007`, `0009`, `0010`), consolidating 3 prompts per review into 1 request (`v1.1`) cut processing time from `1,200`s to `480`s (`-60.0%`), and batching all 5 reviews into 1 request (`v1.2`) cut it further to `240`s (`-80.0%` vs. `v1.0`, `-50.0%` vs. `v1.1`) while preserving `10/10` complaint-pair accuracy.
4. **Proactive Anomaly Flagging:** In both Batch 01 and `v1.1`/`v1.2`, Gemini noticed the synthetic mismatch in `PM-REV-0010` (*Nike Gym Duffel Bag* vs. *motor malfunction*) and set `requires_human_review: true`.

---

## 2. What Failed or Exposed Edge Cases

1. **Manual Web-UI Prompting Was Initially Slower Than Human Reading:** On the common 5-review sample, the manual human baseline took **`215` seconds** (`43.0`s/review; across all 10 reviews: `410`s / `41.0`s/review). By contrast, live Gemini `v1.0` took **`1,200` seconds** (`240.0`s/review)—**`985` seconds (`5.58x`) slower** than manual reading! Even `v1.1` (`480`s) remained slower than manual reading (`215`s), and `v1.2` (`240`s) only brought AI processing close to the manual baseline.
2. **Long-Review Chunk-Merge Bug (Caught & Fixed in Phase 6):** In `src/process_reviews.py`, `merge_chunk_extractions()` initially retained chunk-level `OTHER_OR_UNCLEAR` tags from intro paragraphs of long reviews, causing `7/10` long reviews in `Mock Demonstration` mode to score `Partly correct`. Fixing the merge filter restored `36/36` (`100%`) Mock accuracy.
3. **Manual Baseline Special-Label Slip (`PM-REV-0021`):** During the 10-review manual baseline, the human reviewer classified `PM-REV-0021` (*"Very bad service this time..."*) as `NO_COMPLAINT` instead of `OTHER_OR_UNCLEAR / Insufficient Evidence`, showing that humans also make triage errors under time pressure.
4. **Live Model Wording Escalation (`ISS-GEM-001`):** In `PM-REV-0002`, Gemini paraphrased *"demanded extra cash"* as *"extortion"*, proving that even accurate LLMs require human QA before internal escalation or customer replies.
5. **Regex PII Limits:** Automated regex testing (`tests/test_responsible_ai_acceptance.py`) confirmed that spaced phone numbers (`98765 43210`) bypass simple 10-digit regexes.

---

## 3. Honest Limitations

- **Unmeasured Human Verification Time:** `human_review_time_seconds` was **not measured** in `v1.0`, `v1.1`, or `v1.2`; therefore, **no human verification time savings are claimed**.
- **Incomplete Live Coverage:** Only `5` of `36` comparison reviews were run live on ChatGPT (`GPT-6`) and Gemini (`Auto`); `31` reviews and `10`-run live reliability tests remain `NOT_RUN`, and Batch 01 latency was not measured.
- **Synthetic Data Scope:** All `120` reviews and sale-week findings (`Damaged Delivery` +12.03 pp, `Tracking Not Updated` +11.97 pp) are from controlled synthetic data, not real PixelMart records.

---

## 4. What Should Be Improved Next (If Deployed Beyond College Scope)

1. **Automated Batch API Execution:** Move from manual web-UI copy-pasting to paid/enterprise API batching (which eliminates manual submission overhead at the 10,000 reviews/month scale).
2. **NER-Based PII Scrubbing:** Replace narrow regexes with an NER model + human spot-checks before any external API call.
3. **Noisy & Regional Test Set:** Add Hinglish/Telugu-English code-mixed reviews, typos, and sarcasm to test real-world robustness.
4. **Time Human Verification Explicitly:** Measure `human_review_time_seconds` alongside AI latency to compute true end-to-end net time savings.

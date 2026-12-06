# Productivity Measurement Protocol (Phase 8.1)

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Requirement:** *"Measure time and quality before and after using AI."*

---

## 1. Purpose of the Experiment
This protocol defines a fair, reproducible before-and-after experiment comparing **manual review classification** (without AI) against **AI-assisted review classification + human verification** on the exact same 10 synthetic reviews.

## 2. Fixed 10-Review Test Sample
All 10 reviews are drawn from [data/tool_comparison_test.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/data/tool_comparison_test.csv) and verified against [data/ground_truth.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/data/ground_truth.csv) in [evidence/productivity/productivity_test_sample.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/productivity_test_sample.csv):

- **Short (`<= 40` words):** `PM-REV-0003` (31w, positive `NO_COMPLAINT`), `PM-REV-0009` (40w, 2 non-delivery complaints), `PM-REV-0021` (21w, ambiguous `OTHER_OR_UNCLEAR`), `PM-REV-0067` (29w, neutral `NO_COMPLAINT`).
- **Medium (`41–120` words):** `PM-REV-0010` (62w, mixed delivery + product quality), `PM-REV-0047` (61w, single non-delivery complaint).
- **Long (`> 120` words):** `PM-REV-0002` (191w, 4 complaints), `PM-REV-0007` (171w, 2 delivery complaints), `PM-REV-0014` (186w, 4 complaints), `PM-REV-0097` (231w, 4 complaints).

## 3. Manual Baseline Procedure (`manual_baseline_log.csv`)
1. Open [evidence/productivity/manual_baseline_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/manual_baseline_log.csv) and have the Phase 1 taxonomy (`docs/Complaint_Taxonomy.md`) open for reference.
2. **Stopwatch Rule:** Start a stopwatch when you begin reading `PM-REV-0002` and stop when you finish writing its predicted `(category, subcategory)` labels. Record `start_time`, `end_time`, and `elapsed_seconds`.
3. Do **not** use any AI tool or `data/ground_truth.csv` while classifying.
4. Repeat for all 10 reviews. After completing all 10, compare your predictions against `data/ground_truth.csv` and fill `correctly_identified_complaints`, `missed_complaints`, `incorrect_complaints`, and `correction_count`.

## 4. AI-Assisted Procedure (`ai_assisted_measurement_log.csv`)
1. Open [evidence/productivity/ai_assisted_measurement_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/ai_assisted_measurement_log.csv).
2. Run the **same 10 reviews** using a real live AI tool (ChatGPT or Gemini) with the locked `v1.0` prompts (`prompts/01_cleaning.txt`–`03_extraction.txt`). **Never** use `MockLLMProvider` timing as a substitute for live AI productivity.
3. Record:
   - `tool_name` and the **exact displayed `model_name`**.
   - **AI execution time (`elapsed_seconds`):** Stopwatch from submitting the prompt to receiving the final response (including any retries, noted in `notes`).
   - **Human verification time (`human_review_time_seconds`):** Stopwatch for checking PII masking, verifying labels against the review text, and fixing errors.
   - `correction_count` and `execution_status` (`EXECUTED`).

## 5. Quality Evaluation Rules (Same Rules for Both Modes)
Using `data/ground_truth.csv` as reference:
- **Exact Review-Level Label Match:** `1` if the predicted set of `(category, subcategory)` pairs equals the ground-truth set, else `0`.
- **Complaint-Level Precision:** $\text{TP} / (\text{TP} + \text{FP})$, where $\text{TP}$ = `correctly_identified_complaints` and $\text{FP}$ = `incorrect_complaints`.
- **Complaint-Level Recall:** $\text{TP} / (\text{TP} + \text{FN})$, where $\text{FN}$ = `missed_complaints`.
- **F1 Score:** $2 \times (\text{Precision} \times \text{Recall}) / (\text{Precision} + \text{Recall})$.
- **Critical Rule:** Classification accuracy is **separate** from productivity. **Do not count a human correction as an original AI success**—score the raw AI output before human fixes.

## 6. Fairness & Known Limitations
- Comparing identical 10 reviews eliminates review-length bias.
- **Limitations:** A 10-review sample is small; learning effects can occur if the same student reads the same 10 reviews manually first and then immediately verifies AI outputs; and historical Batch 01 logs (`evidence/tool-comparison/timing_and_runs_log.csv`) have blank latency and are kept untouched.
- **Metric Separation:** Keep live AI time, manual human time, human verification time, and local `MockLLMProvider` runtime strictly separate.

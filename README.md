# PixelMart — Customer Review Insight and Reply Assistant

**Case Study No. 64 (Variant D)** | B.Tech CSE AI & Prompt Engineering Project

A structured, prompt-based AI workflow for cleaning/anonymising, classifying, verifying, and drafting human-approved replies to e-commerce customer reviews for **PixelMart** (Hyderabad, India).

---

## Project Structure

- `docs/` — Phase 1 design documentation ([Problem_Canvas.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Problem_Canvas.md), [Complaint_Taxonomy.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Complaint_Taxonomy.md), [Workflow_Design.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Workflow_Design.md), [Long_Review_Processing.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Long_Review_Processing.md), [Design_Decisions.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Design_Decisions.md))
- `diagrams/` — [PixelMart_Workflow.mmd](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/diagrams/PixelMart_Workflow.mmd)
- `src/` — [generate_reviews.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/src/generate_reviews.py) (Phase 2 synthetic dataset & ground-truth generator)
- `data/` — [synthetic_reviews.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/data/synthetic_reviews.csv) and [ground_truth.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/data/ground_truth.csv)
- `prompts/`, `outputs/`, `reports/`, `evidence/` — Reserved for upcoming implementation and evaluation phases
- [Design_Review.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/Design_Review.md) — Phase 1 verification and self-audit report

---

## Phase 2: Synthetic Dataset & Ground Truth

### Why Synthetic Data Is Used
No real PixelMart customer records are used in this project. Synthetic reviews allow us to safely test PII anonymisation, multi-label classification, long-review chunking (up to 300 words), and sale-week vs. normal-week delivery analysis without exposing real customer data.

### What Each CSV File Contains
1. **`data/synthetic_reviews.csv`** (120 unique reviews):
   - Columns: `review_id`, `review_date`, `customer_id`, `product_name`, `product_category`, `rating`, `review_text`, `sentiment`, `is_sale_week`, `sale_event`, `order_id`.
   - Includes short, medium, and multi-paragraph long reviews (up to 231 words; strictly ≤ 300 words), positive/neutral/negative tones, multi-complaint reviews, ambiguous reviews, and fictional PII (invented names, test phone numbers, order IDs, and `@example.in`/`.com` emails) in raw `review_text` for Stage 1 testing.
2. **`data/ground_truth.csv`** (197 complaint-level records):
   - Columns: `review_id`, `expected_category`, `expected_subcategory`, `expected_complaint`, `evidence_text`, `expected_sentiment`, `is_delivery_complaint`, `is_sale_week`, `requires_human_review`.
   - Multi-complaint reviews have one row per distinct complaint sharing the same `review_id`.
   - **Non-complaint & unclear conventions:**
     - Positive/neutral reviews with no complaint use `expected_category = "NO_COMPLAINT"` and `expected_subcategory = "None"`.
     - Ambiguous reviews lacking sufficient evidence use `expected_category = "OTHER_OR_UNCLEAR"`, `expected_subcategory = "Insufficient Evidence"`, and `requires_human_review = True`.

### How Ground Truth Will Be Used Later
In later phases, AI-generated classifications from ChatGPT and Gemini (and Stage 3 spreadsheet counts) will be compared against `data/ground_truth.csv` to measure category accuracy, multi-label recall on long reviews, and human-review routing.

### How to Run and Reproduce the Dataset
The generator uses Python 3.10+ standard libraries only (no third-party packages required) and a fixed random seed (`SEED = 42`). Running it overwrites both CSV files deterministically without creating duplicates:

```bash
python3 src/generate_reviews.py
```

---

## Phase 4: Python Pipeline & Excel Integration

### Running the Pipeline (Local Demonstration / Mock Mode)
No API key is required to run the pipeline in local demonstration mode (`--provider mock`, which uses deterministic rule-based simulation and is clearly labelled `mock_demonstration` in `outputs/processing_log.csv`):

```bash
python3 src/process_reviews.py --batch-size 25 --provider mock
python3 src/validate_results.py
.venv/bin/python src/spreadsheet_generator.py
```

Optional live API providers (`openai`, `gemini`) are supported via environment variables documented in [`.env.example`](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/.env.example).

### Generated Outputs & Workbook
- `outputs/` — `cleaned_reviews.csv`, `chunk_results.jsonl`, `classified_reviews.csv`, `extracted_complaints.csv`, `ai_counts.json`, `verified_counts.csv`, `ranked_complaints.csv`, `reply_drafts.csv`, and `processing_log.csv`.
- [PixelMart_Analysis.xlsx](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/PixelMart_Analysis.xlsx) and [outputs/PixelMart_Analysis.xlsx](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/outputs/PixelMart_Analysis.xlsx) — Identical 16-sheet recalculated workbooks (11 pipeline sheets + 5 Phase 6 validation sheets) with frozen headers, auto-filters, and 192/192 cached formula values (`COUNTIF`/`COUNTIFS`, period rates, percentage change).

---

## Phase 6: Validation, Accuracy & Reliability Status

**Status: Phase 6 — COMPLETE** *(for all programmatic, spreadsheet-recalculated, and Batch 01 manual comparison evidence; 31 remaining live comparison reviews and 10 live reliability runs remain `NOT_RUN` pending manual/API execution).*

- Run unit tests: `python3 -m unittest discover -s tests -v` (`11/11` passing)
- Run output validator: `python3 src/validate_results.py` (`6/6` passing)
- Run Phase 6 validation: `python3 src/run_phase6_validation.py`
- Final completion report: [reports/Phase_6_Final_Completion_Report.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Phase_6_Final_Completion_Report.md)

---

## Phase 7: Responsible AI Review

**Status: Phase 7 — COMPLETE**

- Responsible AI audit covering Bias & Fairness, Privacy & Data Protection, Copyright & IP, Transparency & Disclosure, Human-in-the-Loop Oversight, Risk Register, Go/No-Go Decision, and Academic AI-Use Disclosure: [reports/Responsible_AI_Review.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Responsible_AI_Review.md)
- Phase 7 completion review: [reports/Phase_7_Completion_Review.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Phase_7_Completion_Review.md)

---

## Phase 8.1: Productivity Measurement Baseline

**Status: Phase 8.1 — READY FOR MANUAL MEASUREMENT**

- Protocol & comparison template: [reports/Productivity_Measurement_Protocol.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Productivity_Measurement_Protocol.md) and [reports/Productivity_Comparison_Template.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Productivity_Comparison_Template.md)
- Fixed 10-review sample & blank logs: [evidence/productivity/productivity_test_sample.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/productivity_test_sample.csv), [manual_baseline_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/manual_baseline_log.csv), [ai_assisted_measurement_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/ai_assisted_measurement_log.csv)
- Completion review: [reports/Phase_8_1_Completion_Review.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Phase_8_1_Completion_Review.md) and [reports/Phase_8_2_Comparison.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Phase_8_2_Comparison.md)

---

## Phase 8.2: Controlled Improvement Iterations (`v1.1` & `v1.2`)

**Status: Phase 8.2 COMPLETE — Iteration 1 (`v1.1`: `60.0%` time reduction vs `v1.0`) & Iteration 2 (`v1.2`: `80.0%` time reduction vs `v1.0`, `50.0%` vs `v1.1`) LIVE GEMINI PASS**

- Prompts: [07_single_request_chain_v1.1.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/versions/07_single_request_chain_v1.1.txt) and [08_multi_review_batch_v1.2.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/versions/08_multi_review_batch_v1.2.txt)
- Manual Gemini execution guide: [evidence/productivity/phase8_2_manual_execution_guide.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/phase8_2_manual_execution_guide.md)
- Comparison report: [reports/Phase_8_2_Comparison.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Phase_8_2_Comparison.md)

---

## Phase 8.3: Rubric Evaluation, Reflection, Final PDF & Demo/Viva Prep

**Status: Phase 8.3 — COMPLETE**

- Final 2-page PDF report: [reports/PixelMart_Final_Report.pdf](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/PixelMart_Final_Report.pdf)
- Rubric evaluation: [reports/Rubric_Evaluation.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Rubric_Evaluation.md) (`6 Met`, `2 Partially Met` due to `31` `NOT_RUN` live cases)
- Project reflection: [reports/Project_Reflection.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Project_Reflection.md)
- Live demo & viva guide: [reports/Demo_and_Viva_Guide.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Demo_and_Viva_Guide.md)


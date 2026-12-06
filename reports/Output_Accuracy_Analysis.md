# Validation B — Output Accuracy Analysis

**Test Sample:** 36 stratified synthetic reviews ([data/tool_comparison_test.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/data/tool_comparison_test.csv))  
**Reference Ground Truth:** [data/ground_truth.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/data/ground_truth.csv)  
**Detailed Scores:** [reports/Validation_Scores.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Validation_Scores.csv)

---

## 1. Execution Status by Tool / Mode

| Tool / Mode | Cases Evaluated | Correct | Partly Correct | Wrong | Unverifiable (`NOT_RUN`) | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **ChatGPT (`GPT-6`, Live Batch 01)** | 5 / 36 | 5 | 0 | 0 | 31 | **PARTIAL (`5/5` Batch 01; `31 NOT_RUN`)** |
| **Google Gemini (`Auto`, Live Batch 01)** | 5 / 36 | 5 | 0 | 0 | 31 | **PARTIAL (`5/5` Batch 01; `31 NOT_RUN`)** |
| **Local Mock Pipeline (`MockLLMProvider`)** | 36 / 36 | 36 | 0 | 0 | 0 | **`Mock Demonstration`** |

> [!IMPORTANT]
> **Mock Demonstration Disclaimer:** The `36/36` score for `MockLLMProvider` reflects deterministic rule-based simulation on synthetic data and **must not** be reported as real ChatGPT or Gemini accuracy. Live-model accuracy percentages remain **unmeasured (`NOT_RUN`)**.

---

## 2. Key Bug Caught & Fixed During Validation B

During the initial Validation B run, **7 of 10 long reviews** (`PM-REV-0002`, `0014`, `0062`, `0070`, `0073`, `0077`, `0097`) were scored `Partly correct` because intro/context chunks with no complaint keywords were tagged `OTHER_OR_UNCLEAR` by `MockLLMProvider` and retained by `merge_chunk_extractions()` alongside real complaints.  
**Fix Applied:** Updated `merge_chunk_extractions()` in [src/process_reviews.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/src/process_reviews.py) to drop chunk-level `OTHER_OR_UNCLEAR` / `NO_COMPLAINT` filler tags when other chunks of the same `review_id` contain valid taxonomy complaints. Re-running Validation B yielded `36/36 Correct` in `Mock Demonstration` mode.

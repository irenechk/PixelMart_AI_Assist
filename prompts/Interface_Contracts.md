# JSON and Interface Contracts — PixelMart Prompt Chain

This document defines the data contracts connecting the six operational prompts in strict sequence:

`01_cleaning` -> `02_classification` -> `03_extraction` -> `04_counting` -> `05_ranking` -> `06_reply`

---

## 1. End-to-End Pipeline Contract Table

| Step | Prompt | Inputs Required | Outputs Returned | Mandatory Fields | Nullable / Empty Allowed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | `01_cleaning.txt` | `review_id`, `review_text`, `review_date` | Cleaned JSON with `cleaned_text`, PII actions, `requires_human_review` | `review_id`, `cleaned_text`, `requires_human_review` | `detected_sensitive_information` (`[]`), `anonymisation_actions` (`[]`), `review_notes` (`""`) |
| **2** | `02_classification.txt` | `review_id`, `cleaned_text`, `category_taxonomy` | Multi-label `classifications[]`, `requires_human_review` | `review_id`, `classifications`, `requires_human_review` | `classifications` must have ≥ 1 item (`NO_COMPLAINT` or `OTHER_OR_UNCLEAR` if no complaint) |
| **3** | `03_extraction.txt` | `review_id`, `cleaned_text`, `classification_result`, `review_metadata` | `extracted_complaints[]`, `extraction_notes`, `requires_human_review` | `review_id`, `extracted_complaints`, `requires_human_review` | `extracted_complaints` (`[]` when `NO_COMPLAINT`); `expected_outcome` (`"Not explicitly stated"`) |
| **4** | `04_counting.txt` | Merged `extracted_complaints[]`, `review_metadata[]`, `category_taxonomy` | `counts[]` per `(category, subcategory)`, `data_quality_flags` | `counts`, `total_unique_delivery_reviews`, `data_quality_flags` | `data_quality_flags` (`[]`) |
| **5** | `05_ranking.txt` | Spreadsheet-verified `verified_counts`, `total_reviews`, `period_information` | `ranked_complaints[]`, `data_limitations` | `ranked_complaints`, `data_limitations` | `percentage_change` (`"Undefined (normal_week_rate is 0)"` if denominator is 0) |
| **6** | `06_reply.txt` | `review_id`, `cleaned_review`, `verified_complaint`, `available_order_information`, `brand_tone` | `reply_draft`, `requires_human_approval: true`, `approval_reason` | All 7 output fields | `available_order_information` input may be `"None available"` |

---

## 2. Cross-Stage Rules

### 2.1 Review ID Preservation
- `review_id` is generated once in `data/synthetic_reviews.csv` and passed unchanged through every prompt.
- For long reviews (> 120 words), chunks add `chunk_id` (`<review_id>-C1`, `-C2`, ...) during Steps 2 and 3, then collapse back to a single `review_id` during merge before Step 4 (`04_counting.txt`).

### 2.2 Human-Review Flag Propagation
- If `requires_human_review == true` at **Step 1** (unmasked PII or corrupted text), the review is paused for manual redaction before Step 2.
- If `requires_human_review == true` at **Step 2** (`OTHER_OR_UNCLEAR` or low-confidence evidence), the flag propagates into **Step 3** (`03_extraction.txt`) and routes the record to human QA before Stage 3 spreadsheet counting.
- At **Step 6** (`06_reply.txt`), `requires_human_approval` is **always `true`** regardless of earlier flags.

### 2.3 Verification Boundary Before Ranking & Reply Drafting
- `05_ranking.txt` must consume **spreadsheet-verified counts** (Stage 3 output), never raw unverified `04_counting.txt` totals when a mismatch exists.
- `06_reply.txt` must consume **verified complaint records** (`verified_complaint`), never unverified or `OTHER_OR_UNCLEAR` predictions.

### 2.4 Error Handling for Malformed or Missing JSON
1. **Invalid JSON Syntax:** Strip accidental markdown fences (` ```json `) if present and re-parse; if parsing still fails, retry once with strict JSON reminder or route the `review_id` to `requires_human_review = true`.
2. **Missing Mandatory Fields / Unknown Category:** Reject the output at the Stage 2/3 validation gate, log the schema error, and route to human review—never silently coerce an unknown category into one of the 4 main categories.

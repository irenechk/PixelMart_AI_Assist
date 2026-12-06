# Four-Stage Workflow Design — PixelMart

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Phase:** Phase 1 — Project Design and Workflow Architecture  
**Diagram Reference:** [PixelMart_Workflow.mmd](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/diagrams/PixelMart_Workflow.mmd)

---

## 1. End-to-End Workflow Overview

The PixelMart workflow is structured as a **four-stage prompt-and-verification pipeline** with explicit validation gates and human-in-the-loop checkpoints between stages. Failed or uncertain outputs are never allowed to pass silently as verified results; instead, they are routed to human review.

| Stage | Name | Core Responsibility | Gate Before Next Stage |
| :--- | :--- | :--- | :--- |
| **Stage 1** | Cleaned and Anonymised Reviews | Mask PII (names, phone numbers, order IDs) while preserving `review_id` and complaint context | **Cleaning Validation Gate:** Verify zero unmasked PII and intact `review_id` |
| **Stage 2** | Classify and Extract | Multi-label 4-category classification, subcategory tagging, evidence extraction, and long-review chunking/merging | **Extraction Validation Gate:** Schema check, evidence grounding, and merge integrity |
| **Stage 3** | Verify Counts | Independent spreadsheet recounting (`COUNTIF`/`COUNTIFS`) vs. AI summary counts | **Count Reconciliation Gate:** Mismatches or `Other / Unclear` items routed to human review |
| **Stage 4** | Ranked Complaint Table and Draft Replies | Rank verified complaints (highlighting sale-week delivery trends) and draft customer replies | **Human Approval Gate:** Mandatory agent approval before any reply is published |

### Workflow Diagram Legend
The visual flowchart in [PixelMart_Workflow.mmd](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/diagrams/PixelMart_Workflow.mmd) uses standard flowchart notation:
- **Start / End Symbols:** Stadium/rounded-pill nodes (`([...])`) marking workflow entry and exit.
- **Process Symbols:** Rectangular nodes (`[...]`) for automated or structured prompt steps.
- **Decision / Validation Gate Symbols:** Diamond nodes (`{...}`) checking whether outputs pass quality/consistency rules.
- **Human-Review Symbols:** Subroutine/double-bordered nodes (`[[...]]`) indicating mandatory human inspection or approval.
- **Directional Arrows:** Solid arrows (`-->`) showing normal forward flow and conditional failure/re-route paths.

---

## 2. Stage-by-Stage Specification

### Stage 1: Cleaned and Anonymised Reviews

- **Purpose:** Protect customer privacy before sending review text to external general-purpose AI chat tools (ChatGPT / Gemini), while preserving all complaint details and metadata needed for downstream analysis.
- **Input:** Raw synthetic customer review records containing `review_id`, `review_date` / `week_type` (`sale_week` or `regular_week`), and `raw_review_text` (up to 300 words).
- **Processing:**
  1. Scan `raw_review_text` for simulated Personally Identifiable Information (PII): customer/delivery-agent names, 10-digit phone numbers, email addresses, and PixelMart order IDs (e.g., `PM-ORD-12345`).
  2. Replace detected PII with standardized placeholders: `[CUSTOMER_NAME]`, `[PHONE]`, `[ORDER_ID]`, `[EMAIL]`.
  3. Normalize whitespace and encoding without altering sentiment, dates, product names, or complaint descriptions.
  4. Preserve the original `review_id` and `week_type` unchanged.
- **Output:** Cleaned dataset (`cleaned_reviews`) containing `review_id`, `week_type`, `word_count`, and `anonymised_text`.
- **Validation Check (Gate 1):**
  - Confirm `review_id` is non-null and unique.
  - Run regex/pattern check (and spot-check) to confirm no unmasked phone numbers, order IDs, or names remain.
  - Confirm `anonymised_text` is non-empty and retains complaint meaning.
- **Possible Errors:**
  - Over-masking (accidentally masking a product model number or delivery delay duration such as *"5 days"* as a phone/order ID).
  - Under-masking (missing an unusual name format or spaced phone number like `98765 43210`).
- **Human-Review Requirement:** Any record failing Gate 1 (suspected unmasked PII or corrupted text) is paused and routed to a human reviewer for manual redaction before entering Stage 2.

---

### Stage 2: Classify and Extract

- **Purpose:** Accurately assign one or more of the 4 complaint categories, identify delivery subcategories, extract supporting evidence quotes, and record contextual details—handling both short reviews and long reviews (up to 300 words).
- **Input:** Validated `cleaned_reviews` from Stage 1 (`review_id`, `week_type`, `word_count`, `anonymised_text`).
- **Processing:**
  1. **Length Routing Decision:**
     - If `word_count <= 120` words: process directly via the single-review Classification & Extraction prompt.
     - If `word_count > 120` words (up to 300 words): route to the **Long-Review Prompt Chain** (split into sentence-safe overlapping chunks with `chunk_id`, classify each chunk, merge and deduplicate per [Long_Review_Processing.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Long_Review_Processing.md)).
  2. **Multi-Label Classification:** Assign 1 to 4 categories from [Complaint_Taxonomy.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Complaint_Taxonomy.md). For `Delivery & Logistics`, also assign the specific subcategory (e.g., `Late Delivery`, `Missing Package`).
  3. **Evidence & Detail Extraction:** Extract verbatim supporting quotes, severity/tone, and sale-week context.
  4. **Insufficient Evidence Rule:** If no complaint evidence exists, mark as `NO_COMPLAINT` (praise) or flag `OTHER_OR_UNCLEAR` (never force into the 4 categories).
- **Output:** Structured classification table (`classified_reviews`) with `review_id`, `week_type`, `categories[]`, `delivery_subcategories[]`, `evidence_quotes[]`, `other_unclear_flag`, and `processing_mode` (`direct` or `chunked_merged`).
- **Validation Check (Gate 2):**
  - Confirm all assigned category names strictly match the 4 approved categories (or `OTHER_OR_UNCLEAR` flag).
  - Confirm every assigned category has a non-empty `evidence_quote` present in `anonymised_text`.
  - For chunked reviews, confirm all chunks share the same `review_id` and duplicate `(review_id, category, subcategory)` pairs were removed.
- **Possible Errors:**
  - Hallucinated category names or ungrounded evidence quotes.
  - Duplicate counting of the same complaint across overlapping chunks.
  - Misclassifying transit damage (`Delivery & Logistics`) as manufacturing defect (`Product Quality & Accuracy`).
- **Human-Review Requirement:** Records with missing evidence quotes, schema violations, or `OTHER_OR_UNCLEAR` flags are routed to a human QA reviewer before Stage 3 counting.

---

### Stage 3: Verify Counts

- **Purpose:** Eliminate LLM arithmetic and aggregation errors by independently recounting all complaint categories and subcategories using deterministic spreadsheet formulas.
- **Input:** Validated `classified_reviews` table from Stage 2, plus any AI-generated summary count table produced during Stage 2/chat sessions.
- **Processing:**
  1. Export structured Stage 2 outputs into a tabular spreadsheet format (one row per `review_id`, with binary/boolean indicator columns for each of the 4 main categories and 8 delivery subcategories, plus `week_type`).
  2. Compute independent totals using spreadsheet formulas (`COUNTIF` for main categories, `COUNTIFS` for `week_type = "sale_week"` vs. `"regular_week"` delivery subcategories).
  3. Compare the AI-reported category/subcategory counts against the spreadsheet-calculated counts.
- **Output:** `verified_count_report` containing formula-verified totals, discrepancy flags (`MATCH` vs. `MISMATCH`), and a list of any questionable rows.
- **Validation Check (Gate 3):**
  - Automated formula check: `AI_Count == Spreadsheet_COUNTIF_Count` for every category and subcategory.
  - Row-level sanity check: confirm no `review_id` is counted twice in the same main category.
- **Possible Errors:**
  - AI summary miscounts rows (e.g., reporting 42 Delivery complaints when 45 rows are tagged).
  - Formatting inconsistencies (e.g., `"Delivery & Logistics"` vs. `"Delivery and Logistics"`) causing `COUNTIF` to miss a row.
- **Human-Review Requirement:** Any `MISMATCH` between AI counts and spreadsheet counts, or any malformed label, **must** be inspected and corrected by a human reviewer before Stage 4 proceeds.

---

### Stage 4: Ranked Complaint Table and Draft Replies

- **Purpose:** Deliver actionable business insights—specifically answering *"Which delivery complaints rise during sale weeks?"*—and generate safe, consistent customer reply drafts ready for human sign-off.
- **Input:** `verified_count_report` and validated `classified_reviews` from Stage 3.
- **Processing:**
  1. **Complaint Ranking:** Sort the 4 main categories by verified frequency and percentage. Produce a focused sub-ranking of the 8 `Delivery & Logistics` subcategories comparing `sale_week` vs. `regular_week` rates.
  2. **Reply Drafting:** For each complaint review, run a Reply Drafting prompt using the anonymised complaint details, categories, and PixelMart tone guidelines (empathetic, concise, non-committal on unauthorized refunds/compensation).
  3. **Queue for Approval:** Place all drafted replies in a `PENDING_APPROVAL` status.
- **Output:**
  - **Verified Ranked Complaint Table** (overall + sale-week delivery breakdown).
  - **Customer Reply Drafts** (linked to `review_id`, marked `PENDING_APPROVAL` until signed off).
- **Validation Check (Gate 4):**
  - Verify that rankings strictly match Stage 3 verified counts.
  - Check reply drafts for policy safety (no invented refund timelines, no unverified promises, placeholders intact for agent personalization).
- **Possible Errors:**
  - Over-promising compensation or citing wrong order details in a reply draft.
  - Misinterpreting small-sample noise as a major trend without noting sample size.
- **Human-Review Requirement:** **Mandatory.** No drafted customer reply may be published or sent to a customer without explicit human agent review, personalization (re-inserting real order/customer context internally), and final approval.

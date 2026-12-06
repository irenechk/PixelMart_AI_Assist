# Prompt Library Version History

All six operational prompts are currently at their **initial baseline version (`v1.0`)**. Future iterations will be logged here only after actual execution and evaluation in later phases.

| Prompt Name | File | Initial Version | Version Number | Date Created | Purpose | Changes Made | Reason for Changes |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| **01 — Cleaning & Anonymisation** | `prompts/01_cleaning.txt` | Yes | `v1.0` | `2026-12-04` | Mask PII (`[NAME]`, `[PHONE]`, `[EMAIL]`, `[ORDER_ID]`) while preserving `review_id` and complaint details. | Initial release | Baseline Phase 3 prompt creation |
| **02 — Complaint Classification** | `prompts/02_classification.txt` | Yes | `v1.0` | `2026-12-04` | Multi-label classification into the 4 Phase 1 categories and 21 subcategories, plus `NO_COMPLAINT` and `OTHER_OR_UNCLEAR`. | Initial release | Baseline Phase 3 prompt creation |
| **03 — Complaint Extraction** | `prompts/03_extraction.txt` | Yes | `v1.0` | `2026-12-04` | Extract structured complaint records, customer concern, explicit outcome, sentiment, delivery flag, and sale-week flag. | Initial release | Baseline Phase 3 prompt creation |
| **04 — Complaint Counting** | `prompts/04_counting.txt` | Yes | `v1.0` | `2026-12-04` | Aggregate complaint records into unique review counts split by sale week vs. normal week without double-counting chunks. | Initial release | Baseline Phase 3 prompt creation |
| **05 — Complaint Ranking** | `prompts/05_ranking.txt` | Yes | `v1.0` | `2026-12-04` | Rank complaints, compute period-normalized rates and percentage changes (with zero-division guard), and highlight sale-week delivery rises. | Initial release | Baseline Phase 3 prompt creation |
| **06 — Customer Reply Drafting** | `prompts/06_reply.txt` | Yes | `v1.0` | `2026-12-04` | Draft empathetic, policy-safe replies grounded in verified complaints with mandatory human approval. | Initial release | Baseline Phase 3 prompt creation |
| **07 — Single-Request Three-Stage Chain (Iteration 1)** | `prompts/versions/07_single_request_chain_v1.1.txt` | No | `v1.1` | `2026-12-06` | Combine Cleaning, Classification, and Extraction into one request per review while preserving all `v1.0` contracts. | Merged Stages 1–2 into 3 separated JSON objects | Reduce Phase 8.1 prompt-submission overhead (3 requests → 1 per review) |
| **08 — Multi-Review Batch Processing (Iteration 2)** | `prompts/versions/08_multi_review_batch_v1.2.txt` | No | `v1.2` | `2026-12-06` | Process up to 5 delimited reviews independently in one request with strict cross-review isolation and missing-review detection. | Extended `v1.1` to batch up to 5 reviews | Reduce per-review submission overhead in Phase 8.2 |

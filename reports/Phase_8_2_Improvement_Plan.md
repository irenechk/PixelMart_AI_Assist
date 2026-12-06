# Phase 8.2 Improvement Plan — Two Controlled Iterations

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Baseline Problem (Phase 8.1):** Manual Gemini `v1.0` required 3 separate prompt submissions per review (`1,200 sec` / `240 sec/review` across 5 reviews), making it `5.58x` slower than manual human reading (`215 sec` / `43 sec/review`).

## Controlled Iteration Design
1. **Iteration 1 (`v1.1` — [07_single_request_chain_v1.1.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/versions/07_single_request_chain_v1.1.txt)):**
   - **Controlled Change:** Combines Cleaning, Classification, and Extraction into **1 request per review** (reducing `15` Gemini submissions to `5` for 5 reviews).
   - **Held Constant:** Exact same 5 reviews (`PM-REV-0002`, `0003`, `0007`, `0009`, `0010`), 4 categories, 21 subcategories, `NO_COMPLAINT`/`OTHER_OR_UNCLEAR`, PII masking, and `requires_human_review` rules.
2. **Iteration 2 (`v1.2` — [08_multi_review_batch_v1.2.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/versions/08_multi_review_batch_v1.2.txt)):**
   - **Controlled Change:** Extends `v1.1` to process **all 5 delimited reviews in 1 batch request** (reducing `5` submissions to `1`).
   - **Held Constant:** Exact same `v1.1` three-stage rules per review, with explicit cross-review isolation and `missing_or_malformed_reviews` reporting.
   - **Execution Outcome:** Completed on live Gemini (`240`s, `1` submission, `10/10` complaint pairs, `80.0%` time reduction vs. `v1.0` and `50.0%` vs. `v1.1`; human verification time not measured).

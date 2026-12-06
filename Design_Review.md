# Design Review — Phase 1 Completion Report

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Phase:** Phase 1 — Project Design and Workflow Architecture  
**Status:** Design Complete (No implementation or testing executed in Phase 1)

---

## 1. Folders and Files Created

### Folders Created
- `docs/`
- `diagrams/`

### Files Created
1. [docs/Problem_Canvas.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Problem_Canvas.md) — Complete PixelMart Problem Canvas (Users, Inputs, Outputs, Pain Points, Proposed Success Measures vs. Unmeasured Status, Risks).
2. [docs/Complaint_Taxonomy.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Complaint_Taxonomy.md) — 4-category taxonomy with 8 delivery subcategories, boundary examples, multi-label rules, and `Other / Unclear` triage rule.
3. [docs/Workflow_Design.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Workflow_Design.md) — Detailed 4-stage workflow specification with Purpose, Input, Processing, Output, Validation Checks, Possible Errors, and Human-Review Requirements.
4. [docs/Long_Review_Processing.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Long_Review_Processing.md) — 10-point prompt-chain architecture for long reviews (up to 300 words), I/O contracts, deduplication rules, and illustrative synthetic example.
5. [docs/Design_Decisions.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Design_Decisions.md) — Justifications for all key architectural choices and clear separation between Phase 1 design and future implementation.
6. [diagrams/PixelMart_Workflow.mmd](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/diagrams/PixelMart_Workflow.mmd) — Mermaid flowchart covering all 4 stages, validation gates, failure loops, and human approval checkpoints.
7. [Design_Review.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/Design_Review.md) — This Phase 1 completion and self-audit report.

*(Existing unrelated file `Ai cs.pdf` in the workspace root was left untouched.)*

---

## 2. Four Selected Complaint Categories

1. **Delivery & Logistics** *(includes 8 subcategories: Late Delivery, Delayed Dispatch, Missing Package, Damaged Delivery, Tracking Not Updated, Delivery Partner Behaviour, Failed Delivery, Incorrect Delivery Address)*
2. **Product Quality & Accuracy**
3. **Payment, Pricing & Refunds**
4. **Customer Support & Return Experience**

*(`Other / Unclear` is defined strictly as a non-category triage flag for insufficient evidence, praise, or spam—not a 5th main category.)*

---

## 3. Main Design Decisions Summary

- **Privacy-First Stage 1:** PII (names, phone numbers, order IDs) is masked and validated before any text reaches external AI chat tools.
- **Multi-Label & Evidence-Grounded Stage 2:** Reviews can map to multiple categories, and every tag requires a verbatim evidence quote.
- **Modular Prompt Chain:** Separate stages prevent instruction drift and allow systematic comparison between ChatGPT and Gemini in later phases.
- **Deterministic Stage 3 Verification:** Spreadsheet `COUNTIF`/`COUNTIFS` formulas independently recount AI-generated labels and route any mismatch to human review.
- **Human-in-the-Loop Stage 4:** All drafted customer replies remain in `PENDING_APPROVAL` until reviewed and approved by a human agent.
- **Scale Readiness:** Data contracts and batchable stages are designed for PixelMart's 10,000 reviews/month target scale while remaining practical for a 100-review synthetic student evaluation.

---

## 4. Long-Review Processing Architecture Summary

Reviews exceeding 120 words (up to 300 words) are routed into a 3-step prompt chain:
1. **Sentence-Safe Chunking (Step 2A):** Splits at sentence boundaries into 80–110 word chunks with a 1-sentence trailing overlap and a global header (`review_id`, `week_type`), assigning composite `chunk_id`s (`<review_id>-C1`, `-C2`, etc.).
2. **Chunk-Level Classification (Step 2B):** Extracts categories, subcategories, evidence quotes, and 1-sentence summaries per chunk.
3. **Merge & Deduplicate (Step 2C + Gate 2):** Combines all chunks sharing a `review_id`, deduplicates repeated complaints by `(review_id, main_category, subcategory)`, preserves overall narrative meaning, and validates evidence grounding before Stage 3.

---

## 5. Detailed Phase 1 Verification Results

| # | Verification Criterion | Status | Actual Verification Findings |
| :---: | :--- | :---: | :--- |
| 1 | **Exactly four main complaint categories defined consistently across all documents** | **PASS** | Verified across `Problem_Canvas.md`, `Complaint_Taxonomy.md`, `Workflow_Design.md`, `Long_Review_Processing.md`, `Design_Decisions.md`, and `PixelMart_Workflow.mmd`: all use the exact 4 categories (*Delivery & Logistics*, *Product Quality & Accuracy*, *Payment, Pricing & Refunds*, *Customer Support & Return Experience*), with `Other / Unclear` strictly as a triage flag. |
| 2 | **Workflow diagram has valid Mermaid syntax and renders correctly** | **PARTIAL / SYNTAX VERIFIED** | Audited `diagrams/PixelMart_Workflow.mmd` and fixed two layout/parser issues: (a) moved `LEN`, `EXPORT`, and `RANK` cleanly inside their respective subgraphs (`S2`, `S3`, `S4`) and `INPUT --> CLEAN` outside `S1` to prevent subgraph-pulling, and (b) quoted all node/edge labels containing `>`, `&`, `==`, or `/` and separated Gate 4's failure loop (`HR4_FIX`) from final approval (`HR4`). **Note:** `mmdc` (Mermaid CLI) is not installed in this environment, so automated SVG/PNG rendering could not be executed locally; syntax was verified by manual inspection. |
| 3 | **Long-review example demonstrates chunking, preserving review IDs, merging, and duplicate removal** | **PASS (FIXED)** | Verified `docs/Long_Review_Processing.md` Section 3 (`PM-REV-SYNTH-019`). Found and fixed a word-count discrepancy using `python3` (`total: 186`, `C1: 50`, `C2: 66`, `C3: 70` words; previously stated as 214/54/67/68) and aligned the target chunk size in Section 1.2 to `50–110 words`. Confirmed `review_id` and `chunk_id` preservation, Step 2C merging, and deduplication of `Late Delivery` across `C2` and `C3`. |
| 4 | **Four workflow stages match the original case study** | **PASS** | Verified Stage 1 (*Cleaned and Anonymised Reviews*), Stage 2 (*Classify and Extract*), Stage 3 (*Verify Counts*), and Stage 4 (*Ranked Complaint Table and Draft Replies*) in `Workflow_Design.md` and `PixelMart_Workflow.mmd` match the case study sequence and requirements. |
| 5 | **Validation gates and human-review checkpoints are correctly represented** | **PASS** | Verified Gates 1–4 (`GATE1`–`GATE4`) and human-review checkpoints (`HR1`, `HR2`, `HR3`, `HR4_FIX`, `HR4`) in `Workflow_Design.md` and `PixelMart_Workflow.mmd`. Failed or uncertain outputs loop back through human review and cannot silently proceed. |
| 6 | **No actual implementation, testing, or performance results are falsely claimed** | **PASS** | Verified across all files: `Problem_Canvas.md` marks all measured outcomes `*Not yet tested*`; `Long_Review_Processing.md` labels `PM-REV-SYNTH-019` as an illustrative fictional example; `Design_Decisions.md` and `Design_Review.md` explicitly separate Phase 1 design from unimplemented future phases. |
| 7 | **All fixed Variant D parameters are consistent** | **PASS** | Verified across all documents: PixelMart, E-commerce, Hyderabad, India, 10,000 reviews/month target scale (not yet processed), 4 categories, synthetic reviews up to 300 words, *"Which delivery complaints rise during sale weeks?"*, ChatGPT vs. Gemini planned comparison, and long-review prompt-chain splitting. |

---

## 6. Unresolved Design Questions & Limitations

1. **Free-Tier Batch Size Limits:** Exact number of reviews per chat prompt batch when testing on free-tier ChatGPT and Gemini will need tuning during Phase 2.
2. **Word-Count Threshold Tuning:** The 120-word threshold for triggering long-review chunking is an initial design choice and may be adjusted if Phase 2 testing shows shorter multi-issue reviews also benefit from chunking.
3. **Edge-Case Boundary Arbitration:** Reviews where a customer blames *both* transit handling and poor product packaging may require a clear tie-breaker guideline during human ground-truth labeling.

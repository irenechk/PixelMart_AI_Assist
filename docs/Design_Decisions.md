# Design Decisions and Architectural Justifications — PixelMart

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Phase:** Phase 1 — Project Design and Workflow Architecture

> [!NOTE]
> **Design vs. Implementation Scope:** This document records the **architectural decisions made in Phase 1** and their engineering justifications. Features such as prompt authoring, synthetic data generation, spreadsheet implementation, and ChatGPT vs. Gemini benchmarking belong to **later phases** and have **not** been implemented or tested yet.

---

## 1. Key Architectural Decisions

### Decision 1: Selecting Four Specific Complaint Categories
- **Decision:** Define the four main categories as: (1) *Delivery & Logistics*, (2) *Product Quality & Accuracy*, (3) *Payment, Pricing & Refunds*, and (4) *Customer Support & Return Experience*, with `Other / Unclear` handled strictly as a non-category triage flag.
- **Justification:** The case study mandates exactly four categories and asks *"Which delivery complaints rise during sale weeks?"*. Making *Delivery & Logistics* a dedicated category with 8 granular subcategories directly supports sale-week trend analysis, while the remaining three categories cleanly cover the rest of PixelMart's e-commerce operations without overlap.

### Decision 2: Multi-Label Classification Instead of Single-Label
- **Decision:** Allow each review to be tagged with multiple main categories and multiple subcategories.
- **Justification:** Real e-commerce reviews—especially 200–300 word reviews—frequently describe cascading failures (e.g., a late delivery *and* a damaged item *and* an unhelpful support chat). Forcing a single label would hide secondary complaints and systematically undercount delivery or support issues.

### Decision 3: Anonymisation Before AI Processing (Stage 1 First)
- **Decision:** Perform PII masking (names, phone numbers, order IDs) in Stage 1 with a validation gate *before* any text reaches Stage 2 classification prompts.
- **Justification:** In a real marketplace, sending raw customer PII to external general-purpose AI chat tools (ChatGPT or Gemini) violates data minimization and privacy best practices. Designing anonymisation as a mandatory first stage demonstrates responsible AI engineering even though Phase 2 will use synthetic data.

### Decision 4: Modular Prompt Chain Instead of One Large Prompt
- **Decision:** Separate the workflow into distinct, single-purpose stages (Anonymise -> Chunk/Classify -> Merge -> Verify Counts -> Rank & Draft Replies) rather than asking an LLM to clean, classify, count, rank, and write replies in one mega-prompt.
- **Justification:** Single mega-prompts suffer from instruction drift, inconsistent formatting, and silent errors. A modular prompt chain makes each step testable, allows independent validation gates between stages, and simplifies comparing ChatGPT and Gemini in later phases.

### Decision 5: Chunking and Merging for Long Reviews (Up to 300 Words)
- **Decision:** Route reviews over 120 words through a sentence-safe, overlapping chunker (`review_id` + `chunk_id`) followed by a deduplicating merge step.
- **Justification:** Long reviews packed into batch prompts often lose middle-paragraph complaints. Sentence-boundary chunking with 1-sentence overlap preserves narrative context, while `(review_id, main_category, subcategory)` deduplication prevents double counting.

### Decision 6: Independent Spreadsheet-Based Recounting (Stage 3)
- **Decision:** Never trust LLM-generated summary counts directly; export Stage 2 labels to a spreadsheet and recompute totals using deterministic `COUNTIF` / `COUNTIFS` formulas, routing any mismatch to human review.
- **Justification:** General-purpose chat LLMs are probabilistic text generators, not calculators, and frequently miscount rows across batches. Deterministic spreadsheet formulas guarantee 100% arithmetic accuracy and provide an auditable trail for management.

### Decision 7: Mandatory Human Approval Before Publishing Replies (Stage 4)
- **Decision:** All AI-drafted customer replies remain in `PENDING_APPROVAL` until a human support agent reviews, personalizes, and approves them.
- **Justification:** LLMs can hallucinate refund commitments, misread sarcasm, or use an inappropriate tone. Human-in-the-loop oversight prevents brand, legal, and financial risk while still saving agents significant drafting time.

### Decision 8: Supporting Target Scale of 10,000 Reviews/Month
- **Decision:** Design the data contracts (`review_id`, `week_type`, tabular schema, batchable stages, and deterministic Stage 3 formulas) so the architecture scales conceptually to 10,000 reviews/month, while keeping Phase 2/3 testing realistic for a student project (e.g., 100 synthetic reviews on free-tier ChatGPT/Gemini).
- **Justification:** At 10,000 reviews/month (~330/day), manual reading is unsustainable. In production, Stage 1 regex masking, Stage 2 API batching, and Stage 3 spreadsheet/SQL aggregation handle 10,000 rows effortlessly, while the exact same logic can be demonstrated on a 100-review synthetic sample in a college environment.

---

## 2. Phase 1 Design vs. Future Implementation Roadmap

| Component | Phase 1 (Completed Here) | Future Phases (Not Yet Implemented) |
| :--- | :--- | :--- |
| **Taxonomy & Rules** | 4 categories, 8 delivery subcategories, multi-label & `Other / Unclear` rules defined. | Apply rules to 100 synthetic reviews and build human ground-truth labels. |
| **Workflow & Prompts** | 4-stage architecture, I/O contracts, validation gates, and Mermaid diagram designed. | Write the 6 operational prompts and run them on ChatGPT and Gemini. |
| **Long-Review Chain** | Chunking threshold, overlap, IDs, deduplication, and illustrative example defined. | Test chunking vs. non-chunking recall on synthetic 200–300 word reviews. |
| **Count Verification** | Stage 3 `COUNTIF`/`COUNTIFS` reconciliation logic specified. | Build the Excel/spreadsheet analysis workbook and measure mismatch rates. |
| **Evaluation & Metrics** | Proposed targets defined in Problem Canvas. | Measure accuracy, time saved, and ChatGPT vs. Gemini comparison results. |

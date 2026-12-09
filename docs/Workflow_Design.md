# Workflow Design — PixelMart Customer Review Insight and Reply Assistant

## 1. Workflow Overview

The PixelMart AI Assistant processes unstructured e-commerce customer reviews through a **four-stage, human-in-the-loop (HITL) pipeline** designed for auditability, long-review fidelity, and zero automatic reply publication:

`Raw Reviews (CSV)` -> **Stage 1: Cleaning & PII Masking** -> **Stage 2: Long-Review Chunking & Classification** -> **Stage 3: Structured Extraction & Verified Reporting** -> **Stage 4: Reply Drafting & Mandatory Human Approval** -> `Approved Drafts (Never Auto-Published)`.

Every stage is governed by strict JSON interface contracts ([`Interface_Contracts.md`](../prompts/Interface_Contracts.md)), automated validation gates, and explicit human-review escalation paths.

---

## 2. Visual Workflow Diagrams

- **Editable Draw.io Diagram:** [`diagrams/PixelMart_Workflow.drawio`](../diagrams/PixelMart_Workflow.drawio) (diagrams.net / VS Code Draw.io XML)
- **High-Resolution PNG Render:** [`diagrams/PixelMart_Workflow.png`](../diagrams/PixelMart_Workflow.png)
- **Vector SVG Render:** [`diagrams/PixelMart_Workflow.svg`](../diagrams/PixelMart_Workflow.svg)
- **Mermaid Source:** [`diagrams/PixelMart_Workflow.mmd`](../diagrams/PixelMart_Workflow.mmd)

![PixelMart AI Customer Review Insight and Reply Workflow](../diagrams/PixelMart_Workflow.png)

---

## 3. Stage 1 — Review Cleaning & PII Masking

- **What happens:** Raw review text is normalized, language-tagged, noise-checked, and scrubbed of personally identifiable information (PII) before any downstream analytics or reply drafting.
- **Input:** Raw customer reviews (`review_id`, `review_text`, `rating`, `product_category`, `is_sale_week`, etc.) from `data/synthetic_reviews.csv`.
- **Processing:** Executes `prompts/01_cleaning.txt` (`Prompt 01`) to normalize whitespace/emojis, detect language (`English`, `Hinglish`, `Telugu`, `Mixed`), and mask emails (`[REDACTED_EMAIL]`), phone numbers (`[REDACTED_PHONE]`), and order IDs (`[REDACTED_ORDER_ID]`).
- **Output:** `outputs/cleaned_reviews.csv` and structured JSON records with `pii_masked`, `language_detected`, `noise_flags`, and `requires_human_review`.
- **Validation Gate (Gate 1):** Verifies valid JSON schema, non-empty `cleaned_text`, and zero residual email/phone/order-ID regex patterns.
- **Human Review Trigger:** If Gate 1 fails (malformed JSON, residual PII, or unparseable noise), the record is routed to **Human Review: Fix or Quarantine** before advancing.
- **Why this stage is necessary:** Prevents PII leakage into downstream LLM prompts, Excel reports, or draft replies, and isolates malformed/adversarial inputs early.

---

## 4. Stage 2 — Long-Review Chunking & Complaint Classification

- **What happens:** Cleaned reviews are routed by word count so long multi-issue reviews are split into sentence-safe chunks, classified against the fixed taxonomy, and merged without duplicate counting.
- **Input:** Validated cleaned reviews from Stage 1 + [`Complaint_Taxonomy.md`](Complaint_Taxonomy.md) (4 categories, 21 subcategories).
- **Processing:**
  - **If `word_count <= 120`:** Direct single-pass classification via `prompts/02_classification.txt` (`Prompt 02`).
  - **If `word_count > 120`:** Split into sentence-safe chunks (`50–110` words, `1`-sentence overlap) per [`Long_Review_Processing.md`](Long_Review_Processing.md), classify each chunk with `Prompt 02`, then merge and deduplicate by `(review_id, category, subcategory)`.
- **Output:** Deduplicated multi-label complaint classifications per `review_id` with evidence snippets, confidence/severity, and `requires_human_review` flags.
- **Validation Gate (Gate 2):** Verifies every `(category, subcategory)` belongs strictly to the 21-subcategory taxonomy, `NO_COMPLAINT` is mutually exclusive with complaint labels, and zero chunks are dropped (`chunk_count` reconciliation).
- **Human Review Trigger:** Taxonomy mismatches, low-confidence/contradictory claims (e.g., product/defect mismatch in `PM-REV-0010`), or missing chunks escalate to **Human Review: Re-classify / Verify**.
- **Why this stage is necessary:** Solves the core Variant D challenge—preventing truncation or missed secondary complaints in 120–300 word reviews while preserving exact taxonomy governance.

---

## 5. Stage 3 — Structured Extraction & Verified Reporting

- **What happens:** Classified reviews are enriched with structured root-cause/severity extraction, exported to a multi-sheet Excel workbook, analyzed for sale-week delivery spikes, and independently cross-checked in Python.
- **Input:** Deduplicated Stage 2 classifications and cleaned review metadata (`is_sale_week`, `rating`, `product_category`).
- **Processing:** Executes `prompts/03_extraction.txt` (`Prompt 03`), builds `outputs/PixelMart_Analysis.xlsx` (16 sheets, 192 Excel formulas), computes sale-week vs. normal-week delivery deltas (`outputs/Sale_Week_Delivery_Analysis.csv`), and runs an independent Python recount (`outputs/verified_counts.csv`).
- **Output:** `outputs/extracted_complaints.csv`, `outputs/verified_counts.csv`, `outputs/Sale_Week_Delivery_Analysis.csv`, and `outputs/PixelMart_Analysis.xlsx`.
- **Validation Gate (Gate 3):** Verifies 100% numeric reconciliation between Excel formula totals and Python independent counts (`21/21 MATCH`, `0` formula errors).
- **Human Review Trigger:** Any count mismatch, formula error, or `OTHER_OR_UNCLEAR` spike routes to **Human Review: Reconcile Discrepancy**.
- **Why this stage is necessary:** LLM summaries and spreadsheets can silently drift; independent Python recounting guarantees every reported figure is mathematically verifiable.

---

## 6. Stage 4 — Reply Drafting & Mandatory Human Approval

- **What happens:** Prioritized complaint themes and individual complaint records receive empathetic, policy-safe reply drafts that are strictly blocked from automatic publication until a human approves them.
- **Input:** Verified complaint extractions, severity/impact rankings, and policy guardrails (`prompts/06_reply.txt`).
- **Processing:** Ranks top complaint drivers, generates draft replies (`Prompt 06`) citing only grounded facts from the review (no invented refund amounts, dates, or order IDs), and enforces `requires_human_approval=True` and `auto_publish_allowed=False`.
- **Output:** `outputs/reply_drafts.csv` containing draft replies, grounding checks, and approval status fields.
- **Validation Gate (Gate 4):** Automated policy/grounding check verifies no unmasked PII, no unauthorized promises/refund commitments, and no fabricated identifiers.
- **Human Review Trigger:** Gate 4 failures route to **Human Review: Edit or Reject Draft**; **100% of passing drafts** still enter the mandatory **Human Approval Gate: Review & Approve Reply** before being marked ready.
- **Why this stage is necessary:** Customer-facing replies carry reputational, financial, and legal risk; mandatory human approval prevents hallucinated commitments or inappropriate wording (such as `ISS-GEM-001` observed in live Gemini testing).

---

## 7. Long-Review Splitting & Merging Logic

1. **Threshold:** Reviews exceeding **120 words** trigger sentence-safe splitting (`src/chunker.py`).
2. **Window & Overlap:** Sentences are grouped into **50–110 word** chunks with a **1-sentence overlap** between consecutive chunks so complaints spanning sentence boundaries retain context.
3. **Traceability:** Each chunk carries `(review_id, chunk_id, total_chunks)` metadata.
4. **Deduplication:** After per-chunk classification, overlapping detections are merged and deduplicated on `(review_id, category, subcategory)` so repeated overlap mentions are never double-counted.

---

## 8. Quality Gates & Validation Rules

| Gate | Stage | Automated Checks | Failure Action |
| --- | --- | --- | --- |
| **Gate 1** | Stage 1 | JSON schema valid, `cleaned_text` non-empty, zero residual PII patterns | Quarantine / Human fix & re-run |
| **Gate 2** | Stage 2 | Strict 4-category / 21-subcategory allowlist, `NO_COMPLAINT` exclusivity, zero dropped chunks | Escalate to Human Re-classification |
| **Gate 3** | Stage 3 | Python independent recount == Excel formula outputs (`0` errors, `100%` match) | Halt export & reconcile discrepancy |
| **Gate 4** | Stage 4 | Grounding check, zero PII, zero unauthorized refund/SLA promises, `requires_human_approval=True` | Edit/Reject draft; mandatory Human Approval |

---

## 9. Human-in-the-Loop Controls

- **Hard Architectural Guardrail:** No code path, prompt, or export script can publish replies automatically (`NO-GO: Automatic publication of AI-generated replies`).
- **Flag Propagation:** Any `requires_human_review=True` flag raised in Stage 1 or Stage 2 (e.g., product/defect mismatch on `PM-REV-0010`) propagates through Stage 3 and Stage 4.
- **Auditability:** Every output row retains `review_id`, `chunk_id` (if applicable), `evidence_quote`, and `requires_human_approval=True`.

---

## 10. Output Artifacts & Reporting

- `outputs/cleaned_reviews.csv` — Cleaned, PII-masked review corpus (120 rows)
- `outputs/extracted_complaints.csv` — Structured complaint extractions
- `outputs/verified_counts.csv` — Independent Python category/subcategory verification
- `outputs/Sale_Week_Delivery_Analysis.csv` — Sale-week vs. normal-week delivery complaint comparison
- `outputs/PixelMart_Analysis.xlsx` — 16-sheet formatted Excel workbook (192 formulas, 0 errors)
- `outputs/reply_drafts.csv` — 90 human-gated reply drafts (`requires_human_approval=True`)

---

## 11. Design Justification

1. **Why 4 stages instead of 1 monolithic prompt?** Separating cleaning/PII masking, chunked classification, Python-verified counting, and human-gated reply drafting prevents error propagation and keeps each stage independently testable (`tests/`).
2. **Why sentence-safe overlapping chunking at >120 words?** Directly satisfies Variant D's requirement to split long reviews (up to 300 words) without losing meaning across chunk boundaries, while deduplication prevents inflated counts.
3. **Why deterministic Python cross-checking?** LLMs are probabilistic and spreadsheets are fragile; pairing AI extraction with deterministic Python recounting guarantees 100% count accuracy.
4. **Why mandatory human approval on all replies?** Enforces Responsible AI governance (`Conditional GO` for synthetic academic demo only; `NO-GO` for real customer data and `NO-GO` for auto-publishing).

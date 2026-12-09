# Problem Canvas — PixelMart Customer Review Insight and Reply Assistant

**Case Study No. 64 — Variant D (E-commerce, Hyderabad)**

## 1. Quick Summary of the 6 Problem Canvas Elements

| Element | Summary |
| --- | --- |
| **1. User** | PixelMart Customer Support Leads, Operations & Logistics Managers, Category/Quality Managers, and QA/Compliance Reviewers (Hyderabad operations). |
| **2. Input** | Unstructured customer product reviews (up to 300 words, noisy/mixed-language/emoji-heavy, containing PII and sale-week flags) against a **10,000 reviews/month** business scale and a **120-review synthetic academic test dataset**. |
| **3. Output** | Cleaned PII-masked reviews, taxonomy-classified complaints (4 categories, 21 subcategories), verified Excel workbook (`PixelMart_Analysis.xlsx`), sale-week delivery spike analysis, and grounded reply drafts gated by mandatory human approval. |
| **4. Pain Point** | Manual review triage cannot keep pace with 10,000 reviews/month; long multi-issue reviews risk truncation or missed secondary complaints; spreadsheet counts drift without cross-checks; unreviewed AI replies risk hallucinations or PII leaks. |
| **5. Success Measure** | Accurate complaint categorization, zero unmasked PII, 100% Python-to-Excel count reconciliation, faster AI-assisted processing without accuracy loss, and 100% human approval before any reply is published. |
| **6. Risk** | Prompt injection, PII leakage, hallucinated orders/refunds/promises, silent chunk loss on long reviews, taxonomy drift, and premature real-customer or auto-publish deployment. |

---

## 2. Detailed Problem Canvas

### 2.1 User (Primary & Secondary Stakeholders)
- **Primary Users:** PixelMart Customer Support Team Leads and Operations Managers handling post-purchase complaints and high-volume sale-week spikes in Hyderabad.
- **Secondary Users:** Logistics & Delivery Operations Analysts (investigating *"Which delivery complaints rise during sale weeks?"*), Category/Product Quality Managers, and Human QA/Compliance Reviewers who inspect flagged reviews and approve every reply draft.

### 2.2 Input (Scale Distinction: Business Target vs. Academic Prototype)
- **Target Business Scale (`Ai cs.pdf`):** **10,000 customer reviews per month** across electronics, home/kitchen, fashion, and grocery categories, with sale-week surges.
- **Academic Evaluation Dataset:** **120 synthetic reviews** ([`data/synthetic_reviews.csv`](../data/synthetic_reviews.csv)) with **59 sale-week** and **61 normal-week** reviews, including long multi-complaint reviews up to **300 words**, noisy formatting, emojis, mixed English/Hinglish/Telugu phrasing, and synthetic PII (emails, phone numbers, order IDs).
- **Governing Rules:** 4-category, 21-subcategory taxonomy ([`Complaint_Taxonomy.md`](Complaint_Taxonomy.md)) and sentence-safe chunking for reviews > 120 words ([`Long_Review_Processing.md`](Long_Review_Processing.md)).

### 2.3 Output
1. **Cleaned & Masked Reviews:** Normalized text with PII replaced by `[REDACTED_EMAIL]`, `[REDACTED_PHONE]`, `[REDACTED_ORDER_ID]`, and language/noise flags (`outputs/cleaned_reviews.csv`).
2. **Taxonomy-Aligned Classifications & Extractions:** Multi-label complaint records mapped strictly to the 4 categories / 21 subcategories (`outputs/extracted_complaints.csv`).
3. **Verified Analytics & Workbook:** 16-sheet Excel workbook (`outputs/PixelMart_Analysis.xlsx`) with recalculated formulas and Python cross-check (`outputs/verified_counts.csv`), plus sale-week spike analysis (`outputs/Sale_Week_Delivery_Analysis.csv`).
4. **Human-Gated Reply Drafts:** Empathetic, policy-safe draft responses (`outputs/reply_drafts.csv`) with `requires_human_approval=True` and zero auto-publication.

### 2.4 Pain Point
- **Manual Triage Bottleneck:** Manually reading, tagging, and summarizing 10,000 reviews/month is slow (measured manual classification baseline: **43.0 seconds/review** on the 5-review common sample, **215 seconds** total).
- **Long-Review Blind Spots:** Single-pass manual or naive LLM classification frequently misses secondary complaints buried in 150–300 word reviews.
- **Reporting & Compliance Risk:** Manual spreadsheet tallying is error-prone, while unguarded generative AI can invent order numbers, promise unauthorized refunds, or leak customer PII.

### 2.5 Success Measures (Proposed Targets vs. Measured Outcomes)

| Metric | Proposed Target (Phase 1) | Measured Outcome (Phases 6–8.2) | Scope & Evidence |
| --- | --- | --- | --- |
| **Taxonomy & Schema Validity** | >= 95% valid JSON & taxonomy compliance | **100% schema/count reconciliation** (`21/21 MATCH`, `192` Excel formulas, `0` errors) | Deterministic `MockLLMProvider` on **120** synthetic reviews ([`Independent_Count_Validation.md`](../reports/Independent_Count_Validation.md)) |
| **Long-Review Recall** | Zero silent truncation on >120-word reviews | **169 chunks** processed across 120 reviews; **10/10** complaint pairs matched on live 5-review sample | `MockLLMProvider` + Live Gemini `v1.0`/`v1.1`/`v1.2` ([`Phase_8_2_Comparison.md`](../reports/Phase_8_2_Comparison.md)) |
| **Processing Speedup** | Reduce manual review-processing effort | **-60.0%** (`v1.1`: 480s vs 1,200s) and **-80.0%** (`v1.2`: 240s vs 1,200s) | Live Gemini on `n=5` common sample; human verification time **NOT measured** |
| **Tool Comparison (ChatGPT vs. Gemini)** | 36-review live comparison & 10-run reliability | **5/5** ChatGPT (`GPT-6`) vs **5/5** Gemini (`Auto`) in Batch 01; **31/36** `NOT_RUN`; 10-run live reliability `NOT_RUN` | [`Tool_Comparison.md`](../reports/Tool_Comparison.md) |
| **Human Oversight** | 100% human approval before reply publish | **90/90** reply drafts flagged `requires_human_approval=True`; **0** auto-published | [`test_responsible_ai_acceptance.py`](../tests/test_responsible_ai_acceptance.py) |

### 2.6 Risks & Mitigations
- **PII Leakage:** Mitigated in Stage 1 (`Prompt 01` + regex/validator checks); real customer data remains **NO-GO** until independent security/privacy audit.
- **Hallucinated Facts or Unauthorized Promises:** Mitigated via grounded extraction (`Prompt 03`), policy-safe reply rules (`Prompt 06`), and mandatory human approval (**NO-GO** for auto-publish).
- **Chunk Boundary Loss on Long Reviews:** Mitigated via sentence-safe 50–110 word chunking with 1-sentence overlap and `(review_id, category, subcategory)` deduplication.
- **Unmeasured Human Verification Overhead:** Explicitly disclosed as not measured; efficiency claims apply strictly to AI prompt-submission/processing time, not end-to-end human QA time.

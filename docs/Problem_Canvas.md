# Problem Canvas — PixelMart Customer Review Insight and Reply Assistant

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Phase:** Phase 1 — Project Design and Workflow Architecture  
**Status:** Design Specification (Not yet implemented or tested)

---

## 1. Case Context & Fixed Parameters

| Parameter | Value |
| :--- | :--- |
| **Business Name** | PixelMart |
| **Industry** | E-commerce (Online Marketplace) |
| **Location** | Hyderabad, India |
| **Target Monthly Volume** | 10,000 customer reviews/month *(expected business scale; not yet processed)* |
| **Complaint Categories** | Exactly 4 main categories |
| **Input Data (Project Scope)** | Synthetic customer reviews, including long reviews up to 300 words |
| **Core Business Question** | *"Which delivery complaints rise during sale weeks?"* |
| **AI Tools Planned for Comparison** | Two general-purpose AI chat tools (e.g., ChatGPT and Gemini) |
| **Special Architectural Requirement** | Split long reviews (up to 300 words) across a prompt chain without losing meaning |

---

## 2. Problem Canvas

### 2.1 User — Who Will Use the Solution?

| User Role | Primary Responsibilities | How They Use the System |
| :--- | :--- | :--- |
| **Customer Support Agents** | Respond to customer reviews and support tickets daily. | Review AI-drafted customer replies, verify tone and accuracy, edit if needed, and approve before publishing. |
| **Support Team Leads / QA Reviewers** | Audit classification accuracy and resolve edge cases. | Inspect reviews flagged at validation gates (e.g., spreadsheet count mismatches, low-confidence classifications, or `Other / Unclear` items). |
| **Operations & Logistics Managers** | Monitor delivery SLAs, courier partners, and warehouse dispatch speed. | Use the verified ranked complaint table—especially sale-week vs. non-sale-week delivery breakdowns—to answer *"Which delivery complaints rise during sale weeks?"* and take corrective action. |
| **Product & Marketplace Management** | Track overall customer satisfaction and recurring platform issues. | Review monthly complaint trends and productivity metrics to prioritize systemic fixes. |

---

### 2.2 Input — What Data Will Enter the System?

- **Primary Text Input:** Unstructured customer reviews and support messages (for Phase 2/implementation, a controlled set of synthetic reviews modeled on PixelMart's e-commerce operations).
- **Review Length Profile:** Short reviews (1–3 sentences) up to **long reviews of up to 300 words** containing multiple complaints, narrative context, and mixed sentiments.
- **Metadata Fields:**
  - `review_id` (unique identifier preserved across all stages)
  - `review_date` / `week_type` (e.g., `sale_week` vs. `regular_week`, required to answer the core business question)
  - `raw_review_text` (may initially contain simulated PII such as customer names, phone numbers, and order IDs, which must be masked in Stage 1)
- **Constraint:** No real PixelMart customer data is used in this college project; all test inputs will be synthetic.

---

### 2.3 Output — What Results Will the System Generate?

1. **Stage 1 Output:** Cleaned and anonymised review dataset with `review_id` preserved and PII (names, phone numbers, order IDs) masked.
2. **Stage 2 Output:** Structured multi-label classification table mapping each review (and chunk, for long reviews) to one or more of the 4 main complaint categories, relevant subcategories, extracted evidence quotes, and key details (e.g., courier/sale-week context).
3. **Stage 3 Output:** Verification report comparing AI-generated category counts against independent spreadsheet formula counts (`COUNTIF` / `COUNTIFS`), flagging mismatches for human review.
4. **Stage 4 Output:**
   - **Verified Ranked Complaint Table:** Frequency and percentage breakdown of complaints, including sale-week vs. regular-week delivery complaint trends.
   - **Human-Approved Reply Drafts:** Polite, context-aware customer reply drafts queued for mandatory human approval before publication.
   - **Productivity & Comparison Metrics:** Planned evaluation metrics comparing manual effort vs. AI-assisted workflow across two AI tools (ChatGPT and Gemini).

---

### 2.4 Pain Point — What Problems Does PixelMart Currently Face?

1. **Late Identification of Recurring Issues:** Reading thousands of reviews manually (at a scale of ~10,000/month) delays detection of sudden spikes—such as delivery delays or missing packages during sale weeks.
2. **Inconsistent Customer Replies:** Without structured reply templates grounded in extracted complaint details, different support agents send replies with inconsistent tone, completeness, and accuracy.
3. **Inability to Quantify Complaint Frequency:** Free-text reviews cannot be reliably aggregated without consistent categorization, leaving management unable to measure which specific delivery issues rise during sale weeks.
4. **Information Loss in Long Reviews:** Long, multi-issue reviews (up to 300 words) are error-prone when skimmed manually or processed in a single monolithic prompt, causing secondary complaints to be missed.
5. **Privacy & Compliance Risk:** Raw reviews contain names, phone numbers, and order IDs that should not be exposed directly to external AI chat tools without anonymisation.

---

### 2.5 Success Measures — Proposed Targets vs. Measured Outcomes

> [!IMPORTANT]
> **Design-Phase Distinction:** All numerical targets below are **proposed design targets** for later evaluation. Because Phase 1 covers design and architecture only, **no outcomes have been measured yet**.

| Dimension | Indicator | Proposed Target (Future Evaluation) | Measured Outcome (Current Phase 1) |
| :--- | :--- | :--- | :--- |
| **Privacy / Anonymisation** | PII removal rate in Stage 1 | 100% of synthetic names, phone numbers, and order IDs masked before Stage 2 | *Not yet tested* |
| **Classification Quality** | Agreement with human ground truth (synthetic test set) | ≥ 85% category-level accuracy / F1 across the 4 main categories | *Not yet tested* |
| **Count Reliability** | AI count vs. spreadsheet `COUNTIF` discrepancy | 0% unflagged mismatches; 100% of discrepancies routed to human review | *Not yet tested* |
| **Long-Review Integrity** | Retention of distinct complaints in 200–300 word reviews | ≥ 90% recall of embedded complaints without duplicate counting | *Not yet tested* |
| **Reply Quality & Safety** | Human approval readiness of drafted replies | 100% of published replies reviewed and approved by a human agent; zero hallucinated promises (e.g., unauthorized refunds) | *Not yet tested* |
| **Productivity Gain** | Time saved per 100 reviews (manual vs. AI-assisted) | Target ≥ 50% reduction in triage and drafting time (to be measured in Phase 2/3) | *Not yet tested* |
| **Business Insight** | Actionable answer to core business question | Clear ranking of delivery subcategories comparing sale weeks vs. regular weeks | *Not yet tested* |

---

### 2.6 Risks — What Could Go Wrong?

| Risk | Description | Mitigation Built into Phase 1 Design |
| :--- | :--- | :--- |
| **PII Leakage to External AI Tools** | Customer names, phone numbers, or order IDs sent to ChatGPT/Gemini. | Mandatory Stage 1 cleaning & anonymisation + validation gate before Stage 2. |
| **Duplicate Counting in Long Reviews** | Splitting a 300-word review into chunks causes the same complaint mentioned across overlapping chunks to be counted twice. | Chunk-level IDs (`review_id` + `chunk_id`), semantic deduplication step during merging, and Stage 3 spreadsheet verification. |
| **Hallucinated Counts by LLM** | General-purpose chat LLMs frequently miscount rows when asked to summarize totals directly. | Stage 3 independent spreadsheet formula recounting (`COUNTIF`) with human review for any mismatch. |
| **Forced Misclassification** | AI forces praise, spam, or ambiguous text into one of the 4 categories. | Explicit "insufficient evidence" rule and `Other / Unclear` fallback flag routed to human review. |
| **Loss of Context Across Chunks** | Splitting mid-sentence or without overlap breaks cause-and-effect (e.g., *"ordered during Diwali sale... arrived 9 days late"*). | Sentence-boundary-preserving chunking with overlapping context window and original `review_id` linkage. |
| **Unverified / Harmful Customer Replies** | AI drafts a reply promising an instant refund or blaming the customer. | Mandatory human-in-the-loop approval gate before any reply can be published. |
| **Tool Variability** | ChatGPT and Gemini may format outputs differently or show different error rates. | Strict input/output contracts per stage and planned side-by-side comparison in later phases. |

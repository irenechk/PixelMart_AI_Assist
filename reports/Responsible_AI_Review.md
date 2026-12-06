# Phase 7 — Responsible AI Review: PixelMart AI Assistant

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Phase:** Phase 7 — Responsible AI Review  
**Audit Date:** 2026-12-06  
**Scope:** Academic evaluation of Bias & Fairness, Privacy & Data Protection, Copyright & IP, Transparency & Disclosure, and Human Oversight based on actual project files and Phase 6 evidence.

---

## 1. Inspected Project Evidence

This review is grounded in direct inspection of:
- **Design & Taxonomy:** [docs/Problem_Canvas.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Problem_Canvas.md), [docs/Complaint_Taxonomy.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Complaint_Taxonomy.md), [docs/Workflow_Design.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Workflow_Design.md), [docs/Design_Decisions.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Design_Decisions.md), and `Ai cs.pdf`.
- **Operational Prompts:** [prompts/01_cleaning.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/01_cleaning.txt), [prompts/02_classification.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/02_classification.txt), [prompts/03_extraction.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/03_extraction.txt), and [prompts/06_reply.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/06_reply.txt).
- **Pipeline & Validation Code:** [src/llm_provider.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/src/llm_provider.py), [src/process_reviews.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/src/process_reviews.py), [src/json_validator.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/src/json_validator.py), and [tests/test_pixelmart_pipeline.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/tests/test_pixelmart_pipeline.py).
- **Outputs & Phase 6 Evidence:** [outputs/cleaned_reviews.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/outputs/cleaned_reviews.csv), [outputs/reply_drafts.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/outputs/reply_drafts.csv), [evidence/validation/hallucination_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/validation/hallucination_log.csv), [reports/Hallucination_Analysis.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Hallucination_Analysis.md), [reports/Tool_Comparison.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Tool_Comparison.md), [reports/Phase_6_Final_Completion_Report.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Phase_6_Final_Completion_Report.md), and [evidence/tool-comparison/official_docs_references.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/tool-comparison/official_docs_references.md).

---

## 2. Five Mandatory Responsible AI Dimensions

### A. Bias and Fairness

1. **Category Consistency & Sentiment Handling:**
   - The 4-category taxonomy ([docs/Complaint_Taxonomy.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Complaint_Taxonomy.md)) and [prompts/02_classification.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/02_classification.txt) separate negative sentiment from actual complaints using `NO_COMPLAINT` (`30/120` synthetic reviews) and `OTHER_OR_UNCLEAR` (`8/120` synthetic reviews). Multi-label classification prevents secondary issues in long reviews from being suppressed.
   - However, **the system cannot be claimed unbiased merely because the data is synthetic**. In fact, [src/generate_reviews.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/src/generate_reviews.py) composes reviews from controlled English templates, which under-represent real-world linguistic diversity.
2. **Sarcasm, Informal Language, Spelling & Regional Expressions:**
   - Real Hyderabad e-commerce reviews frequently include Hinglish/Telugu-English code-mixing, typos, informal abbreviations, and sarcasm (e.g., *"Amazing service, arrived only 10 days late!"*).
   - `MockLLMProvider` relies on exact English regex patterns and would misclassify sarcasm or spelling variants; even live LLMs were only tested on 5 clean synthetic reviews (`Batch 01`), so robustness on regional or noisy text is **unverified**.
3. **Fair Interpretation of Customers & Delivery Partners:**
   - In Phase 6 (`ISS-GEM-001` in [evidence/validation/hallucination_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/validation/hallucination_log.csv)), Google Gemini escalated *"The delivery agent demanded extra cash for carrying the box up to my flat"* (`PM-REV-0002`) into *"Unprofessional extortion of extra charges"*. Using a criminal/legal term (*"extortion"*) goes beyond literal evidence and could unfairly prejudice internal HR/courier disciplinary reviews if left unchecked.
4. **Reply Fairness Safeguards:**
   - [prompts/06_reply.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/06_reply.txt) explicitly prohibits blaming the customer or using insensitive/discriminatory wording, and all `90/90` drafts in `outputs/reply_drafts.csv` maintain a neutral, polite tone.
5. **Mitigations:** Expand future test sets with Hinglish/regional phrasing, typos, and sarcastic reviews; add a prompt constraint forbidding legalistic/inflammatory paraphrases (*"extortion"*, *"fraud"*) unless the customer used those words; and require human QA on Delivery Partner Behaviour escalations.

---

### B. Privacy and Data Protection

1. **Stage 1 Anonymisation & Metadata Preservation:**
   - [prompts/01_cleaning.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/01_cleaning.txt) runs *before* Stage 2 classification/extraction, masking names (`[NAME]`), phone numbers (`[PHONE]`), emails (`[EMAIL]`), and order IDs (`[ORDER_ID]`) while preserving `review_id`, product names, and complaint evidence.
   - Across `120` synthetic reviews in `outputs/cleaned_reviews.csv`, `0` unmasked `PM-ORD-`, `@example.`, or 10-digit phone patterns were detected, and both ChatGPT and Gemini masked `PM-REV-0002` cleanly in Batch 01.
2. **Limitations of Regex-Based Masking:**
   - **Complete anonymisation is NOT guaranteed.** `MockLLMProvider._mock_cleaning()` in [src/llm_provider.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/src/llm_provider.py) uses fixed regexes (e.g., names only after `"My name is "`, `"for ... in "`, `"I am "`, `"Contact "`; 10-digit phones starting with `6–9` without spaces or `+91-`). Real customer reviews with spaced numbers (`98765 43210`), single-word names, nicknames, or street/apartment names can easily slip past regexes.
   - **Indirect Identification:** Even with `[NAME]` masked, combining `review_date` + `product_name` + Hyderabad locality (e.g., `Madhapur`) in `outputs/cleaned_reviews.csv` or `outputs/PixelMart_Analysis.xlsx` can indirectly identify an order if joined with internal order tables.
3. **Storage & External AI Risks:**
   - Raw PII still resides in `data/synthetic_reviews.csv` and the `Raw_Reviews` sheet of `PixelMart_Analysis.xlsx` (acceptable here *only* because all data is fictional/synthetic).
   - Per [official_docs_references.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/tool-comparison/official_docs_references.md): Consumer ChatGPT (*"Improve the model for everyone"* ON by default) and Gemini Free-Tier API / personal Gemini Apps (human review + up to 3-year decoupled retention) can expose submitted text to model training unless opted out or run on paid/enterprise APIs.
   - **Secrets Check:** A scan of `src/*.py` and `.env.example` confirmed **0 hardcoded API keys or secrets**.
4. **Recommendations:** Never upload real customer PII to consumer web tools; enforce data minimisation (do not include `customer_id` or raw `order_id` in LLM prompts); use environment variables (`.env` excluded from Git); and route any uncertain `requires_human_review=True` cleaning cases to `HR1`.

---

### C. Copyright and Intellectual Property

1. **Origin of Project Data & Prompts:**
   - All `120` reviews in `data/synthetic_reviews.csv` were programmatically generated from original fictional templates in [src/generate_reviews.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/src/generate_reviews.py). All six prompts (`prompts/01_cleaning.txt`–`06_reply.txt`) were authored specifically for this case study. **No scraped third-party marketplace reviews** (e.g., Amazon/Flipkart) are used.
2. **External AI & Reply Reproduction Risks:**
   - Submitting third-party copyrighted text to external AI platforms can violate platform Terms of Service (ToS) or data-use rules. In production, PixelMart must ensure its own customer terms permit internal automated review analysis.
   - Generated replies (`prompts/06_reply.txt`) are short, functional support messages grounded in verified complaints, making copyright infringement unlikely, though human reviewers must still check that replies do not copy third-party brand policies or external URLs.
3. **Attribution & Legal Scope:**
   - Official OpenAI and Google Gemini documentation is cited in `evidence/tool-comparison/official_docs_references.md`. This academic review does **not** constitute legal advice or certify formal copyright/ToS compliance for commercial deployment.

---

### D. Transparency and Disclosure

1. **Separation of AI Outputs, Mock Demos, and Verified Results:**
   - `outputs/processing_log.csv` explicitly records `provider=mock` and `execution_mode=mock_demonstration` on every row.
   - `PixelMart_Analysis.xlsx` keeps `AI_Counts` (Prompt 04) strictly separate from formula-driven `Verified_Counts` (`COUNTIFS`).
   - All `Sale_Week_Delivery_Analysis.csv` and `ranked_complaints.csv` rows carry `data_scope = synthetic_dataset_120_reviews` / `synthetic_test_data`, explicitly disclosing that findings are **not** real PixelMart metrics.
2. **Preserved Phase 6 Execution Boundaries (No Fabricated Evidence):**
   - **ChatGPT Batch 01 (`GPT-6`):** `5/5` tested (`PM-REV-0002`, `0003`, `0007`, `0009`, `0010`).
   - **Google Gemini Batch 01 (`Auto` model label):** `5/5` tested on the same 5 reviews.
   - **Remaining 31 Test Reviews:** `NOT_RUN` (`Unverifiable`) for both live tools.
   - **Live 10-Run Reliability:** `NOT_RUN` (20 rows in `reports/Reliability_Test.csv`).
   - **Latency:** `NOT_VERIFIABLE` (not measured during manual chat runs).
   - **Mock Demonstration:** `36/36` accuracy and `10/10` deterministic consistency are reported strictly as `Mock Demonstration`, never as live LLM performance.
3. **Human Reviewer Visibility:**
   - Every row in `outputs/reply_drafts.csv` includes `complaint_addressed`, `suggested_next_step`, `requires_human_approval = True`, and `approval_reason` so the human agent knows *why* the draft was generated and *what* to verify.

---

### E. Human Oversight

1. **Evaluation of the Three Oversight Levels:**
   - **Human-in-the-Loop (HITL):** AI drafts/classifies, and a human **must review and approve** an action before it takes effect. *(Selected for PixelMart)*
   - **Human-on-the-Loop (HOTL):** AI executes actions automatically while a human monitors dashboards and intervenes on exceptions. *(Insufficient for customer-facing replies because a single hallucinated refund promise or rude reply causes immediate financial/reputational harm before intervention.)*
   - **Human-out-of-the-Loop (HOOTL):** AI acts fully autonomously with zero human review. *(Unacceptable for e-commerce support and complaint triage.)*
2. **Justification & Verification of HITL Controls:**
   - **Selected Level: Human-in-the-Loop (HITL).**
   - Verified in [prompts/06_reply.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/06_reply.txt): `requires_human_approval` is schema-enforced to `true` (`src/json_validator.py` rejects `false`).
   - Verified in `outputs/reply_drafts.csv`: `90/90` (`100%`) reply drafts have `requires_human_approval = True`, and the Python pipeline has **no auto-publish or email/API sending code**.
   - Verified in `src/process_reviews.py` & `prompts/02_classification.txt`: `OTHER_OR_UNCLEAR` (`8` reviews) sets `requires_human_review = True`, and Gemini proactively flagged `PM-REV-0010` (`requires_human_review = true`) for human inspection.
   - **Role Responsibilities:**
     - *Support Agents:* Verify internal courier tracking, refund ARN/UPI status, and return eligibility before personalizing and approving any reply; never publish unverified refund/replacement/delivery commitments.
     - *Support Team Leads / QA Reviewers:* Audit `OTHER_OR_UNCLEAR` items, Gate 1 PII flags, Gate 3 count mismatches, and wording escalations (like `ISS-GEM-001`).

---

## 3. Phase 6 Evidence Review: What It Demonstrates vs. Does Not Demonstrate

| Verified Phase 6 Finding | What It Demonstrates | What It Does **NOT** Demonstrate |
| :--- | :--- | :--- |
| `120` synthetic reviews, `0` leaked PII in `cleaned_reviews.csv` | Regex + prompt cleaning works on predictable synthetic PII patterns. | Does **not** prove 100% PII removal on noisy real-world text. |
| `90/90` mock reply drafts require human approval; `0` unsupported promises | Structural HITL enforcement and policy-safe mock templates work. | Does **not** prove live LLMs will never hallucinate promises across 100+ real reviews. |
| `ISS-GEM-001` (*"extortion"* in `PM-REV-0002`) | Even accurate live LLMs can escalate wording beyond literal text. | Does **not** mean Gemini is unusable, but proves human QA is essential. |
| `PM-REV-0010` proactive anomaly flag by Gemini | Live LLMs can catch semantic inconsistencies (duffel bag vs. motor). | Does **not** guarantee all anomalies will be caught consistently. |
| `5/5` Batch 01 match for ChatGPT & Gemini; `31` `NOT_RUN`; live reliability `NOT_RUN` | Initial feasibility of `v1.0` prompts on 5 reviews. | Does **not** prove statistical accuracy, fairness, or multi-run stability. |

---

## 4. Responsible AI Risk Register

| Risk ID | Responsible AI Dimension | Risk Description | Likelihood | Impact | Existing Safeguard | Remaining Gap | Recommended Mitigation | Priority |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :--- | :---: |
| **RAI-01** | Bias & Fairness | Misclassification of sarcasm, typos, or Hinglish/regional expressions. | High | Medium | `OTHER_OR_UNCLEAR` fallback avoids forced tagging. | Synthetic dataset is clean English only. | Add noisy/regional test cases and human QA sampling. | **Medium** |
| **RAI-02** | Bias & Fairness | LLM escalates wording unfairly (e.g., `ISS-GEM-001` *"extortion"*). | Medium | Medium | Taxonomy labels remain neutral; human QA log exists. | Prompts don't explicitly ban legalistic paraphrasing. | Add negative constraint in `03_extraction.txt` against unstated legal terms. | **Low** |
| **RAI-03** | Privacy & Data Protection | Regex misses unusual names, spaced phones, or street addresses in real reviews. | High | High | Stage 1 prompt + `HR1` human review gate. | `MockLLMProvider` uses narrow regexes; no NER model. | Add NER-based PII detection + mandatory human spot-checks before external APIs. | **High** |
| **RAI-04** | Privacy & Data Protection | Consumer ChatGPT / Free-Tier Gemini retains prompts for training. | Medium | High | Synthetic-only data used; API privacy docs reviewed. | Free-tier student testing uses web UIs. | Never submit real customer data to consumer/free-tier tools; use Paid/Enterprise API with opt-out. | **High** |
| **RAI-05** | Privacy & Data Protection | Indirect re-identification via `review_date` + `product_name` + locality. | Medium | Medium | `customer_id` and `order_id` excluded from prompts. | Workbook `Raw_Reviews` stores all columns together. | Restrict access to `Raw_Reviews` and drop `customer_id` in shared analytics. | **Medium** |
| **RAI-06** | Copyright & IP | Accidental use of scraped third-party reviews or ToS violation. | Low | Medium | 100% original synthetic dataset (`generate_reviews.py`). | Production data rights require legal/ToS review. | Confirm PixelMart customer ToS covers AI processing before live use. | **Low** |
| **RAI-07** | Transparency & Disclosure | Mock or synthetic results mistaken for live LLM or real PixelMart metrics. | Medium | High | Explicit `mock_demonstration` and `synthetic_test_data` labels. | Readers might skim summary tables without caveats. | Keep prominent disclaimers in all reports and presentations. | **Medium** |
| **RAI-08** | Human Oversight | Support agent rubber-stamps AI reply drafts without verifying order/refund status. | Medium | High | `requires_human_approval=True` + `approval_reason` field. | No UI-level checklist forcing agent verification yet. | Require agent sign-off checklist (tracking/ARN check) in ticketing UI before send. | **High** |

---

## 5. Go / No-Go Recommendation

| Deployment Context | Decision | Justification |
| :--- | :---: | :--- |
| **1. Academic Project with Synthetic Data** | **Conditional GO** | Safe to demonstrate and submit provided all synthetic/mock labels remain intact, `31` `NOT_RUN` live tests are disclosed honestly, and `requires_human_approval=True` is preserved. |
| **2. Production Use with Real Customer Data** | **NO-GO** | Regex-only PII masking is insufficient for real customer text, `31/36` live comparison cases and `10`-run reliability remain `NOT_RUN`, and paid/enterprise zero-training API contracts + access controls are not yet in place. |
| **3. Automatic Publication of AI-Generated Replies** | **NO-GO** | Unacceptable risk of hallucinated refund/delivery promises or tone errors (as illustrated by `ISS-GEM-001`). **Human-in-the-Loop** approval must remain mandatory. |

---

## 6. Recommended Safeguards Lifecycle

| Lifecycle Stage | Existing Controls | Proposed Improvements |
| :--- | :--- | :--- |
| **Before Processing a Review** | Stage 1 PII masking (`01_cleaning.txt`), `review_id` preservation, synthetic-only rule. | Add NER-based PII scrubbing and block raw `customer_id`/`order_id` from entering LLM context. |
| **During AI Processing** | Modular 6-prompt chain, sentence-safe chunking, `MockLLMProvider` isolation, env-var API keys. | Enforce Paid/Enterprise API tiers (no training on data) and log API latency/errors automatically. |
| **Before Accepting a Classification** | `json_validator.py` schema checks, `OTHER_OR_UNCLEAR` flag, Stage 3 `COUNTIFS` recount. | Add negative constraint against legalistic wording escalation (`ISS-GEM-001`) and test on noisy/regional text. |
| **Before Sending a Customer Reply** | `requires_human_approval = True` on 100% of drafts; no auto-send mechanism. | Require support agents to verify live tracking/refund ARN in internal systems before clicking Send. |
| **During Storage & Retention** | `.env.example` without secrets; `0` hardcoded keys; separate `AI_Counts` vs. `Verified_Counts`. | Encrypt raw review exports, set retention limits (e.g., 30–90 days), and restrict `Raw_Reviews` access. |
| **Before Production Deployment** | Unit tests (`11/11`) and output validation (`6/6`). | Complete full 36-review + 10-run live LLM benchmarks, security audit, and legal/ToS sign-off. |

---

## 7. Editable Academic AI-Use Disclosure Statement

> **AI-Use Disclosure (For Final College Report — Student to Confirm Details):**  
> *"In this project (PixelMart — Case Study No. 64, Variant D), AI coding and language assistants were used to help design the Phase 1 workflow architecture, draft the Phase 3 prompt library (`v1.0`), implement and test the Python processing pipeline and Excel workbook (`MockLLMProvider` local demonstration), and structure the Responsible AI review. All synthetic customer reviews (`120` records) were generated programmatically using `src/generate_reviews.py` with no real customer data. Manual comparison runs were performed on Batch 01 (`5` reviews) using ChatGPT (`GPT-6`) and Google Gemini (`Auto`), while the remaining `31` comparison reviews and `10`-run live reliability tests remain `NOT_RUN` and are disclosed as pending. [Student to confirm: exact ChatGPT/Gemini account tiers used during Batch 01 and any manual edits made to the final report.]"*

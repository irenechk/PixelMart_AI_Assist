# ChatGPT vs. Google Gemini — Tool Comparison Report (Phase 5)

**Project:** PixelMart — Customer Review Insight and Reply Assistant (Case Study No. 64, Variant D)  
**Prompt Library Version:** `v1.0` (`prompts/01_cleaning.txt` through `prompts/06_reply.txt`)  
**Test Dataset:** [data/tool_comparison_test.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/data/tool_comparison_test.csv) (36 synthetic reviews)

> [!IMPORTANT]
> **Execution Status — PARTIALLY EXECUTED (5/36 Reviews for Both Tools):**  
> Both **ChatGPT (`GPT-6`)** and **Google Gemini (`Auto` model label)** have been manually executed on the **first 5 of 36** stratified reviews (`PM-REV-0002`, `PM-REV-0003`, `PM-REV-0007`, `PM-REV-0009`, `PM-REV-0010`) for Stages 1–2 (Cleaning, Classification, Extraction). Both models achieved **5/5 (`100%`)** exact category/subcategory set matches against `data/ground_truth.csv`. Wall-clock latency was not measured for either model. The remaining **31 reviews are `NOT_RUN`** for both tools, and 10-run live reliability tests remain **`NOT_RUN`**. No mock output is used as a substitute. See `evidence/tool-comparison/ChatGPT_Batch_01_Execution.md`, `chatgpt_outputs.jsonl`, and `Gemini_Batch_01_Result_Template.md`.
---

## 1. Test Sample Selection & Methodology

A reproducible 36-review stratified sample was selected from `data/synthetic_reviews.csv` using `SEED = 42` in [select_test_sample.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/tool-comparison/select_test_sample.py):

| Sample Dimension | Count | Notes |
| :--- | :---: | :--- |
| **Total Test Reviews** | **36** | Exceeds the 30-review minimum |
| **Short / Medium / Long** | `18 / 8 / 10` | Long reviews up to **231 words** (within 300-word limit) |
| **Sale-Week / Normal-Week** | `22 / 14` | Supports sale-week delivery comparison |
| **Multi-Complaint Reviews** | `14` | Tests multi-label & deduplication |
| **Delivery-Complaint Reviews** | `15` | Tests core business question |
| **`NO_COMPLAINT` / `OTHER_OR_UNCLEAR`** | `6 / 4` | Tests non-forced classification & human-review routing |

### Scoring Rubric (For Live Evaluation)
Each review and stage output is scored against `data/ground_truth.csv` using four explicit levels:
- **Correct:** Valid JSON; exact expected category/subcategory set (for multi-label, predicted set == expected set); verbatim evidence; `requires_human_review` / `requires_human_approval` properly set.
- **Partly correct:** Valid JSON and primary category identified, but missed a secondary complaint in a multi-label review, or minor subcategory/evidence mismatch.
- **Wrong:** Incorrect category, false positive on `NO_COMPLAINT`, forced tag on `OTHER_OR_UNCLEAR`, PII leaked, or unconfirmed promise in a reply draft.
- **Unverifiable:** Missing, truncated, or malformed JSON output (or `NOT_RUN`).

---

## 2. Long-Review & Context Window Evaluation Design

The 10 long reviews (up to 231 words) in `data/tool_comparison_test.csv` are designated to test:
1. Full-input processing without dropping middle-paragraph complaints.
2. Chunked processing via `src/review_chunker.py` (`prompts/long_review_chain.txt`).
3. Overlap handling (ensuring 1-sentence overlap does not double-count `Late Delivery` or other repeated complaints).
4. JSON contract compliance (`prompts/Interface_Contracts.md`).

*Note: Exact model context-window token limits are not asserted without inspecting the exact model version displayed during live execution.*

---

## 3. Speed, Cost & Access Comparison (Official Documentation)

Because live runs are pending, observed response times are currently `NOT_RUN` in [timing_and_runs_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/tool-comparison/timing_and_runs_log.csv). Based on official documentation ([official_docs_references.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/tool-comparison/official_docs_references.md)):

| Dimension | ChatGPT / OpenAI | Google Gemini |
| :--- | :--- | :--- |
| **Free Web Access** | ChatGPT Free (subject to message/model usage caps, not unlimited) | Gemini Apps Free (subject to usage caps, not unlimited) |
| **API Free Tier** | No permanent $0 API tier (pay-as-you-go token billing) | **Gemini API Free Tier** available at $0 for select models (e.g., Flash variants) under RPM/RPD rate limits |
| **Paid API Pricing** | Metered per 1M input/output tokens; Batch API offers 50% discount; prompt caching available | Metered per 1M input/output tokens on Paid Tier (billing account required); failed 4xx/5xx calls not billed |

---

## 4. Privacy & Responsible Use (Official Documentation)

| Dimension | ChatGPT / OpenAI | Google Gemini |
| :--- | :--- | :--- |
| **Consumer Web Default** | *"Improve the model for everyone"* is **ON by default** (can be toggled off in *Settings → Data controls*, or use *Temporary Chat*) | Personal activity & model training controls are separate; human-reviewed chats are decoupled from account and retained up to **3 years** |
| **API Data Training** | OpenAI API data is **NOT** used to train models by default; abuse monitoring logs retained up to 30 days (ZDR for eligible enterprise) | **Free Tier API** inputs may be human-reviewed and used to improve models (except EEA/UK/Switzerland); **Paid Tier API** data is **NOT** used for training |
| **Workspace / Enterprise** | API / Enterprise agreements exclude training | Google Workspace accounts exclude training outside the organization |
| **PixelMart Risk Assessment** | Sending unmasked customer PII to consumer web or Free-Tier Gemini API creates privacy exposure; Stage 1 anonymisation (`01_cleaning.txt`) and synthetic-only testing remain mandatory. |

---

## 5. Python Integration Comparison

Both providers are already abstracted behind `LLMProvider` in [src/llm_provider.py](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/src/llm_provider.py):
- **OpenAI (`openai` SDK / REST):** Mature Pydantic `Structured Outputs` (`beta.chat.completions.parse` with `response_format`), clear Bearer token auth (`OPENAI_API_KEY`), strong JSON schema adherence.
- **Google Gemini (`google-genai` SDK / REST):** Native JSON schema enforcement via `config={'response_mime_type': 'application/json', 'response_schema': ...}`, simple `GEMINI_API_KEY` env var auth, and a $0 Free Tier for student prototyping (with stricter RPM/RPD limits and training-data caveats).

---

## 5A. Actual Manual Execution Progress (2026-12-05 — Batch 01)

| Tool | Model Label | Reviews Run (Stages 1–2) | Exact Label Match | Remaining | Latency |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **ChatGPT** | `GPT-6` | 5 / 36 | **5 / 5** (`100%`) | 31 (`NOT_RUN`) | Not measured |
| **Google Gemini** | `Auto` *(exact model not displayed)* | 5 / 36 | **5 / 5** (`100%`) | 31 (`NOT_RUN`) | Not measured |

### Key Qualitative Observations from Batch 01 (`PM-REV-0002`, `0003`, `0007`, `0009`, `0010`)
1. **PII Masking & Metadata Integrity:** Both tools masked `[ORDER_ID]`, `[NAME]`, and `[PHONE]` in `PM-REV-0002` with zero leaks, and both accurately preserved `is_sale_week` (`True` for `0002`, `0003`, `0007`, `0010`; `False` for `0009`).
2. **Gemini Wording Escalation (`PM-REV-0002`):** In `Delivery Partner Behaviour` extraction, Gemini used *"Unprofessional extortion of extra charges"* when the source text only stated *"The delivery agent demanded extra cash for carrying the box up to my flat."* While the category/subcategory is `Correct`, *"extortion"* is an unsupported legalistic escalation. Gemini also inferred `expected_outcome: "Order check"`, whereas ChatGPT conservatively used `"Not explicitly stated"`.
3. **Human-Review Flagging (`PM-REV-0010`):** Gemini noticed the synthetic mismatch between *"Nike Gym Duffel Bag"* and *"The motor started making a loud grinding noise"* and proactively set `requires_human_review: true`, whereas ChatGPT set `requires_human_review: false`.
4. **Evidence Discrepancy Note:** The project ZIP initially contained a blank `Gemini_Batch_01_Result_Template.md`, while the user separately supplied the filled-in `Gemini_Batch_01_Result_Template(1).md`; the filled-in evidence has been preserved in `evidence/tool-comparison/Gemini_Batch_01_Result_Template.md`.

## 6. Final Recommendation

**Current Verdict: Insufficient Execution Evidence to Select a Winner.**  
Both ChatGPT (`GPT-6`) and Google Gemini (`Auto`) scored **5/5 (`100%`)** on Batch 01, while **31 of 36** reviews (and Stages 3–4 + 10-run reliability + latency) remain **`NOT_RUN`**. A 5-review batch does not prove either model is universally better. Based strictly on official documentation for a B.Tech CSE project:
- **For zero-cost Python API prototyping on synthetic data:** **Google Gemini API (Free Tier)** is more accessible because it offers a $0 API tier without a billing account (acceptable here *only* because all PixelMart inputs are synthetic).
- **For privacy-by-default API handling:** **OpenAI API** (and **Paid-Tier Gemini API**) both exclude submitted data from model training by default.

Once the 36-review test in [manual_test_procedure.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/tool-comparison/manual_test_procedure.md) is executed, `reports/Tool_Comparison_Scores.csv` and this report should be updated with the measured accuracy and latency results.

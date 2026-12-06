# Validation D — Hallucination and Error Analysis

**Audit Log:** [evidence/validation/hallucination_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/validation/hallucination_log.csv)

---

## 1. Observed Results

1. **Google Gemini Batch 01 (`5` reviews: `PM-REV-0002`, `0003`, `0007`, `0009`, `0010`):**
   - **`ISS-GEM-001` (`PM-REV-0002`, Extraction, Low Severity):** Gemini described the delivery partner complaint as *"Unprofessional extortion of extra charges by the delivery executive for doorstep delivery,"* whereas the source text only says *"The delivery agent demanded extra cash for carrying the box up to my flat."* Category/subcategory (`Delivery & Logistics — Delivery Partner Behaviour`) remained correct, but *"extortion"* is an unsupported legalistic escalation of the customer's wording.
   - **Extraction Nuance (`PM-REV-0002`):** Gemini set `expected_outcome` to `"Order check"` (referring to *"Please check order [ORDER_ID]"*), whereas ChatGPT conservatively used `"Not explicitly stated"`.
   - **Proactive Anomaly Flag (`PM-REV-0010`):** Gemini proactively flagged `requires_human_review: true` because the synthetic review pairs *"Nike Gym Duffel Bag"* with *"The motor started making a loud grinding noise"*.
   - **PII & JSON:** `0` PII leaks and `0` malformed JSON blocks across all 15 Gemini outputs.
2. **ChatGPT Batch 01 (`GPT-6`, `5` reviews):**
   - `0` PII leaks, `0` malformed JSON blocks, `0` unsupported wording escalations (`expected_outcome: "Not explicitly stated"` across all extracted complaints).
3. **Local Mock Pipeline (`Mock Demonstration`, `120` reviews / `90` reply drafts):**
   - `0` PII leaks in `cleaned_reviews.csv`; `0` unsupported promises or PII in `reply_drafts.csv`; `100%` (`90/90`) carry `requires_human_approval = True`.
4. **Remaining 31 Test Reviews (`ChatGPT` & `Gemini`):**
   - Logged as `ISS-LIVE-PENDING` with `Execution status = Not Run`. No fictional hallucinations were invented.

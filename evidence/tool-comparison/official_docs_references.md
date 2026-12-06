# Official Documentation References — ChatGPT (OpenAI) vs. Google Gemini

Collected for Phase 5 evaluation of **PixelMart — Customer Review Insight and Reply Assistant**.

## 1. OpenAI (ChatGPT & OpenAI API)
- **API Pricing & Batch API:** https://openai.com/api/pricing/
  - Metered per 1M input/output tokens; Batch API offers a 50% discount for asynchronous jobs; prompt caching reduces repeated input token costs.
- **Data Controls & Privacy (Consumer vs. API):**
  - Consumer ChatGPT (Free/Plus/Pro): *"Improve the model for everyone"* is enabled by default unless toggled off under **Settings → Data controls**, or **Temporary Chat** is used.
  - OpenAI API: Prompts and completions are **not** used to train models by default; abuse monitoring logs are retained for up to 30 days (Zero Data Retention available for eligible enterprise accounts).
- **Structured Outputs & Python SDK:** `openai` Python SDK (`client.beta.chat.completions.parse` / `response_format` with Pydantic JSON Schema enforcement).

## 2. Google Gemini (Gemini Apps & Gemini API)
- **Gemini API Pricing & Free Tier:** https://ai.google.dev/pricing
  - **Free Tier:** Available for select models (e.g., Gemini Flash variants) at $0 token cost without a billing account, subject to project-based RPM/RPD rate limits. **Important privacy distinction:** Free-tier API inputs/outputs may be reviewed by human annotators and used by Google to improve products and ML models (except in EEA/UK/Switzerland where paid-tier privacy rules apply).
  - **Paid Tier:** Requires a linked Google Cloud billing account; metered per 1M tokens; data is **not** used to train or improve Google's models.
- **Gemini Apps Privacy Hub (Consumer Web/App vs. Workspace):**
  - Personal accounts: Activity history (default 18-month auto-delete, configurable 3/36 months) and model training controls are separate. Data selected for human review is decoupled from the Google Account and retained up to 3 years.
  - Google Workspace (work/school) accounts: Prompts and data are not used to train generalized generative AI models outside the organization.
- **Structured Outputs & Python SDK:** `google-genai` Python SDK (`client.models.generate_content` with `config={'response_mime_type': 'application/json', 'response_schema': ...}`).

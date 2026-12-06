# Live Demo & Viva Preparation Guide — PixelMart AI Assistant

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)

---

## 1. Reproducible 5–7 Minute Live Demonstration

### Step 1 (1 min) — Show Architecture & Taxonomy
- Open [diagrams/PixelMart_Workflow.mmd](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/diagrams/PixelMart_Workflow.mmd) and [docs/Complaint_Taxonomy.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Complaint_Taxonomy.md).
- Point out the **4 stages**, **4 validation gates**, **human-review loops**, and **4 main categories + 21 subcategories** (with `NO_COMPLAINT` and `OTHER_OR_UNCLEAR` kept separate).

### Step 2 (2 min) — Run Fallback Local Mock Pipeline & Tests
Run these exact commands in the project root (no API key required; clearly explain this is `MockLLMProvider` local demonstration mode):

```bash
python3 src/process_reviews.py --batch-size 25 --provider mock
python3 src/validate_results.py
python3 -m unittest discover -s tests -v
```

**Expected Observed Outputs:**
- `process_reviews.py`: `total_reviews: 120`, `cleaned: 120`, `chunks: 169`, `extracted_complaints: 167`, `reply_drafts: 90`, `failed_reviews: 0`.
- `validate_results.py`: **6/6 PASS** (`0` leaked PII, `169` chunks reconstructed, `197` classified rows, `21` verified subcategories, `90` reply drafts with `requires_human_approval=True`, `159/159` exact-match TP in mock mode).
- `unittest`: **25/25 tests PASSED** (`OK`).

### Step 3 (2 min) — Show Recalculated Excel Workbook & Sale-Week Insight
- Open [outputs/PixelMart_Analysis.xlsx](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/outputs/PixelMart_Analysis.xlsx) (`16` sheets, `192/192` cached formula values):
  - `AI_Counts` vs. `Verified_Counts` (`COUNTIFS` formulas, `ai_vs_formula_diff = 0`).
  - `Sale_Week_Analysis`: Show `Damaged Delivery` (**+12.03 pp**) and `Tracking Not Updated` (**+11.97 pp**) on the synthetic 120-review dataset (`59` sale / `61` normal).
  - `Reply_Drafts`: Show `requires_human_approval = True` on all `90` rows.

### Step 4 (1–2 min) — Show Prompt Evolution (`v1.0` → `v1.1` → `v1.2`)
- Compare [prompts/01_cleaning.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/01_cleaning.txt) (`v1.0`) with [07_single_request_chain_v1.1.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/versions/07_single_request_chain_v1.1.txt) (`v1.1`) and [08_multi_review_batch_v1.2.txt](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/prompts/versions/08_multi_review_batch_v1.2.txt) (`v1.2`), citing the measured live Gemini reduction: `1,200s → 480s → 240s`.

---

## 2. How Core Components Work (For Viva Explanation)
- **Prompt Chain:** Stage 1 masks PII (`[NAME]`, `[PHONE]`, `[EMAIL]`, `[ORDER_ID]`) *before* Stage 2 classification/extraction; Stage 3 recounts with spreadsheet `COUNTIFS`; Stage 4 ranks and drafts replies with mandatory human approval.
- **Long-Review Chunking (`src/review_chunker.py`):** Reviews `> 120` words (up to `231` words in our dataset) split at sentence boundaries with 1-sentence overlap, keeping `review_id` + `chunk_id` (`-C1`, `-C2`). `merge_chunk_extractions()` deduplicates by `(review_id, category, subcategory)` so repeated complaints never double-count.
- **JSON Validation (`src/json_validator.py`):** Checks required keys, types, exact taxonomy names, `requires_human_approval=True`, and rejects unconfirmed refund/voucher promises or PII in reply drafts.

---

## 3. How to Modify a Prompt Without Breaking Its JSON Contract
If an examiner asks you to modify a prompt live during the viva (e.g., *"Add a rule banning legalistic words like 'extortion' in extraction"*):
1. Edit **only** `## TASK` or `## CONSTRAINTS` (e.g., add `- NEGATIVE CONSTRAINT: Do NOT use legalistic labels such as 'extortion' unless the customer wrote them.`).
2. **Never** rename or remove keys inside `## OUTPUT FORMAT` or change category/subcategory spellings, because `src/json_validator.py` validates exact key names and exact Phase 1 taxonomy strings.
3. Re-run `python3 -m unittest discover -s tests -v` to confirm all 25 tests still pass.

---

## 4. Likely Viva Questions & Evidence-Backed Answers
1. **Why did `v1.0` take 240s/review while manual reading took 43s/review?**  
   *Answer:* Manual copy-pasting of 3 separate prompts per review in a web UI added huge submission overhead (`15` submissions for `5` reviews). Consolidating into `v1.1` (`5` submissions, `480`s) and `v1.2` (`1` submission, `240`s) cut AI processing time by `80%`, though human verification time was not measured.
2. **Why not make `OTHER_OR_UNCLEAR` a 5th main category?**  
   *Answer:* The case study fixes the taxonomy at **4 categories**. `OTHER_OR_UNCLEAR` is a triage flag for insufficient evidence so vague reviews (like `PM-REV-0021`) route to human review without distorting the 4-category ranking.
3. **Why choose Human-in-the-Loop instead of Human-on-the-Loop?**  
   *Answer:* A single hallucinated refund promise or wording escalation (`ISS-GEM-001`) causes immediate financial or brand harm if sent automatically. HITL enforces `requires_human_approval=True` on 100% (`90/90`) of drafts before publication.
4. **Can you deploy this to PixelMart's 10,000 real monthly reviews tomorrow?**  
   *Answer:* **NO-GO.** Real customer deployment is blocked until NER-based PII masking (beyond regexes), paid/enterprise zero-training APIs, and full 36-review + 10-run live benchmarks are completed.

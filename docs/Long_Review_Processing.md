# Long-Review Processing Architecture — PixelMart

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Phase:** Phase 1 — Project Design and Workflow Architecture  
**Special Requirement:** Split long reviews (up to 300 words) across a prompt chain without losing their overall meaning.

---

## 1. Ten-Point Architectural Design

### 1. Why Long Reviews May Need to Be Split
Reviews up to 300 words often weave together multiple distinct issues—for example, a sale-week shipping delay, a damaged box, a wrong item inside, and a frustrating support chat. When a general-purpose AI chat tool processes many long multi-issue reviews in a single large prompt, attention drops in the middle of the text ("lost-in-the-middle" effect), secondary complaints are skipped, and evidence quotes become vague or inaccurate. Splitting long reviews into focused chunks ensures every sentence receives full analytical attention.

### 2. How Reviews Will Be Divided into Smaller, Meaningful Chunks
- **Routing Threshold:** Reviews with `word_count <= 120` words are processed directly. Reviews with `word_count > 120` words (up to 300 words) enter the long-review prompt chain.
- **Target Chunk Size:** Each chunk targets **50–110 words** (typically 2 to 4 sentences), which is small enough for high-accuracy extraction in ChatGPT or Gemini while keeping local narrative context intact.
- A 300-word review will therefore typically produce **3 to 4 chunks**.

### 3. How Sentence Boundaries Will Be Preserved
- Text is **never** split by raw character count or fixed word count mid-sentence.
- Splitting occurs strictly at sentence-ending punctuation (`.`, `!`, `?`) or paragraph breaks.
- If adding the next full sentence would push a chunk slightly past 110 words (e.g., to 125 words), the boundary is placed cleanly after that sentence completes rather than cutting a clause in half.

### 4. How Overlap or Shared Context Prevents Information Loss
- **1-Sentence Trailing Overlap:** The final sentence of Chunk `k` is repeated as the leading context sentence of Chunk `k+1` (marked as `[CONTEXT_OVERLAP]` so the prompt knows it is shared context).
- **Global Review Header:** Every chunk also receives a lightweight 1-line header carrying `review_id`, `week_type` (e.g., `sale_week`), and `total_chunks`. This ensures that if the customer mentioned *"I ordered during the Diwali Mega Sale"* in Chunk 1, Chunk 3 still knows the review belongs to a sale week.

### 5. How Every Chunk Retains the Original Review ID and Chunk ID
Every chunk is assigned a composite identifier:
- `review_id`: Preserved unchanged from Stage 1 (e.g., `PM-REV-0042`).
- `chunk_id`: Sequential identifier in the format `PM-REV-0042-C1`, `PM-REV-0042-C2`, `PM-REV-0042-C3`.
This guarantees full traceability back to the original review and prevents cross-review mix-ups.

### 6. How Each Chunk Will Be Classified and Analysed
Each chunk is passed through the **Chunk Extraction Prompt** (Step 2B), which outputs:
- `review_id` and `chunk_id`
- Detected `main_category` (from the 4 approved categories) and `subcategory`
- `evidence_quote` (exact sentence/phrase from that chunk)
- `chunk_summary` (1-sentence summary of what happened in that chunk)
- `other_unclear_flag` if no clear complaint is present in that chunk (e.g., a purely introductory or closing paragraph).

### 7. How Extracted Complaints from Different Chunks Will Be Combined
All chunk outputs sharing the same `review_id` are passed into the **Merge & Synthesize Prompt** (Step 2C), which:
1. Groups all chunk extractions under the single `review_id`.
2. Aggregates all distinct categories, subcategories, and evidence quotes.
3. Combines the `chunk_summary` values into a unified `overall_review_summary` (2–3 sentences).

### 8. How Duplicate Complaints Will Be Identified and Removed
Because of the 1-sentence overlap—and because customers often repeat their main frustration at the end of a long review—the same complaint may appear in multiple chunks. Duplicates are removed using a **two-level deduplication rule**:
1. **Exact Key Deduplication:** Group by `(review_id, main_category, subcategory)`. If Chunk 1 and Chunk 2 both extract `Delivery & Logistics -> Late Delivery` for the same order event, merge them into **one** record and keep the stronger/combined `evidence_quote`.
2. **Semantic Deduplication in Merge Prompt:** The Merge prompt explicitly checks whether two chunk extractions refer to the *same underlying incident* (e.g., *"arrived 6 days late"* in Chunk 1 and *"still waiting 6 days past the promised date"* in Chunk 3) vs. *two distinct issues* (e.g., *Late Delivery* in Chunk 1 and *Damaged Delivery* in Chunk 2).

### 9. How the System Preserves the Original Review's Overall Meaning
- The **Global Review Header** (`week_type`, `review_id`) keeps temporal/sale-week context alive across all chunks.
- The **1-Sentence Overlap** preserves cause-and-effect transitions between adjacent paragraphs.
- The **Merge & Synthesize Prompt** reconstructs a holistic `overall_review_summary` from all chunks and checks for contradictions (e.g., if Chunk 1 says *"item arrived late"* and Chunk 3 says *"return pickup was also missed"*, both are preserved in the unified narrative for Stage 4 reply drafting).

### 10. How the Final Merged Output Will Be Validated
Before leaving Stage 2, the merged record must pass **Gate 2 (Long-Review Merge Validation)**:
- **Chunk Completeness:** All `chunk_id`s from `C1` to `Cn` are accounted for.
- **No Duplicate Keys:** No repeated `(review_id, main_category, subcategory)` pairs remain.
- **Evidence Grounding:** Every retained category has an `evidence_quote` verified to exist in the Stage 1 `anonymised_text`.
- **Fallback Routing:** If chunks contradict each other or produce `OTHER_OR_UNCLEAR` across all chunks despite negative sentiment, the review is routed to human QA review.

---

## 2. Step-by-Step Input / Output Contracts

| Chain Step | Input Contract | Output Contract |
| :--- | :--- | :--- |
| **Step 2A: Sentence-Safe Chunker** | `review_id`, `week_type`, `word_count`, `anonymised_text` | List of chunks: `{review_id, chunk_id, total_chunks, week_type, overlap_context, chunk_text}` |
| **Step 2B: Chunk Classifier & Extractor** | Single chunk object from Step 2A + 4-category taxonomy rules | `{review_id, chunk_id, extracted_complaints: [{main_category, subcategory, evidence_quote}], chunk_summary, other_unclear_flag}` |
| **Step 2C: Merge & Deduplicate** | All Step 2B JSON/table outputs sharing the same `review_id` | `{review_id, week_type, final_categories[], final_subcategories[], merged_evidence[], overall_review_summary, deduplicated_count}` |
| **Gate 2: Merge Validator** | Step 2C merged output + Stage 1 `anonymised_text` | `PASS` (proceed to Stage 3) or `FAIL -> HUMAN_REVIEW` (with reason code) |

---

## 3. Illustrative Example (Fictional Synthetic Review)

> [!NOTE]
> **Illustrative Example Only:** The review below is a fictional synthetic example created to demonstrate the chunking, deduplication, and merging logic. It does not represent real PixelMart data or an executed test run.

### 3.1 Original Review (Stage 1 Anonymised Output)
- **`review_id`:** `PM-REV-SYNTH-019`
- **`week_type`:** `sale_week`
- **`word_count`:** 186 words

> "I ordered a Bluetooth soundbar from PixelMart during the Mega Diwali Sale week under order [ORDER_ID] because the promised delivery date was within two days. Unfortunately, the order was not even dispatched from the warehouse for four days, and the tracking page stayed stuck at 'Label Created' with zero updates. When the package finally reached Hyderabad on the seventh day, the delivery partner called me, spoke very rudely, and refused to bring the box to my apartment gate, leaving it with the security guard without asking me. To make matters worse, when I opened the outer carton, the cardboard corner was completely crushed and wet, and the soundbar had a visible dent on the side grill. I immediately raised a return request on the PixelMart app. That was five days ago, and no pickup agent has arrived yet. I tried chatting with customer support twice, and both times the agent pasted a generic script and closed my ticket without giving a pickup date. I paid via UPI, and I am worried my money is stuck. Please fix your sale-week delivery delays and train your support team."

### 3.2 Example Chunk Division (Step 2A Output)

| `chunk_id` | Overlap Context | Chunk Text |
| :--- | :--- | :--- |
| `PM-REV-SYNTH-019-C1` | *(None — first chunk)* | *"I ordered a Bluetooth soundbar from PixelMart during the Mega Diwali Sale week under order [ORDER_ID] because the promised delivery date was within two days. Unfortunately, the order was not even dispatched from the warehouse for four days, and the tracking page stayed stuck at 'Label Created' with zero updates."* (50 words) |
| `PM-REV-SYNTH-019-C2` | *"Unfortunately, the order was not even dispatched... with zero updates."* | *"When the package finally reached Hyderabad on the seventh day, the delivery partner called me, spoke very rudely, and refused to bring the box to my apartment gate, leaving it with the security guard without asking me. To make matters worse, when I opened the outer carton, the cardboard corner was completely crushed and wet, and the soundbar had a visible dent on the side grill."* (66 words) |
| `PM-REV-SYNTH-019-C3` | *"To make matters worse, when I opened the outer carton... dent on the side grill."* | *"I immediately raised a return request on the PixelMart app. That was five days ago, and no pickup agent has arrived yet. I tried chatting with customer support twice, and both times the agent pasted a generic script and closed my ticket without giving a pickup date. I paid via UPI, and I am worried my money is stuck. Please fix your sale-week delivery delays and train your support team."* (70 words) |

### 3.3 Chunk-Level Results (Step 2B Output)

| `chunk_id` | Extracted Categories & Subcategories | Evidence Quote |
| :--- | :--- | :--- |
| `C1` | 1. `Delivery & Logistics` — `Delayed Dispatch`<br>2. `Delivery & Logistics` — `Tracking Not Updated` | *"not even dispatched from the warehouse for four days"* / *"tracking page stayed stuck at 'Label Created'"* |
| `C2` | 1. `Delivery & Logistics` — `Late Delivery`<br>2. `Delivery & Logistics` — `Delivery Partner Behaviour`<br>3. `Delivery & Logistics` — `Damaged Delivery` | *"reached Hyderabad on the seventh day"* / *"spoke very rudely, and refused to bring the box"* / *"cardboard corner was completely crushed and wet"* |
| `C3` | 1. `Customer Support & Return Experience` — `Return / Exchange Pickup Delay`<br>2. `Customer Support & Return Experience` — `Unresponsive / Unhelpful Support`<br>3. `Delivery & Logistics` — `Late Delivery` *(repeated mention in closing sentence)* | *"five days ago, and no pickup agent has arrived yet"* / *"pasted a generic script and closed my ticket"* / *"fix your sale-week delivery delays"* |

### 3.4 Merged Result (Step 2C Output)

- **`review_id`:** `PM-REV-SYNTH-019` (`sale_week`)
- **Main Categories (2 distinct):**
  1. `Delivery & Logistics` *(counted **once** at the main-category level)*
  2. `Customer Support & Return Experience` *(counted **once** at the main-category level)*
- **Distinct Subcategories (7 total, deduplicated):**
  - `Delivery & Logistics`: `Delayed Dispatch`, `Tracking Not Updated`, `Late Delivery` *(deduplicated across C2 and C3)*, `Delivery Partner Behaviour`, `Damaged Delivery`
  - `Customer Support & Return Experience`: `Return / Exchange Pickup Delay`, `Unresponsive / Unhelpful Support`
- **Note on UPI Mention:** *"I paid via UPI, and I am worried my money is stuck"* is **not** tagged as `Payment, Pricing & Refunds` because no payment failure, double charge, or overdue refund after pickup has occurred yet—respecting the evidence-based rule.
- **Overall Review Summary:** *"During the Mega Diwali Sale, the customer experienced a 4-day dispatch delay, stale tracking, a 7-day late delivery, rude delivery partner behaviour, and transit damage to a soundbar. Subsequent return pickup has been delayed for 5 days, and support closed two chat tickets without resolution."*

### 3.5 How Duplicate Counting Is Prevented
Notice that `Late Delivery` appeared in `C2` (*"reached Hyderabad on the seventh day"*) and again in `C3`'s closing sentence (*"fix your sale-week delivery delays"*). Because Step 2C deduplicates by `(review_id, main_category, subcategory)`, `Late Delivery` is counted **only once** for `PM-REV-SYNTH-019`, and `Delivery & Logistics` is counted **only once** at the main-category level.

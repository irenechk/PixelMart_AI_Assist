# Prompt Library Illustrative Test Examples

> [!NOTE]
> **Illustrative Expected Outputs Only:** The examples below demonstrate how each of the six prompts is intended to be called and what valid JSON outputs look like. They are **not** actual LLM execution logs or experimental results.

---

## Prompt 1 (`01_cleaning.txt`) — Cleaning and Anonymisation
- **Input:** `review_id="PM-REV-EX-01"`, `review_date="2026-10-20"`, `review_text="Please check order PM-ORD-50210 for Priya Reddy in Gachibowli; my number is 9000023456. The parcel arrived 5 days late."`
- **Expected Output:**
```json
{
  "review_id": "PM-REV-EX-01",
  "cleaned_text": "Please check order [ORDER_ID] for [NAME] in Gachibowli; my number is [PHONE]. The parcel arrived 5 days late.",
  "detected_sensitive_information": [
    {"type": "ORDER_ID", "original_span_masked": true},
    {"type": "NAME", "original_span_masked": true},
    {"type": "PHONE", "original_span_masked": true}
  ],
  "anonymisation_actions": [
    "Masked order ID with [ORDER_ID]",
    "Masked customer name with [NAME]",
    "Masked phone number with [PHONE]"
  ],
  "information_preserved": "Locality (Gachibowli) and 5-day late delivery complaint preserved.",
  "requires_human_review": false,
  "review_notes": "All PII masked cleanly."
}
```
- **Why Appropriate:** Masks all three PII items while keeping `Gachibowli` and `5 days late` intact for downstream delivery analysis.

---

## Prompt 2 (`02_classification.txt`) — Complaint Classification
- **Input:** `review_id="PM-REV-EX-01"`, `cleaned_text="Please check order [ORDER_ID] for [NAME] in Gachibowli; my number is [PHONE]. The parcel arrived 5 days late."`
- **Expected Output:**
```json
{
  "review_id": "PM-REV-EX-01",
  "classifications": [
    {
      "category": "Delivery & Logistics",
      "subcategory": "Late Delivery",
      "evidence_text": "The parcel arrived 5 days late.",
      "confidence": 0.97,
      "classification_reason": "Explicitly states the parcel arrived 5 days past expected time."
    }
  ],
  "requires_human_review": false
}
```
- **Why Appropriate:** Uses the exact Phase 1 category and subcategory with verbatim evidence and high confidence.

---

## Prompt 3 (`03_extraction.txt`) — Complaint Extraction
- **Input:** `PM-REV-EX-01` cleaned text + classification result + `{"review_date": "2026-10-20", "is_sale_week": true, "sale_event": "Mega Diwali Sale"}`.
- **Expected Output:**
```json
{
  "review_id": "PM-REV-EX-01",
  "extracted_complaints": [
    {
      "complaint_description": "Parcel arrived 5 days late in Gachibowli during Mega Diwali Sale.",
      "category": "Delivery & Logistics",
      "subcategory": "Late Delivery",
      "evidence_text": "The parcel arrived 5 days late.",
      "customer_concern": "Delayed order arrival.",
      "expected_outcome": "Not explicitly stated",
      "sentiment": "Negative",
      "is_delivery_complaint": true,
      "is_sale_week": true
    }
  ],
  "extraction_notes": "Single delivery complaint extracted; outcome not stated by customer.",
  "requires_human_review": false
}
```
- **Why Appropriate:** Preserves `review_id`, avoids guessing an unstated `expected_outcome`, and attaches `is_delivery_complaint` and `is_sale_week`.

---

## Prompt 4 (`04_counting.txt`) — Complaint Counting
- **Input:** Two extracted records for `PM-REV-EX-01` (both `Late Delivery` from two chunks) and one record for `PM-REV-EX-02` (`Late Delivery`, `is_sale_week: false`).
- **Expected Output:**
```json
{
  "counts": [
    {
      "category": "Delivery & Logistics",
      "subcategory": "Late Delivery",
      "complaint_record_count": 3,
      "unique_review_count": 2,
      "sale_week_unique_review_count": 1,
      "normal_week_unique_review_count": 1,
      "counting_notes": "Deduplicated PM-REV-EX-01 across chunks so it counts as 1 unique review."
    }
  ],
  "total_delivery_complaint_records": 3,
  "total_unique_delivery_reviews": 2,
  "data_quality_flags": []
}
```
- **Why Appropriate:** Separates record count (`3`) from unique review count (`2`) and splits sale-week vs. normal-week counts.

---

## Prompt 5 (`05_ranking.txt`) — Complaint Ranking
- **Input:** Verified counts for `Late Delivery` (`sale=1`, `normal=1`) with `total_sale_week_reviews=10`, `total_normal_week_reviews=20`.
- **Expected Output:**
```json
{
  "ranked_complaints": [
    {
      "rank": 1,
      "category": "Delivery & Logistics",
      "subcategory": "Late Delivery",
      "unique_review_count": 2,
      "sale_week_rate": 0.1,
      "normal_week_rate": 0.05,
      "percentage_change": 100.0,
      "interpretation": "Late Delivery rate doubled from 5.0% in normal weeks to 10.0% in sale weeks (+100.0%)."
    }
  ],
  "data_limitations": "Illustrative synthetic example with very small sample size."
}
```
- **Why Appropriate:** Normalizes by period totals instead of comparing raw counts (`1` vs `1`) misleadingly.

---

## Prompt 6 (`06_reply.txt`) — Customer Reply Drafting
- **Input:** `PM-REV-EX-01`, verified complaint `Delivery & Logistics — Late Delivery`, `available_order_information="Delivered 5 days late; no active ticket."`
- **Expected Output:**
```json
{
  "review_id": "PM-REV-EX-01",
  "reply_draft": "Thank you for reaching out to PixelMart. We sincerely apologise for the 5-day delay in delivering your order. We understand how frustrating late deliveries can be and have shared your feedback with our logistics team. Please contact our in-app Help Centre if you need any further assistance with this order.",
  "tone": "Polite, empathetic, and accountable",
  "complaint_addressed": "Delivery & Logistics — Late Delivery",
  "suggested_next_step": "Customer invited to reach out via Help Centre if follow-up is needed.",
  "requires_human_approval": true,
  "approval_reason": "Mandatory human review before publishing to confirm no additional compensation policy applies."
}
```
- **Why Appropriate:** Empathetic, makes zero unconfirmed promises, and enforces `requires_human_approval: true`.

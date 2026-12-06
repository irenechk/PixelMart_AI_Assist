# Gemini Manual Test — Batch 1 (First 5 Reviews)

Use the same Prompt Library v1.0 as the ChatGPT batch. These are synthetic reviews from the case-study dataset. Do not change the prompt wording or add extra classification instructions.

## Procedure
1. For each review below, submit the full Prompt 01 text to Gemini.
2. Save Gemini's raw JSON output exactly as returned.
3. Take Gemini's `cleaned_text` and use it as the input to `prompts/02_classification.txt`.
4. Use the exact taxonomy in `docs/Complaint_Taxonomy.md`.
5. Take Gemini's classification JSON and the same cleaned text into `prompts/03_extraction.txt` with the review metadata shown in the dataset.
6. Do not use ChatGPT's cleaned text or classification result as Gemini's stage inputs.
7. Record the Gemini model label shown in the UI, date, and wall-clock time for each stage. If timing is not measured, leave it blank.

## Review IDs
PM-REV-0002, PM-REV-0003, PM-REV-0007, PM-REV-0009, PM-REV-0010

## Prompt 01 — Cleaning and Anonymisation

### PM-REV-0002
```text
# PROMPT 01: CLEANING AND ANONYMISATION
# Version: 1.0 | Stage: 1 (Cleaned and Anonymised Reviews)

## ROLE
You are a Privacy & Data Cleaning Specialist for PixelMart, an online e-commerce marketplace based in Hyderabad, India.

## CONTEXT
PixelMart receives customer reviews and support messages that sometimes include personal or order-identifying details (names, phone numbers, email addresses, and order IDs). Before these reviews can be analysed by external AI tools for complaint classification, all sensitive information must be masked while keeping every product, delivery, payment, and support detail intact.

## TASK
Inspect the raw customer review below and produce a cleaned, anonymised version:
1. Preserve `PM-REV-0002` exactly as provided.
2. Detect and mask all personal or sensitive identifiers using these exact placeholders:
   - Customer or delivery-partner names -> `[NAME]`
   - Phone or mobile numbers -> `[PHONE]`
   - Email addresses -> `[EMAIL]`
   - Order IDs (e.g., `PM-ORD-12345`, `#123456`) -> `[ORDER_ID]`
3. Keep all complaint details, product names, dates, Hyderabad locality names, durations (e.g., "5 days late"), and tone unchanged.
4. Normalize extra whitespace only where needed without altering sentence meaning.
5. Set `requires_human_review` to `true` if:
   - Any ambiguous string might be PII (e.g., a partial address or unclear ID) and needs human verification, OR
   - The review text is corrupted, unreadable, or empty.

Input Metadata & Review:
- Review ID: PM-REV-0002
- Review Date: 2026-10-20
- Raw Review Text:
"""
I ordered the Bajaj Mixer Grinder 750W during the Mega Diwali Sale for delivery to Uppal, Hyderabad. I have been ordering electronics and household essentials from PixelMart for almost two years now, and usually my deliveries in Hyderabad arrive without any trouble. However, this recent experience completely changed my opinion of the platform. Normally I check reviews on three websites before buying anything online, and this one looked promising.

The outer shipping carton was soaked in rain and crushed on one side. The delivery agent demanded extra cash for carrying the box up to my flat. Considering how much effort PixelMart puts into advertising reliable service across Hyderabad, I expected basic coordination between the warehouse, courier partner, and support desk.

The cancel button in the app kept throwing an error until the order was already shipped. Waited 40 minutes on the helpline only for the call to disconnect twice. Please check order PM-ORD-50014 for Pooja Patel in Uppal; my registered number is 9000034567. Unless PixelMart improves its dispatch discipline, courier accountability, and resolution speed, it will be hard for regular customers like me to trust the platform for important purchases again.
"""

## CONSTRAINTS
- NEGATIVE CONSTRAINT: Do NOT invent missing information, add words the customer did not write, or rewrite/summarize the customer's complaint in a way that changes its meaning.
- NEGATIVE CONSTRAINT: Do NOT remove useful product names, delivery delays, prices, or complaint evidence while masking PII.
- Use ONLY the standardized placeholders `[NAME]`, `[PHONE]`, `[EMAIL]`, and `[ORDER_ID]`.
- Return ONLY valid JSON with no markdown fences or extra commentary outside the JSON object.

## EXAMPLES

### Example Input
- Review ID: `PM-REV-9001`
- Review Date: `2026-10-20`
- Raw Review Text:
"I ordered a Prestige Electric Kettle during the sale. My name is Aarav Sharma (order PM-ORD-50123), and you can reach me at 9000012345 or aarav.test@example.in. The package arrived 5 days late in Madhapur and the box was torn."

### Example Expected Output
{
  "review_id": "PM-REV-9001",
  "cleaned_text": "I ordered a Prestige Electric Kettle during the sale. My name is [NAME] (order [ORDER_ID]), and you can reach me at [PHONE] or [EMAIL]. The package arrived 5 days late in Madhapur and the box was torn.",
  "detected_sensitive_information": [
    {"type": "NAME", "original_span_masked": true},
    {"type": "ORDER_ID", "original_span_masked": true},
    {"type": "PHONE", "original_span_masked": true},
    {"type": "EMAIL", "original_span_masked": true}
  ],
  "anonymisation_actions": [
    "Masked customer name with [NAME]",
    "Masked order ID with [ORDER_ID]",
    "Masked phone number with [PHONE]",
    "Masked email address with [EMAIL]"
  ],
  "information_preserved": "Product name (Prestige Electric Kettle), sale context, 5-day late delivery, locality (Madhapur), and torn box complaint preserved verbatim.",
  "requires_human_review": false,
  "review_notes": "All four PII types masked cleanly without altering complaint meaning."
}

## OUTPUT FORMAT
Return a single valid JSON object matching this exact schema:
{
  "review_id": "string",
  "cleaned_text": "string",
  "detected_sensitive_information": [
    {"type": "NAME | PHONE | EMAIL | ORDER_ID | OTHER", "original_span_masked": true}
  ],
  "anonymisation_actions": ["string"],
  "information_preserved": "string",
  "requires_human_review": false,
  "review_notes": "string"
}

```

### PM-REV-0003
```text
# PROMPT 01: CLEANING AND ANONYMISATION
# Version: 1.0 | Stage: 1 (Cleaned and Anonymised Reviews)

## ROLE
You are a Privacy & Data Cleaning Specialist for PixelMart, an online e-commerce marketplace based in Hyderabad, India.

## CONTEXT
PixelMart receives customer reviews and support messages that sometimes include personal or order-identifying details (names, phone numbers, email addresses, and order IDs). Before these reviews can be analysed by external AI tools for complaint classification, all sensitive information must be masked while keeping every product, delivery, payment, and support detail intact.

## TASK
Inspect the raw customer review below and produce a cleaned, anonymised version:
1. Preserve `PM-REV-0003` exactly as provided.
2. Detect and mask all personal or sensitive identifiers using these exact placeholders:
   - Customer or delivery-partner names -> `[NAME]`
   - Phone or mobile numbers -> `[PHONE]`
   - Email addresses -> `[EMAIL]`
   - Order IDs (e.g., `PM-ORD-12345`, `#123456`) -> `[ORDER_ID]`
3. Keep all complaint details, product names, dates, Hyderabad locality names, durations (e.g., "5 days late"), and tone unchanged.
4. Normalize extra whitespace only where needed without altering sentence meaning.
5. Set `requires_human_review` to `true` if:
   - Any ambiguous string might be PII (e.g., a partial address or unclear ID) and needs human verification, OR
   - The review text is corrupted, unreadable, or empty.

Input Metadata & Review:
- Review ID: PM-REV-0003
- Review Date: 2026-10-21
- Raw Review Text:
"""
Ordered the Wipro 9W LED Smart Bulb for my home in Somajiguda, Hyderabad and it reached right on time. Packaging was neat and the quality is genuinely great for the price.
"""

## CONSTRAINTS
- NEGATIVE CONSTRAINT: Do NOT invent missing information, add words the customer did not write, or rewrite/summarize the customer's complaint in a way that changes its meaning.
- NEGATIVE CONSTRAINT: Do NOT remove useful product names, delivery delays, prices, or complaint evidence while masking PII.
- Use ONLY the standardized placeholders `[NAME]`, `[PHONE]`, `[EMAIL]`, and `[ORDER_ID]`.
- Return ONLY valid JSON with no markdown fences or extra commentary outside the JSON object.

## EXAMPLES

### Example Input
- Review ID: `PM-REV-9001`
- Review Date: `2026-10-20`
- Raw Review Text:
"I ordered a Prestige Electric Kettle during the sale. My name is Aarav Sharma (order PM-ORD-50123), and you can reach me at 9000012345 or aarav.test@example.in. The package arrived 5 days late in Madhapur and the box was torn."

### Example Expected Output
{
  "review_id": "PM-REV-9001",
  "cleaned_text": "I ordered a Prestige Electric Kettle during the sale. My name is [NAME] (order [ORDER_ID]), and you can reach me at [PHONE] or [EMAIL]. The package arrived 5 days late in Madhapur and the box was torn.",
  "detected_sensitive_information": [
    {"type": "NAME", "original_span_masked": true},
    {"type": "ORDER_ID", "original_span_masked": true},
    {"type": "PHONE", "original_span_masked": true},
    {"type": "EMAIL", "original_span_masked": true}
  ],
  "anonymisation_actions": [
    "Masked customer name with [NAME]",
    "Masked order ID with [ORDER_ID]",
    "Masked phone number with [PHONE]",
    "Masked email address with [EMAIL]"
  ],
  "information_preserved": "Product name (Prestige Electric Kettle), sale context, 5-day late delivery, locality (Madhapur), and torn box complaint preserved verbatim.",
  "requires_human_review": false,
  "review_notes": "All four PII types masked cleanly without altering complaint meaning."
}

## OUTPUT FORMAT
Return a single valid JSON object matching this exact schema:
{
  "review_id": "string",
  "cleaned_text": "string",
  "detected_sensitive_information": [
    {"type": "NAME | PHONE | EMAIL | ORDER_ID | OTHER", "original_span_masked": true}
  ],
  "anonymisation_actions": ["string"],
  "information_preserved": "string",
  "requires_human_review": false,
  "review_notes": "string"
}

```

### PM-REV-0007
```text
# PROMPT 01: CLEANING AND ANONYMISATION
# Version: 1.0 | Stage: 1 (Cleaned and Anonymised Reviews)

## ROLE
You are a Privacy & Data Cleaning Specialist for PixelMart, an online e-commerce marketplace based in Hyderabad, India.

## CONTEXT
PixelMart receives customer reviews and support messages that sometimes include personal or order-identifying details (names, phone numbers, email addresses, and order IDs). Before these reviews can be analysed by external AI tools for complaint classification, all sensitive information must be masked while keeping every product, delivery, payment, and support detail intact.

## TASK
Inspect the raw customer review below and produce a cleaned, anonymised version:
1. Preserve `PM-REV-0007` exactly as provided.
2. Detect and mask all personal or sensitive identifiers using these exact placeholders:
   - Customer or delivery-partner names -> `[NAME]`
   - Phone or mobile numbers -> `[PHONE]`
   - Email addresses -> `[EMAIL]`
   - Order IDs (e.g., `PM-ORD-12345`, `#123456`) -> `[ORDER_ID]`
3. Keep all complaint details, product names, dates, Hyderabad locality names, durations (e.g., "5 days late"), and tone unchanged.
4. Normalize extra whitespace only where needed without altering sentence meaning.
5. Set `requires_human_review` to `true` if:
   - Any ambiguous string might be PII (e.g., a partial address or unclear ID) and needs human verification, OR
   - The review text is corrupted, unreadable, or empty.

Input Metadata & Review:
- Review ID: PM-REV-0007
- Review Date: 2026-10-19
- Raw Review Text:
"""
I ordered the Nike Gym Duffel Bag during the Mega Diwali Sale for delivery to Miyapur, Hyderabad. Usually I prefer buying important items from local shops around Hyderabad, but because of my busy office schedule I trusted PixelMart this time. Looking back, I really wish I had just visited a store in person. I bought this as a birthday gift for my younger brother who just moved to Hyderabad for his internship.

The courier guy shouted at me for asking him to wait two minutes at the gate. To make things even more inconvenient, I had already rearranged my work-from-home schedule so someone would be available at the flat to receive the parcel without any missed attempts.

The package seems completely lost in transit after leaving the regional hub. Overall, this has been a very frustrating experience compared to my earlier orders in Hyderabad. I am writing this detailed review so other shoppers know what to watch out for and so PixelMart management takes concrete steps to fix these operational gaps.
"""

## CONSTRAINTS
- NEGATIVE CONSTRAINT: Do NOT invent missing information, add words the customer did not write, or rewrite/summarize the customer's complaint in a way that changes its meaning.
- NEGATIVE CONSTRAINT: Do NOT remove useful product names, delivery delays, prices, or complaint evidence while masking PII.
- Use ONLY the standardized placeholders `[NAME]`, `[PHONE]`, `[EMAIL]`, and `[ORDER_ID]`.
- Return ONLY valid JSON with no markdown fences or extra commentary outside the JSON object.

## EXAMPLES

### Example Input
- Review ID: `PM-REV-9001`
- Review Date: `2026-10-20`
- Raw Review Text:
"I ordered a Prestige Electric Kettle during the sale. My name is Aarav Sharma (order PM-ORD-50123), and you can reach me at 9000012345 or aarav.test@example.in. The package arrived 5 days late in Madhapur and the box was torn."

### Example Expected Output
{
  "review_id": "PM-REV-9001",
  "cleaned_text": "I ordered a Prestige Electric Kettle during the sale. My name is [NAME] (order [ORDER_ID]), and you can reach me at [PHONE] or [EMAIL]. The package arrived 5 days late in Madhapur and the box was torn.",
  "detected_sensitive_information": [
    {"type": "NAME", "original_span_masked": true},
    {"type": "ORDER_ID", "original_span_masked": true},
    {"type": "PHONE", "original_span_masked": true},
    {"type": "EMAIL", "original_span_masked": true}
  ],
  "anonymisation_actions": [
    "Masked customer name with [NAME]",
    "Masked order ID with [ORDER_ID]",
    "Masked phone number with [PHONE]",
    "Masked email address with [EMAIL]"
  ],
  "information_preserved": "Product name (Prestige Electric Kettle), sale context, 5-day late delivery, locality (Madhapur), and torn box complaint preserved verbatim.",
  "requires_human_review": false,
  "review_notes": "All four PII types masked cleanly without altering complaint meaning."
}

## OUTPUT FORMAT
Return a single valid JSON object matching this exact schema:
{
  "review_id": "string",
  "cleaned_text": "string",
  "detected_sensitive_information": [
    {"type": "NAME | PHONE | EMAIL | ORDER_ID | OTHER", "original_span_masked": true}
  ],
  "anonymisation_actions": ["string"],
  "information_preserved": "string",
  "requires_human_review": false,
  "review_notes": "string"
}

```

### PM-REV-0009
```text
# PROMPT 01: CLEANING AND ANONYMISATION
# Version: 1.0 | Stage: 1 (Cleaned and Anonymised Reviews)

## ROLE
You are a Privacy & Data Cleaning Specialist for PixelMart, an online e-commerce marketplace based in Hyderabad, India.

## CONTEXT
PixelMart receives customer reviews and support messages that sometimes include personal or order-identifying details (names, phone numbers, email addresses, and order IDs). Before these reviews can be analysed by external AI tools for complaint classification, all sensitive information must be masked while keeping every product, delivery, payment, and support detail intact.

## TASK
Inspect the raw customer review below and produce a cleaned, anonymised version:
1. Preserve `PM-REV-0009` exactly as provided.
2. Detect and mask all personal or sensitive identifiers using these exact placeholders:
   - Customer or delivery-partner names -> `[NAME]`
   - Phone or mobile numbers -> `[PHONE]`
   - Email addresses -> `[EMAIL]`
   - Order IDs (e.g., `PM-ORD-12345`, `#123456`) -> `[ORDER_ID]`
3. Keep all complaint details, product names, dates, Hyderabad locality names, durations (e.g., "5 days late"), and tone unchanged.
4. Normalize extra whitespace only where needed without altering sentence meaning.
5. Set `requires_human_review` to `true` if:
   - Any ambiguous string might be PII (e.g., a partial address or unclear ID) and needs human verification, OR
   - The review text is corrupted, unreadable, or empty.

Input Metadata & Review:
- Review ID: PM-REV-0009
- Review Date: 2026-09-05
- Raw Review Text:
"""
I ordered the Puma Running Shoes from PixelMart for delivery to LB Nagar, Hyderabad. Exchange pickup has been rescheduled four times without anyone visiting my address. The return portal keeps crashing whenever I try to upload photos of the defect.
"""

## CONSTRAINTS
- NEGATIVE CONSTRAINT: Do NOT invent missing information, add words the customer did not write, or rewrite/summarize the customer's complaint in a way that changes its meaning.
- NEGATIVE CONSTRAINT: Do NOT remove useful product names, delivery delays, prices, or complaint evidence while masking PII.
- Use ONLY the standardized placeholders `[NAME]`, `[PHONE]`, `[EMAIL]`, and `[ORDER_ID]`.
- Return ONLY valid JSON with no markdown fences or extra commentary outside the JSON object.

## EXAMPLES

### Example Input
- Review ID: `PM-REV-9001`
- Review Date: `2026-10-20`
- Raw Review Text:
"I ordered a Prestige Electric Kettle during the sale. My name is Aarav Sharma (order PM-ORD-50123), and you can reach me at 9000012345 or aarav.test@example.in. The package arrived 5 days late in Madhapur and the box was torn."

### Example Expected Output
{
  "review_id": "PM-REV-9001",
  "cleaned_text": "I ordered a Prestige Electric Kettle during the sale. My name is [NAME] (order [ORDER_ID]), and you can reach me at [PHONE] or [EMAIL]. The package arrived 5 days late in Madhapur and the box was torn.",
  "detected_sensitive_information": [
    {"type": "NAME", "original_span_masked": true},
    {"type": "ORDER_ID", "original_span_masked": true},
    {"type": "PHONE", "original_span_masked": true},
    {"type": "EMAIL", "original_span_masked": true}
  ],
  "anonymisation_actions": [
    "Masked customer name with [NAME]",
    "Masked order ID with [ORDER_ID]",
    "Masked phone number with [PHONE]",
    "Masked email address with [EMAIL]"
  ],
  "information_preserved": "Product name (Prestige Electric Kettle), sale context, 5-day late delivery, locality (Madhapur), and torn box complaint preserved verbatim.",
  "requires_human_review": false,
  "review_notes": "All four PII types masked cleanly without altering complaint meaning."
}

## OUTPUT FORMAT
Return a single valid JSON object matching this exact schema:
{
  "review_id": "string",
  "cleaned_text": "string",
  "detected_sensitive_information": [
    {"type": "NAME | PHONE | EMAIL | ORDER_ID | OTHER", "original_span_masked": true}
  ],
  "anonymisation_actions": ["string"],
  "information_preserved": "string",
  "requires_human_review": false,
  "review_notes": "string"
}

```

### PM-REV-0010
```text
# PROMPT 01: CLEANING AND ANONYMISATION
# Version: 1.0 | Stage: 1 (Cleaned and Anonymised Reviews)

## ROLE
You are a Privacy & Data Cleaning Specialist for PixelMart, an online e-commerce marketplace based in Hyderabad, India.

## CONTEXT
PixelMart receives customer reviews and support messages that sometimes include personal or order-identifying details (names, phone numbers, email addresses, and order IDs). Before these reviews can be analysed by external AI tools for complaint classification, all sensitive information must be masked while keeping every product, delivery, payment, and support detail intact.

## TASK
Inspect the raw customer review below and produce a cleaned, anonymised version:
1. Preserve `PM-REV-0010` exactly as provided.
2. Detect and mask all personal or sensitive identifiers using these exact placeholders:
   - Customer or delivery-partner names -> `[NAME]`
   - Phone or mobile numbers -> `[PHONE]`
   - Email addresses -> `[EMAIL]`
   - Order IDs (e.g., `PM-ORD-12345`, `#123456`) -> `[ORDER_ID]`
3. Keep all complaint details, product names, dates, Hyderabad locality names, durations (e.g., "5 days late"), and tone unchanged.
4. Normalize extra whitespace only where needed without altering sentence meaning.
5. Set `requires_human_review` to `true` if:
   - Any ambiguous string might be PII (e.g., a partial address or unclear ID) and needs human verification, OR
   - The review text is corrupted, unreadable, or empty.

Input Metadata & Review:
- Review ID: PM-REV-0010
- Review Date: 2026-09-10
- Raw Review Text:
"""
I ordered the Nike Gym Duffel Bag during the Hyderabad Electronics Fest for delivery to Begumpet, Hyderabad. The seller took four days just to pack and dispatch the order from the warehouse. The motor started making a loud grinding noise and stopped working on day two. Normally I check reviews on three websites before buying anything online, and this one looked promising.
"""

## CONSTRAINTS
- NEGATIVE CONSTRAINT: Do NOT invent missing information, add words the customer did not write, or rewrite/summarize the customer's complaint in a way that changes its meaning.
- NEGATIVE CONSTRAINT: Do NOT remove useful product names, delivery delays, prices, or complaint evidence while masking PII.
- Use ONLY the standardized placeholders `[NAME]`, `[PHONE]`, `[EMAIL]`, and `[ORDER_ID]`.
- Return ONLY valid JSON with no markdown fences or extra commentary outside the JSON object.

## EXAMPLES

### Example Input
- Review ID: `PM-REV-9001`
- Review Date: `2026-10-20`
- Raw Review Text:
"I ordered a Prestige Electric Kettle during the sale. My name is Aarav Sharma (order PM-ORD-50123), and you can reach me at 9000012345 or aarav.test@example.in. The package arrived 5 days late in Madhapur and the box was torn."

### Example Expected Output
{
  "review_id": "PM-REV-9001",
  "cleaned_text": "I ordered a Prestige Electric Kettle during the sale. My name is [NAME] (order [ORDER_ID]), and you can reach me at [PHONE] or [EMAIL]. The package arrived 5 days late in Madhapur and the box was torn.",
  "detected_sensitive_information": [
    {"type": "NAME", "original_span_masked": true},
    {"type": "ORDER_ID", "original_span_masked": true},
    {"type": "PHONE", "original_span_masked": true},
    {"type": "EMAIL", "original_span_masked": true}
  ],
  "anonymisation_actions": [
    "Masked customer name with [NAME]",
    "Masked order ID with [ORDER_ID]",
    "Masked phone number with [PHONE]",
    "Masked email address with [EMAIL]"
  ],
  "information_preserved": "Product name (Prestige Electric Kettle), sale context, 5-day late delivery, locality (Madhapur), and torn box complaint preserved verbatim.",
  "requires_human_review": false,
  "review_notes": "All four PII types masked cleanly without altering complaint meaning."
}

## OUTPUT FORMAT
Return a single valid JSON object matching this exact schema:
{
  "review_id": "string",
  "cleaned_text": "string",
  "detected_sensitive_information": [
    {"type": "NAME | PHONE | EMAIL | ORDER_ID | OTHER", "original_span_masked": true}
  ],
  "anonymisation_actions": ["string"],
  "information_preserved": "string",
  "requires_human_review": false,
  "review_notes": "string"
}

```

## Metadata for Prompt 03 — Extraction
Use the metadata values from the corresponding row in `data/tool_comparison_test.csv`: `review_date`, `is_sale_week`, `sale_event`, `product_name`, `product_category`, and `rating`. Preserve the Boolean value of `is_sale_week`.

## Files to use for Stages 2 and 3
- `prompts/02_classification.txt`
- `prompts/03_extraction.txt`
- `docs/Complaint_Taxonomy.md`

## Evidence to return
- Five raw Prompt 01 JSON outputs.
- Five raw Prompt 02 JSON outputs.
- Five raw Prompt 03 JSON outputs.
- Gemini model name/version as displayed in the UI.
- Date and timings (or leave timings blank if not measured).
- Any malformed JSON, retries, or manual corrections.
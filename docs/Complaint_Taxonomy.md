# Complaint Taxonomy — PixelMart

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Phase:** Phase 1 — Project Design and Workflow Architecture

---

## 1. Taxonomy Overview & Suitability Justification

The case study specifies **exactly four main complaint categories** without prescribing their names. Based on PixelMart's e-commerce marketplace model in Hyderabad and the core business question (*"Which delivery complaints rise during sale weeks?"*), the following four categories are selected:

1. **Delivery & Logistics**
2. **Product Quality & Accuracy**
3. **Payment, Pricing & Refunds**
4. **Customer Support & Return Experience**

### Why These Four Categories Are Suitable
- **Direct Alignment with the Business Question:** Isolating **Delivery & Logistics** as its own dedicated main category with granular subcategories enables precise tracking of delivery-related spikes during sale weeks.
- **Complete E-Commerce Lifecycle Coverage:** Together, the four categories cover the entire post-purchase journey: *getting the item* (Delivery & Logistics), *what arrived* (Product Quality & Accuracy), *what was paid/refunded* (Payment, Pricing & Refunds), and *how issues were handled* (Customer Support & Return Experience).
- **Minimal Overlap & Clear Boundaries:** Each category maps to a distinct operational team at PixelMart (Logistics, Catalog/QA, Finance/Payments, and Customer Support), making the final ranked table directly actionable.

---

## 2. Detailed Category Definitions

### Category 1: Delivery & Logistics

- **Description:** Any complaint related to order dispatch, shipping transit, tracking visibility, courier/delivery partner conduct, delivery timing, address handling, or physical condition caused during transit/delivery.
- **Subcategories (8):**
  1. **Late Delivery:** Order arrived after the promised delivery date/window.
  2. **Delayed Dispatch:** Seller or warehouse took too long to hand the package over to the courier.
  3. **Missing Package:** Package marked delivered but not received, or lost in transit.
  4. **Damaged Delivery:** Outer packaging crushed, torn, wet, or item visibly damaged due to mishandling in transit.
  5. **Tracking Not Updated:** Tracking status stuck, missing, or showing no movement for an extended period.
  6. **Delivery Partner Behaviour:** Rude, unprofessional, uncooperative, or negligent behaviour by the delivery executive (e.g., refusing doorstep delivery, demanding extra tips).
  7. **Failed Delivery:** Delivery attempt failed without valid reason, false "customer unavailable" mark, or repeated rescheduling.
  8. **Incorrect Delivery Address:** Package delivered to the wrong address, wrong flat/building, or wrong recipient.
- **Example Customer Complaints *(illustrative)*:**
  - *"Ordered during the Big Sale week and the package arrived 6 days after the promised date."* (`Late Delivery`)
  - *"Tracking has been stuck at Hyderabad hub for 4 days with zero updates."* (`Tracking Not Updated`)
  - *"The delivery boy refused to come to the 2nd floor and marked it as customer unreachable."* (`Delivery Partner Behaviour` / `Failed Delivery`)
- **Classification Rules:**
  - Classify here whenever the issue occurs between order confirmation/packing and final handover at the customer's address.
  - Record the specific subcategory (from the 8 above) to support sale-week trend analysis.
- **What Does NOT Belong Here (Boundary Examples):**
  - *"The mixer grinder motor stopped working after 2 days"* -> Belongs to **Product Quality & Accuracy** (not transit damage).
  - *"I returned the item 10 days ago and still haven't got my money back"* -> Belongs to **Payment, Pricing & Refunds**.
  - *"The pickup agent for my return never came"* -> Belongs to **Customer Support & Return Experience** (reverse-logistics return pickup, unless specifically about initial forward delivery).

---

### Category 2: Product Quality & Accuracy

- **Description:** Any complaint about the physical quality, authenticity, functionality, completeness, or accuracy of the product received compared to the product listing.
- **Subcategories:**
  - **Defective / Non-Functional Item:** Product arrived broken internally, dead-on-arrival, or failed shortly after use (manufacturing defect).
  - **Wrong Item / Variant Received:** Wrong product, size, color, or model sent.
  - **Missing Parts / Accessories:** Sealed box missing cables, manuals, or bundled components.
  - **Counterfeit / Poor Quality:** Suspected fake product, cheap material, or expired item.
  - **Not as Described:** Product specifications, dimensions, or appearance do not match the PixelMart listing.
- **Example Customer Complaints *(illustrative)*:**
  - *"Ordered a medium blue kurta, received an extra-large green one."*
  - *"The earbuds had no charging cable inside the sealed box and the left bud doesn't pair."*
- **Classification Rules:**
  - Classify here when the complaint is about *what* was inside the package or *how* the product performs, assuming the outer delivery box was intact.
- **What Does NOT Belong Here:**
  - *"The outer carton was soaked in rain and crushed, breaking the glass jar inside"* -> **Delivery & Logistics (`Damaged Delivery`)**.
  - *"The price was ₹500 higher at checkout than on the banner"* -> **Payment, Pricing & Refunds**.

---

### Category 3: Payment, Pricing & Refunds

- **Description:** Any complaint involving checkout payments, failed/duplicate transactions, sale discounts or promo codes, billing discrepancies, COD issues, or delays/errors in receiving refunds.
- **Subcategories:**
  - **Refund Delay / Not Received:** Refund overdue after cancellation or completed return.
  - **Duplicate Charge / Payment Failure:** Money debited twice or debited without order confirmation.
  - **Discount / Sale Price Discrepancy:** Promised sale-week coupon, bank offer, or cashback not applied.
  - **Billing / Hidden Charges:** Unexpected delivery/platform fees or invoice mismatch.
- **Example Customer Complaints *(illustrative)*:**
  - *"UPI payment was deducted twice during the flash sale and support hasn't reversed it."*
  - *"Returned the shoes 12 days ago, pickup is done, but my refund is still pending."*
- **Classification Rules:**
  - Classify here whenever the core grievance is financial (money charged, discounted, or owed back).
- **What Does NOT Belong Here:**
  - *"They refused to approve my return request in the app"* -> **Customer Support & Return Experience** (policy/service issue, not refund processing).

---

### Category 4: Customer Support & Return Experience

- **Description:** Any complaint about PixelMart's customer service interactions, complaint resolution speed, return/exchange initiation, reverse-pickup delays, or warranty/escalation handling.
- **Subcategories:**
  - **Unresponsive / Unhelpful Support:** Long wait times, bot loops, or scripted replies that do not solve the issue.
  - **Return / Exchange Pickup Delay:** Scheduled return pickup repeatedly missed or delayed.
  - **Unfair Return Rejection:** Valid return or replacement request denied.
  - **Cancellation / Portal Friction:** App/website errors preventing cancellation or ticket tracking.
- **Example Customer Complaints *(illustrative)*:**
  - *"Chatted with support three times; every agent closes the ticket without reading my message."*
  - *"Raised a return request 5 days ago and nobody has come to pick up the parcel."*
- **Classification Rules:**
  - Classify here when the customer is complaining about *how PixelMart's support team or return process treated them*, rather than the original delivery, product, or payment issue itself.
- **What Does NOT Belong Here:**
  - *"The delivery guy was rude when handing over my order"* -> **Delivery & Logistics (`Delivery Partner Behaviour`)**.

---

## 3. Cross-Cutting Classification Rules

1. **Multi-Label Classification:**
   - A single review **may contain more than one complaint** across different categories (e.g., *"Package arrived 4 days late AND the wrong size was inside AND support closed my chat"* -> `Delivery & Logistics` + `Product Quality & Accuracy` + `Customer Support & Return Experience`).
   - Every applicable category must be recorded with its own supporting evidence quote.

2. **Evidence-Based Classification (No Forced Tagging):**
   - Do **not** force a review into one of the four categories if there is insufficient evidence.
   - If a review is vague (e.g., *"Worst experience ever, never buying again"*), purely positive (*"Great service!"*), or off-topic/spam, it must **not** be guessed into a category.

3. **`Other / Unclear` Handling Rule (Not a 5th Main Category):**
   - `Other / Unclear` is a **triage flag**, **not** a fifth main complaint category.
   - Reviews flagged as `Other / Unclear` are excluded from the 4-category complaint ranking and routed to human review (or marked as non-complaint feedback if purely positive).

4. **Handling Duplicate Mentions Within One Review:**
   - If a customer repeats the **same complaint** multiple times within one review (for example, complaining about a 5-day late delivery in paragraph 1 and again in paragraph 3), it counts as **only 1 instance** of `Delivery & Logistics (Late Delivery)` for that `review_id`.
   - If a review mentions **two distinct delivery issues** (e.g., `Late Delivery` AND `Damaged Delivery`), it counts as **1 review** under `Delivery & Logistics` at the main-category level, while both distinct subcategories are preserved for subcategory-level analysis.
   - In long reviews split into chunks, deduplication is enforced by `(review_id, main_category, subcategory)` during the Stage 2 merge step (detailed in [Long_Review_Processing.md](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/docs/Long_Review_Processing.md)).

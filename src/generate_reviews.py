#!/usr/bin/env python3
"""
Synthetic Dataset & Ground-Truth Generator for PixelMart (Phase 2)
Case Study No. 64: PixelMart (E-commerce) - Customer Review Insight & Reply Assistant (Variant D)

Generates:
  - data/synthetic_reviews.csv  (raw synthetic customer reviews, up to 300 words each)
  - data/ground_truth.csv       (complaint-level ground-truth labels & verbatim evidence)

Uses Python standard library only and a fixed random seed for reproducibility.
"""

from __future__ import annotations

import csv
import datetime as dt
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

SEED = 42
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REVIEWS_CSV = DATA_DIR / "synthetic_reviews.csv"
GROUND_TRUTH_CSV = DATA_DIR / "ground_truth.csv"

# ---------------------------------------------------------------------------
# Exact Phase 1 Taxonomy (Source of Truth: docs/Complaint_Taxonomy.md)
# ---------------------------------------------------------------------------
TAXONOMY: dict[str, list[str]] = {
    "Delivery & Logistics": [
        "Late Delivery",
        "Delayed Dispatch",
        "Missing Package",
        "Damaged Delivery",
        "Tracking Not Updated",
        "Delivery Partner Behaviour",
        "Failed Delivery",
        "Incorrect Delivery Address",
    ],
    "Product Quality & Accuracy": [
        "Defective / Non-Functional Item",
        "Wrong Item / Variant Received",
        "Missing Parts / Accessories",
        "Counterfeit / Poor Quality",
        "Not as Described",
    ],
    "Payment, Pricing & Refunds": [
        "Refund Delay / Not Received",
        "Duplicate Charge / Payment Failure",
        "Discount / Sale Price Discrepancy",
        "Billing / Hidden Charges",
    ],
    "Customer Support & Return Experience": [
        "Unresponsive / Unhelpful Support",
        "Return / Exchange Pickup Delay",
        "Unfair Return Rejection",
        "Cancellation / Portal Friction",
    ],
}

NON_COMPLAINT_CATEGORY = "NO_COMPLAINT"
UNCLEAR_CATEGORY = "OTHER_OR_UNCLEAR"

HYDERABAD_AREAS = [
    "Madhapur", "Gachibowli", "Banjara Hills", "Kondapur", "Jubilee Hills",
    "Secunderabad", "Kukatpally", "Miyapur", "Begumpet", "Ameerpet",
    "Hitech City", "Manikonda", "Somajiguda", "LB Nagar", "Uppal",
]

PRODUCTS = [
    ("boAt Stone Bluetooth Speaker", "Electronics"),
    ("Noise ColorFit Smartwatch", "Electronics"),
    ("Philips Steam Iron", "Home Appliances"),
    ("Prestige Electric Kettle", "Kitchen & Home"),
    ("Puma Running Shoes", "Footwear"),
    ("Cotton Printed Kurta Set", "Fashion"),
    ("Milton Thermosteel Flask", "Kitchen & Home"),
    ("TP-Link Wi-Fi Router", "Electronics"),
    ("Wildcraft Laptop Backpack", "Bags & Luggage"),
    ("Lakme Matte Compact Powder", "Beauty & Personal Care"),
    ("Borosil Glass Lunch Box", "Kitchen & Home"),
    ("Logitech Wireless Mouse", "Electronics"),
    ("Wipro 9W LED Smart Bulb", "Home Appliances"),
    ("Nike Gym Duffel Bag", "Bags & Luggage"),
    ("Bajaj Mixer Grinder 750W", "Kitchen & Home"),
]

SALE_EVENTS = [
    ("Mega Diwali Sale", dt.date(2026, 10, 18), dt.date(2026, 10, 24)),
    ("Hyderabad Electronics Fest", dt.date(2026, 9, 10), dt.date(2026, 9, 16)),
    ("Monsoon Mega Sale", dt.date(2026, 8, 5), dt.date(2026, 8, 11)),
]

FICTIONAL_NAMES = [
    "Aarav Sharma", "Priya Reddy", "Karthik Rao", "Sneha Verma",
    "Rohan Kulkarni", "Ananya Nair", "Vikram Desai", "Divya Menon",
    "Siddharth Joshi", "Meera Iyer", "Nikhil Gupta", "Pooja Patel",
]

FICTIONAL_PHONES = [
    "9000012345", "9000023456", "9000034567", "9000045678",
    "9000056789", "9000067890", "9876500001", "9876500002",
    "9876500003", "9876500004", "9988770011", "9988770022",
]

FICTIONAL_EMAILS = [
    "aarav.test@example.in", "priya.demo@example.in",
    "karthik.sample@example.com", "sneha.mock@example.in",
    "rohan.testuser@example.in", "ananya.demo@example.com",
]

# ---------------------------------------------------------------------------
# Varied Complaint Clauses (each entry: (evidence_text, short_description))
# ---------------------------------------------------------------------------
COMPLAINT_BANK: dict[tuple[str, str], list[tuple[str, str]]] = {
    ("Delivery & Logistics", "Late Delivery"): [
        ("The package arrived five days after the promised delivery date.", "Order delivered 5 days past promised date"),
        ("Delivery was delayed by almost a week even though I live in central Hyderabad.", "Delivery delayed by nearly a week"),
        ("It showed next-day delivery at checkout, yet the parcel reached me four days late.", "Next-day promise missed by 4 days"),
        ("My order took nine full days to arrive instead of the estimated two-day window.", "Order took 9 days instead of 2 days"),
    ],
    ("Delivery & Logistics", "Delayed Dispatch"): [
        ("The seller took four days just to pack and dispatch the order from the warehouse.", "4-day delay in warehouse dispatch"),
        ("My order stayed in 'Confirmed' status for three whole days before being handed over to the courier.", "Order stuck in confirmed status for 3 days"),
        ("Dispatch from the Hyderabad fulfilment centre was delayed by 72 hours.", "72-hour dispatch delay from fulfilment centre"),
    ],
    ("Delivery & Logistics", "Missing Package"): [
        ("The app marked my parcel as delivered last evening, but nothing was received at my house.", "Marked delivered but package never received"),
        ("The package seems completely lost in transit after leaving the regional hub.", "Package lost in transit after regional hub"),
        ("Courier status says handed over to resident, yet neither I nor my security guard got the parcel.", "False delivery mark with missing package"),
    ],
    ("Delivery & Logistics", "Damaged Delivery"): [
        ("The outer shipping carton was soaked in rain and crushed on one side.", "Outer shipping carton arrived wet and crushed"),
        ("The delivery box arrived torn open with the inner product packaging dented badly.", "Torn outer box and dented inner packaging"),
        ("Because of rough handling in transit, the cardboard box was smashed and the glass lid cracked.", "Transit mishandling smashed box and cracked lid"),
    ],
    ("Delivery & Logistics", "Tracking Not Updated"): [
        ("Tracking has been stuck at the Shamshabad hub for four days with zero updates.", "Tracking stuck at hub for 4 days"),
        ("The tracking link shows 'Label Created' since Monday and never updated after that.", "Tracking frozen at Label Created"),
        ("There were no live tracking scans for five straight days, leaving me guessing where the order was.", "No tracking updates for 5 days"),
    ],
    ("Delivery & Logistics", "Delivery Partner Behaviour"): [
        ("The delivery executive spoke very rudely on the phone and refused to climb to the second floor.", "Rude delivery partner refused doorstep delivery"),
        ("The courier guy shouted at me for asking him to wait two minutes at the gate.", "Unprofessional shouting by delivery executive"),
        ("The delivery agent demanded extra cash for carrying the box up to my flat.", "Delivery partner demanded extra tip/cash"),
    ],
    ("Delivery & Logistics", "Failed Delivery"): [
        ("The courier marked 'customer unavailable' twice without even calling my number.", "False customer unavailable mark without calling"),
        ("Delivery was rescheduled three days in a row with no valid reason.", "Repeated unexcused delivery rescheduling"),
        ("The delivery attempt failed at 9 PM even though someone was home all day.", "Unexpected failed delivery attempt"),
    ],
    ("Delivery & Logistics", "Incorrect Delivery Address"): [
        ("The rider dropped my parcel at the wrong flat in the neighbouring block.", "Delivered to wrong flat in neighbouring block"),
        ("My package was delivered to an entirely different street in Kondapur.", "Package delivered to wrong street address"),
        ("Even with the exact landmark in the address, the courier handed it to the wrong recipient.", "Parcel handed to wrong recipient"),
    ],
    ("Product Quality & Accuracy", "Defective / Non-Functional Item"): [
        ("When I plugged it in, the device did not power on at all out of the box.", "Product dead on arrival"),
        ("The motor started making a loud grinding noise and stopped working on day two.", "Motor failed on second day of use"),
        ("One side of the wireless unit fails to charge even after keeping it plugged in overnight.", "Charging defect out of the box"),
    ],
    ("Product Quality & Accuracy", "Wrong Item / Variant Received"): [
        ("I ordered a medium navy blue kurta, but received an extra-large maroon one instead.", "Wrong size and color variant delivered"),
        ("The box had a wired mouse inside even though I paid for the wireless model.", "Wrong product model inside package"),
        ("They sent a completely different brand of flask than the one I selected.", "Wrong brand item received"),
    ],
    ("Product Quality & Accuracy", "Missing Parts / Accessories"): [
        ("The sealed product box was missing the USB charging cable and user manual.", "Missing charging cable and manual in sealed box"),
        ("Two attachment jars listed on the box were not inside the package.", "Missing attachment jars from set"),
        ("The mounting screws and wall bracket were absent from the sealed kit.", "Missing mounting hardware in kit"),
    ],
    ("Product Quality & Accuracy", "Counterfeit / Poor Quality"): [
        ("The stitching is coming apart already and the fabric feels like cheap counterfeit material.", "Poor stitching and suspected counterfeit fabric"),
        ("The plastic body feels flimsy and looks like a duplicate copy rather than original.", "Flimsy plastic and suspected duplicate product"),
        ("The compact powder had a weird chemical smell and looked like a fake batch.", "Suspected counterfeit cosmetic product"),
    ],
    ("Product Quality & Accuracy", "Not as Described"): [
        ("The actual capacity is much smaller than the 1.5-litre specification shown on the listing.", "Product capacity smaller than listing specs"),
        ("The product colour and finish look nothing like the photos on PixelMart.", "Appearance does not match product photos"),
        ("Listing claimed stainless steel interior, but it turned out to be coated plastic.", "Material does not match listing description"),
    ],
    ("Payment, Pricing & Refunds", "Refund Delay / Not Received"): [
        ("My return was picked up twelve days ago, yet the refund is still pending in my account.", "Refund overdue 12 days after return pickup"),
        ("It has been two weeks since I cancelled the order and my money has not been credited back.", "Refund not received 2 weeks post-cancellation"),
        ("The app says refund initiated ten days back, but nothing has hit my bank.", "Stuck refund after initiation notice"),
    ],
    ("Payment, Pricing & Refunds", "Duplicate Charge / Payment Failure"): [
        ("UPI debited the amount twice during checkout while the app showed payment failed.", "Duplicate UPI debit on failed checkout"),
        ("Money was deducted from my card immediately, yet no order was created.", "Payment deducted without order confirmation"),
        ("I was charged twice for a single order during the rush hour checkout.", "Double charge for single order"),
    ],
    ("Payment, Pricing & Refunds", "Discount / Sale Price Discrepancy"): [
        ("The 15% bank discount shown on the sale banner was not applied to my final bill.", "Promised sale bank discount not applied"),
        ("My promo coupon showed valid in the cart, but full MRP was charged at payment.", "Coupon discount missing in final charge"),
        ("The sale price jumped up by ₹300 on the payment confirmation screen.", "Price mismatch between listing and checkout"),
    ],
    ("Payment, Pricing & Refunds", "Billing / Hidden Charges"): [
        ("An unexpected ₹99 platform handling fee was added silently on the final invoice.", "Unexpected platform fee on invoice"),
        ("The GST invoice amount does not match what I paid via cash on delivery.", "Invoice amount mismatch with COD payment"),
        ("They charged an extra convenience fee that was never mentioned before checkout.", "Hidden convenience fee charged"),
    ],
    ("Customer Support & Return Experience", "Unresponsive / Unhelpful Support"): [
        ("I chatted with customer support three times and every agent pasted scripted replies without helping.", "Support agents gave scripted unhelpful replies"),
        ("My support ticket was closed automatically without anyone calling me back or solving the issue.", "Support ticket closed without resolution"),
        ("Waited 40 minutes on the helpline only for the call to disconnect twice.", "Long helpline wait and dropped calls"),
    ],
    ("Customer Support & Return Experience", "Return / Exchange Pickup Delay"): [
        ("I raised a return request five days ago and no pickup agent has come to collect it.", "Return pickup delayed by 5 days"),
        ("Exchange pickup has been rescheduled four times without anyone visiting my address.", "Exchange pickup missed four times"),
        ("Still waiting for the reverse pickup executive to show up after a full week.", "Reverse pickup pending for a week"),
    ],
    ("Customer Support & Return Experience", "Unfair Return Rejection"): [
        ("PixelMart rejected my valid return request claiming the seal was opened, even though it arrived damaged.", "Valid return request unfairly rejected"),
        ("Support denied an exchange for the wrong size saying it was a final-sale item, which wasn't stated.", "Unfair exchange denial for wrong size"),
    ],
    ("Customer Support & Return Experience", "Cancellation / Portal Friction"): [
        ("The cancel button in the app kept throwing an error until the order was already shipped.", "App error prevented timely order cancellation"),
        ("The return portal keeps crashing whenever I try to upload photos of the defect.", "Return portal crashes on photo upload"),
    ],
}

POSITIVE_TEMPLATES = [
    "Ordered the {product} for my home in {area}, Hyderabad and it reached right on time. Packaging was neat and the quality is genuinely great for the price.",
    "Super smooth shopping experience on PixelMart! The {product} was delivered within 24 hours, neatly packed, and works perfectly out of the box.",
    "Very happy with this purchase. Got the {product} during the offer period, billing was transparent, and the delivery partner politely called before arriving at {area}.",
    "Great value for money. The {product} matches the listing photos accurately and arrived two days earlier than expected in {area}.",
    "I was a bit worried ordering electronics online, but PixelMart delivered the {product} safely with intact seal and proper invoice.",
    "Quick dispatch and courteous delivery in {area}. The {product} is sturdy and performs just as advertised. Will buy from PixelMart again.",
]

NEUTRAL_TEMPLATES = [
    "Bought the {product} last week. Delivery to {area} was on schedule and the item works okay, though the build feels pretty average for the price.",
    "The {product} arrived as promised. Nothing extraordinary to complain about or praise, just a standard online shopping experience.",
    "Packaging was fine and delivery was on time. The {product} is decent for daily use, though I wish the colour looked a bit brighter.",
    "Average experience overall with the {product}. Checkout was smooth and delivery in {area} was fine, quality is acceptable.",
]

UNCLEAR_TEMPLATES = [
    "Worst experience ever with this {product}, totally disappointed. Please look into it.",
    "Not happy at all with my PixelMart order for {area}. Everything went wrong from start to finish.",
    "Complete waste of money and time!! Never ordering from here again.",
    "Very bad service this time. I expected much better from PixelMart.",
    "Something is seriously wrong with this order, kindly check and fix immediately.",
]

IRRELEVANT_FILLERS = [
    "I usually shop at local stores near {area}, but decided to try PixelMart this month because my cousin recommended it.",
    "I bought this as a birthday gift for my younger brother who just moved to Hyderabad for his internship.",
    "Normally I check reviews on three websites before buying anything online, and this one looked promising.",
    "My neighbour also ordered something similar last month and had a decent time, so I went ahead.",
]


def word_count(text: str) -> int:
    return len(text.split())


def pick_date(rng: random.Random, is_sale: bool) -> tuple[str, str]:
    if is_sale:
        event_name, start, end = rng.choice(SALE_EVENTS)
        delta = rng.randint(0, (end - start).days)
        return (start + dt.timedelta(days=delta)).isoformat(), event_name
    # Pick a normal-week date outside sale windows in Aug-Oct 2026
    while True:
        day_offset = rng.randint(0, 88)
        d = dt.date(2026, 8, 1) + dt.timedelta(days=day_offset)
        in_sale = any(s <= d <= e for _, s, e in SALE_EVENTS)
        if not in_sale:
            return d.isoformat(), ""


def maybe_add_pii(rng: random.Random, area: str, order_id: str, include_pii: bool) -> str:
    if not include_pii:
        return ""
    name = rng.choice(FICTIONAL_NAMES)
    phone = rng.choice(FICTIONAL_PHONES)
    email = rng.choice(FICTIONAL_EMAILS)
    style = rng.choice([0, 1, 2, 3])
    if style == 0:
        return f"My name is {name} (order {order_id}), and you can reach me at {phone} if needed."
    if style == 1:
        return f"Please check order {order_id} for {name} in {area}; my registered number is {phone}."
    if style == 2:
        return f"I am {name} ({email}), and my order ID is {order_id}."
    return f"Contact {name} on {phone} or {email} regarding order {order_id}."


LONG_CONTEXT_INTROS = [
    "I have been ordering electronics and household essentials from PixelMart for almost two years now, and usually my deliveries in Hyderabad arrive without any trouble. However, this recent experience completely changed my opinion of the platform.",
    "I placed this order after comparing prices across three different apps because PixelMart promised fast doorstep delivery and easy returns. Sadly, almost everything that could go wrong with an online order happened in this single purchase.",
    "Usually I prefer buying important items from local shops around Hyderabad, but because of my busy office schedule I trusted PixelMart this time. Looking back, I really wish I had just visited a store in person.",
    "I ordered this well in advance so that everything would be ready before my family function at home. Instead of saving time, this order turned into a week-long headache with multiple follow-ups.",
]

LONG_CONTEXT_MIDDLES = [
    "At first I thought it might just be a minor system glitch, so I waited patiently for another day instead of complaining immediately. When nothing moved, I checked the order page again and realised the issue was much bigger.",
    "To make things even more inconvenient, I had already rearranged my work-from-home schedule so someone would be available at the flat to receive the parcel without any missed attempts.",
    "I even asked my family members to keep an eye out near the apartment security desk and checked my phone messages repeatedly, hoping for a proper status update from PixelMart.",
    "Considering how much effort PixelMart puts into advertising reliable service across Hyderabad, I expected basic coordination between the warehouse, courier partner, and support desk.",
]

LONG_CONTEXT_OUTROS = [
    "Overall, this has been a very frustrating experience compared to my earlier orders in Hyderabad. I am writing this detailed review so other shoppers know what to watch out for and so PixelMart management takes concrete steps to fix these operational gaps.",
    "I rarely leave long negative reviews, because I understand that high order volumes can sometimes slow things down. Still, customers deserve honest communication, proper packaging, and responsive support when something goes wrong.",
    "Unless PixelMart improves its dispatch discipline, courier accountability, and resolution speed, it will be hard for regular customers like me to trust the platform for important purchases again.",
]


def build_complaint_review(
    rng: random.Random,
    complaints: list[tuple[str, str]],
    product: str,
    area: str,
    order_id: str,
    is_sale: bool,
    sale_event: str,
    target_length: str,  # "short", "medium", "long"
    include_pii: bool,
) -> tuple[str, list[dict]]:
    """Build review text and matching ground-truth complaint records."""
    opening_sale = (
        f"I ordered the {product} during the {sale_event} for delivery to {area}, Hyderabad."
        if is_sale
        else f"I ordered the {product} from PixelMart for delivery to {area}, Hyderabad."
    )

    chosen_clauses: list[tuple[str, str, str, str]] = []
    for cat, subcat in complaints:
        evidence, desc = rng.choice(COMPLAINT_BANK[(cat, subcat)])
        chosen_clauses.append((cat, subcat, evidence, desc))

    if target_length == "short":
        body = " ".join(c[2] for c in chosen_clauses)
        pii = maybe_add_pii(rng, area, order_id, include_pii)
        text = f"{body} {pii}".strip() if pii else body
    elif target_length == "medium":
        filler = rng.choice(IRRELEVANT_FILLERS).format(area=area) if rng.random() < 0.5 else ""
        pii = maybe_add_pii(rng, area, order_id, include_pii)
        parts = [opening_sale] + [c[2] for c in chosen_clauses]
        if filler:
            parts.append(filler)
        if pii:
            parts.append(pii)
        text = " ".join(parts)
    else:
        # Long multi-paragraph review (150 to 275 words, strictly <= 300)
        intro_extra = rng.choice(LONG_CONTEXT_INTROS)
        filler = rng.choice(IRRELEVANT_FILLERS).format(area=area)
        middle_extra = rng.choice(LONG_CONTEXT_MIDDLES)
        outro_extra = rng.choice(LONG_CONTEXT_OUTROS)
        pii = maybe_add_pii(rng, area, order_id, include_pii)

        para1 = f"{opening_sale} {intro_extra} {filler}"
        mid = len(chosen_clauses) // 2 or 1
        para2 = " ".join([c[2] for c in chosen_clauses[:mid]] + [middle_extra])
        para3_parts = [c[2] for c in chosen_clauses[mid:]]
        if pii:
            para3_parts.append(pii)
        para3_parts.append(outro_extra)
        para3 = " ".join(para3_parts)
        text = f"{para1}\n\n{para2}\n\n{para3}"

    # Safety cap to ensure <= 300 words
    while word_count(text) > 295:
        # Trim trailing sentence if ever close to 300
        text = text.rsplit(".", 2)[0] + "."

    gt_rows = []
    for cat, subcat, evidence, desc in chosen_clauses:
        gt_rows.append(
            {
                "expected_category": cat,
                "expected_subcategory": subcat,
                "expected_complaint": desc,
                "evidence_text": evidence,
                "expected_sentiment": "Negative",
                "is_delivery_complaint": str(cat == "Delivery & Logistics"),
                "is_sale_week": str(is_sale),
                "requires_human_review": "False",
            }
        )
    return text, gt_rows


def generate_dataset() -> tuple[list[dict], list[dict]]:
    rng = random.Random(SEED)
    reviews: list[dict] = []
    ground_truth: list[dict] = []
    seen_texts: set[str] = set()

    # Build a balanced plan of 120 reviews:
    # - Guarantee every single subcategory (21 total) appears at least twice.
    # - Include ~30 long multi-complaint reviews, ~48 medium, ~42 short.
    # - Include ~55 sale-week reviews and ~65 normal-week reviews.
    # - Include ~22 positive, ~8 neutral, ~8 unclear/human-review, ~82 complaint reviews.
    all_subcats = [(cat, sub) for cat, subs in TAXONOMY.items() for sub in subs]
    delivery_subcats = [(c, s) for c, s in all_subcats if c == "Delivery & Logistics"]
    non_delivery_subcats = [(c, s) for c, s in all_subcats if c != "Delivery & Logistics"]

    plan: list[dict] = []

    # 1. 30 Long multi-complaint reviews (16 sale-week, 14 normal-week)
    for i in range(30):
        is_sale = i < 16
        # Sale-week long reviews lean heavily into delivery + another category
        n_complaints = rng.choice([2, 3, 4])
        if is_sale:
            chosen = rng.sample(delivery_subcats, k=min(2, n_complaints))
            while len(chosen) < n_complaints:
                cand = rng.choice(all_subcats)
                if cand not in chosen:
                    chosen.append(cand)
        else:
            chosen = rng.sample(all_subcats, k=n_complaints)
        plan.append(
            {
                "kind": "complaint",
                "length": "long",
                "is_sale": is_sale,
                "complaints": chosen,
                "include_pii": (i % 3 == 0),
                "rating": rng.choice([1, 2]),
            }
        )

    # 2. Ensure every subcategory appears in single/medium reviews too (21 reviews)
    for idx, pair in enumerate(all_subcats):
        is_sale = (pair[0] == "Delivery & Logistics" and idx % 2 == 0) or (idx % 3 == 0)
        plan.append(
            {
                "kind": "complaint",
                "length": "medium" if idx % 2 == 0 else "short",
                "is_sale": is_sale,
                "complaints": [pair],
                "include_pii": (idx % 4 == 0),
                "rating": rng.choice([1, 2]),
            }
        )

    # 3. 31 additional single & double complaint reviews (higher delivery share in sale weeks)
    for i in range(31):
        is_sale = i < 16
        n_complaints = 2 if i % 3 == 0 else 1
        if is_sale:
            chosen = rng.sample(delivery_subcats, k=1)
            if n_complaints == 2:
                chosen.append(rng.choice(non_delivery_subcats))
        else:
            chosen = rng.sample(non_delivery_subcats if i % 2 == 0 else delivery_subcats, k=1)
            if n_complaints == 2:
                extra = rng.choice(all_subcats)
                if extra not in chosen:
                    chosen.append(extra)
        plan.append(
            {
                "kind": "complaint",
                "length": "medium" if i % 2 == 0 else "short",
                "is_sale": is_sale,
                "complaints": chosen,
                "include_pii": (i % 4 == 1),
                "rating": rng.choice([1, 2, 3]),
            }
        )

    # 4. 22 Positive reviews (10 sale-week, 12 normal-week)
    for i in range(22):
        plan.append(
            {
                "kind": "positive",
                "length": "short" if i % 2 == 0 else "medium",
                "is_sale": i < 10,
                "complaints": [],
                "include_pii": (i % 7 == 0),
                "rating": rng.choice([4, 5]),
            }
        )

    # 5. 8 Neutral reviews (4 sale-week, 4 normal-week)
    for i in range(8):
        plan.append(
            {
                "kind": "neutral",
                "length": "short",
                "is_sale": i < 4,
                "complaints": [],
                "include_pii": False,
                "rating": 3,
            }
        )

    # 6. 8 Unclear / Ambiguous reviews requiring human review (4 sale-week, 4 normal-week)
    for i in range(8):
        plan.append(
            {
                "kind": "unclear",
                "length": "short",
                "is_sale": i < 4,
                "complaints": [],
                "include_pii": (i % 3 == 0),
                "rating": rng.choice([1, 2]),
            }
        )

    rng.shuffle(plan)

    for idx, item in enumerate(plan, start=1):
        review_id = f"PM-REV-{idx:04d}"
        customer_id = f"CUST-HYD-{1000 + idx}"
        order_id = f"PM-ORD-{50000 + idx * 7}"
        product_name, product_category = rng.choice(PRODUCTS)
        area = rng.choice(HYDERABAD_AREAS)
        is_sale = item["is_sale"]
        review_date, sale_event = pick_date(rng, is_sale)

        if item["kind"] == "complaint":
            text, gt_items = build_complaint_review(
                rng=rng,
                complaints=item["complaints"],
                product=product_name,
                area=area,
                order_id=order_id,
                is_sale=is_sale,
                sale_event=sale_event,
                target_length=item["length"],
                include_pii=item["include_pii"],
            )
            sentiment = "Negative"
        elif item["kind"] == "positive":
            base = rng.choice(POSITIVE_TEMPLATES).format(product=product_name, area=area)
            pii = maybe_add_pii(rng, area, order_id, item["include_pii"])
            text = f"{base} {pii}".strip() if pii else base
            sentiment = "Positive"
            gt_items = [
                {
                    "expected_category": NON_COMPLAINT_CATEGORY,
                    "expected_subcategory": "None",
                    "expected_complaint": "No complaint; positive customer feedback",
                    "evidence_text": base.split(".")[0] + ".",
                    "expected_sentiment": "Positive",
                    "is_delivery_complaint": "False",
                    "is_sale_week": str(is_sale),
                    "requires_human_review": "False",
                }
            ]
        elif item["kind"] == "neutral":
            text = rng.choice(NEUTRAL_TEMPLATES).format(product=product_name, area=area)
            sentiment = "Neutral"
            gt_items = [
                {
                    "expected_category": NON_COMPLAINT_CATEGORY,
                    "expected_subcategory": "None",
                    "expected_complaint": "No valid complaint; neutral product feedback",
                    "evidence_text": text.split(".")[0] + ".",
                    "expected_sentiment": "Neutral",
                    "is_delivery_complaint": "False",
                    "is_sale_week": str(is_sale),
                    "requires_human_review": "False",
                }
            ]
        else:  # unclear
            base = rng.choice(UNCLEAR_TEMPLATES).format(product=product_name, area=area)
            pii = maybe_add_pii(rng, area, order_id, item["include_pii"])
            text = f"{base} {pii}".strip() if pii else base
            sentiment = "Negative"
            gt_items = [
                {
                    "expected_category": UNCLEAR_CATEGORY,
                    "expected_subcategory": "Insufficient Evidence",
                    "expected_complaint": "Ambiguous dissatisfaction without specific category evidence",
                    "evidence_text": base,
                    "expected_sentiment": "Negative",
                    "is_delivery_complaint": "False",
                    "is_sale_week": str(is_sale),
                    "requires_human_review": "True",
                }
            ]

        # Guarantee uniqueness of review_text
        if text in seen_texts:
            text = f"{text} (Ref: {area})"
        seen_texts.add(text)

        reviews.append(
            {
                "review_id": review_id,
                "review_date": review_date,
                "customer_id": customer_id,
                "product_name": product_name,
                "product_category": product_category,
                "rating": str(item["rating"]),
                "review_text": text,
                "sentiment": sentiment,
                "is_sale_week": str(is_sale),
                "sale_event": sale_event,
                "order_id": order_id,
            }
        )

        for gt in gt_items:
            ground_truth.append({"review_id": review_id, **gt})

    return reviews, ground_truth


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def validate_datasets() -> tuple[bool, list[str]]:
    """Read generated CSVs from disk and run all automated Phase 2 quality checks."""
    with REVIEWS_CSV.open("r", encoding="utf-8") as f:
        reviews = list(csv.DictReader(f))
    with GROUND_TRUTH_CSV.open("r", encoding="utf-8") as f:
        gt_rows = list(csv.DictReader(f))

    review_map = {r["review_id"]: r for r in reviews}
    valid_subcats = {sub for subs in TAXONOMY.values() for sub in subs}
    checks: list[str] = []
    all_ok = True

    def record(name: str, passed: bool, detail: str = "") -> None:
        nonlocal all_ok
        if not passed:
            all_ok = False
        status = "PASS" if passed else "FAIL"
        checks.append(f"[{status}] {name}" + (f" — {detail}" if detail else ""))

    record("1. At least 100 unique reviews", len(reviews) >= 100, f"count={len(reviews)}")
    record("2. Unique review_ids", len(review_map) == len(reviews), f"unique={len(review_map)}")
    record(
        "3. All ground-truth review_ids exist in raw dataset",
        all(g["review_id"] in review_map for g in gt_rows),
        f"gt_rows={len(gt_rows)}",
    )

    dates_ok = True
    for r in reviews:
        try:
            dt.date.fromisoformat(r["review_date"])
        except ValueError:
            dates_ok = False
            break
    record("4. All review dates valid (YYYY-MM-DD)", dates_ok)

    ratings_ok = all(r["rating"].isdigit() and 1 <= int(r["rating"]) <= 5 for r in reviews)
    record("5. All ratings between 1 and 5", ratings_ok)

    max_wc = max(word_count(r["review_text"]) for r in reviews)
    record("6. No review exceeds 300 words", max_wc <= 300, f"max_words={max_wc}")

    cats_present = {g["expected_category"] for g in gt_rows} & set(TAXONOMY.keys())
    record("7. All 4 Phase 1 categories represented", len(cats_present) == 4, f"found={sorted(cats_present)}")

    subcats_ok = all(
        (g["expected_subcategory"] in valid_subcats)
        or (g["expected_category"] == NON_COMPLAINT_CATEGORY and g["expected_subcategory"] == "None")
        or (g["expected_category"] == UNCLEAR_CATEGORY and g["expected_subcategory"] == "Insufficient Evidence")
        for g in gt_rows
    )
    record("8. All subcategories match Phase 1 taxonomy or documented convention", subcats_ok)

    gt_by_rev = Counter(g["review_id"] for g in gt_rows)
    multi_count = sum(1 for c in gt_by_rev.values() if c > 1)
    record("9. Multi-complaint reviews represented", multi_count >= 10, f"multi_complaint_reviews={multi_count}")

    sale_cnt = sum(1 for r in reviews if r["is_sale_week"] == "True")
    norm_cnt = sum(1 for r in reviews if r["is_sale_week"] == "False")
    record("10. Sale-week and normal-week reviews exist", sale_cnt > 0 and norm_cnt > 0, f"sale={sale_cnt}, normal={norm_cnt}")

    del_sale = sum(1 for g in gt_rows if g["is_delivery_complaint"] == "True" and g["is_sale_week"] == "True")
    del_norm = sum(1 for g in gt_rows if g["is_delivery_complaint"] == "True" and g["is_sale_week"] == "False")
    record("11. Delivery complaints in both periods", del_sale > 0 and del_norm > 0, f"sale={del_sale}, normal={del_norm}")

    ev_ok = all(g["evidence_text"] in review_map[g["review_id"]]["review_text"] for g in gt_rows)
    record("12. All evidence passages appear verbatim in review_text", ev_ok)

    unique_texts = len({r["review_text"] for r in reviews})
    record("13. No duplicate review_text entries", unique_texts == len(reviews), f"unique_texts={unique_texts}")

    return all_ok, checks


def print_summary() -> None:
    """Compute and print summary statistics directly from the generated CSV files."""
    with REVIEWS_CSV.open("r", encoding="utf-8") as f:
        reviews = list(csv.DictReader(f))
    with GROUND_TRUTH_CSV.open("r", encoding="utf-8") as f:
        gt_rows = list(csv.DictReader(f))

    short_n = sum(1 for r in reviews if word_count(r["review_text"]) <= 40)
    med_n = sum(1 for r in reviews if 41 <= word_count(r["review_text"]) <= 120)
    long_n = sum(1 for r in reviews if word_count(r["review_text"]) > 120)

    sale_n = sum(1 for r in reviews if r["is_sale_week"] == "True")
    norm_n = sum(1 for r in reviews if r["is_sale_week"] == "False")

    complaint_rows = [g for g in gt_rows if g["expected_category"] in TAXONOMY]
    cat_dist = Counter(g["expected_category"] for g in gt_rows)
    gt_per_rev = Counter(g["review_id"] for g in gt_rows)
    multi_n = sum(1 for c in gt_per_rev.values() if c > 1)
    human_n = len({g["review_id"] for g in gt_rows if g["requires_human_review"] == "True"})

    pii_pattern = re.compile(r"(\b9\d{9}\b|PM-ORD-\d+|@example\.(in|com))")
    pii_n = sum(1 for r in reviews if pii_pattern.search(r["review_text"]))

    del_sale = sum(1 for g in gt_rows if g["is_delivery_complaint"] == "True" and g["is_sale_week"] == "True")
    del_norm = sum(1 for g in gt_rows if g["is_delivery_complaint"] == "True" and g["is_sale_week"] == "False")

    print("\n=== PIXELMART PHASE 2 DATASET SUMMARY (COMPUTED FROM CSV) ===")
    print(f"Total reviews:                        {len(reviews)}")
    print(f"Unique review IDs:                    {len({r['review_id'] for r in reviews})}")
    print(f"Total ground-truth records:           {len(gt_rows)} (valid complaints: {len(complaint_rows)})")
    print(f"Length breakdown (short/med/long):    {short_n} / {med_n} / {long_n}")
    print(f"Sale-week vs. normal-week reviews:    {sale_n} / {norm_n}")
    print(f"Delivery complaints (sale / normal):  {del_sale + del_norm} ({del_sale} sale / {del_norm} normal)")
    print(f"Multi-complaint reviews:              {multi_n}")
    print(f"Reviews requiring human review:       {human_n}")
    print(f"Reviews containing synthetic PII:     {pii_n}")
    print("Category distribution (ground truth):")
    for cat, cnt in sorted(cat_dist.items()):
        print(f"  - {cat}: {cnt}")


def main() -> None:
    reviews, ground_truth = generate_dataset()

    review_fields = [
        "review_id", "review_date", "customer_id", "product_name",
        "product_category", "rating", "review_text", "sentiment",
        "is_sale_week", "sale_event", "order_id",
    ]
    gt_fields = [
        "review_id", "expected_category", "expected_subcategory",
        "expected_complaint", "evidence_text", "expected_sentiment",
        "is_delivery_complaint", "is_sale_week", "requires_human_review",
    ]

    write_csv(REVIEWS_CSV, review_fields, reviews)
    write_csv(GROUND_TRUTH_CSV, gt_fields, ground_truth)

    all_ok, checks = validate_datasets()
    print("=== DATA QUALITY VALIDATION ===")
    for line in checks:
        print(line)

    print_summary()

    if not all_ok:
        raise SystemExit("Validation failed. Please fix errors before proceeding.")


if __name__ == "__main__":
    main()

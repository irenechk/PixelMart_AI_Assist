# Productivity Comparison Report — Phase 8.1 (Partial: 5/10 Gemini Reviews Measured)

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Manual Baseline:** 10 reviews ([manual_baseline_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/manual_baseline_log.csv))  
**Gemini Batch 2:** 5 of 10 reviews ([ai_assisted_measurement_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/ai_assisted_measurement_log.csv))  
**Date Recorded:** `2026-12-05` | **Model Label:** `Auto (Gemini-selected model; exact underlying model not displayed)` | **Prompt Version:** `v1.0`

> [!IMPORTANT]
> **Scope & Timing Caveat:**  
> Only **5 of 10** reviews (`PM-REV-0002`, `0003`, `0007`, `0009`, `0010`) have been executed in Gemini (`PM-REV-0014`, `0021`, `0047`, `0067`, `0097` remain **`NOT_RUN`**). Gemini timings are **stage-processing sums** (Cleaning + Classification + Extraction) recorded to the **nearest minute**, **not** continuous wall-clock time, and **exclude** unmeasured human verification time.

---

## 1. Manual Baseline Summary (All 10 Reviews)

- **Total manual time (10 reviews):** `410` seconds (`6 min 50 sec`)
- **Average manual time (10 reviews):** `41.0` seconds/review
- **Manual complaint-level quality (10 reviews):** `19/19` complaint pairs (`Precision = 100.0%`, `Recall = 100.0%`, `F1 = 100.0%`), with **1 special-label mismatch** on `PM-REV-0021` (predicted `NO_COMPLAINT` vs. ground truth `OTHER_OR_UNCLEAR / Insufficient Evidence`).

---

## 2. Common 5-Review Time Comparison (`PM-REV-0002`, `0003`, `0007`, `0009`, `0010`)

To ensure a fair comparison, only the **5 common reviews** executed in both modes are compared below:

| Review ID | Manual Time (sec) | Gemini Cleaning (sec) | Gemini Classification (sec) | Gemini Extraction (sec) | Gemini Total Stage Time (sec) | Time Saved (`Manual - Gemini`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `PM-REV-0002` | 65 | 120 | 60 | 180 | 360 | **-295 sec** |
| `PM-REV-0003` | 23 | 60 | 60 | 60 | 180 | **-157 sec** |
| `PM-REV-0007` | 40 | 120 | 60 | 60 | 240 | **-200 sec** |
| `PM-REV-0009` | 42 | 60 | 60 | 120 | 240 | **-198 sec** |
| `PM-REV-0010` | 45 | 60 | 60 | 60 | 180 | **-135 sec** |
| **Common-5 Total** | **215 sec** | **420 sec** | **300 sec** | **480 sec** | **1,200 sec** | **-985 sec** |
| **Common-5 Average** | **43.0 sec** | **84.0 sec** | **60.0 sec** | **96.0 sec** | **240.0 sec** | **-197.0 sec** |

### Before-and-After Summary Table (`n = 5` Common Reviews)

| Metric | Manual Baseline (`n=5`) | Gemini Batch 2 (`Auto`, `v1.0`, `n=5`) |
| :--- | :---: | :---: |
| **Manual analysis time** | `215` sec (`43.0` sec/review) | N/A |
| **Measured AI stage-processing time** | N/A | `1,200` sec (`240.0` sec/review; nearest-minute sum) |
| **Human verification time** | N/A | *Not measured (blank)* |
| **Total AI-assisted time** | N/A | `>= 1,200` sec *(excludes unmeasured verification)* |
| **Time saved (`Manual - AI`)** | — | **`-985` seconds** *(negative savings)* |
| **Percentage time saved (`(Saved / Manual) * 100`)** | — | **`-458.14%`** *(AI stage-by-stage took `5.58x` longer)* |
| **Exact review-level label match** | `5 / 5` (`100.0%`) | `5 / 5` (`100.0%`) |
| **Complaint-level Precision / Recall / F1 (`n=10` pairs)** | `100.0% / 100.0% / 100.0%` | `100.0% / 100.0% / 100.0%` |
| **Correction count** | `0` | *Not measured (blank)* |

**Interpretation:** Manual stage-by-stage prompting in the Gemini web UI (3 separate prompts per review, copy-pasting inputs/outputs, rounded to the nearest minute) took **985 seconds longer** than reading and classifying the 5 reviews manually. This honest negative time-saving result shows that **web-UI manual prompt chaining per review is slower than human reading**; automated batch API execution would be needed to achieve time savings at scale.

---

## 3. Quality Metrics & Special-Label Treatment (`n = 5` Gemini Reviews)

- **Complaint-Level Metrics (excluding `NO_COMPLAINT` & `OTHER_OR_UNCLEAR`):**
  - Correct complaint pairs (`TP`): **10** (`PM-REV-0002`: 4, `0007`: 2, `0009`: 2, `0010`: 2)
  - Incorrect (`FP`): **0** | Missed (`FN`): **0**
  - **Precision:** `10 / 10 = 100.0%` | **Recall:** `10 / 10 = 100.0%` | **F1:** `100.0%`
- **Special Tag (`PM-REV-0003`):** Correctly classified as `NO_COMPLAINT` (excluded from complaint instance count).
- **Human-Review Oversight (`PM-REV-0010`):** Gemini proactively set `requires_human_review: true` due to the product-vs-defect mismatch (*Nike Gym Duffel Bag* vs. *motor malfunction*).

---

## 4. Execution Deviations & Limitations
1. **`PM-REV-0002` Pre-Masked PII:** Sensitive identifiers were manually pre-masked before submitting Stage 1 to Gemini, so this run does not independently prove Gemini's raw PII detection on `PM-REV-0002`.
2. **`PM-REV-0002`, `0007`, `0010` Metadata Placeholder:** Stage 3 output did not populate the review metadata placeholder as intended (recorded as an execution deviation; raw outputs unaltered).
3. **`PM-REV-0002` Wording Escalation (`ISS-GEM-001`):** Gemini used *"extortion"* in extraction where the source text only stated *"demanded extra cash"*.
4. **Incomplete Sample (`5/10`):** Reviews `PM-REV-0014`, `0021`, `0047`, `0067`, and `0097` remain `NOT_RUN` in Gemini, and `human_review_time_seconds` / `correction_count` were not measured.

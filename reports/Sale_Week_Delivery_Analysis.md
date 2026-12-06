# Sale-Week Delivery Complaints Analysis (Business Question)

**Business Question:** *"Which delivery complaints rise during sale weeks?"*  
**Dataset:** Complete 120-review synthetic dataset (`59` sale-week reviews, `61` normal-week reviews)  
**Data Table:** [outputs/Sale_Week_Delivery_Analysis.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/outputs/Sale_Week_Delivery_Analysis.csv)

> [!IMPORTANT]
> **Synthetic Data Disclosure:** All figures below are computed from the **synthetic 120-review dataset** created for this college case study. They do **not** represent actual PixelMart business records.

---

## 1. Delivery Subcategory Rates (Sale Week vs. Normal Week)

| Delivery Subcategory | Sale-Week Unique (`n=59`) | Normal-Week Unique (`n=61`) | Sale-Week Rate | Normal-Week Rate | Diff (pp) | % Increase |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Damaged Delivery** | 10 | 3 | 16.95% | 4.92% | **+12.03 pp** | +244.51% |
| **Tracking Not Updated** | 9 | 2 | 15.25% | 3.28% | **+11.97 pp** | +364.94% |
| **Failed Delivery** | 7 | 2 | 11.86% | 3.28% | **+8.58 pp** | +261.59% |
| **Missing Package** | 6 | 1 | 10.17% | 1.64% | **+8.53 pp** | +520.12% |
| **Delayed Dispatch** | 8 | 4 | 13.56% | 6.56% | **+7.00 pp** | +106.71% |
| **Delivery Partner Behaviour** | 9 | 6 | 15.25% | 9.84% | **+5.41 pp** | +54.98% |
| **Late Delivery** | 5 | 2 | 8.47% | 3.28% | **+5.19 pp** | +158.23% |
| **Incorrect Delivery Address** | 8 | 7 | 13.56% | 11.48% | **+2.08 pp** | +18.12% |

---

## 2. Key Findings (Synthetic Dataset)

1. **Largest Absolute Rate Rises (Percentage Points):** `Damaged Delivery` (**+12.03 pp**, from 4.92% to 16.95%) and `Tracking Not Updated` (**+11.97 pp**, from 3.28% to 15.25%) show the sharpest increases during sale weeks.
2. **Highest Relative Increases:** `Missing Package` (+520.12%, albeit on a small normal-week base of `1/61`), `Tracking Not Updated` (+364.94%), and `Failed Delivery` (+261.59%) rise steeply when normalized by period review volume.
3. **Smallest Change:** `Incorrect Delivery Address` shows the smallest difference (+2.08 pp), as address errors occur at a relatively steady baseline rate across both periods.

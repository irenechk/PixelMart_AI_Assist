# Phase 8.2 Comparison Report (`v1.0` vs. `v1.1` vs. `v1.2`)

**Sample:** 5 common reviews (`PM-REV-0002`, `0003`, `0007`, `0009`, `0010`) | **Reference:** `data/ground_truth.csv`  
**Comparison Table:** [evidence/productivity/phase8_2_comparison.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/productivity/phase8_2_comparison.csv)

---

## 1. Controlled Comparison Table

| Version | Workflow | Execution Mode | Submissions | Total Time (sec) | Avg / Review | Time Saved vs. `v1.0` | % Time Saved | Precision / Recall / F1 | JSON Validation | Status |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`v1.0`** | 3 separate prompts/review | Live Gemini (Web UI) | `15` | `1,200` | `240.0` | `0` | `0.0%` | `100% / 100% / 100%` | `100%` (`15/15`) | **EXECUTED_BASELINE** |
| **`v1.1`** | 1 request/review (3 stages) | Live Gemini (Web UI) | `5` | `480` | `96.0` | `720` | `60.0%` | `100% / 100% / 100%` | `100%` (`5/5`) | **EXECUTED_PASS** |
| **`v1.2`** | 1 request for 5 reviews | Live Gemini (Web UI) | **`1`** | **`240`** | **`48.0`** | **`960`** | **`80.0%`** | **`100% / 100% / 100%`** | **`100%` (`1/1` batch)** | **EXECUTED_PASS** |
| `v1.1_mock` | 1 request/review (3 stages) | Mock Demonstration | `5` | N/A | N/A | N/A | N/A | `100% / 100% / 100%` | `100%` (`5/5`) | `EXECUTED_MOCK_DEMO` |
| `v1.2_mock` | 1 request for 5 reviews | Mock Demonstration | `1` | N/A | N/A | N/A | N/A | `100% / 100% / 100%` | `100%` (`1/1` batch) | `EXECUTED_MOCK_DEMO` |

---

## 2. Verified Findings & Limitations
- **Iteration 1 (`v1.1`) vs. `v1.0`:** `60.0%` processing-time reduction (`1,200s → 480s`) and `66.7%` fewer submissions (`15 → 5`), with `10/10` accuracy.
- **Iteration 2 (`v1.2`) vs. `v1.0` and `v1.1`:**
  - **`80.0%` processing-time reduction vs. `v1.0`** (`1,200s → 240s`) and **`93.3%` fewer submissions** (`15 → 1`).
  - **`50.0%` processing-time reduction vs. `v1.1`** (`480s → 240s`) and **`80.0%` fewer submissions** (`5 → 1`).
  - Maintained `10/10` complaint pairs, `NO_COMPLAINT` (`PM-REV-0003`), PII masking (`PM-REV-0002`), `requires_human_review=true` (`PM-REV-0010`), and `0` cross-review contamination.
- **Honest Caveats:**
  - **Human verification time was NOT measured** in `v1.0`, `v1.1`, or `v1.2`; therefore, no human verification time savings are claimed.
  - Compared with the manual human baseline (`215`s for the same 5 reviews), `v1.2` AI processing (`240`s) is nearly comparable (`48.0`s/review vs. `43.0`s/review), showing that batching eliminates almost all web-UI submission overhead—while automated API batching would be needed for 10,000 monthly reviews.
  - A 5-review test does not prove production performance on 10,000 monthly reviews.

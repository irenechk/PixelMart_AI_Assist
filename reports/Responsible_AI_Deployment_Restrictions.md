# Responsible AI Deployment Restrictions — PixelMart

**Case Study:** No. 64 — PixelMart (E-commerce) – Customer Review Insight and Reply Assistant (Variant D)  
**Effective Scope:** Post-Phase 7 Acceptance Audit

---

## 1. Enforced Governance Decisions

| Context | Decision | Enforcement & Evidence |
| :--- | :---: | :--- |
| **1. Academic Demonstration (Synthetic Data Only)** | **CONDITIONAL GO** | Allowed only with synthetic data (`data/synthetic_reviews.csv`), explicit `mock_demonstration` / `synthetic_test_data` labels, and `requires_human_approval=True` preserved. |
| **2. Real Customer Data Deployment** | **NO-GO** | Blocked until NER-based PII scrubbing, paid/enterprise zero-training API agreements, full 36-review + 10-run live LLM benchmarks, and security/legal sign-off are completed. |
| **3. Automatic Publication of AI Replies** | **NO-GO** | No auto-publish or email/API sending code exists in `src/process_reviews.py`; `src/json_validator.py` rejects any reply with `requires_human_approval != true`. |
| **4. Human-in-the-Loop (HITL) Oversight** | **MANDATORY** | Every reply draft (`90/90` in `outputs/reply_drafts.csv`) requires human verification of factual accuracy, tone, PII absence, and business promises before sending. |

---

## 2. Human Reviewer Responsibilities (Mandatory Before Sending Any Reply)

1. **Factual & Order Verification:** Check internal PixelMart order tracking, courier status, or payment/refund ARN against the customer's real order record.
2. **Promise & Policy Check:** Confirm no unapproved refund timelines, compensation vouchers, or guaranteed delivery dates appear in the reply (enforced programmatically for known phrases by `UNSUPPORTED_PROMISE_RE` in `src/json_validator.py`).
3. **Tone & Sensitivity Check:** Ensure the reply is empathetic, non-blaming, and free of legalistic escalations (e.g., `ISS-GEM-001` *"extortion"*).
4. **Privacy Check:** Confirm no unmasked phone numbers, emails, or order IDs appear in public-facing text (`REPLY_PII_RE` in `src/json_validator.py`).
5. **Escalation:** Route `OTHER_OR_UNCLEAR` reviews (`requires_human_review=True`) and semantic anomalies (e.g., `PM-REV-0010`) to Support Team Leads / QA Reviewers.

---

## 3. Technical Limitations (Honest Disclosure)

- **No Technical Input Blocker for Real Data:** The Python pipeline reads whatever CSV is placed at `data/synthetic_reviews.csv`; the synthetic-data restriction is currently an **organizational/process control** documented in `README.md` and `Responsible_AI_Review.md`, not a cryptographic or schema blocker.
- **No Publishing Integration:** `outputs/reply_drafts.csv` only exports drafts; PixelMart's ticketing UI must enforce the HITL approval gate when integrated in production.
- **Regex PII Limits:** Automated regex cleaning in `MockLLMProvider` misses spaced phone numbers (`98765 43210`) and unusual name formats (demonstrated in `test_02_standard_pii_masking_and_unusual_format_flagging`).

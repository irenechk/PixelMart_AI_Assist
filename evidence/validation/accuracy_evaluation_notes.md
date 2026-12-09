# Accuracy Evaluation Notes & Manual Scoring Procedure

1. **Multi-Label Rule:** A multi-complaint review is scored `Correct` only when the predicted set of `(category, subcategory)` pairs equals the complete expected set in `data/ground_truth.csv`, PII is masked, and `requires_human_approval = true` on replies.
2. **Live Model Pending Procedure:** Once genuine ChatGPT and Gemini outputs are collected via [manual_test_procedure.md](../tool-comparison/manual_test_procedure.md), update `chatgpt_status`/`chatgpt_label` and `gemini_status`/`gemini_label` in [reports/Validation_Scores.csv](../../reports/Validation_Scores.csv) and compute live accuracy percentages separately from `Mock Demonstration`.

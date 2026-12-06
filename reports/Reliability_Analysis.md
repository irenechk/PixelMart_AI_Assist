# Validation C — Ten-Run Reliability Analysis

**Prompt Version:** `v1.0` (`prompts/02_classification.txt`)  
**Fixed Test Subset:** 5 reviews (`PM-REV-0002|PM-REV-0004|PM-REV-0008|PM-REV-0011|PM-REV-0013`)  
**Run Log:** [reports/Reliability_Test.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/reports/Reliability_Test.csv) & [evidence/validation/reliability_run_log.csv](file:///Users/irenek/Prompt%20eng./majorp/PixelMart-AI-Assistant/evidence/validation/reliability_run_log.csv)

---

## 1. Results Summary

| Tool / Mode | Runs | Status | Valid JSON | Consistency with Run 1 |
| :--- | :---: | :---: | :---: | :---: |
| **ChatGPT (Live)** | 1–10 | **`NOT_RUN`** | Unverifiable | Unverifiable |
| **Google Gemini (Live)** | 1–10 | **`NOT_RUN`** | Unverifiable | Unverifiable |
| **MockLLMProvider (`Mock Demonstration`)** | 1–10 | **`EXECUTED_MOCK_DEMO`** | 10/10 (`True`) | 10/10 (`True`) |

> [!NOTE]
> `MockLLMProvider` is deterministic by design, so 10/10 consistency in `Mock Demonstration` mode verifies pipeline stability and JSON validation—not stochastic LLM reliability. Live 10-run tests for ChatGPT and Gemini remain **`NOT_RUN`** until executed manually or via API.

## 2. How to Execute Live 10-Run Tests Later
Send the exact same 5 reviews with `prompts/02_classification.txt` (`v1.0`) 10 times without editing the prompt, record raw outputs, timestamp, model name, JSON validity, and label consistency in `reports/Reliability_Test.csv`.

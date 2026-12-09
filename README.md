# PixelMart — Customer Review Insight and Reply Assistant


## 1. About the Project

PixelMart is a prompt-based AI system designed to automate the analysis of e-commerce customer reviews.

The project helps identify customer complaints, classify recurring issues, analyse delivery trends, and generate appropriate customer reply drafts.

It uses a structured four-stage AI workflow combining prompt engineering, Python processing, Excel verification, and Human-in-the-Loop (HITL) approval.

**Key Features:**
- Review cleaning and PII anonymisation.
- Multi-label complaint classification using 4 categories and 21 subcategories.
- Long-review processing through sentence-safe chunking.
- Structured complaint extraction and verification.
- Sale-week vs. normal-week complaint analysis.
- ChatGPT vs. Gemini evaluation.
- Automated complaint ranking and reply drafting.
- Mandatory human approval before customer replies are used.

**Dataset:** 120 synthetic reviews. No real customer records are used.

## 2. Project Structure

```text
PixelMart-AI-Assistant/
│
├── docs/           # Project design documentation
├── diagrams/       # Workflow diagrams
├── src/            # Python source code
├── data/           # Synthetic reviews and ground truth
├── prompts/        # AI prompts and versions
├── outputs/        # Generated pipeline results
├── reports/        # Evaluation and project reports
├── evidence/       # Testing and execution evidence
│
├── Design_Review.md
├── PixelMart_Analysis.xlsx
└── .env.example
```

### Important Documentation

- [Problem Canvas](docs/Problem_Canvas.md)
- [Complaint Taxonomy](docs/Complaint_Taxonomy.md)
- [Workflow Design](docs/Workflow_Design.md)
- [Long Review Processing](docs/Long_Review_Processing.md)
- [Design Decisions](docs/Design_Decisions.md)
- [Workflow Diagram](diagrams/PixelMart_Workflow.mmd)

## 3. Dataset — Phase 2

The project uses two synthetic CSV files:

| File | Description |
|---|---|
| `synthetic_reviews.csv` | 120 unique customer reviews |
| `ground_truth.csv` | 197 complaint-level records |

Dataset characteristics:
- Short, medium, and long reviews (up to 231 words).
- Positive, neutral, and negative sentiments.
- Multi-complaint and ambiguous reviews.
- Fictional PII for anonymisation testing.
- 59 sale-week and 61 normal-week reviews.

**Ground-truth conventions:**
- `NO_COMPLAINT` — Reviews without complaints.
- `OTHER_OR_UNCLEAR` — Reviews with insufficient evidence, requiring human review.

### Reproduce the Dataset

Python 3.10+ required. No third-party packages are needed.

```bash
python3 src/generate_reviews.py
```

Uses a fixed random seed (`SEED = 42`) for deterministic generation.

## 4. Python Pipeline & Excel — Phase 4

### Run the Pipeline

Local demonstration mode does not require an API key.

```bash
python3 src/process_reviews.py --batch-size 25 --provider mock

python3 src/validate_results.py

.venv/bin/python src/spreadsheet_generator.py
```

Optional live providers:
- OpenAI (`openai`)
- Gemini (`gemini`)

Configure API credentials using environment variables documented in `.env.example`.

### Generated Outputs

The `outputs/` directory contains:

- `cleaned_reviews.csv`
- `chunk_results.jsonl`
- `classified_reviews.csv`
- `extracted_complaints.csv`
- `ai_counts.json`
- `verified_counts.csv`
- `ranked_complaints.csv`
- `reply_drafts.csv`
- `processing_log.csv`

**Excel Workbook:** `PixelMart_Analysis.xlsx`

- 16 worksheets.
- 192/192 cached formula values.
- COUNTIF and COUNTIFS verification.
- Frozen headers and auto-filters.
- Pipeline and Phase 6 validation results.

## 5. Phase Completion Status

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Problem definition and system design | COMPLETE |
| Phase 2 | Synthetic dataset and ground truth | COMPLETE |
| Phase 4 | Python pipeline and Excel integration | COMPLETE |
| Phase 6 | Validation, accuracy and reliability | COMPLETE* |
| Phase 7 | Responsible AI review | COMPLETE |
| Phase 8.1 | Productivity measurement baseline | READY FOR MANUAL MEASUREMENT |
| Phase 8.2 | Controlled prompt improvement iterations | COMPLETE |
| Phase 8.3 | Rubric evaluation and final submission | COMPLETE |

*Phase 6 programmatic, spreadsheet, and Batch 01 manual comparison evidence is complete. Remaining 31 live comparison reviews and 10 live reliability runs are `NOT_RUN`.*

### Phase 6 — Validation

```bash
python3 -m unittest discover -s tests -v

python3 src/validate_results.py

python3 src/run_phase6_validation.py
```

Results:
- Unit tests: 11/11 passing.
- Output validation: 6/6 passing.

[Phase 6 Completion Report](reports/Phase_6_Final_Completion_Report.md)

### Phase 7 — Responsible AI

Audit covers:
- Bias and fairness.
- Privacy and data protection.
- Copyright and IP.
- Transparency and disclosure.
- Human oversight.
- Risk assessment and deployment decisions.

[Responsible AI Review](reports/Responsible_AI_Review.md)

[Phase 7 Completion Review](reports/Phase_7_Completion_Review.md)

### Phase 8.1 — Productivity Measurement

Establishes the manual baseline and AI-assisted measurement framework.

- [Measurement Protocol](reports/Productivity_Measurement_Protocol.md)
- [Comparison Template](reports/Productivity_Comparison_Template.md)
- [Test Sample](evidence/productivity/productivity_test_sample.csv)
- [Manual Baseline Log](evidence/productivity/manual_baseline_log.csv)
- [AI-Assisted Measurement Log](evidence/productivity/ai_assisted_measurement_log.csv)

### Phase 8.2 — Prompt Improvement Iterations

Two live Gemini prompt improvements were evaluated:

| Version | Approach | Time Reduction vs. v1.0 |
|---|---|---:|
| v1.0 | Three-stage per review | Baseline |
| v1.1 | Single-request chain | 60.0% |
| v1.2 | Five-review batch prompt | 80.0% |

Both improved versions maintained 10/10 complaint-pair accuracy in the measured sample.

- [v1.1 Prompt](prompts/versions/07_single_request_chain_v1.1.txt)
- [v1.2 Prompt](prompts/versions/08_multi_review_batch_v1.2.txt)
- [Manual Execution Guide](evidence/productivity/phase8_2_manual_execution_guide.md)
- [Comparison Report](reports/Phase_8_2_Comparison.md)

### Phase 8.3 — Final Submission

- [Final Project PDF](reports/PixelMart_Final_Report.pdf)
- [Rubric Evaluation](reports/Rubric_Evaluation.md)
- [Project Reflection](reports/Project_Reflection.md)
- [Demo & Viva Guide](reports/Demo_and_Viva_Guide.md)

**Rubric Result:** 6 Met, 2 Partially Met (due to remaining NOT_RUN live comparison cases).

## 6. Key Results 

**Key Results:**
- 120 synthetic reviews processed.
- 197 ground-truth complaint-level records.
- 21/21 subcategories matched in pipeline verification.
- 16-sheet Excel workbook with 192 formulas.
- 10/10 complaint-pair accuracy across measured Gemini prompt iterations.
- 80% reduction in AI processing time with v1.2 compared with v1.0.
- Human approval required for all generated reply drafts.


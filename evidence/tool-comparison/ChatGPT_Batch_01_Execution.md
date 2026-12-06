# ChatGPT Manual Execution — Batch 1

**Execution date:** 2026-12-05  
**Tool:** ChatGPT  
**Model label:** GPT-6  
**Prompt library:** v1.0  
**Reviews:** PM-REV-0002, PM-REV-0003, PM-REV-0007, PM-REV-0009, PM-REV-0010

## Scope

For these five reviews, the cleaning, classification, and extraction prompts were executed in this ChatGPT conversation. Outputs are preserved in `chatgpt_outputs.jsonl`.

- PM-REV-0002: order ID, customer name and phone masked before downstream processing.
- PM-REV-0003: correctly identified as `NO_COMPLAINT`.
- PM-REV-0007: two distinct delivery complaints identified.
- PM-REV-0009: two distinct return/support complaints identified.
- PM-REV-0010: delayed dispatch and defective/non-functional item identified.

## Scoring

All five predicted category/subcategory sets matched the corresponding ground-truth sets, and the cited evidence was present verbatim in the cleaned text.

| Review ID | Expected labels | ChatGPT labels | Score |
|---|---:|---:|---|
| PM-REV-0002 | 4 | 4 | Correct |
| PM-REV-0003 | No complaint | No complaint | Correct |
| PM-REV-0007 | 2 | 2 | Correct |
| PM-REV-0009 | 2 | 2 | Correct |
| PM-REV-0010 | 2 | 2 | Correct |

**Batch result: 5/5 Correct (100%)** for this small, initial batch only. This is not the final 36-review comparison and must not be presented as a representative overall benchmark.

## Timing and limitations

Exact wall-clock latency was not independently measured, so `execution_time_sec` remains blank in the timing log. This batch records the model label shown for the current ChatGPT model as GPT-6. Gemini has not yet been run on this batch. Reliability testing is also pending.

## Next step

Run the same five review IDs through Gemini with the same v1.0 prompts and the same stage inputs. Continue with the remaining 31 reviews only after this first batch is recorded.

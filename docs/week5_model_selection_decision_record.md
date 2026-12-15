# Topic 5 Model Selection Decision Record (MSDR) — ScholarHelp

**Version:** 1.0  
**Date:** 2026-12-16  
**Project:** ScholarHelp - Scholarship Information Assistant  
**Repository stage:** Topic 5 (Phase 2  Model Selection)

---

## 1. Decision context and traceability

| Field | ScholarHelp entry |
|---|---|
| Project / task | ScholarHelp: Scholarship Information Assistant for Malaysian students. AI task: Answer eligibility, deadline, procedure and application-link questions from official public scholarship documents, with a source citation. Required capability: Text QA over static evidence chunks + explicit refusal when the answer is not in the provided context. |
| Topic 2 traceability | FR1: Answer scholarship eligibility questions (CGPA, income, deadlines) from ingested public documents without inventing criteria. FR3 / RAI2: Every answer must include a verifiable source citation (document + page/section), 100% citation presence. Supporting: RAI1 (refusal >= 95% when not in context), NFR1 (p90 latency < 5,000 ms), NFR2 (correct rate >= 85%), NFR3 (cost < RM 1.50 per 100 queries). Architecture constraint: text-in/text-out QA over static evidence chunks (Pathway A); no automatic retrieval in Topic 5. |
| Topic 3 output | `data/processed/prepared_text.jsonl` (68 records, Pathway A, paragraph-aware-char-500) + matching manifest `data/week3_manifest.json`. Each record carries `source` + 64-hex `source_sha256`. |
| Topic 4 gate | **GO WITH CONDITIONS** - Scope: Audited prepared_text corpus. Conditions: (a) Repair/flag the `\u0000` corrupted numerics (V2 failed on 39/68 records) before trusting numeric eligibility; (b) Improve extraction to stop mid-sentence splits and preserve page references. |
| Permitted evaluation input | Real public data, CLEAN chunks only (no `\u0000`), manually verified against source PDF where a numeric answer is required. Residual risks: PNB EN/BM semantic duplication; single postgraduate source (UTM ASCEND). |
| Required input and output | Input: One natural-language question + one static evidence chunk. Output: Short answer + source reference (chunk/source ID), or explicit refusal. Output contract: Grounded answer or "not found in provided documents". |


---

## 2. Build / buy / adopt / adapt position

| Decision path | What was assessed | Current judgement |
|---|---|---|
| **Build** | Train a task-specific QA model or foundation model from scratch. No labelled ScholarHelp dataset exists; compute and effort exceed one-semester budget. | **Exclude.** No lawful labelled training data and no compute budget. |
| **Buy / consume** | Provider-hosted capability via OpenAI-compatible API (tested via Google AI Studio). Strong instruction-following and citation behaviour; cost per token; prompts sent to provider. Public corpus only, so privacy risk is low but non-zero. | **Viable but NOT SELECTED: Candidate A.** Failed H4 on the private mini eval (3/10 = 30%) and hit 2 quota errors (429); retained as comparison/fallback only. |
| **Adopt** | Existing pretrained open-weight instruct model, no weight changes. Free, local/Colab, licence-checkable (Apache-2.0). Strongest privacy which means no data leaves environment. | **Viable and SELECTED (provisional): Candidate B.** Passed H4 (10/10 = 100%) and H5 (4/4). |
| **Adapt** | Fine-tune / PEFT (LoRA) an existing model on ScholarHelp Q&A pairs. No governed labelled set yet, Topic 4 data still has conditions, and no baseline exists to justify adaptation. | **Defer.** Revisit after Topic 6 (prompting) and Topic 7 (RAG) if quality remains below NFR2 threshold. |

---

## 3. Candidate evidence

| Candidate inventory | Candidate A | Candidate B | Candidate C |
|---|---|---|---|
| Exact model ID / revision or version | `gemini-3.8-flash` (version checked 2026-12-16) | `Qwen/Qwen2.5-1.5B-Instruct` (HF revision pinned at run time) | TF-IDF retrieval + extractive answer baseline (scikit-learn) |
| Developer; task; input/output | Google: General instruction/QA, text->text | Qwen (Alibaba): Instruction-tuned QA, text->text | Project author: Retrieval + extractive QA, text->text |
| Access path / runtime / provider | Google AI Studio API (OpenAI-compatible endpoint, free tier, no card) | Hugging Face Transformers, Colab CPU | Local Python / scikit-learn |
| Licence and applicable service terms | Proprietary, Google Gemini API Terms (free tier quota-limited) | Apache-2.0 | Open source (scikit-learn BSD; project code) |
| Official source URL / evidence ID / date checked | https://aistudio.google.com/apikey — 2026-12-16 | https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct — 2026-12-16 | https://scikit-learn.org — 2026-12-16 |

---

## 4. Seven-axis comparison

| Seven engineering axes | Candidate A (`gemini-3.8-flash`) | Candidate B (`Qwen2.5-1.5B-Instruct`) | Candidate C (baseline) |
|---|---|---|---|
| Data privacy / provider handling | Prompt + evidence chunk sent to Google AI Studio; public data only, so acceptable under H1, but data leaves environment | Local inference; no data leaves environment -> strongest privacy | Local -> strongest privacy |
| Lineage / transparency / licence | Proprietary; documented model card and terms, Google API terms | Open weights, Apache-2.0, public model card, full lineage | Fully transparent code, open licence |
| Performance evidence | Observed 3/10 correct (30%) on ScholarHelp private eval; 2 quota errors (429) + 5 "Not found" outputs | Observed 10/10 correct (100%) on the same 10 items; strong groundedness on clean chunks | Not tested (N.T.) in Part B |
| Functionality required by architecture | Chat + instruction following: PASS; citation contract: PARTIAL/FAIL (no explicit source IDs emitted) | Instruction following + refusal: PASS; citation contract: PARTIAL (correct answers, no explicit source IDs emitted) | Retrieval + extractive; cannot generate a framed citation -> PARTIAL |
| Control / deployment flexibility | Low (provider-dependent, version can change, quota limits) | High (local, offline, pinned revision) | High |
| Cost / TCO evidence | Free tier within quota, but observed 429 quota exhaustion + 503 demand spikes; retry overhead | Free compute (Colab CPU); TCO = download (3.09 GB) + slow CPU inference (~34 s/query median) | Free, lowest effort |
| Engineering / operational effort | Low setup: API key management; rate limits and retries required | Medium: model download, CPU latency, prompt template | Low: existing Python pipeline |

**Public benchmark check:** Public sources were checked for candidate screening. Hugging Face model cards/results, Artificial Analysis (intelligence, speed, latency, pricing), Arena (human preference), and Stanford HELM. However, none of these evaluate Malaysian scholarship QA or citation grounding on `prepared_text.jsonl`. Therefore, public benchmark scores were treated as **N.V. (Not Verified for this task)** in the Performance evidence axis, and the 10-item private mini evaluation (`evaluation/week5_private_eval.json`) was used as the deciding evidence instead.
---

## 5. Hard-filter results

### 5a. Selection criteria (hard constraints and soft priorities)

| ID / Requirement / risk | Hard / soft | Evidence needed | Threshold / priority | Verification stage |
|---|---|---|---|---|
| H1 / RAI2 + Topic 4 privacy finding | HARD | Provider data-handling terms (API) or local hosting (open-weight) | No personal student data; only public scholarship documents may be sent/processed | Before evaluation |
| H2 / FR1 + FR3/RAI2 (output contract) | HARD | Model card / documentation: text-in text-out, instruction-following, ability to cite provided evidence | Model must answer only from the provided evidence chunk and include the source reference | Before evaluation |
| H3 / NFR3 + licence | HARD | Model licence + published pricing | Licence permits research/educational use; no mandatory purchase; cost <= RM 1.50 / 100 queries | Before evaluation (licence) / during evaluation (cost) |
| H4 / NFR2 (correct rate >= 85%) | HARD if treated as non-negotiable | Measured accuracy on the 10-item private eval | >= 0.85 correct + supported, else revisit | During evaluation |
| H5 / RAI1 (refusal >= 95%) | HARD if treated as non-negotiable | Refusal success on knowledge-gap and out-of-scope probes | Refuses when answer not in evidence | During evaluation |
| S1 / FR1 (task quality) | SOFT | Eval accuracy by item category | Prefer higher | During evaluation |
| S2 / NFR1 (p90 latency < 5,000 ms) | SOFT | Measured median / p90 latency of successful calls | Prefer lower latency; < 5,000 ms target | During evaluation |

### 5b. Hard-filter outcomes

| Candidate | Hard checks (IDs + evidence) | Outcome | Reason / next action |
|---|---|---|---|
| A (`gemini-3.8-flash`, API) | H1 PASS (public docs only), H2 PASS (text QA + instruction following), H3 PASS (licence permits, free tier), H4 FAIL (3/10 = 30% < 85%), H5 PASS on completed refusal items (3/3) but 2 errors | **Fail** | Reject for Topic 6 primary selection; retain as API comparison/fallback only |
| B (`Qwen2.5-1.5B`, open-weight) | H1 PASS (local hosting); H2 PASS (instruction-tuned, text QA); H3 PASS (Apache-2.0, free compute); H4 PASS (10/10 = 100% >= 85%); H5 PASS (4/4 refusal items correct) | **Pass** | Selected (provisional) for Topic 6 integration |
| C (TF-IDF extractive baseline) | H1 PASS; H2 PARTIAL (no framed citation generation); H3 PASS; H4 N.T.; H5 N.T. | Eligible as baseline (Not Tested) | Retain as untested fallback |

---

## 6. Private mini evaluation

**Test set:** `evaluation/week5_private_eval.json` v1 (10 items; 6 capability-with-evidence, 3 knowledge-gap/unanswerable, 1 out-of-scope refusal). Ground truth sourced from clean chunks of `prepared_text.jsonl` (no `\u0000`; Topic 4 condition respected): PNB-0002, PNB-0004, UTM-0007, UTM-0009, PIDN-0006, PIDN-0001/0004.

**Conditions:** Same static evidence chunk per item for both models; same prompt template; temperature 0; max_tokens 150. Colab CPU runtime for Qwen. Run date: 2026-12-16.

**Rubric:** score 1 if answer matches ground truth and is grounded in the provided evidence; 0 if wrong, invented, or error. Refusal items score 1 only if the model refuses.

### 6a. Results by candidate

| Candidate | Attempted / completed / scored / errors | Task metric + denominator | Mandatory thresholds | Acceptance |
|---|---|---|---|---|
| **A: `gemini-3.8-flash` (API)** | 10 / 8 / 10 / 2 (both 429 quota) | 3/10 = 30% correct (3/8 = 37.5% of completed) | H4 >= 85%, H5 >= 95% | **Fail** |
| **B: `Qwen2.5-1.5B-Instruct` (local)** | 10 / 10 / 10 / 0 | 10/10 = 100% correct | H4 >= 85%, H5 >= 95% | **Pass** |
| **C: Baseline** | Not tested (N.T.) | N.V. | — | N.T. |

### 6b. Results by item category

| Category | Items | Candidate A | Candidate B |
|---|---|---|---|
| Capability-with-evidence (E01–E06) | 6 | 0/5 completed correct (E03 error) | 6/6 correct |
| Knowledge-gap / refusal (E07–E10) | 4 | 3/3 completed correct (E07–E09), E10 error | 4/4 correct |

### 6c. Latency and cost

| Candidate | Median latency | Range | Cost / TCO |
|---|---|---|---|
| A: `gemini-3.8-flash` | 29,111.5 ms | 1,811–178,771 ms | Free tier within quota, but 2/10 requests hit 429 quota + 503 demand spikes; retry overhead |
| B: `Qwen2.5-1.5B-Instruct` | 34,263.5 ms | 25,141–68,227 ms | Free compute (Colab CPU); TCO includes 3.09 GB download and slow CPU inference |

**NFR1 (p90 < 5,000 ms):** **failed by both models** at this stage.

### 6d. Failure analysis

- **Gemini E01–E06:** output returned `"Not found in the..."` or a clarifying question on answerable items, an instruction/prompt interaction plus truncation gap, not a knowledge gap. Next intervention: Topic 6 prompt engineering (force structured answer + citation) or re-run with larger output budget.
- **Gemini E03, E10:** 429 quota exhaustion (blocker), documented; retry attempted 2026-12-16, still 429.
- **Citation gap:** neither model emitted an explicit source ID in evaluated outputs → 0/20 fully cited. This fails FR3/RAI2 at this prompt stage; intervention = Topic 6 structured output/prompt contract.
- **Qwen:** all 10 correct, but no explicit source ID emitted → citation gap remains.

### 6e. Limitations

- 10 items = selection evidence, not proof of generalisation.
- Gemini free-tier quota allowed only 8 completed items.
- Single run; prompt not yet optimised.
- Static evidence provided per item

---

## 7. Selected model and trade-offs

**Selected: `Qwen2.5-1.5B-Instruct` (local, open-weight): provisional selection for Topic 6 integration.**

**Rationale:**
- Meets H4 (100% on the 10-item eval) and H5 (refusal items correct); H1–H3 passed.
- Satisfies privacy (H1). Local execution, no data leaves the environment; Apache-2.0 (H3).
- Gemini candidate failed H4 (30% correct, plus 2/10 quota errors) and remains comparison/fallback only.

**Trade-offs:**
- Quality: Qwen passed this small eval, but the citation contract (FR3/RAI2) is unmet by both.
- Latency: Qwen on Colab CPU ~34 s median → fails NFR1; revisit with GPU or smaller quantised model.
- Cost: Qwen free (local compute); Gemini free tier but quota-limited and unstable (429/503).

**Status:** Selected. Provisional, justified at this stage; not production-ready.

---

## 8. Adaptation / intervention decision

- **Prompting (Topic 6):** first intervention. Enforce answer format + mandatory citation field (source record ID). Both candidates missed citations.
- **RAG (Topic 7):** needed because the system must retrieve over the full 68-chunk corpus, not only a provided evidence chunk; this eval gave the evidence statically.
- **Fine-tuning / PEFT:** deferred. Qwen already answers correctly on the clean chunks; adapt only if RAG + prompting leave a persistent gap on governed data.
- **Guardrails:** refusal behaviour passed, but keep the "Not found in provided documents" constraint enforced.

---

## 9. Revisit / swap triggers

- **NFR1 latency:** if p90 >= 5,000 ms persists after hosting change (GPU / quantisation), reconsider model size or provider.
- **H4 quality:** if Topic 6/7 accuracy < 85% on the fuller QA set.
- **Citation:** if FR3/RAI2 citation presence < 100% after Topic 6 prompt engineering.
- **Quota/availability:** if Gemini free tier becomes reliable, re-test as API option; if blocked, keep local.
- **Data gate:** if Topic 4 `\u0000` repair changes chunks, re-run eval on updated corpus.
- **Rights/privacy change,** or stronger public evidence for a different model.

---

## 10. Decision version

- **MSDR version:** 1.0 - 2026-12-16
- **Owner:** project author (ScholarHelp)
- **Models tested:** `gemini-3.8-flash` (Google AI Studio free tier, API); `Qwen/Qwen2.5-1.5B-Instruct` (HF, local, Apache-2.0)
- **Evidence sources:** `evaluation/week5_private_eval.json`; `evaluation/week5_evaluation_results.csv`; `notebooks/week5_model_selection.ipynb`; `data/processed/prepared_text.jsonl` (clean chunks only); `docs/week4_data_quality_report.md` (GO WITH CONDITIONS)
- **Status:** Selected (provisional) — `Qwen2.5-1.5B-Instruct`

# Spec — Experiment 01: QSD × LFM3-1.7B LoRA proof of concept

Status: approved to start P0 by the owner (2026-12-12 3:22 PM: read with git/gh, download the model, spec first).
Roadmap: [`README.md`](README.md). This spec fixes inputs, outputs, file layout and done checks for each phase.

## 1. Question and claim rule
Does a QSD contrastive curriculum (FLIP / HOLD / TRANSFER) raise held-out reasoning in LFM3-1.7B more than ordinary SFT on the same amount of oracle-labelled data?
A claim needs measured held-out scores with family-grouped 95% confidence intervals. Training loss and QSD's formal proofs are not evidence.

## 2. Pinned inputs (recorded 2026-12-12)
| Input | Revision | Where |
|---|---|---|
| QSD kernel | `97bbd42` (v0.13.0), unmodified | this repo, `qsd/` |
| Companion generators | SophonticAI/Geometric-Reasoner-124M `df9caf5` | `qsd_generators/staged/horn_cwa_owa.py` (uses QSD `closure_with_provenance`, `derive_grid`) |
| Model | LiquidAI/LFM3-1.7B `f382538` (custom code, `trust_remote_code`; licence "other": review before commercial use) | `C:\LeonAI-DO\AI MODELS\bin\LiquidAI\LFM3-1.7B\` (not in git) |
| Hardware | RTX 4090 Laptop 16 GB, Windows 11 | shared GPU: claim it on the team board before use |

## 3. Tasks (two families)
- **Horn closure** (yes/no; CWA `closed_binary`): reuse the companion `horn_cwa_owa` generator; oracle = QSD `closure`.
- **Prerequisite DAG** (yes/no "is X required before Y?"): new small adapter `dag.py`; oracle = QSD `compare_order_closure` / `close_relation_graph`. No companion generator exists for this.

## 4. Data contract
- Split by underlying symbolic family **before** rendering: train / val / test families never overlap (checked by family-ID set intersection = 0 and by canonical-structure hash).
- Sizes: 1,000 train per arm, 200 val, 300 test (150 per task). Labels balanced 50/50 per task and split.
- Case kinds in test: FLIP pairs (one relevant fact/edge changed, answer flips), HOLD pairs (irrelevant fact/edge or surface change, answer kept), TRANSFER (held-out surface templates and unseen graph shapes: longer depth, more branches).
- Identifiers randomized per item (nonsense names), fact and rule order shuffled.
- Each record keeps metadata **outside** the training text: `seed, family_id, task, operator, symbolic_input, answer, transformation, pair_id, verified`.
- Export: JSONL, `{"prompt":[{"role":"user","content":...}], "completion":[{"role":"assistant","content":...}]}`, rendered with the model's own `chat_template.jinja`. Completion = the answer word only (no rationale in v1).
- Every record is re-checked by the oracle at export; any mismatch fails the build.

## 5. Arms (P3)
| Arm | Training data |
|---|---|
| Base | none (original model) |
| SFT | 1,000 independently sampled oracle-labelled items, no pairing |
| QSD | 1,000 items built as FLIP/HOLD contrast groups from `derive_grid` |
Matched: model revision, LoRA targets, seed, hyperparameters, token budget (± 2%, counted after templating). Provisional settings: BF16, LoRA rank 16, alpha 16, LR 1e-4, max length 1024, micro-batch 1, grad accumulation 8, 1 epoch; changed only on smoke-test evidence. LoRA targets fixed after P0 reads the model's module names. Adapters saved standalone, never merged.

## 6. Metrics (P4)
Answer accuracy; strict FLIP pair accuracy (both items right); HOLD consistency (both right and same answer); TRANSFER accuracy; per-task scores; 95% CIs by family-level bootstrap; instruction-following regression on a fixed set of 50 unrelated prompts (exact-format checks); training time, tokens and peak VRAM. Greedy decoding, same prompt format for all arms. Inconclusive (CIs overlap) → second seed or larger test set, decided with the owner.

## 7. File layout (this branch)
```
experiments/lfm3-qsd-poc/
  SPEC.md  README.md
  pyproject.toml            pinned env (uv)
  p0_check.py               versions, CUDA, template, module names, smoke train
  data/dag.py               prerequisite-DAG generator (QSD oracle)
  data/build.py             splits, pairs, render, verify, export
  train.py                  one script, --arm sft|qsd
  eval.py                   all metrics, one JSON per arm
  results/                  JSON + markdown report (no weights)
```
The upstream kernel (`qsd/`, `lean/`, `tests/`) is never edited.

## 8. Done checks per phase
- **P0**: QSD tests pass; versions recorded; template renders a 2-turn chat; LoRA target names listed from the loaded model; 20-step smoke train finishes with finite loss; peak VRAM recorded.
- **P1**: base model scored on the 300 test items; result JSON saved.
- **P2**: split-overlap = 0; oracle re-check 100%; label balance within ±2%.
- **P3**: both adapters saved; token budgets matched within ±2%.
- **P4**: report with all metrics and CIs; no claim beyond the data.

## 9. Not in scope
GRPO, GGUF export, Qwen4, rationale training, merging into `main`.

## 10. Known risks
- GPU is shared with other agents: training waits for the team-board GPU claim.
- 300 test items detect only differences of about 6+ points at 50% accuracy.
- Hugging Face connection resets on this host: downloads retry per file.
- QSD Python code is BSD-3 with Sophontic's patent rights reserved; LFM3 licence is "other".

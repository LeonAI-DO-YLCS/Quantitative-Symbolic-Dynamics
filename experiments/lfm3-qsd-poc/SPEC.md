# Spec — Experiment 01: QSD × LFM3-1.7B LoRA proof of concept

Status (2026-12-12): **P0 done** (env, model, CPU checks, GPU smoke train). **P2 data built and checked** (this branch). P1 baseline, P3 training and P4 evaluation not started.
Order changed by the owner: **P2 (data) before P1 (baseline)**, so the baseline runs on the final exam sets.
Roadmap: [`README.md`](README.md). Evidence: `results/p0_*.json`, `data/out/reports/p2_report.json`, `data/out/reports/p2_examples.md`.

## 1. Question and claim rule
Does a QSD contrastive curriculum (FLIP / HOLD groups) raise held-out reasoning in LFM3-1.7B more than ordinary SFT on the same amount of oracle-labelled data?
A claim needs measured held-out scores with family-grouped 95% confidence intervals. Training loss, QSD's formal proofs and public-benchmark scores alone are not evidence of fresh reasoning generalization.

## 2. Pinned inputs
| Input | Revision | Use |
|---|---|---|
| QSD kernel | `97bbd42` (v0.13.0), unmodified | every answer in every internal set (oracle) |
| Companion generators | SophonticAI/Geometric-Reasoner-124M `df9caf5` | 30 exam items only (unseen structure and wording) |
| Model | LiquidAI/LFM3-1.7B `f382538` (LFM Open License v1.0) | `C:\LeonAI-DO\AI MODELS\bin\LiquidAI\LFM3-1.7B\` (not in git) |
| ProofWriter | AllenAI official `proofwriter-dataset-V2020.12.3.zip`, sha256 `bbc56949…fc26` | **public benchmark only, never trained on** |
| tasksource/proofwriter | HF `ee4d22d` | provenance check only (same question counts per config as the official OWA test) |
| axon-rl/RuleTaker-d3-70k | HF `e4f1fc8` | not used (no licence, no test split, no source info; overlaps ProofWriter depth-3 practice data) |
| CharlesLi/graph_task | HF `e22ec6d` | not used (no licence; general graph-algorithm puzzles, not prerequisite reasoning) |

Licences: no licence text found in the official ProofWriter release, its README or its download folder, and the Hugging Face copies declare none or conflicting ones. Therefore ProofWriter is excluded from training and used only for evaluation. If the owner confirms a licence, ProofWriter-seeded counterfactuals can be added later as a separate decision.

## 3. Tasks (two internal, one public)
- **horn** — open-world rule reasoning, answers `True / False / Unknown` (same semantics as ProofWriter OWA). Oracle: QSD `closure_with_provenance` + `apply_policy(open_ternary)`. Unknown is kept as its own answer, never forced to True/False.
- **dag** — prerequisite order, answers `Yes / No`. Oracle: QSD `compare_order_closure`. No public dataset fits; generated only.
- **public ProofWriter (OWA)** — separate stratum, 600 items (synthetic depth-0..5: 300; birds-electricity: 150; NatLang paraphrases: 150), balanced over the 3 answers, one question per theory, de-duplicated across configs.

## 4. Data contract (implemented in `data/`)
- Generated per family (one theory or graph = one family) **before** rendering; a group's original and variant share a family. Families never cross splits; WL structure hashes (isomorphic inputs always collide) are checked across all splits.
- Practice and check words (names, adjectives, step names) avoid ProofWriter's vocabulary; exam transfer words are a separate pool.
- Every record keeps metadata **outside** the model text in `data/out/manifests/` (id, family, task, operator, seed, symbolic input, answer, transformation, pair type, depth, structure hash, token counts, verification). Model files `data/out/internal/` hold only `id, prompt, completion, chat_template_kwargs`.
- Format: conversational `prompt`/`completion` arrays, rendered by the native chat template with `enable_thinking=False` (passed per example as `chat_template_kwargs`, which TRL forwards). Completion is the answer word only.
- Built by `data/build.py` (deterministic: fixed seed; byte-identical across runs and Python hash seeds).

| Set | Items | Contents |
|---|---|---|
| train_qsd | 1,000 | 250 horn + 250 dag groups of 2: 125 FLIP + 125 HOLD per task |
| train_sft | 1,000 | 1,000 independent items, same task × answer × depth mix as train_qsd, item for item |
| val | 200 | 50 horn + 50 dag groups (25 FLIP + 25 HOLD each), in-distribution |
| exam | 300 | horn: 60 in-distribution pairs, 60 transfer (new words, new wording, depth 3-5), 30 companion-structure pairs; dag: 60 in-distribution, 90 transfer (new words, reversed wording, 9-14 steps, paths 2-6) |

FLIP edits (answer must change): remove a supporting fact, add a fact (never the asked statement), flip a rule's conclusion; for dag remove/add an edge. HOLD edits (answer must stay): remove or add an irrelevant fact/edge. Each edit is checked by the oracle.

## 5. Arms (P3)
| Arm | Training data |
|---|---|
| Base | none (original model) |
| SFT | `train_sft.jsonl` |
| QSD | `train_qsd.jsonl` |
Matched: model revision, LoRA targets (q/k/v/o, in/out, w1/w2/w3), seed, hyperparameters, task × answer × depth mix (exact), token budget (within ±2%; measured −1.1%). Provisional: BF16, rank 16, alpha 16, LR 1e-4, max length 1024, micro-batch 1, grad accumulation 8, 1 epoch. Adapters saved standalone, never merged.

## 6. Metrics (P4)
Internal exam: accuracy; strict FLIP pair accuracy (both right); HOLD consistency (both right); per subset (in-distribution vs transfer) and per task; 95% CIs by family bootstrap. Public ProofWriter: accuracy per stratum and per answer, reported separately and never mixed with the internal exam (possible pre-training contamination of the base model). Plus instruction-following regression, time, tokens, peak VRAM. Greedy decoding, same prompt format for all arms.

## 7. File layout
```
experiments/lfm3-qsd-poc/
  SPEC.md README.md pyproject.toml uv.lock
  p0_check.py smoke_train.py results/p0_*.json
  data/qsdgen.py        horn + dag generators, oracles, FLIP/HOLD edits, structure hashes
  data/public_pw.py     ProofWriter official importer + QSD label check
  data/build.py         builds every set, runs every check, writes reports
  data/out/internal/    model files (in git)      data/out/manifests/ metadata (in git)
  data/out/public/      ProofWriter text (NOT in git)   data/raw/ downloads (NOT in git)
  data/out/reports/     p2_report.json, p2_examples.md
  tests/test_p2_data.py
```
The upstream kernel (`qsd/`, `lean/`, `tests/`) is never edited.

## 8. Done checks per phase
- **P0** ✓: QSD tests 16/16; versions recorded; template renders; 9 LoRA target names found; 20-step smoke train finite loss, peak 3,681 MiB.
- **P2** ✓: oracle recheck 100% on all 2,500 internal items; family overlap 0 and structure overlap 0 across splits; labels balanced; difficulty mix identical between arms; token budgets within ±2%; 750 FLIP/HOLD groups all correct; render check 100% (single start token, single assistant turn, TRL output equals the native template); ProofWriter OWA test 174,476/174,476 labels agree with QSD.
- **P1**: base model scored on the 300-item exam and the 600-item public benchmark.
- **P3**: both adapters saved; token budgets within ±2%.
- **P4**: report with all metrics and CIs; no claim beyond the data.

## 9. Not in scope
GRPO, GGUF export, Qwen4, rationale training, training on any public dataset, merging into `main`.

## 10. Known risks
- GPU is shared with other agents: P1/P3 wait for the team-board GPU claim.
- 300 exam items detect only differences of about 6+ points at 50% accuracy.
- Internal tasks are synthetic and unary-attribute only; ProofWriter adds binary relations and paraphrases (a harder transfer).
- QSD Python code is BSD-3 with Sophontic's patent rights reserved; LFM3 licence is LFM Open License v1.0; ProofWriter licence unverified.

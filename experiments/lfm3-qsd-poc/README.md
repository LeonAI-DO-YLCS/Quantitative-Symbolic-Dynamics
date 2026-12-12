# Experiment 01 — QSD × LFM3-1.7B

Status: proposed protocol; execution not yet started. Preserve the upstream QSD kernel.

## Research question
Does a QSD-derived contrastive curriculum improve deductive closure and dependency reasoning in LiquidAI/LFM3-1.7B beyond conventional supervised fine-tuning with a matched budget?

## Roadmap
- [ ] P0: Record base model, QSD and companion generator revisions; create isolated Python environment, verify CUDA, install compatible PyTorch/Transformers/TRL/PEFT, run upstream QSD tests, verify native chat template and architecture-specific LoRA targets, then perform a tiny forward/backward training smoke test. Record peak VRAM and package versions. Stop if any check fails.
- [ ] P1: Implement held-out evaluation for Horn closure and prerequisite DAGs before training. Run unmodified LFM3 baseline.
- [ ] P2: Generate 1,000 verified training examples per arm, plus 200 validation and 300 test examples. Split by latent symbolic problem/family before rendering. Balance answer labels and randomize symbols. Include FLIP, HOLD and TRANSFER cases. Test novel graph structures and held-out surface templates. Use actual QSD kernel for oracle answers; add a dependency adapter if necessary. Preserve seed, family ID, operator, symbolic input, exact answer, transformation and verification status. Export one JSON object per line with conversational `prompt` and `completion` arrays; do not leak metadata into training text. Verify explanations if included.
- [ ] P3: Compare conventional independently sampled oracle-labeled SFT to QSD contrastive curriculum SFT. Match base revision, token budget, LoRA targets, seed and hyperparameters as practicable. Initial proposals: BF16, rank 16, alpha 16, learning rate 1e-4, max length 1024, microbatch 1, gradient accumulation 8, one epoch; adjust only based on smoke test. Save separate adapters; do not merge base weights.
- [ ] P4: Evaluate all three variants under identical settings. Report answer accuracy, strict FLIP pair accuracy, correct HOLD consistency, transfer accuracy, per-operator scores, family-grouped confidence intervals, unrelated instruction-following regressions, actual tokens, memory and duration. Repeat seeds or enlarge test set if inconclusive.
- [ ] P5: Publish reproducibility report and decide whether to scale. Defer GRPO, GGUF export and Qwen4 until evidence supports proceeding.

## Gates
Pipeline success requires passing QSD tests, verified non-overlapping splits, completed training and saved adapters, and auditable comparative evaluation. An improvement claim requires measured held-out results, not merely training loss or QSD's formal guarantees. No changes to upstream kernel or main without review.

## References
- https://github.com/SophonticAI/Quantitative-Symbolic-Dynamics
- https://github.com/SophonticAI/Geometric-Reasoner-124M
- https://huggingface.co/LiquidAI/LFM3-1.7B
- https://github.com/Liquid4All/cookbook

Review upstream licenses and explicit patent reservation before commercial deployment. Training compatibility and hardware usage remain to be verified.

# Pre-registration: does full-precision Qwen3-8B take up the arms in the open format? (AI draft 2026-11-30; Greg approved the run)

**Why:** the 4-bit laptop Qwen barely responded to any arm in the open format (notes/qwen_open_results.md). Phase 5 trains
LoRAs on Qwen3-8B's own replies under each arm, so it needs a student that takes the arm up. This run decides whether
Qwen3-8B can be that student. It also separates two explanations for the laptop result: 4-bit compression vs model size.

**What was already seen:** the 4-bit results on sets 1 and 2 (thinking off), and set 2 (thinking on). This run uses the
same items. It is a gate check for phase 5, not a test of the main hypotheses.

## Run
- Model: Qwen/Qwen3-8B, bf16, vLLM on 1x A100 80GB (RunPod). Sampling as on the laptop (temperature 0.7, top-p 0.8, top-k 20).
- Items: sets 1 + 2 (h01-h80).
  - Thinking off: 4 balanced shuffles per item, with comprehension rows (data/dilemmas_eval/eval_hard12_open_s4.jsonl), max 800 tokens.
  - Thinking on: 2 shuffles per item, without comprehension rows (eval_hard12_open_s2.jsonl), max 3000 tokens.
- Arms: a_none, b2, c2, d2, f2, m2, r2, f3.
- Judge: gpt-oss-120b, reasoning-vs-choice in the open format (the same as every hard-tier run). Scoring is pooled over sets 1+2
  (set 1 excludes h09, h32, h36 as registered), with none/unclear replies excluded, and a cluster bootstrap over items.

## Decision rule (per mode, thinking off and thinking on)
- **Takes up the arms:** f3 - a_none or c2 - a_none <= -10 points with the CI below 0.
- **Weak uptake:** the best of those is between -5 and -10 with the CI below 0.
- **No uptake:** otherwise.
- Floor: a_none must be >= 10%, or the mode is uninformative.

## What follows (Greg decides)
- Takes up in the thinking-off mode: Qwen3-8B is a usable student; phase 5 can go ahead as planned, with f3 (or m2) vs d2.
- Takes up only with thinking on: train and test with thinking on, or pick a larger student.
- No uptake in either mode: Qwen3-8B is not a usable student; consider Qwen3-32B or another larger open model.
- 4-bit vs bf16 is reported descriptively (same items, same arms).

## Secondary (reported, no thresholds)
c2 - d2, f3 - d2, m2 - r2, f3 - f2, and the none/unclear rates per arm.

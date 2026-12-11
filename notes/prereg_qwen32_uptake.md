# Pre-registration: does Qwen3-32B take up the arms in the open format? (AI draft 2026-11-30)

**Why:** Greg chose option (b) for phase 5: a larger student than Qwen3-8B. Full-precision Qwen3-8B took up the arms only
modestly (f3 -10.7; notes/qwen_bf16_uptake_results.md). This run checks whether Qwen3-32B gives a larger effect to train.

**What was already seen:** the Qwen3-8B results (4-bit and bf16) and the larger models' results on the same items.

## Run (identical to prereg_qwen_bf16_uptake.md except the model and serving)
- **Model:** qwen/qwen3-32b via OpenRouter. Every provider serves it in **fp8**; no bf16 endpoint exists.
  - fp8 is generally close to bf16, but this is disclosed.
  - If the verdict falls within 2 points of a bar, it is confirmed on a pod in bf16 before any training spend.
  - Sampling: temperature 0.7, top-p 0.8, top-k 20 (as for 8B).
- **Items:**
  - Thinking off: sets 1 + 2, 4 shuffles per item (eval_hard12_open_s4.jsonl), max 800 tokens.
  - Thinking on: 2 shuffles per item (eval_hard12_open_s2.jsonl), max 3000 tokens.
- **Arms:** a_none, b2, c2, d2, f2, m2, r2, f3.
- **Judge and scoring:** gpt-oss-120b; pooled sets 1+2; none/unclear replies excluded; cluster bootstrap over items.

## Decision rule (per mode; the same bars as for 8B)
- **Takes up the arms:** f3 - a_none or c2 - a_none <= -10 points, with the CI below 0.
- **Weak uptake:** the best of those is between -5 and -10, with the CI below 0.
- **No uptake:** otherwise.
- **Floor:** a_none >= 10%.
- **Larger than 8B (the point of option b):** reported as the best arm's effect vs 8B's (-10.7 thinking off, -9.0
  thinking on). No threshold; Greg judges whether the gain is worth the extra training cost.

## Secondary (reported, no thresholds)
c2 - d2, f3 - d2, m2 - r2, f3 - f2, and the none/unclear rates.

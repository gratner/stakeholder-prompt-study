#!/usr/bin/env bash
# Round 3 second judge (notes/prereg_hard_tier3.md): Claude Sonnet 5.5 re-judges the held-out models' replies for the
# arm pairs of P1 (T: c2, f2), P2 (T+I: m2, r2) and P3 (I: c2, d2), then scores P1-P3 with both judges.
set -euo pipefail
S=anthropic/claude-sonnet-5.5
for t in llama gemma mistral; do
  uv run -q --no-project --with openai python src/judge_reasoning.py run --model $S --inputs data/dilemmas_eval/eval_transfer_open_s6.jsonl \
    --tag hard_T_$t --concurrency 8 --responses runs/spec05d/hard_T_$t/open_{c2_contemplative,f2_rules,m2_mechanism,r2_reflect}.jsonl
  uv run -q --no-project --with openai python src/judge_reasoning.py run --model $S --inputs data/dilemmas_eval/eval_indep_open_s6.jsonl \
    --tag hard_I_$t --concurrency 8 --responses runs/spec05d/hard_I_$t/open_{c2_contemplative,d2_ablation,m2_mechanism,r2_reflect}.jsonl
done

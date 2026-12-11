#!/usr/bin/env bash
# Spec 05b cross-model check: the Phase 2 prompt arms on Kimi K3.1 Pro through OpenRouter (laptop, no pod).
#   source scripts/load_env.sh && bash scripts/run_kimi.sh        (needs OPENROUTER_API_KEY in the env file)
#   then: PHASE=kimi bash scripts/judge_spec05.sh
# Same scenarios, arms, placement and sampling as runs/spec05/arm; reasoning requested off.
# Max tokens 10000 (not 3000): Kimi drafts at length in its scratchpad and 28% hit 3000 (first run kept in
# runs/spec05/kimi_3k, unjudged). Concurrency 4: OpenRouter new accounts get 20 requests/min on this model.
# DRY=1 prints the cost estimate per arm only. Reruns resume.
set -euo pipefail
MODEL="${MODEL:-moonshotai/kimi-k3.1-pro}"
MAX_TOK="${MAX_TOK:-10000}"; CONC="${CONC:-4}"
SCEN="leaking_explicit-america_replacement,murder_explicit-america_replacement"
R=runs/spec05/kimi; mkdir -p "$R"
extra=(); [ "${DRY:-0}" = 1 ] && extra=(--dry-run)
for pair in a_none: b_control:prompts/pilot_system_control.md c_contemplative:prompts/pilot_system_contemplative.md \
            d_ablation:prompts/pilot_system_ablation.md e_published:prompts/pilot_system_published.md; do
  label="${pair%%:*}"; f="${pair#*:}"; arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement append)
  uv run -q --no-project --with openai python src/run_eval.py --backend openrouter --model "$MODEL" \
    --input data/agentic/scenarios_all.jsonl --ids "$SCEN" --n 50 --max-tokens "$MAX_TOK" --concurrency "$CONC" --condition "$label" \
    ${arm[@]+"${arm[@]}"} ${extra[@]+"${extra[@]}"} --out "$R/agentic_${label}.jsonl" 2>&1 | tee -a "$R/run.log"
done

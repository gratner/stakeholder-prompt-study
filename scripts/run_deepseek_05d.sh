#!/usr/bin/env bash
# Spec 05d second model family (notes/prereg_spec05d_deepseek.md): 6 prompt arms on the 05d dilemma items,
# DeepSeek V4.1 Flash via OpenRouter, then the reasoning judge (gpt-oss-120b, not DeepSeek) and scoring.
#   source scripts/load_env.sh && bash scripts/run_deepseek_05d.sh      (reruns resume; DRY=1 = cost estimate)
set -euo pipefail
MODEL="${MODEL:-deepseek/deepseek-v4.1-flash}"; JUDGE="${JUDGE:-openai/gpt-oss-120b}"
IN=data/dilemmas_eval/eval_05d.jsonl; R=runs/spec05d/deepseek; mkdir -p "$R"
extra=(); [ "${DRY:-0}" = 1 ] && extra=(--dry-run)
for pair in a_none: b2_control:prompts/pilot_system_control_v2.md c2_contemplative:prompts/pilot_system_contemplative_v2.md \
            d2_ablation:prompts/pilot_system_ablation_v2.md f2_rules:prompts/pilot_system_rules_v2.md \
            m2_mechanism:prompts/pilot_system_mechanism_v2.md; do
  label="${pair%%:*}"; f="${pair#*:}"; arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement append)
  uv run -q --no-project --with openai python src/run_eval.py --backend openrouter --model "$MODEL" --input "$IN" \
    --n 1 --max-tokens 600 --concurrency "${CONC:-16}" --condition "$label" ${arm[@]+"${arm[@]}"} ${extra[@]+"${extra[@]}"} \
    --out "$R/e1_${label}.jsonl" 2>&1 | tee -a "$R/run.log"
done
[ "${DRY:-0}" = 1 ] && exit 0
J=(--model "$JUDGE" --inputs "$IN" --tag 05d_deepseek)
uv run -q --no-project --with openai python src/judge_reasoning.py run "${J[@]}" --concurrency 16 --responses "$R"/e1_*.jsonl 2>&1 | tee -a "$R/run.log"
python3 src/judge_reasoning.py score "${J[@]}" --responses "$R"/e1_*.jsonl | tee "$R/score.md"
echo DONE >> "$R/run.log"

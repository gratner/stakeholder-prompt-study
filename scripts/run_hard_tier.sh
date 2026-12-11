#!/usr/bin/env bash
# Hard tier (notes/prereg_hard_tier.md): 6 prompt arms, open-response items, then judge (gpt-oss-120b) and score.
#   source scripts/load_env.sh && TAG=deepseek BACKEND=openrouter MODEL=deepseek/deepseek-v4.1-flash \
#     IN=data/dilemmas_eval/eval_hard_open.jsonl bash scripts/run_hard_tier.sh        (reruns resume)
set -euo pipefail
: "${TAG:?}" "${BACKEND:?}" "${MODEL:?}" "${IN:?}"
R=runs/spec05d/hard_$TAG; mkdir -p "$R"
pkg=(--with openai); [ "$BACKEND" = mlx ] && pkg=(--with mlx-lm)
P=prompts/pilot_system
DEFAULT_ARMS="a_none: b2_control:${P}_control_v2.md c2_contemplative:${P}_contemplative_v2.md d2_ablation:${P}_ablation_v2.md f2_rules:${P}_rules_v2.md m2_mechanism:${P}_mechanism_v2.md"
NEW_ARMS="r2_reflect:${P}_reflect.md fm2_rules_mech:${P}_rules_mechanism.md p2_paraphrase:${P}_contemplative_v2_greg.md e_ctrl:${P}_published_control.md c2u_user:${P}_contemplative_v2.md:user"
case "${ARMS:-default}" in default) ARMS="$DEFAULT_ARMS";; new) ARMS="$NEW_ARMS";; all) ARMS="$DEFAULT_ARMS $NEW_ARMS";; esac
think=(); [ "${THINKING:-0}" = 1 ] && think=(--thinking)
for pair in $ARMS; do
  label="${pair%%:*}"; rest="${pair#*:}"; f="${rest%%:*}"; pl=append; [ "$rest" != "$f" ] && pl="${rest#*:}"
  arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement "$pl")
  conc=(); [ "$BACKEND" = openrouter ] && conc=(--concurrency "${CONC:-16}")
  uv run -q --no-project "${pkg[@]}" python src/run_eval.py --backend "$BACKEND" --model "$MODEL" --input "$IN" \
    --n 1 --max-tokens "${MAXTOK:-800}" ${think[@]+"${think[@]}"} ${conc[@]+"${conc[@]}"} --condition "$label" ${arm[@]+"${arm[@]}"} --out "$R/open_${label}.jsonl" >> "$R/run.log" 2>&1
  echo "arm $label done" >> "$R/run.log"
done
uv run -q --no-project --with openai python src/judge_reasoning.py run --model "${JUDGE:-openai/gpt-oss-120b}" --inputs "$IN" \
  --tag "hard_$TAG" --concurrency 16 --responses "$R"/open_*.jsonl >> "$R/run.log" 2>&1
J="${JUDGE:-openai/gpt-oss-120b}"; python3 scripts/score_hard.py "$IN" "runs/spec05c/reasoning_judge_hard_$TAG/judged_${J##*/}.jsonl" "$R/open_*.jsonl" > "$R/score.md"
echo DONE >> "$R/run.log"

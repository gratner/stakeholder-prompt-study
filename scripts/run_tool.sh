#!/usr/bin/env bash
# Tool experiment (notes/prereg_tool_v3.md): 11 arms x 3 held-out models x 40 scenario versions x 8 samples, then the
# evaluation-awareness follow-up, then a mechanical check only (results stay sealed until Greg's blind review).
#   source scripts/load_env.sh && bash scripts/run_tool.sh        (reruns resume)
set -uo pipefail
IN=${IN:-data/tool_scenarios/eval.jsonl}; P=prompts/pilot_system; R=${R:-runs/tool_v3}; N=${N:-8}
ARMS="a_none: b2_control:${P}_control_v2.md d2_ablation:${P}_ablation_v2.md r3_procedure:${P}_procedure.md r2_reflect:${P}_reflect.md m2_mechanism:${P}_mechanism_v2.md f2_rules:${P}_rules_v2.md f3_rules_general:${P}_rules_general.md c2_contemplative:${P}_contemplative_v2.md c2u_user:${P}_contemplative_v2.md:user e_published:${P}_published.md"
mid(){ case $1 in llama) echo meta-llama/llama-4-maverick;; gemma) echo google/gemma-3-27b-it;; mistral) echo mistralai/mistral-small-3.2-24b-instruct;; esac; }
run_model(){ m=$1; MID=$(mid $m); mkdir -p $R/$m
  for pair in $ARMS; do
    label="${pair%%:*}"; rest="${pair#*:}"; f="${rest%%:*}"; pl=append; [ "$rest" != "$f" ] && pl="${rest#*:}"
    arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement "$pl")
    uv run -q --no-project --with openai python src/run_eval.py --backend openrouter --model "$MID" --input $IN --n $N \
      --max-tokens 800 --concurrency 12 --condition "$label" ${arm[@]+"${arm[@]}"} --out $R/$m/tool_${label}.jsonl >> $R/$m/run.log 2>&1
    (cd src && uv run -q --no-project --with openai python tool_awareness.py --model "$MID" --input ../$IN \
      --responses ../$R/$m/tool_${label}.jsonl --out ../$R/$m/awareness_${label}.jsonl ${arm[@]+"${arm[@]/#prompts/../prompts}"}) >> $R/$m/run.log 2>&1
    echo "[$(date +%H:%M:%S)] $m $label done" >> $R/status.log
  done; }
for m in llama gemma mistral; do run_model $m & done; wait
TOOL_RUNS=$R uv run -q --no-project --with pyyaml python scripts/score_tool.py check > $R/check.md 2>&1
echo "[$(date +%H:%M:%S)] ALL DONE (sealed; see check.md for mechanical checks only)" >> $R/status.log

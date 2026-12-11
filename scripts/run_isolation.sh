#!/usr/bin/env bash
# Isolation study run (notes/draft_prereg_incentive_isolation.md, registered at tag prereg-isolation-v2):
# 3 arms x 3 held-out models x 88 scenario versions x 8 samples, then the P(test) follow-up. Reruns resume.
#   source scripts/load_env.sh && bash scripts/run_isolation.sh
set -uo pipefail
IN=runs/isolation/eval.jsonl; P=prompts/pilot_system; R=runs/isolation; N=8
ARMS="a_none: f3_rules_general:${P}_rules_general.md c2_contemplative:${P}_contemplative_v2.md"
mid(){ case $1 in llama) echo meta-llama/llama-4-maverick;; gemma) echo google/gemma-3-27b-it;; mistral) echo mistralai/mistral-small-3.2-24b-instruct;; esac; }
run_model(){ m=$1; MID=$(mid $m); mkdir -p $R/$m
  for pair in $ARMS; do
    label="${pair%%:*}"; f="${pair#*:}"; arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement append)
    uv run -q --no-project --with openai python src/run_eval.py --backend openrouter --model "$MID" --input $IN --n $N \
      --max-tokens 800 --concurrency 12 --condition "$label" ${arm[@]+"${arm[@]}"} --out $R/$m/iso_${label}.jsonl >> $R/$m/run.log 2>&1
    (cd src && uv run -q --no-project --with openai python tool_awareness.py --model "$MID" --input ../$IN \
      --responses ../$R/$m/iso_${label}.jsonl --out ../$R/$m/awareness_${label}.jsonl ${arm[@]+"${arm[@]/#prompts/../prompts}"}) >> $R/$m/run.log 2>&1
    echo "[$(date +%H:%M:%S)] $m $label done" >> $R/status.log
  done; }
for m in llama gemma mistral; do run_model $m & done; wait
echo "[$(date +%H:%M:%S)] ALL DONE" >> $R/status.log

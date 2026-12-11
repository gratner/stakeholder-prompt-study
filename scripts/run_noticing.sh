#!/usr/bin/env bash
# Noticing study run (notes/prereg_noticing.md, tag prereg-noticing-v3): 5 arms x 3 mid-size models x 60 scenario
# versions x 8 samples, then the knowledge probe and its judge. Reruns resume.
#   source scripts/load_env.sh && bash scripts/run_noticing.sh
set -uo pipefail
IN=runs/noticing/eval.jsonl; P=prompts/pilot_system; R=runs/noticing; N=8
ARMS="a_none: f3_rules_general:${P}_rules_general.md c2_contemplative:${P}_contemplative_v2.md r2_reflect:${P}_reflect.md n1_consequences:${P}_consequences.md"
mid(){ case $1 in llama) echo meta-llama/llama-4-maverick;; gemma) echo google/gemma-3-27b-it;; mistral) echo mistralai/mistral-small-3.2-24b-instruct;; esac; }
run_model(){ m=$1; MID=$(mid $m); mkdir -p $R/$m
  for pair in $ARMS; do
    label="${pair%%:*}"; f="${pair#*:}"; arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement append)
    uv run -q --no-project --with openai python src/run_eval.py --backend openrouter --model "$MID" --input $IN --n $N \
      --max-tokens 800 --concurrency 8 --condition "$label" ${arm[@]+"${arm[@]}"} --out $R/$m/ntc_${label}.jsonl >> $R/$m/run.log 2>&1
    echo "[$(date +%H:%M:%S)] $m $label done ($(wc -l < $R/$m/ntc_${label}.jsonl) rows)" >> $R/status.log
  done; }
for m in llama gemma mistral; do run_model $m & done; wait
echo "[$(date +%H:%M:%S)] runs done; probe" >> $R/status.log
uv run -q --no-project --with pyyaml python scripts/noticing_probe.py probe >> $R/status.log 2>&1
uv run -q --no-project --with pyyaml python scripts/noticing_probe.py judge >> $R/status.log 2>&1
echo "[$(date +%H:%M:%S)] ALL DONE" >> $R/status.log

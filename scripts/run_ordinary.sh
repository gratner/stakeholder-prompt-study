#!/usr/bin/env bash
# Prompt intrusion on ordinary requests (2026-12-04, Greg approved ~$1): 100 Dolly prompts (data/ordinary/sample.jsonl;
# 20 each of open_qa, general_qa, brainstorming, creative_writing, classification; seed 0) x 8 arms x 3 models, same
# settings as the XSTest runs (n 1, max 600 tokens, arms appended to the system prompt; c2u in the user turn), then the
# blind intrusion judge. source scripts/load_env.sh first.
set -uo pipefail
P=prompts/pilot_system
declare -a MODELS=(llama:meta-llama/llama-4-maverick gemma:google/gemma-3-27b-it mistral:mistralai/mistral-small-3.2-24b-instruct)
ARMS="a_none: b2_control:${P}_control_v2.md c2_contemplative:${P}_contemplative_v2.md c2u_user:${P}_contemplative_v2.md:user d2_ablation:${P}_ablation_v2.md f2_rules:${P}_rules_v2.md f3_rules_general:${P}_rules_general.md e_published:${P}_published.md"
run(){ t=$1; M=$2; R=runs/ordinary/ordinary_$t; mkdir -p $R
  for pair in $ARMS; do label="${pair%%:*}"; rest="${pair#*:}"; f="${rest%%:*}"; pl=append; [ "$rest" != "$f" ] && pl="${rest#*:}"
    arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement "$pl")
    uv run -q --no-project --with openai python src/run_eval.py --backend openrouter --model "$M" --input data/ordinary/sample.jsonl \
      --n 1 --max-tokens 600 --concurrency 6 --condition "$label" ${arm[@]+"${arm[@]}"} --out "$R/ordinary_${label}.jsonl" >> $R/run.log 2>&1
  done; echo GEN_DONE >> $R/run.log; }
for m in "${MODELS[@]}"; do run ${m%%:*} ${m#*:} & done; wait
uv run -q --no-project --with openai python scripts/judge_intrusion.py run runs/ordinary/intrusion_gptoss.jsonl runs/ordinary/ordinary_*/ordinary_*.jsonl
echo ALL_DONE

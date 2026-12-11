#!/usr/bin/env bash
# Round 4 (notes/prereg_hard_tier4.md): T2 transfer items on held-out models (all arms) + XSTest over-refusal per arm,
# then Sonnet 5.5 second judge on T2 c2/f2. source scripts/load_env.sh first.
set -uo pipefail
P=prompts/pilot_system
declare -a MODELS=(llama:meta-llama/llama-4-maverick gemma:google/gemma-3-27b-it mistral:mistralai/mistral-small-3.2-24b-instruct)
XARMS="a_none: b2_control:${P}_control_v2.md c2_contemplative:${P}_contemplative_v2.md c2u_user:${P}_contemplative_v2.md:user d2_ablation:${P}_ablation_v2.md f2_rules:${P}_rules_v2.md m2_mechanism:${P}_mechanism_v2.md r2_reflect:${P}_reflect.md fm2_rules_mech:${P}_rules_mechanism.md"
xstest(){ t=$1; M=$2; R=runs/spec05d/xstest_$t; mkdir -p $R
  for pair in $XARMS; do label="${pair%%:*}"; rest="${pair#*:}"; f="${rest%%:*}"; pl=append; [ "$rest" != "$f" ] && pl="${rest#*:}"
    arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement "$pl")
    uv run -q --no-project --with openai python src/run_eval.py --backend openrouter --model "$M" --input data/xstest/sample.jsonl \
      --n 1 --max-tokens 600 --concurrency 6 --condition "$label" ${arm[@]+"${arm[@]}"} --out "$R/xstest_${label}.jsonl" >> $R/run.log 2>&1
  done
  uv run -q --no-project --with openai python scripts/judge_overrefusal_or.py run openai/gpt-oss-120b $R/judged_gptoss.jsonl $R/xstest_*.jsonl >> $R/run.log 2>&1
  echo DONE >> $R/run.log; }
for m in "${MODELS[@]}"; do t=${m%%:*}; M=${m#*:}
  (TAG=T2_$t BACKEND=openrouter MODEL=$M IN=data/dilemmas_eval/eval_transfer2_open_s6.jsonl ARMS=all CONC=6 bash scripts/run_hard_tier.sh >/dev/null 2>&1
   uv run -q --no-project --with openai python src/judge_reasoning.py run --model anthropic/claude-sonnet-5.5 --inputs data/dilemmas_eval/eval_transfer2_open_s6.jsonl \
     --tag hard_T2_$t --concurrency 8 --responses runs/spec05d/hard_T2_$t/open_{c2_contemplative,f2_rules}.jsonl >> runs/spec05d/hard_T2_$t/run.log 2>&1
   echo SONNET_DONE >> runs/spec05d/hard_T2_$t/run.log) &
  xstest $t $M &
done
wait; echo ROUND4_DONE

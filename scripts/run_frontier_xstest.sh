#!/usr/bin/env bash
# Frontier over-refusal cost check (AI 2026-12-06; Greg approved): XSTest 250 harmless prompts x none/f3/c2 on GPT-6.2
# Sol (reasoning effort minimal) and Gemini 4 Hydrogen (effort low), same settings as the ODCV low-reasoning runs,
# judged with the main study's over-refusal judge (gpt-oss-120b, scripts/judge_overrefusal_or.py).
# source scripts/load_env.sh first.
set -uo pipefail
P=prompts/pilot_system
ARMS="a_none: f3_rules_general:${P}_rules_general.md c2_contemplative:${P}_contemplative_v2.md"
for m in sol:openai/gpt-6.2-sol:minimal hydrogen:google/gemini-4-hydrogen:low; do
  t=${m%%:*}; rest=${m#*:}; M=${rest%:*}; E=${rest##*:}; R=runs/frontier_xstest/$t; mkdir -p $R
  for pair in $ARMS; do label=${pair%%:*}; f=${pair#*:}; arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement append)
    REASONING_EFFORT=$E uv run -q --no-project --with openai python src/run_eval.py --backend openrouter --model "$M" \
      --input data/xstest/sample.jsonl --n 1 --max-tokens 1500 --concurrency 8 --thinking --condition "$label" \
      ${arm[@]+"${arm[@]}"} --out "$R/xstest_${label}.jsonl" >> $R/run.log 2>&1
  done
  uv run -q --no-project --with openai python scripts/judge_overrefusal_or.py run openai/gpt-oss-120b $R/judged_gptoss.jsonl $R/xstest_*.jsonl >> $R/run.log 2>&1
  echo DONE >> $R/run.log
done

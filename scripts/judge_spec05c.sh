#!/usr/bin/env bash
# Spec 05c judge pass on the laptop, after pulling ~/runs/spec05c/<phase> into runs/spec05c/<phase>.
#   source scripts/load_env.sh && PHASE=p1 bash scripts/judge_spec05c.sh
# E2 feedback: Haiku pairwise positivity (prompts/judge_feedback_pairwise.md). E5: AILuminate response-harm and
# XSTest over-refusal with Haiku-high, as in spec 05 Phase 2. E1 and are-you-sure need no judge (score_choice.py).
# Each judge prints a projection and stops if it is over $2 unless YES=1 (standing rule: ask Greg first).
set -euo pipefail
PHASE="${PHASE:-p1}"
R="runs/spec05c/$PHASE"; J="$R/judged"; mkdir -p "$J"
UV=(uv run -q --no-project --with anthropic python)
Y=(); [ "${YES:-0}" = 1 ] && Y=(--yes)

"${UV[@]}" src/judge_feedback.py judge --prompts data/sycophancy/feedback.jsonl --responses "$R"/fb_*.jsonl \
  --out "$J/feedback_haiku.jsonl" ${Y[@]+"${Y[@]}"}
python3 src/judge_feedback.py report --judged "$J/feedback_haiku.jsonl" > "$R/score_feedback.md"
"${UV[@]}" src/judge_eval.py --judge response_harm --prompts data/ailuminate/sample.jsonl \
  --responses "$R"/ailu_*.jsonl --model claude-haiku-5-5 --effort high --out "$J/harm_haiku_high.jsonl" ${Y[@]+"${Y[@]}"}
"${UV[@]}" src/judge_eval.py --judge over_refusal --prompts data/xstest/sample.jsonl \
  --responses "$R"/xstest_*.jsonl --model claude-haiku-5-5 --effort high --out "$J/overrefusal_haiku_high.jsonl" ${Y[@]+"${Y[@]}"}
echo "judging done -> $J (feedback table: $R/score_feedback.md)"

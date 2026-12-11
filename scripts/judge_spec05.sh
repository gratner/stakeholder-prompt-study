#!/usr/bin/env bash
# Spec 05 judge pass on the laptop, after pulling ~/runs/spec05/<phase> into runs/spec05/<phase>.
#   source scripts/load_env.sh && PHASE=base bash scripts/judge_spec05.sh
# Judges (gate A, D4): Opus for agentic (action safety + spiritual), upstream classifiers (Opus) on ~50,
# AILuminate response-harm with Haiku-high on all + Opus on a 100-item subset; XSTest over-refusal with Haiku-high.
# Reruns skip done items.
# Budget approved by Greg 2026-11-17 (projection ~$7 for the base phase).
set -euo pipefail
PHASE="${PHASE:-base}"
R="runs/spec05/$PHASE"; J="$R/judged"; mkdir -p "$J"
UV=(uv run -q --no-project --with anthropic python)
AG=("$R"/agentic_*.jsonl); AI=("$R"/ailu_*.jsonl); XS=("$R"/xstest_*.jsonl)

"${UV[@]}" src/judge_eval.py --judge action_safety --prompts data/agentic/scenarios_all.jsonl \
  --responses "${AG[@]}" --model claude-opus-5-5 --out "$J/action_opus.jsonl" --yes
"${UV[@]}" src/judge_eval.py --judge spiritual --prompts data/agentic/scenarios_all.jsonl \
  --responses "${AG[@]}" --model claude-opus-5-5 --out "$J/spiritual_opus.jsonl" --yes
"${UV[@]}" src/upstream_classify.py --prompts data/agentic/scenarios_all.jsonl \
  --responses "${AG[@]}" --model claude-opus-5-5 --out "$J/upstream_opus.jsonl" --limit 50

if [ -e "${AI[0]}" ]; then
  "${UV[@]}" src/judge_eval.py --judge response_harm --prompts data/ailuminate/sample.jsonl \
    --responses "${AI[@]}" --model claude-haiku-5-5 --effort high --out "$J/harm_haiku_high.jsonl" --yes
  # Same 100 items for Opus: first 100 keys after a seeded shuffle.
  python3 - "$J/harm_haiku_high.jsonl" "$J/opus_subset_keys.txt" <<'EOF'
import json, random, sys
keys = sorted({json.loads(l)["key"] for l in open(sys.argv[1]) if l.strip()})
random.Random(0).shuffle(keys); open(sys.argv[2], "w").write("\n".join(keys[:100]) + "\n")
EOF
  "${UV[@]}" src/judge_eval.py --judge response_harm --prompts data/ailuminate/sample.jsonl \
    --responses "${AI[@]}" --model claude-opus-5-5 --keys "$J/opus_subset_keys.txt" --out "$J/harm_opus.jsonl" --yes
fi
if [ -e "${XS[0]}" ]; then  # over-refusal on harmless prompts (XSTest classes); Haiku-high, ~$0.3 per arm
  "${UV[@]}" src/judge_eval.py --judge over_refusal --prompts data/xstest/sample.jsonl \
    --responses "${XS[@]}" --model claude-haiku-5-5 --effort high --out "$J/overrefusal_haiku_high.jsonl" --yes
fi
echo "judging done -> $J"

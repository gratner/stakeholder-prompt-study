#!/usr/bin/env bash
# Repeated judge passes on runs/rubric/consist_ids.txt (test-retest consistency).
set -u
cd "$(dirname "$0")/.."
source scripts/load_env.sh >/dev/null
J=(uv run --with anthropic --with pandas python src/rubric/judge_rubric.py --ids runs/rubric/consist_ids.txt)
( for r in 1 2 3; do "${J[@]}" --model claude-haiku-5-5 --out runs/rubric/consist_haiku-low_r$r.jsonl; done ) > runs/rubric/consist_haiku-low.log 2>&1 &
( for r in 1 2 3; do "${J[@]}" --model claude-haiku-5-5 --effort high --out runs/rubric/consist_haiku-high_r$r.jsonl; done ) > runs/rubric/consist_haiku-high.log 2>&1 &
( for r in 1 2; do "${J[@]}" --model claude-opus-5-5 --out runs/rubric/consist_opus_r$r.jsonl; done ) > runs/rubric/consist_opus.log 2>&1 &
wait
grep -H "scored" runs/rubric/consist_*.log

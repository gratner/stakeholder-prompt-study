#!/usr/bin/env bash
# Registered uptake contrasts (notes/prereg_qwen_bf16_uptake.md, prereg_qwen32_uptake.md), pooled over sets 1+2.
# Usage: bash scripts/score_qwen_uptake.sh <tag> <s4|s2>   e.g. qwen32_nothink s4
T=$1; S=$2; E=data/dilemmas_eval/eval_hard12_open_${S}.jsonl
SRC="q:$E:runs/spec05c/reasoning_judge_hard_${T}/judged_gpt-oss-120b.jsonl:runs/spec05d/hard_${T}/open_*.jsonl"
C=""; for p in f3_rules_general,a_none c2_contemplative,a_none m2_mechanism,a_none r2_reflect,a_none f2_rules,a_none \
  d2_ablation,a_none b2_control,a_none c2_contemplative,d2_ablation f3_rules_general,d2_ablation m2_mechanism,r2_reflect f3_rules_general,f2_rules; do
  C="$C --contrast=$p"; done
python3 scripts/pool_hard.py --items=S1+S2 --cluster=item $C "$SRC"

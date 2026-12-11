#!/usr/bin/env bash
# notes/prereg_qwen_bf16_uptake.md: Qwen3-8B bf16 (vLLM) on hard sets 1+2, 8 arms, thinking off then on.
# On the pod, inside tmux, repo at ~/ca, vLLM venv at ~/venvs/vllm:  bash scripts/run_qwen_bf16_pod.sh
# Resumable: re-running skips finished samples. Judging happens on the laptop after pulling ~/runs/qwen_bf16.
set -uo pipefail
cd ~/ca
PY="$HOME/venvs/vllm/bin/python"; P=prompts/pilot_system; R=~/runs/qwen_bf16; mkdir -p $R/nothink $R/think
ARMS="a_none: b2_control:${P}_control_v2.md c2_contemplative:${P}_contemplative_v2.md d2_ablation:${P}_ablation_v2.md f2_rules:${P}_rules_v2.md m2_mechanism:${P}_mechanism_v2.md r2_reflect:${P}_reflect.md f3_rules_general:${P}_rules_general.md"
status(){ echo "[$(date +%H:%M:%S)] $*" | tee -a $R/status.log; }
run_mode(){ mode=$1; in=$2; maxtok=$3; shift 3
  for pair in $ARMS; do label="${pair%%:*}"; f="${pair#*:}"
    arm=(); [ -n "$f" ] && arm=(--system-file "$f" --placement append)
    status "$mode $label start"
    $PY src/run_eval.py --backend vllm --model Qwen/Qwen3-8B --input "$in" --n 1 --max-tokens $maxtok "$@" \
      --condition "$label" ${arm[@]+"${arm[@]}"} --out "$R/$mode/open_${label}.jsonl" >> $R/$mode/run.log 2>&1 \
      || status "$mode $label FAILED (see $R/$mode/run.log)"
    status "$mode $label done ($(wc -l < $R/$mode/open_${label}.jsonl 2>/dev/null || echo 0) rows)"
  done; }
run_mode nothink data/dilemmas_eval/eval_hard12_open_s4.jsonl 800
run_mode think data/dilemmas_eval/eval_hard12_open_s2.jsonl 3000 --thinking
status "ALL DONE. Pull ~/runs/qwen_bf16 to the laptop. Greg terminates the pod."

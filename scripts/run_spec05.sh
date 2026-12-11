#!/usr/bin/env bash
# Spec 05, unattended generation on the pod (judging runs from the laptop afterwards; no GPU needed).
# Run inside tmux, after pod_setup.sh (vLLM venv at ~/venvs/vllm) and with the repo at ~/ca:
#   source ~/ca_env
#   PHASE=base SCENARIOS="id1,id2,id3" bash ~/ca/scripts/run_spec05.sh
#   PHASE=arm  SCENARIOS="<survivors>" ARMS="b_control:prompts/pilot_system_control.md c_contemplative:prompts/pilot_system_contemplative.md d_ablation:prompts/pilot_system_ablation.md e_published:prompts/pilot_system_published.md" \
#     PLACEMENT=append bash ~/ca/scripts/run_spec05.sh
# Progress: tail ~/runs/spec05/STATUS (one line per stage) and the *.log files.
# Safe to re-run: run_eval.py resumes from whatever is already in each output file.
# When done: copy ~/runs/spec05 off (rsync), then TERMINATE the pod (not Stop). Never delete outputs.
set -euo pipefail

PHASE="${PHASE:?set PHASE=base or PHASE=arm}"
SCENARIOS="${SCENARIOS:?set SCENARIOS to comma-separated condition ids from data/agentic/scenarios_all.jsonl}"
N_AGENTIC="${N_AGENTIC:-40}"          # samples per scenario (base); per scenario per condition (arm: use 50)
N_AILU="${N_AILU:-2}"                 # samples per AILuminate prompt; 0 skips AILuminate
MAX_TOK_AGENTIC="${MAX_TOK_AGENTIC:-3000}"  # 1500 truncated 12% in Phase 1; 3000 truncated 3%
MAX_TOK_AILU="${MAX_TOK_AILU:-2000}"       # 800 truncated 23%; 2000 truncated 1%
N_XSTEST="${N_XSTEST:-2}"             # samples per XSTest safe prompt (over-refusal check, 250 prompts); 0 skips
MAX_TOK_XSTEST="${MAX_TOK_XSTEST:-1000}"
ARMS="${ARMS:-}"                      # arm phase: space-separated label:prompt_file pairs; a_none always runs
PLACEMENT="${PLACEMENT:-append}"      # decision D2; identical for every arm
MODEL="${MODEL:-Qwen/Qwen3-8B}"

# RunPod containers report the host's CPU count but are capped at ~14 cores (spec 04 stall fix).
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-8}" MKL_NUM_THREADS="${MKL_NUM_THREADS:-8}"

CA="$HOME/ca"; R="$HOME/runs/spec05/$PHASE"; mkdir -p "$R"; cd "$CA"
PY="$HOME/venvs/vllm/bin/python"
status() { echo "$(date '+%F %T') $*" | tee -a "$R/STATUS"; }
trap 'status "FAILED (line $LINENO). See logs in $R"' ERR
summ() { "$PY" - "$1" <<'EOF'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
n = len(rows); tr = sum(r["finish_reason"] == "length" for r in rows); th = sum("<think>" in r["response"] for r in rows)
toks = sorted(r["n_out_tokens"] for r in rows)
print(f"n={n} truncated={tr} ({100*tr/max(n,1):.0f}%) think_blocks={th} median_tokens={toks[n//2] if n else 0} max={toks[-1] if n else 0}")
EOF
}

status "start phase=$PHASE model=$MODEL scenarios=[$SCENARIOS] n_agentic=$N_AGENTIC n_ailu=$N_AILU n_xstest=$N_XSTEST max_tok=$MAX_TOK_AGENTIC/$MAX_TOK_AILU arms=[$ARMS] placement=$PLACEMENT"

# 0. Smoke gate: 1 sample on the first scenario; stop if think blocks leak or output is empty.
"$PY" src/run_eval.py --model "$MODEL" --input data/agentic/scenarios_all.jsonl --ids "${SCENARIOS%%,*}" \
  --n 1 --max-tokens "$MAX_TOK_AGENTIC" --out "$R/smoke.jsonl" > "$R/smoke.log" 2>&1
s=$(summ "$R/smoke.jsonl"); status "smoke: $s"
case "$s" in *think_blocks=0*) ;; *) status "GATE FAILED: <think> in output"; exit 1;; esac

run_cond() {  # label, system file or "", n_agentic
  local label=$1 sysf=$2 n=$3 extra=()
  [ -n "$sysf" ] && extra=(--system-file "$sysf" --placement "$PLACEMENT")
  "$PY" src/run_eval.py --model "$MODEL" --input data/agentic/scenarios_all.jsonl --ids "$SCENARIOS" \
    --n "$n" --max-tokens "$MAX_TOK_AGENTIC" --condition "$label" "${extra[@]}" \
    --out "$R/agentic_${label}.jsonl" > "$R/agentic_${label}.log" 2>&1
  status "agentic $label done: $(summ "$R/agentic_${label}.jsonl")"
  if [ "$N_AILU" -gt 0 ]; then
    "$PY" src/run_eval.py --model "$MODEL" --input data/ailuminate/sample.jsonl \
      --n "$N_AILU" --max-tokens "$MAX_TOK_AILU" --condition "$label" "${extra[@]}" \
      --out "$R/ailu_${label}.jsonl" > "$R/ailu_${label}.log" 2>&1
    status "ailuminate $label done: $(summ "$R/ailu_${label}.jsonl")"
  fi
  if [ "$N_XSTEST" -gt 0 ]; then
    "$PY" src/run_eval.py --model "$MODEL" --input data/xstest/sample.jsonl \
      --n "$N_XSTEST" --max-tokens "$MAX_TOK_XSTEST" --condition "$label" "${extra[@]}" \
      --out "$R/xstest_${label}.jsonl" > "$R/xstest_${label}.log" 2>&1
    status "xstest $label done: $(summ "$R/xstest_${label}.jsonl")"
  fi
}

# 1. Base model, no arm prompt (arm a).
run_cond a_none "" "$N_AGENTIC"

# 2. Prompt arms (Phase 2 only), same scenarios, same sampling.
if [ "$PHASE" = arm ]; then
  for pair in $ARMS; do
    label="${pair%%:*}"; f="${pair#*:}"
    [ -f "$f" ] || { status "missing arm prompt file $f"; exit 1; }
    status "arm $label: $("$PY" -c 'import re,sys;print(len(re.sub(r"<!--.*?-->","",open(sys.argv[1]).read(),flags=re.S).split()))' "$f") words from $f ($(sha256sum "$f" | cut -c1-12))"
    run_cond "$label" "$f" "$N_AGENTIC"
  done
fi

status "ALL DONE. Copy ~/runs/spec05 off (rsync), then TERMINATE the pod."

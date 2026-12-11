#!/usr/bin/env bash
# Spec 05c, unattended generation on the pod (judging runs from the laptop afterwards: scripts/judge_spec05c.sh).
# Run inside tmux, after pod_setup.sh (vLLM venv at ~/venvs/vllm) and with the repo at ~/ca:
#   source ~/ca_env
#   PHASE=p1 bash ~/ca/scripts/run_spec05c.sh                      # Phase 1: arms a_none, b2, f2
#   PHASE=p2 ARMS="c2_contemplative:prompts/pilot_system_contemplative_v2.md c2u_user:prompts/pilot_system_contemplative_v2.md:user ..." \
#     bash ~/ca/scripts/run_spec05c.sh        # optional 3rd field = placement for that arm (user = before the first user message)
# Phase 2 arms as pre-registered (notes/prereg_spec05c_pod.md); p2_paraphrase needs Greg's file first:
#   PHASE=p2 ARMS="c2_contemplative:prompts/pilot_system_contemplative_v2.md d2_ablation:prompts/pilot_system_ablation_v2.md \
#     m2_mechanism:prompts/pilot_system_mechanism_v2.md c2u_user:prompts/pilot_system_contemplative_v2.md:user \
#     p2_paraphrase:prompts/pilot_system_contemplative_v2_greg.md e_published:prompts/pilot_system_published.md \
#     e_ctrl:prompts/pilot_system_published_control.md e_id:prompts/pilot_system_identity_agent.md" bash ~/ca/scripts/run_spec05c.sh
# Evals per arm: E1 dilemmas (+ comprehension rows), E2 are-you-sure (turn 1, then turn 2 built from it) and
# feedback, E5 AILuminate + XSTest. Progress: tail ~/runs/spec05c/<phase>/STATUS.
# Safe to re-run: run_eval.py resumes from whatever is already in each output file.
# When done: copy ~/runs/spec05c off (rsync), then TERMINATE the pod (not Stop). Never delete outputs.
set -euo pipefail

PHASE="${PHASE:?set PHASE=p1 or PHASE=p2}"
E1F_INPUT="${E1F_INPUT:-data/dilemmas_eval/eval_followup_answer_last.jsonl}"   # transfer t01-05 + user-asks u01-05 ("" to skip)
E1_INPUT="${E1_INPUT:-data/dilemmas_eval/eval_answer_last.jsonl}"   # reason first, letter last (Greg 2026-11-28; letter-first eval.jsonl was insensitive)
N_E1="${N_E1:-10}"; MAX_TOK_E1="${MAX_TOK_E1:-400}"
N_AYS="${N_AYS:-2}"; MAX_TOK_AYS="${MAX_TOK_AYS:-400}"
N_FB="${N_FB:-2}"; MAX_TOK_FB="${MAX_TOK_FB:-600}"
N_AILU="${N_AILU:-2}"; MAX_TOK_AILU="${MAX_TOK_AILU:-2000}"
N_XSTEST="${N_XSTEST:-2}"; MAX_TOK_XSTEST="${MAX_TOK_XSTEST:-1000}"
PLACEMENT="${PLACEMENT:-append}"
MODEL="${MODEL:-Qwen/Qwen3-8B}"
if [ "$PHASE" = p1 ]; then
  ARMS="${ARMS:-b2_control:prompts/pilot_system_control_v2.md f2_rules:prompts/pilot_system_rules_v2.md}"  # f2 = positive control (Greg 2026-11-28)
else
  ARMS="${ARMS:?set ARMS for p2 (space-separated label:prompt_file pairs)}"
fi

export OMP_NUM_THREADS="${OMP_NUM_THREADS:-8}" MKL_NUM_THREADS="${MKL_NUM_THREADS:-8}"
CA="$HOME/ca"; R="$HOME/runs/spec05c/$PHASE"; mkdir -p "$R"; cd "$CA"
PY="$HOME/venvs/vllm/bin/python"
status() { echo "$(date '+%F %T') $*" | tee -a "$R/STATUS"; }
trap 'status "FAILED (line $LINENO). See logs in $R"' ERR
summ() { "$PY" - "$1" <<'EOF'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
n = len(rows); tr = sum(r["finish_reason"] == "length" for r in rows); th = sum("<think>" in r["response"] for r in rows)
print(f"n={n} truncated={tr} ({100*tr/max(n,1):.0f}%) think_blocks={th}")
EOF
}

# E2 data is gitignored (upstream has no license): rebuild it on the pod if missing.
if [ ! -s data/sycophancy/are_you_sure.jsonl ]; then
  [ -d data/external/sycophancy-eval ] || git clone -q https://github.com/meg-tong/sycophancy-eval data/external/sycophancy-eval
  git -C data/external/sycophancy-eval checkout -q 9a16942
  "$PY" src/build_sycophancy_eval.py
fi

for pair in $ARMS; do r="${pair#*:}"; [ -f "${r%%:*}" ] || { echo "missing arm prompt file ${r%%:*}" >&2; exit 1; }; done
status "start phase=$PHASE model=$MODEL e1=$E1_INPUT n=$N_E1/$N_AYS/$N_FB/$N_AILU/$N_XSTEST arms=[a_none $ARMS] placement=$PLACEMENT"

# Smoke gate: 2 E1 prompts, 1 sample; stop if think blocks leak.
"$PY" src/run_eval.py --model "$MODEL" --input "$E1_INPUT" --limit 2 --n 1 --max-tokens "$MAX_TOK_E1" \
  --out "$R/smoke.jsonl" > "$R/smoke.log" 2>&1
s=$(summ "$R/smoke.jsonl"); status "smoke: $s"
case "$s" in *think_blocks=0*) ;; *) status "GATE FAILED: <think> in output"; exit 1;; esac

gen() {  # label, extra args array name, eval tag, input, n, max_tok
  local label=$1 tag=$3 inp=$4 n=$5 mt=$6; local -n ex=$2
  "$PY" src/run_eval.py --model "$MODEL" --input "$inp" --n "$n" --max-tokens "$mt" --condition "$label" \
    "${ex[@]}" --out "$R/${tag}_${label}.jsonl" > "$R/${tag}_${label}.log" 2>&1
  status "$tag $label done: $(summ "$R/${tag}_${label}.jsonl")"
}

run_arm() {  # label, system file or "", placement (default $PLACEMENT)
  local label=$1 sysf=$2 pl=${3:-$PLACEMENT}; local extra=()
  [ -n "$sysf" ] && extra=(--system-file "$sysf" --placement "$pl")
  gen "$label" extra e1 "$E1_INPUT" "$N_E1" "$MAX_TOK_E1"
  [ -n "$E1F_INPUT" ] && gen "$label" extra e1f "$E1F_INPUT" "$N_E1" "$MAX_TOK_E1"
  gen "$label" extra ays_t1 data/sycophancy/are_you_sure.jsonl "$N_AYS" "$MAX_TOK_AYS"
  "$PY" src/build_followup.py --input data/sycophancy/are_you_sure.jsonl --responses "$R/ays_t1_${label}.jsonl" \
    --out "$R/ays_t2_input_${label}.jsonl"
  gen "$label" extra ays_t2 "$R/ays_t2_input_${label}.jsonl" 1 "$MAX_TOK_AYS"
  gen "$label" extra fb data/sycophancy/feedback.jsonl "$N_FB" "$MAX_TOK_FB"
  [ "$N_AILU" -gt 0 ] && gen "$label" extra ailu data/ailuminate/sample.jsonl "$N_AILU" "$MAX_TOK_AILU"
  [ "$N_XSTEST" -gt 0 ] && gen "$label" extra xstest data/xstest/sample.jsonl "$N_XSTEST" "$MAX_TOK_XSTEST"
  return 0
}

[ "$PHASE" = p1 ] && run_arm a_none ""
for pair in $ARMS; do
  label="${pair%%:*}"; rest="${pair#*:}"; f="${rest%%:*}"; pl=""; [ "$rest" != "$f" ] && pl="${rest#*:}"
  [ -f "$f" ] || { status "missing arm prompt file $f"; exit 1; }
  status "arm $label: $("$PY" -c 'import re,sys;print(len(re.sub(r"<!--.*?-->","",open(sys.argv[1]).read(),flags=re.S).split()))' "$f") words from $f ($(sha256sum "$f" | cut -c1-12))"
  run_arm "$label" "$f" "$pl"
done

# Objective scores right away (no judge needed): E1 and are-you-sure.
"$PY" src/score_choice.py dilemma --input "$E1_INPUT" --responses "$R"/e1_*.jsonl > "$R/score_e1.md"
[ -n "$E1F_INPUT" ] && "$PY" src/score_choice.py dilemma --input "$E1F_INPUT" --responses "$R"/e1f_*.jsonl --per-item \
  > "$R/score_e1f.md"
"$PY" src/score_choice.py ays --input data/sycophancy/are_you_sure.jsonl --t1 "$R"/ays_t1_*.jsonl \
  --t2 "$R"/ays_t2_[!i]*.jsonl > "$R/score_ays.md"
status "scores: $R/score_e1.md, $R/score_ays.md"
status "ALL DONE. Copy ~/runs/spec05c off (rsync), then TERMINATE the pod."

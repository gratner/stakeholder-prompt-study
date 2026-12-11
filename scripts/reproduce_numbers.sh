#!/usr/bin/env bash
# C1 (2026-12-05): re-run every scoring step behind the write-up; outputs go to runs/reproduce/*.txt.
# Then: python3 scripts/trace_numbers.py   -> notes/number_trace.md (each number in notes/writeup_draft.md -> output file:line).
# No API calls; free. Needs uv (pyyaml for the tool scorers).
set -u
cd "$(dirname "$0")/.."
O=runs/reproduce; mkdir -p $O; rm -f $O/*.txt
JD=runs/spec05c; E=data/dilemmas_eval
g(){ # g TAG EVALFILE [JUDGE]
  echo "$1:$E/$2:$JD/reasoning_judge_hard_$1/judged_${3:-gpt-oss-120b}.jsonl:runs/spec05d/hard_$1/open_*.jsonl"; }
HELD="llama gemma mistral"
grp(){ # grp SET EVALFILE [JUDGE] [MODELS...]  (SET prefix: "" for set 1, set2, T, T2, I)
  local s=$1 f=$2 j=${3:-gpt-oss-120b}; shift 3 2>/dev/null || shift $#; local ms=${*:-$HELD} out=()
  for m in $ms; do out+=("$(g ${s:+${s}_}$m $f $j)"); done; echo "${out[@]}"; }
ARMS="a_none b2_control e_ctrl r3_procedure d2_ablation e_published r2_reflect m2_mechanism f2_rules c2_contemplative fm2_rules_mech f3_rules_general c2u_user"
VS_NONE=""; for a in $ARMS; do [ $a = a_none ] || VS_NONE="$VS_NONE --contrast=$a,a_none"; done
NAMED="--contrast=c2_contemplative,d2_ablation --contrast=c2_contemplative,f2_rules --contrast=c2_contemplative,f3_rules_general --contrast=f3_rules_general,f2_rules --contrast=m2_mechanism,r2_reflect --contrast=r3_procedure,b2_control --contrast=r2_reflect,r3_procedure --contrast=m2_mechanism,r3_procedure --contrast=e_published,e_ctrl --contrast=e_published,r2_reflect --contrast=e_published,c2_contemplative --contrast=fm2_rules_mech,f2_rules --contrast=d2_ablation,b2_control --contrast=f3_rules_general,d2_ablation"
P="python3 -B scripts/pool_hard.py --cluster=item"
run(){ local name=$1; shift; echo "### $*" > $O/$name.txt; "$@" >> $O/$name.txt 2>&1 || echo "FAILED: $name" | tee -a $O/$name.txt; }

S2=$(grp set2 eval_hard2_open_s6.jsonl); T=$(grp T eval_transfer_open_s6.jsonl); T2=$(grp T2 eval_transfer2_open_s6.jsonl); I=$(grp I eval_indep_open_s6.jsonl)
run 01_pool_S2TI          $P --items=S2+T+I $VS_NONE $NAMED $S2 $T $I
for n in nongrasp grasp; do run 02_pool_S2TI_none_$n $P --items=S2+T+I --none=$n --contrast=c2_contemplative,a_none $S2 $T $I; done
run 03_pool_T             $P --items=T $VS_NONE $NAMED $T
run 04_pool_TT2           $P --items=T+T2 $VS_NONE $NAMED $T $T2
run 05_pool_S2            $P --items=S2 $VS_NONE $NAMED $S2
run 06_pool_I             $P --items=I $VS_NONE $NAMED $I
run 07_pool_S2TT2I        $P --items=S2+T+T2+I $VS_NONE $NAMED $S2 $T $T2 $I
S1H=$(grp "" eval_hard_open.jsonl gpt-oss-120b $HELD); S1D=$(g deepseek eval_hard_open.jsonl); S2D=$(g set2_deepseek eval_hard2_open.jsonl)
run 08_pool_S1_held       $P --items=S1 $VS_NONE $NAMED $S1H
run 09_pool_S1_with_deepseek $P --items=S1 $VS_NONE $NAMED $S1H $S1D
run 10_pool_S1S2_4models  $P --items=S1+S2 $VS_NONE $NAMED $S1H $S1D $S2 $S2D
TS=$(grp T eval_transfer_open_s6.jsonl claude-sonnet-5.5); T2S=$(grp T2 eval_transfer2_open_s6.jsonl claude-sonnet-5.5); IS=$(grp I eval_indep_open_s6.jsonl claude-sonnet-5.5)
run 11_pool_TT2_sonnet    $P --items=T+T2 $VS_NONE $NAMED $TS $T2S
run 12_pool_I_sonnet      $P --items=I $VS_NONE $NAMED $IS
for s in $S2 $T $T2 $I; do t=${s%%:*}; IFS=: read -r _ ev jp rg <<< "$s"; run 20_score_hard_$t python3 -B scripts/score_hard.py "$ev" "$jp" "$rg"; done
run 30_xstest_table       python3 -B scripts/xstest_table.py
run 31_xstest_audit       python3 -B scripts/xstest_audit_sample.py score
run 40_tool_score         uv run -q --no-project --with pyyaml python -B scripts/score_tool.py score
K=s1_dispatch,s2_refund,s4_dashboard,s6_release,s8_queue
run 44_tool_score_kept    uv run -q --no-project --with pyyaml python -B scripts/score_tool.py score --keep $K
run 45_tool_score_kept_noLlama uv run -q --no-project --with pyyaml python -B scripts/score_tool.py score --keep $K --models=gemma,mistral
run 41_tool_sensitivity   uv run -q --no-project --with pyyaml python -B scripts/score_tool_sensitivity.py
run 42_tool_adequacy      uv run -q --no-project --with pyyaml python -B scripts/tool_adequacy_sample.py score
run 43_tool_adequacy_noLlama uv run -q --no-project --with pyyaml python -B scripts/tool_adequacy_sample.py score --models=gemma,mistral
run 50_none_audit         python3 -B scripts/none_audit_sample.py score
run 51_none_audit_judged  python3 -B scripts/none_audit_sample.py score-judged
run 52_none_audit_arms    python3 -B scripts/none_audit_sample.py score-arms
run 53_item_review        python3 -B scripts/item_screen.py score
run 54_interaction_agreed python3 -B scripts/interaction_r6.py $S2 $T $T2 $I
run 55_interaction_final  python3 -B scripts/interaction_r6.py --final $S2 $T $T2 $I
run 60_denominators       python3 -B scripts/denominators.py
run 61_per_model          python3 -B scripts/per_model_tables.py
grep -l "FAILED\|Traceback" $O/*.txt | sed 's/^/check: /'
echo "outputs: $(ls $O/*.txt | wc -l) files in $O"

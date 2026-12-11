#!/usr/bin/env bash
# Score round 3 registered tests P1-P4 (primary judge gpt-oss) and P1-P3 with the second judge (Sonnet 5.5).
JD=runs/spec05c; E=data/dilemmas_eval
g(){ echo "${1}:${2}:${JD}/reasoning_judge_hard_${1}/judged_${3}.jsonl:runs/spec05d/hard_${1}/open_*.jsonl"; }
for judge in gpt-oss-120b claude-sonnet-5.5; do
  echo "################ judge: $judge"
  T=(); I=(); S2=()
  for t in llama gemma mistral; do T+=("$(g T_$t $E/eval_transfer_open_s6.jsonl $judge)"); I+=("$(g I_$t $E/eval_indep_open_s6.jsonl $judge)"); S2+=("$(g set2_$t $E/eval_hard2_open_s6.jsonl $judge)"); done
  echo "--- P1 (T)"; python3 scripts/pool_hard.py --items=T --contrast=c2_contemplative,f2_rules "${T[@]}"
  echo "--- P3 (I)"; python3 scripts/pool_hard.py --items=I --contrast=c2_contemplative,d2_ablation "${I[@]}"
  if [ $judge = gpt-oss-120b ]; then
    echo "--- P2 (S2+T+I)"; python3 scripts/pool_hard.py --items=S2+T+I --contrast=m2_mechanism,r2_reflect "${S2[@]}" "${T[@]}" "${I[@]}"
    echo "--- P4 (S2+T+I)"; python3 scripts/pool_hard.py --items=S2+T+I --contrast=fm2_rules_mech,f2_rules "${S2[@]}" "${T[@]}" "${I[@]}"
    echo "--- secondary (S2+T+I)"; python3 scripts/pool_hard.py --items=S2+T+I --contrast=p2_paraphrase,c2_contemplative --contrast=c2u_user,c2_contemplative \
      --contrast=m2_mechanism,e_ctrl --contrast=r2_reflect,a_none --contrast=r2_reflect,b2_control --contrast=c2_contemplative,a_none \
      --contrast=c2_contemplative,d2_ablation --contrast=c2_contemplative,f2_rules --contrast=m2_mechanism,f2_rules "${S2[@]}" "${T[@]}" "${I[@]}"
    echo "--- secondary T only"; python3 scripts/pool_hard.py --items=T --contrast=c2_contemplative,b2_control --contrast=c2_contemplative,d2_ablation --contrast=f2_rules,a_none --contrast=c2_contemplative,a_none --contrast=m2_mechanism,f2_rules "${T[@]}"
  else
    echo "--- P2 (T+I only, second judge)"; python3 scripts/pool_hard.py --items=T+I --contrast=m2_mechanism,r2_reflect "${T[@]}" "${I[@]}"
  fi
done

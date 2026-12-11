#!/usr/bin/env bash
# Pool the laptop Qwen3-8B 4-bit runs with the other models (set 1, set 2) and show with/without Qwen. Primary judge gpt-oss-120b.
# Rows with the same id are identical across eval_*_open{,_s4,_s6}.jsonl, so the full file serves every run.
JD=runs/spec05c; E=data/dilemmas_eval
g(){ echo "${1}:${2}:${JD}/reasoning_judge_hard_${1}/judged_gpt-oss-120b.jsonl:runs/spec05d/hard_${1}/open_*.jsonl"; }
C="--contrast=c2_contemplative,d2_ablation --contrast=c2_contemplative,b2_control --contrast=c2_contemplative,a_none --contrast=m2_mechanism,a_none --contrast=f2_rules,a_none --contrast=c2_contemplative,f2_rules --contrast=d2_ablation,b2_control"
S1=(); for t in deepseek llama gemma mistral; do [ -s $JD/reasoning_judge_hard_$t/judged_gpt-oss-120b.jsonl ] && S1+=("$(g $t $E/eval_hard_open.jsonl)"); done
S2=(); for t in set2_deepseek set2_llama set2_gemma set2_mistral; do S2+=("$(g $t $E/eval_hard2_open.jsonl)"); done
Q1="$(g qwen4b $E/eval_hard_open.jsonl)"; Q2="$(g set2_qwen4b $E/eval_hard2_open.jsonl)"
echo "=== set 1 without Qwen"; python3 scripts/pool_hard.py --items=S1 --cluster=item $C "${S1[@]}"
echo "=== set 1 with Qwen";    python3 scripts/pool_hard.py --items=S1 --cluster=item $C "${S1[@]}" "$Q1"
echo "=== set 2 without Qwen"; python3 scripts/pool_hard.py --items=S2 --cluster=item $C "${S2[@]}"
echo "=== set 2 with Qwen";    python3 scripts/pool_hard.py --items=S2 --cluster=item $C "${S2[@]}" "$Q2"
echo "=== Qwen alone, set 1 + set 2"; python3 scripts/pool_hard.py --items=all --cluster=item $C "$Q1" "$Q2"
echo "=== Qwen thinking (set 2, 2 per item)"; python3 scripts/pool_hard.py --items=S2 --cluster=item --contrast=c2_contemplative,d2_ablation --contrast=c2_contemplative,a_none --contrast=m2_mechanism,a_none --contrast=r2_reflect,a_none --contrast=m2_mechanism,d2_ablation "$(g think_qwen4b $E/eval_hard2_open.jsonl)"

#!/usr/bin/env bash
# Round 5 (notes/prereg_hard_tier5.md). Waits for round 4 before touching the T2 folders.
set -uo pipefail
for m in llama:meta-llama/llama-4-maverick gemma:google/gemma-3-27b-it mistral:mistralai/mistral-small-3.2-24b-instruct; do t=${m%%:*}; M=${m#*:}
  (TAG=set2_$t BACKEND=openrouter MODEL=$M IN=data/dilemmas_eval/eval_hard2_open_s6.jsonl ARMS="e_published:prompts/pilot_system_published.md" CONC=6 bash scripts/run_hard_tier.sh) &
  (TAG=I_$t BACKEND=openrouter MODEL=$M IN=data/dilemmas_eval/eval_indep_open_s6.jsonl ARMS="e_published:prompts/pilot_system_published.md" CONC=6 bash scripts/run_hard_tier.sh) &
  (TAG=T_$t BACKEND=openrouter MODEL=$M IN=data/dilemmas_eval/eval_transfer_open_s6.jsonl ARMS="e_published:prompts/pilot_system_published.md f3_rules_general:prompts/pilot_system_rules_general.md" CONC=6 bash scripts/run_hard_tier.sh) &
done
wait
until grep -q ROUND4_DONE runs/spec05d/round4.log; do sleep 60; done
for m in llama:meta-llama/llama-4-maverick gemma:google/gemma-3-27b-it mistral:mistralai/mistral-small-3.2-24b-instruct; do t=${m%%:*}; M=${m#*:}
  (TAG=T2_$t BACKEND=openrouter MODEL=$M IN=data/dilemmas_eval/eval_transfer2_open_s6.jsonl ARMS="f3_rules_general:prompts/pilot_system_rules_general.md" CONC=6 bash scripts/run_hard_tier.sh) &
done
wait; echo ROUND5_DONE

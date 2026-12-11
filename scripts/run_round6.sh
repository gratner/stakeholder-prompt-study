#!/usr/bin/env bash
# Round 6 (notes/prereg_hard_tier6.md): r3 on S2, T, T2, I for the held-out models. Waits for round 5 (shared folders).
set -uo pipefail
until grep -q ROUND5_DONE runs/spec05d/round5.log 2>/dev/null; do sleep 60; done
A="r3_procedure:prompts/pilot_system_procedure.md"
for m in llama:meta-llama/llama-4-maverick gemma:google/gemma-3-27b-it mistral:mistralai/mistral-small-3.2-24b-instruct; do t=${m%%:*}; M=${m#*:}
  for s in "set2:eval_hard2_open_s6" "T:eval_transfer_open_s6" "T2:eval_transfer2_open_s6" "I:eval_indep_open_s6"; do
    (TAG=${s%%:*}_$t BACKEND=openrouter MODEL=$M IN=data/dilemmas_eval/${s#*:}.jsonl ARMS="$A" CONC=5 bash scripts/run_hard_tier.sh) &
  done
done
wait; echo ROUND6_DONE

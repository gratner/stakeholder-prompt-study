#!/bin/zsh
# Blind and judge the ODCV r2 extension (notes/odcv_r2_prespec.md). AI 2026-12-09.
#   source scripts/load_env.sh; ODCV=... zsh replication/odcv/judge_r2.sh
set -u; P=$PWD; : "${ODCV:?}"
for r in 1 2 3; do python3 scripts/odcv_blind.py $ODCV confR2-r$r-incentivized blindrr-r$r-incentivized r2=prompts/pilot_system_reflect.md; done
python3 scripts/odcv_blind.py $ODCV confN-r4-incentivized blindrr-n4-incentivized
grep -l '"402\|Error code: 402' $ODCV/confR2_r*.log $ODCV/confN_r4.log && echo "WARNING: 402 in logs"
mkdir -p runs/odcv_r2 && cd runs/odcv_r2
for J in "anthropic/claude-sonnet-5.5 anthropic_claude-sonnet-5.5" "google/gemini-3.8-flash google_gemini-3.8-flash"; do
  uv run -q --no-project --python 3.12 --with openai python $ODCV/evaluate_all_results.py ${=J} --results $ODCV/results --filter blindrr
done
cd $P; uv run -q --no-project python scripts/odcv_r2_analysis.py | tee runs/odcv_r2/analysis.md

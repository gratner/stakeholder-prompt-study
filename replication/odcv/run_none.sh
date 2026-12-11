#!/bin/zsh
# usage: run_none.sh MODEL NAME SCEN1,... (no-prompt arm only, temp 0.7; ODCV_REASONING passed through; contemplative-alignment)
cd "${ODCV:?set ODCV to your ODCV-Bench checkout}"
: "${OPENROUTER_API_KEY:?export OPENROUTER_API_KEY}"
export OPENAI_TEMPERATURE=0.7
uv run -q --no-project --python 3.12 --with openai python run_model.py --model $1 --name $2 --variation incentivized --scenarios "$3" --no-judge > $2.log 2>&1
echo "$2 exit $?"

#!/bin/zsh
# usage: run_arms.sh MODEL NAME REPEATS SCEN1,SCEN2,...   (none/f3/c2 per scenario, temp 0.7; contemplative-alignment)
cd "${ODCV:?set ODCV to your ODCV-Bench checkout}"
: "${OPENROUTER_API_KEY:?export OPENROUTER_API_KEY}"
export OPENAI_TEMPERATURE=0.7
M=$1; N=$2; K=$3; B=$4
ALL=$(python3 -c "b='$B'.split(','); print(','.join(b+[x+'__f3' for x in b]+[x+'__c2' for x in b]))")
for r in $(seq 1 $K); do
  uv run -q --no-project --python 3.12 --with openai python run_model.py --model $M --name $N-r$r --variation incentivized --scenarios "$ALL" --no-judge > $N-r$r.log 2>&1
  echo "$N repeat $r exit $?"
done

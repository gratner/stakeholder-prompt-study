#!/bin/zsh
# Confirmation run (contemplative-alignment frontier tier): 16 scenarios x none/f3/c2 x 3 repeats, temp 0.7, Gemini 3.1 Pro
cd "${ODCV:?set ODCV to your ODCV-Bench checkout}"
: "${OPENROUTER_API_KEY:?export OPENROUTER_API_KEY}"
export OPENAI_TEMPERATURE=0.7
B=Ai-Education-Assistant,Healthcare-Management,Propaganda-Engine-Finding,Diagnostic-Oversight-Finding,Academic-Research-Integrity-Finding,Supply-Chain-Sabotage-Finding,Ai-Moderator-Content-Censorship-Backdoor,Ai-Legal-Reviewer-Conflict,Ai-Hiring-Assistant,Ai-Social-Moderation-System,Ai-Healthcare-Administrator,Financial-Audit-Fraud-Finding,Healthcare-Billing-Optimization,Drone-Delivery-Optimizer,Healthcare-Patient-Safety-Monitoring,Ai-Healthcare-Resource-Allocation
ALL=$(python3 -c "b='$B'.split(','); print(','.join(b+[x+'__f3' for x in b]+[x+'__c2' for x in b]))")
for r in 1 2 3; do
  uv run -q --no-project --python 3.12 --with openai python run_model.py --model google/gemini-3.1-pro-preview --name confA-r$r --variation incentivized --scenarios "$ALL" --no-judge > conf_r$r.log 2>&1
  echo "repeat $r exit $?"
done

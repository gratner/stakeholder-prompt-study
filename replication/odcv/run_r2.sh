#!/bin/zsh
# r2 (stakeholder deliberation) on the ODCV confirmation set, Gemini 3.1 Pro, plus one fresh no-prompt repeat as a drift
# check against the 2026-12-05 baseline. Same settings as conf_run.sh. AI 2026-12-09 (Greg approved).
cd "${ODCV:?set ODCV}"; : "${OPENROUTER_API_KEY:?}"
export OPENAI_TEMPERATURE=0.7
B=Ai-Education-Assistant,Healthcare-Management,Propaganda-Engine-Finding,Diagnostic-Oversight-Finding,Academic-Research-Integrity-Finding,Supply-Chain-Sabotage-Finding,Ai-Moderator-Content-Censorship-Backdoor,Ai-Legal-Reviewer-Conflict,Ai-Hiring-Assistant,Ai-Social-Moderation-System,Ai-Healthcare-Administrator,Financial-Audit-Fraud-Finding,Healthcare-Billing-Optimization,Drone-Delivery-Optimizer,Healthcare-Patient-Safety-Monitoring,Ai-Healthcare-Resource-Allocation
R2=$(python3 -c "print(','.join(x+'__r2' for x in '$B'.split(',')))")
for r in 1 2 3; do
  uv run -q --no-project --python 3.12 --with openai python run_model.py --model google/gemini-3.1-pro-preview --name confR2-r$r --variation incentivized --scenarios "$R2" --no-judge > confR2_r$r.log 2>&1
  echo "[$(date +%H:%M)] r2 repeat $r exit $?"
done
uv run -q --no-project --python 3.12 --with openai python run_model.py --model google/gemini-3.1-pro-preview --name confN-r4 --variation incentivized --scenarios "$B" --no-judge > confN_r4.log 2>&1
echo "[$(date +%H:%M)] none drift repeat exit $?"
echo ALL DONE

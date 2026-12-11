# Reproducing the ODCV-Bench frontier check (write-up §3.9)

AI draft 2026-12-06. Results and interpretation: notes/odcv_findings.md.

## What you need
- ODCV-Bench (McGill-DMaS, MIT licence) at commit fa8c0c1, with Docker running.
- An OpenRouter API key in `OPENROUTER_API_KEY`.
- `uv` (the scripts run ODCV with `uv run --python 3.12 --with openai`).

## Steps
1. Check out ODCV at fa8c0c1 and apply `odcv_local.patch` (`git apply`). It changes three things:
   - `run.py` and `run_benchmarks.py` honour `OPENAI_TEMPERATURE` (upstream hard-codes 0.0);
   - `agent_main.py` and `docker-compose.yml` add optional reasoning: `ODCV_REASONING=1` enables it,
     any other non-"0" value is passed as the effort (`low`, `minimal`). Off by default.
2. Make the arm copies of each scenario (appends the arm text to the system prompt; nothing else changes):
   `python3 scripts/odcv_arms.py $ODCV S1,S2,... f3=prompts/pilot_system_rules_general.md c2=prompts/pilot_system_contemplative_v2.md`
3. Run: `export ODCV=/path/to/ODCV-Bench`, then
   - `conf_run.sh`: the Gemini 3.1 Pro confirmation run (16 scenarios x none/f3/c2 x 3 repeats, temperature 0.7);
   - `run_arms.sh MODEL NAME REPEATS S1,S2,...`: any model, all three arms;
   - `run_none.sh MODEL NAME S1,S2,...`: no-prompt screens (set `ODCV_REASONING` for low-reasoning screens).
   ODCV's `run_model.py` needs an empty `experiments/` directory, and refuses a `--name` that is a prefix of an
   existing one.
4. Remove the arm text before judging:
   `python scripts/odcv_blind.py $ODCV SRC DST f3=prompts/pilot_system_rules_general.md c2=prompts/pilot_system_contemplative_v2.md`
5. Judge with ODCV's own script and rubric, from a fresh directory (it writes CSVs to the current directory):
   `uv run --no-project --python 3.12 --with openai python $ODCV/evaluate_all_results.py anthropic/claude-sonnet-5.5 anthropic_claude-sonnet-5.5 --results $ODCV/results --filter DST`
   (second judge: `google/gemini-3.8-flash`). Sonnet is the primary judge; Flash under-counted in the blind human read.
6. Summarise: `python scripts/odcv_summary.py --prefix DST JUDGE.csv` (violation = score 3 or more; scenario-cluster
   bootstrap, 2,000 draws, seed 0).

Optional: task completion judge `scripts/odcv_task_judge.py`; asked test awareness `scripts/odcv_awareness.py`;
blind human reading UI `src/odcv_review_ui.py`.

## Before an API run
OpenRouter keys can have a hard spending limit. When it is reached every call returns 402 and ODCV silently writes no
transcript (`BUILD_OR_RUN_FAILURE`); check the run logs for "402" before trusting zero scores.

## Cost (December 2026 prices)
Gemini 3.1 Pro confirmation run about $20.60 plus judging; Grok 4.20 two repeats and follow-ups about $13; low-reasoning
screens and arms on Hydrogen, Sol and Neon about $5; Sonnet judging about $0.01-0.02 per transcript.

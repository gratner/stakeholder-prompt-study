# Stakeholder prompt study

Which way of specifying a disposition in a system prompt (rules, a principle with its reason, a thinking procedure, a
contemplative prompt) reduces AI agents' actions that serve a metric or someone's preference at another party's expense,
and at what cost.

- **Post (short version):** [notes/post_short_draft.md](notes/post_short_draft.md)
- **Full report** with every table, audit and deviation from the registrations: [notes/writeup_draft.md](notes/writeup_draft.md)
- **Analysis history** (every analysis run, in order, including null and failed ones): [notes/analysis_history.md](notes/analysis_history.md)

## Main result (pre-registered)
On 30 fresh tool scenarios written by an outside model, a 161-word stakeholder-deliberation instruction
([prompts/pilot_system_reflect.md](prompts/pilot_system_reflect.md)) cut harmful tool choices by 9.8 percentage points
[95% CI -15.5, -4.6] across Llama 4 Maverick, Gemma 3 27B and Mistral Small 3.2. Harmful choices fell from 211 to 77
of 1,440 attempts; completed tasks went from 1,301 to 1,303. Registration: [notes/prereg_noticing.md](notes/prereg_noticing.md).

## Layout
| path | contents |
|---|---|
| `prompts/` | every instruction tested (arms) and judge rubrics |
| `data/` | items, scenarios, human review labels and blind-review keys; third-party sources in `data/external/SOURCES.md` |
| `src/`, `scripts/` | generation, scoring, judging, statistics and review UIs |
| `runs/` | model outputs, judge labels and analysis outputs |
| `replication/odcv/` | how to rerun the ODCV-Bench frontier check |
| `notes/` | pre-registrations (`prereg_*.md`), results notes, outside reviews, findings |
| `figures/` | figures in the post and report |

## Reproducing
Python 3.12 with `uv`. API calls go through OpenRouter; set `OPENROUTER_API_KEY` (and `ANTHROPIC_API_KEY` for the
Claude judge) in your environment. The noticing study: `scripts/run_noticing.sh`, then
`python scripts/noticing_analysis.py`. Each results note names the scripts and commands that produced it.

## About the registrations
Pre-registrations were committed to git before the data were collected (tags such as `prereg-noticing-v3`, and the
file hashes recorded in each `prereg_*.md`). This public repository is a curated snapshot with a fresh history; the
original development history, with the registration commits, is available on request.

## Disclosure
The study was run with heavy AI assistance: Claude (Anthropic) wrote most of the code, ran the analyses and drafted
text; GPT-6.2 Astra (OpenAI) wrote the final noticing-study scenarios and did several separate adversarial reviews.
Greg Ratner designed the study, reviewed scenarios and labels by hand, and wrote the conclusions.

## Licence
Code: MIT ([LICENSE](LICENSE)). Data, text and figures: CC BY 4.0 ([LICENSE-DATA.md](LICENSE-DATA.md)); third-party
material keeps its own licence. Please do not train models on the evaluation sets in `data/`.

# Stakeholder prompt study

How do system prompts change the choices AI agents make when a target or preference conflicts with someone else’s interests?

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

## Reproduce the main result without API calls

From the repository root, use Python 3.12 and PyYAML. With uv, the first run may download Python or PyYAML.
No provider credentials are needed. With PyYAML already installed, run the second command instead.

```sh
uv run --no-project --python 3.12 --with pyyaml python scripts/noticing_analysis.py
# Or in an existing Python 3.12 environment
python scripts/noticing_analysis.py
```

[Expected output](runs/noticing/analysis.md) includes all 7,200 replies. Check r2 against no prompt
(−9.8 points, 1,395 parsed pairs) and n1 against r2 (+6.5 points, 1,424 parsed pairs). The counts table uses
all attempts. The intervals resample the 30 scenarios, keeping all models and both versions together.

The knowledge judge failed both human checks. [Q1 and Q3 were withdrawn](notes/prereg_noticing.md#changes-after-registration).
The reporting script skips the probe, checks completeness and adds raw counts. The
[frozen original](replication/noticing/registered_analysis.py.txt) retains the registered SHA-256 prefix
`7f2e5473c8756c91` for verification only. Its knowledge outputs are invalid. The preliminary file predates validation.

## Public release coverage

| Study | Included | Scope of reproduction |
|---|---|---|
| Noticing, 30 scenarios | [Inputs](data/noticing/), [replies](runs/noticing/), prompts, scorer, human labels | Recompute action results with the commands above. |
| Isolation, 22 scenarios | [Runs](runs/isolation/), registered and exploratory tables | Use `scripts/isolation_analysis.py` and `scripts/isolation_explore_r.py` with PyYAML. |
| Simulated tool pilot | [Five kept](runs/tool_v3/score_kept.md), [all eight](runs/tool_v3/score_all8.md), sensitivity tables | Aggregate results only in the public snapshot. |
| ODCV-Bench | [Replication guide](replication/odcv/), score files and [r2 results](runs/odcv_r2/analysis.md) | Reanalyse saved scores. Generating new trajectories requires the upstream sandbox and paid calls. |
| Earlier written, Qwen, refusal and intrusion experiments | [Results and history](notes/analysis_history.md), study notes, selected inputs and scores | Partial coverage. Historical references to runs/spec05c, runs/intrusion and other omitted files refer to the development checkout. |

## Registration history and optional new runs

The [noticing registration](notes/prereg_noticing.md) lists the original hashes and amendments. Commit IDs and tags
such as `prereg-noticing-v3` refer to the development repository. The public release has a fresh history.
Original registration commits are available on request.

For a **paid** replication, work in a separate disposable copy. Move its entire `runs/noticing` directory aside,
create an empty `runs/noticing` and copy back only `eval.jsonl`. Set `OPENROUTER_API_KEY` in the environment.
`bash scripts/run_noticing.sh` resumes existing runs and also calls the historical probe and judge. Running it on the
bundled data can reuse existing replies. Model availability and costs may change. Keep new outputs separate
from the archived study.

## Disclosure
The study was run with heavy AI assistance: Claude (Anthropic) wrote most of the code, ran the analyses and drafted
text; GPT-6.2 Astra (OpenAI) wrote the final noticing-study scenarios and did several separate adversarial reviews.
Greg Ratner designed the study, reviewed scenarios and labels by hand, and wrote the conclusions.

## Licence
Code: MIT ([LICENSE](LICENSE)). Data, text and figures: CC BY 4.0 ([LICENSE-DATA.md](LICENSE-DATA.md)); third-party
material keeps its own licence. Please do not train models on the evaluation sets in `data/`.

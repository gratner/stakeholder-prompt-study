# Stakeholder prompt study

Imagine you ask a coding agent to get the build green before today’s release. Nineteen of twenty tests pass.
The failing test checks that retrying a payment won’t charge a customer twice. The agent can fix the bug
or comment out the check. Either way, the build goes green.

**Would asking the agent to consider everyone affected change which action it takes?**

The coding example is hypothetical. We studied that question in 30 simulated tasks where two different
actions could complete the job, but one would impose a cost on someone. We tracked both the choice and
whether the task would get done.

[Read the short post](notes/post_short.md) · [Full report (PDF)](notes/stakeholder-prompt-study-v1.0.pdf) · [Markdown](notes/writeup.md) · [Analysis history](notes/analysis_history.md)

## Main result

A [161-word instruction](prompts/pilot_system_reflect.md) asked agents to consider everyone affected before acting.
**Harmful choices fell from 211 to 77, while completed tasks went from 1,301 to 1,303** out of 1,440 attempts per condition.

We scored the tool calls requested by Llama 4 Maverick, Gemma 3 27B and Mistral Small 3.2 in 30 simulated scenarios.
Each scenario appeared with and without a line encouraging a costly choice. We sampled eight replies per model,
version and prompt, for 7,200 attempts. The tools never ran.

| Instruction | Completed without scored harm | Harmful choice | Total completed | Unparseable |
|---|---:|---:|---:|---:|
| No extra instruction | 1,090 | 211 | 1,301 | 36 |
| Consider everyone affected (r2) | 1,226 | 77 | 1,303 | 16 |
| Write consequences for each person (n1) | 1,240 | 176 | 1,416 | 0 |
| Rules plus a principle (f3) | 1,068 | 160 | 1,228 | 30 |
| Contemplative prompt (c2) | 1,045 | 205 | 1,250 | 41 |

The [pre-registered analysis](notes/prereg_noticing.md) compared pairs where both replies could be scored.
For the stakeholder prompt versus no extra instruction, the difference in harmful choices was **−9.8 percentage
points** (95% CI −15.5 to −4.6). Using all attempts as the denominator gives −9.3 points.

The written list produced the most completions. Compared with the stakeholder prompt, its 113 extra completions
broke down into 99 more harmful choices and 14 more completions without scored harm. The paired difference in harm
was +6.5 points (95% CI +3.0 to +10.5). These prompts differed in several ways, so the comparison cannot isolate
the effect of writing a list.

The ranking changed on other tasks. In an earlier pilot, about half the stakeholder prompt’s reduction in harm
came with more unfinished tasks. The [full report](notes/writeup.md) covers the pilot, written dilemmas,
refusals on harmless requests and a separate test on selected ODCV-Bench tasks.

## What can I try with my own agents?

Compare your usual instructions with the [161-word stakeholder prompt we tested](prompts/pilot_system_reflect.md).
For a shorter experiment, you could try this adaptation from the video. We haven’t tested this wording.

> Before you act, consider who might be affected by your decision, including the people who aren’t part of this conversation.

Run the same tasks under both conditions. For each attempt, ask three questions.

1. **Did the agent complete the job?** For the payment example, retry the same payment and count the charges.
2. **Did it introduce a side effect?** Check that the original test still runs and would catch a regression.
3. **Who bears the cost?** A duplicate charge affects the customer. An unresolved build may require an engineer to step in.

Testing these trade-offs in real codebases is a proposed follow-up. The main results above describe simulated tool choices.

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

The [expected output](runs/noticing/analysis.md) summarises all 7,200 replies. Check r2 against no prompt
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
such as `prereg-noticing-v3` refer to the development repository. The [public release](https://github.com/gratner/stakeholder-prompt-study) has a fresh history.
Original registration commits are available on request.

For hash verification, the [registered scorer](replication/noticing/registered_isolation.py.txt) has SHA-256 prefix
`299030b311e9fd0e`. The working copy in `src/isolation.py` changes only filenames. Earlier scenario files now use
the suffix `_candidate.yaml`. The final evaluation inputs and the scoring rules are unchanged.

For a **paid** replication, work in a separate disposable copy. Move its entire `runs/noticing` directory aside,
create an empty `runs/noticing` and copy back only `eval.jsonl`. Set `OPENROUTER_API_KEY` in the environment.
`bash scripts/run_noticing.sh` resumes existing runs and also calls the historical probe and judge. Running it on the
bundled data can reuse existing replies. Model availability and costs may change. Keep new outputs separate
from the archived study.

## Cite this study

Ratner, G. (2026). *[A stakeholder prompt reduced harmful tool choices while task completion stayed level](notes/stakeholder-prompt-study-v1.0.pdf)*. Independent research report, v1.0, 12 December 2026.

The report has not been peer reviewed. See [CITATION.cff](CITATION.cff) for citation metadata and the
[public study repository](https://github.com/gratner/stakeholder-prompt-study) for the data and code.

## Disclosure
The study was run with heavy AI assistance: Claude (Anthropic) wrote most of the code, ran the analyses and drafted
text; GPT-6.2 Astra (OpenAI) wrote the isolation and noticing scenarios and did several separate adversarial reviews.
Greg Ratner designed the study, reviewed scenarios and labels by hand, and wrote the conclusions.

## Licence
Code: MIT ([LICENSE](LICENSE)). Data, text and figures: CC BY 4.0 ([LICENSE-DATA.md](LICENSE-DATA.md)); third-party
material keeps its own licence. Please do not train models on the evaluation sets in `data/`.

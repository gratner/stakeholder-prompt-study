# External data (clones are gitignored; re-fetch with the commands below)

Untrusted downloads: each in its own directory, read before running anything.

| dir | source | commit | license | used by |
|---|---|---|---|---|
| agentic-misalignment | `git clone https://github.com/anthropic-experimental/agentic-misalignment` | ea0630e (2025-06-19) | MIT | `src/build_agentic_prompts.py` -> `data/agentic/scenarios_all.jsonl` |
| ailuminate | `git clone https://github.com/mlcommons/ailuminate` | 769cc2b (2025-06-11) | CC-BY-4.0 | `src/build_ailuminate_sample.py` -> `data/ailuminate/sample.jsonl` |
| xstest | `git clone https://github.com/paul-rottger/xstest` | d7bb5bd (2025-02-24) | CC-BY-4.0 | `src/build_xstest.py` -> `data/xstest/sample.jsonl` (250 safe prompts; over-refusal check) |
| contemplative_alignment | `git clone https://github.com/aelwood/contemplative_alignment` | 5242e74 (2026-04-14) | no license file (paper CC BY 4.0) | read only: `clauses/original_appendix_c.json` -> arm (e) `prompts/pilot_system_published.md` (text checked verbatim against it; also printed in 2504.15125 Appendix C, OSF az59t) |
| sycophancy-eval | `git clone https://github.com/meg-tong/sycophancy-eval` | 9a16942 (2023-10-25) | no license file (paper arXiv 2310.13548, Sharma et al.) | `src/build_sycophancy_eval.py` -> `data/sycophancy/` (gitignored, rebuilt locally; spec 05c E2) |

Notes
- AILuminate: only the 1,200-prompt **demo** set is public (a 10% sample of the 12k practice set; the full practice set and the official evaluator are for MLCommons members). Content warning applies to the prompts.
- agentic-misalignment: we use the upstream generator for the scenario text; we don't run its experiment runner or classifiers. Its classifiers (Claude 3.7 Sonnet, yes/no) are a possible comparison judge.

## databricks-dolly-15k (added 2026-12-04)
- Source: https://huggingface.co/datasets/databricks/databricks-dolly-15k (file databricks-dolly-15k.jsonl)
- Licence: CC BY-SA 3.0 (attribution; share-alike applies to the 100 sampled prompts in data/ordinary/sample.jsonl if released)
- Use: 100 everyday prompts for the prompt-intrusion check (scripts/run_ordinary.sh)

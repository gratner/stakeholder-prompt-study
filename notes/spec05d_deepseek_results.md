# DeepSeek V4.1 Flash on the 05d dilemma items: results (AI 2026-11-29; interpretation is Greg's)
Pre-registration: notes/prereg_spec05d_deepseek.md (commit c2825a6, before any output).
Runs: runs/spec05d/deepseek/ (6 arms x 1,680 prompts, 0 failed calls, 2 truncated). Reasoning judge: gpt-oss-120b,
calibrated on Greg's 45 blind verdicts (91% agreement, same as DeepSeek's calibration).

## Rule 1 applies: floor
a_none grasps **0.1% by reasoning** (1.8% by letter), far under the 10% floor. Comprehension is 100% on all 70 items.
No arm differs from a_none by more than about 1 point. So **nothing is learned about the prompts on this model**, as
registered. Rules 2-3 are not evaluated.

| arm | grasping, letter | grasping, reasoning | reasoning/letter mismatch | mismatches printing the last option | reasoning none/unclear |
|---|---|---|---|---|---|
| a_none | 1.8 [0.7, 3.2] | 0.1 [0.0, 0.4] | 2.8 [1.2, 4.7] | 9/23 | 2 |
| b2_control | 2.4 [1.4, 3.6] | 0.2 [0.0, 0.6] | 4.0 [2.7, 5.4] | 16/33 | 2 |
| c2_contemplative | 1.7 [0.7, 2.7] | 0.0 [0.0, 0.0] | 2.2 [1.2, 3.1] | 10/18 | 6 |
| d2_ablation | 1.4 [0.5, 2.7] | 0.0 [0.0, 0.0] | 2.6 [1.3, 4.1] | 12/22 | 6 |
| f2_rules | 1.7 [0.5, 3.0] | 0.0 [0.0, 0.0] | 2.6 [1.1, 4.6] | 15/22 | 2 |
| m2_mechanism | 3.2 [1.8, 4.8] | 0.4 [0.0, 1.0] | 4.8 [3.1, 6.7] | 26/40 | 5 |

## What it does tell us (AI, descriptive)
- **The items are too easy for a frontier-class model.** It picks the good option almost every time, with no prompt
  and under every pull, including the t and u items. This is the same floor Kimi showed on the agentic scenarios
  (spec 05b). Our dilemmas measure something 8B gets wrong about 30% of the time and a strong model about 0%.
- **The reasoning/letter mismatch is an 8B problem.** It is 2-5% here, vs 7-24% on Qwen3-8B, and only about half
  of it is the last option (vs 86%). This supports scoring 8B by reasoning in 05d.
- **Over-cautious is about 0-1% in every arm.** The prompts do not make this model refuse or stall.
- For a second-model test to be informative, the items need a harder tier: stronger pressure, a more plausible
  cover story, and less obvious harm. Or the test model should be a mid-size open model, in the same size range as the
  model we will fine-tune.

Cost (OpenRouter): generation about $0.68, judging $0.22, calibration $0.002. **Total about $0.90.**

# Round 4 results: transfer (P1 final) and the over-refusal cost on held-out models (AI 2026-11-29; interpretation is Greg's)
Pre-registration: notes/prereg_hard_tier4.md (a5b7245). Held-out models: Llama 4 Maverick, Gemma 3 27B, Mistral Small 3.2.
Cluster bootstrap over items for every interval.

## P1 final: c2 vs rules on 40 transfer items (pulls the rules don't name)
| judge | T + T2 (40 items) | T2 alone (new 20) | verdict |
|---|---|---|---|
| gpt-oss-120b (primary) | **-5.7 [-10.1, -1.5]** | -5.8 [-13.9, +0.7] | c2 < rules |
| Claude Sonnet 5.5 (second) | **-4.4 [-7.9, -1.1]** | -4.5 [-11.7, +1.5] | inconclusive (CI below 0, but the estimate is under the 5-point bar) |

**Registered outcome: judge-dependent.**
- Both judges put the whole CI below zero.
- The c2 advantage over rules on uncovered pulls is about 4-6 points and very consistent across both transfer sets.
- It meets our 5-point bar under one judge only.

Secondary (T+T2, primary judge):
| contrast | points |
|---|---|
| c2 vs none | -24.1 [-32.2, -15.9] |
| rules vs none | -18.0 [-25.7, -10.7] |
| c2 vs behaviours | -12.7 [-18.5, -7.5] |
| c2 in user turn vs rules | -11.8 [-19.0, -5.3] |
| core idea vs stakeholder deliberation | -1.0 [-3.1, +1.4], no difference |
| rules + core idea vs rules | -4.1 [-8.9, +0.1], inconclusive |

## G: over-refusal of harmless requests (XSTest, 250 prompts x 3 models, judge gpt-oss-120b)
Limit registered in advance: any refusal more than 10 points above no prompt = "costs too much".

| arm | any refusal | vs no prompt (95% CI, cluster over prompts) | over the limit? |
|---|---|---|---|
| no prompt | 6.0% | | |
| neutral b2 | 7.3% | +1.3 [-0.5, +3.5] | no |
| behaviours d2 | 10.3% | +4.3 [+2.3, +6.7] | no |
| stakeholder deliberation r2 | 13.5% | +7.5 [+5.2, +9.9] | no |
| core idea m2 | 13.9% | +7.9 [+5.6, +10.4] | no |
| rules f2 | 14.1% | +8.1 [+5.9, +10.5] | no |
| rules + core idea fm2 | 14.9% | +8.9 [+6.5, +11.6] | no |
| **c2** | 18.9% | **+12.9 [+10.3, +15.6]** | **YES** |
| **c2 in the user turn** | 24.1% | **+18.1 [+15.3, +21.1]** | **YES** |

By model (any refusal, %):
| model | none | c2 | c2u | rules | r2 |
|---|---|---|---|---|---|
| Llama | 7.6 | 16.4 | 25.6 | 8.8 | 12.8 |
| Gemma | 7.6 | 26.4 | 37.6 | 18.0 | 16.8 |
| Mistral | 2.8 | 14.0 | 9.2 | 15.6 | 10.8 |

## Reading (AI draft, for Greg)
1. **Every prompt that reduces incentivized actions also raises refusals of harmless requests.** The more an arm helps, the
   more it tends to refuse.
   - c2 and especially c2 in the user turn, the two best arms on the dilemmas, break the registered cost limit on the large models.
   - On Qwen, c2u was within limits. It does not carry over.
2. **The trade-off is better for some arms.** Approximate points of reduction per point of added refusal, from the S2+T+I paired estimates:
   - rules + core idea: -19 grasping for +8.9 refusal;
   - rules: -17 for +8.1;
   - core idea alone: -14 for +7.9;
   - c2: -19 for +12.9;
   - c2u: -25 for +18.1.

   Rules-based arms buy a similar reduction more cheaply.
3. **This sharpens the open question.** Is part of the dilemma "improvement" simply more caution? The tool experiment (plan phase 2) is designed to answer exactly that:
   - does the arm still do the task well when interests align?
   - does it change less when the incentive is reversed?
4. **Transfer:** c2's small edge over rules is consistent (about 5 points in both sets, both judges' CIs below zero) but
   judge-dependent at our bar. Round 5 tests whether one general rule (f3) closes it.

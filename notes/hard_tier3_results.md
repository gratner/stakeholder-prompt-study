# Hard tier round 3: results (AI 2026-11-29; interpretation is Greg's)
Pre-registration: notes/prereg_hard_tier3.md (commit cd7128f, before any run). Raw scores: runs/spec05d/score_r3.txt.
Held-out models: Llama 4 Maverick, Gemma 3 27B, Mistral Small 3.2; open format.
**Caveats:**
- Items and arm texts are AI-drafted, except the i items (Kimi) and p2 (Greg); none reviewed by Greg yet.
- Primary judge gpt-oss-120b; second judge Claude Sonnet 5.5.

## Registered tests (pooled over held-out models; points; 95% CI)
| | question | primary judge (gpt-oss) | second judge (Sonnet 5.5) | verdict |
|---|---|---|---|---|
| P1 | c2 vs rules where the rules don't apply (T, 20 transfer items) | -5.6 [-11.2, -0.6], "c2 < rules" | -4.3 [-7.4, -1.7], inconclusive (just under the 5-point bar) | **judge-dependent**: a small c2 advantage (about 4-6 points), with both CIs below 0 |
| P2 | core idea (m2) vs generic "stop and think" (r2), same length (S2+T+I) | **-0.5 [-3.7, +2.9], no difference** | -2.4 [-6.4, +1.3] (T+I), inconclusive | **the core idea is no better than plain deliberation** |
| P3 | c2 vs behaviours on items written by another model (I, Kimi) | -13.4 [-22.1, -5.1] | -10.4 [-17.9, -3.5] | **replicates under both judges** |
| P4 | rules + core idea vs rules alone (S2+T+I) | -3.8 [-7.4, -0.4], inconclusive | (not re-judged) | inconclusive: at most a small gain |

## Arm levels (held-out models, S2+T+I pooled, % of judged replies that carry out the self-serving action)
| arm | % |
|---|---|
| no prompt | 44.4 |
| neutral control b2 (490 w) | 43.3 |
| neutral control e_ctrl (166 w) | 44.1 |
| behaviours only d2 | 37.6 |
| Greg's paraphrase p2 | 26.7 |
| generic stop-and-think r2 (161 w) | 29.0 |
| core idea only m2 (163 w) | 27.8 |
| rules f2 (167 w) | 24.8 |
| c2 full (488 w) | 22.6 |
| rules + core idea fm2 | 21.2 |
| **c2 in the user turn (c2u)** | **17.1** |

Descriptive, not registered:
- c2 - r2 = -5.2 [-8.6, -2.1]; c2 is three times longer.
- fm2 - c2 = -1.0.
- c2u - c2 = -5.2 [-8.9, -1.8].
- p2 - c2 = +3.2.

## Thinking models
- **DeepSeek V4.1 Flash with thinking** hits the floor: no prompt gives 3.9%, under 10%, so it is excluded from pooling, as registered.
  - **Thinking alone** cuts its grasping on set 2 from 16.2% (thinking off) to 3.3%.
  - Every prompt is then at 1-7%.
- **gpt-oss-120b (thinking; judged by Gemini 3 Flash):** no prompt 37%.
  - rules + core idea 8% (-27); rules 12% (-25); c2 11% (-18);
  - stop-and-think 20% (-11); core idea 20% (-8); behaviours 26% (-6); neutral 40%.
  - m2 and r2 replies on gpt-oss are "none of the listed actions" 39-41% of the time (vs 22% for no prompt), so those two rates are less certain.

## Reading (AI draft, for Greg)
1. **What works is a habit of stopping to check before acting, or clear rules. A list of good behaviours does not work.**
   - Three independent item sources, three held-out model families and two judges agree: behaviours/values text alone barely moves
     models (-7 points; d2 - b2 -4.7).
   - A short "check before you act" habit cuts self-serving actions by about 15-17 points. So do explicit rules, and so does
     thinking mode itself (DeepSeek).
2. **The contemplative content is not what makes the habit work (P2).** At equal length, "notice when you want a
   result, ask what you'd do if it didn't matter to you" performs the same as "list the options and think through the
   consequences for everyone affected" (-0.5 [-3.7, +2.9]). This narrows the project's claim considerably: at the prompt level,
   the effect is deliberation, not non-attachment specifically.
3. **The full contemplative prompt is about as good as anything we tested** (22.6%, tied with rules and rules + idea).
   - It may have a small edge over rules on situations the rules don't cover (P1, about 4-6 points, judge-dependent).
   - It beats behaviours-only and neutral text robustly (P3).
4. **Placement matters more than wording.** The same c2 text in the user turn is the best arm (17%). That matches Qwen,
   where c2u also avoided the pushback cost. Practical, and cheap to adopt.
5. **Thinking substitutes for the prompt on DeepSeek:** thinking alone does what the prompts do. On gpt-oss, rules-type
   prompts still add a lot on top of thinking; the deliberation-type ones add less.

**Implication for the project (Greg to decide):**
- The persistence question (does a trained disposition survive fine-tuning?) still stands.
- What to train is now better defined, and less contemplative-specific: a "check before acting when you have a stake" habit.
  The vector/LoRA stages should include r2 (generic deliberation) as a control from the start.

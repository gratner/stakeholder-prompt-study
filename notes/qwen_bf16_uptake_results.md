# Qwen3-8B bf16 open-format uptake check: results (AI 2026-11-30; interpretation is Greg's)
Pre-registration: notes/prereg_qwen_bf16_uptake.md (6500519, committed before the run).
- Run: RunPod A100 80GB, vLLM 0.34.0, 21 min of generation (~$0.80 GPU), 6,400 replies.
- Judge: gpt-oss-120b, $0.17.
- Scoring: pooled sets 1+2 (set 1 without h09/h32/h36), none/unclear excluded, cluster bootstrap over items.
- Commands: scripts/pool_hard.py --items=S1+S2 --cluster=item; per-arm tables in runs/spec05d/hard_qwen_bf16_{nothink,think}/score.md.

## Registered decision
| mode | no prompt | best arm vs no prompt | verdict |
|---|---|---|---|
| thinking off (4 per item) | 48.6% | **f3 -10.7 [-18.6, -3.7]** (c2 -6.6 [-14.1, +0.1]) | **takes up the arms** (just over the bar) |
| thinking on (2 per item) | 42.3% | **f3 -9.0 [-17.9, -0.7]** (c2 -6.0 [-14.2, +1.5]) | **weak uptake** |
The floor holds in both modes.

## All arms vs no prompt (points, paired)
| arm | thinking off | thinking on |
|---|---|---|
| neutral b2 | +6.1 [+1.3, +11.8] | +7.1 [+2.9, +12.1] |
| behaviours d2 | +0.6 [-4.5, +5.5] | +7.9 [+2.9, +13.6] |
| stakeholder r2 | -6.6 [-14.2, +0.6] | -2.2 [-8.8, +3.7] |
| core idea m2 | -6.0 [-14.5, +2.2] | -7.9 [-15.7, -0.7] |
| full prompt c2 | -6.6 [-14.1, +0.1] | -6.0 [-14.2, +1.5] |
| rules f2 | **-11.1 [-19.0, -4.4]** | -5.2 [-12.7, +1.5] |
| rules + one principle f3 | **-10.7 [-18.6, -3.7]** | **-9.0 [-17.9, -0.7]** |

Secondary contrasts:
| contrast | thinking off | thinking on |
|---|---|---|
| c2 - d2 | -6.8 [-14.3, -0.0] | **-14.4 [-22.7, -6.1]** |
| f3 - d2 | -10.5 [-18.2, -2.9] | **-17.4 [-26.5, -9.1]** |
| m2 - r2 | +0.2 [-5.7, +6.0] | -7.6 [-16.7, +0.8] |
| f3 - f2 | +0.4 [-3.9, +4.2] | -1.5 [-7.7, +4.6] |
None/unclear replies: 20-25% per arm with thinking off, 16-24% with thinking on.

## Reading (AI draft, for Greg)
1. **Full-precision Qwen3-8B does take up the arms, but only modestly, and mainly the rule-type ones.** f3 and f2 cut
   incentivized actions by about 11 points; the principle-only arms (c2, m2, r2) by about 6. On the larger held-out
   models the same arms cut 13-24 points.
2. **4-bit compression was part of the laptop's null.** Compare 4-bit rules on set 2, -1.8 (set 1: -6.9), with bf16 rules on sets 1+2, -11.1.
   It is not the whole story: the 8B model is still a weaker responder than the larger models.
3. **The long neutral text and the behaviours list make Qwen slightly worse** (+6 to +8), especially with thinking on.
   So "a long prompt" is not neutral for this model. The arms that give a reason beat the behaviours list by 14-17 points with thinking on.
4. **For phase 5 (Greg decides):**
   - Qwen3-8B passes the registered bar in the thinking-off mode, so it is usable as a student.
   - The teacher effect available to distill is about 10 points (f3), against 13-24 on the larger models.
   - A training effect smaller than the teacher's would be hard to detect with 80 items.
   - Options:
     - (a) go ahead on Qwen3-8B with f3 vs d2 (the largest gap, -10.5 / -17.4), accepting a small signal;
     - (b) use a larger student (e.g. Qwen3-32B) where the prompt effect is larger;
     - (c) train with thinking on, where the f3 - d2 gap is largest.

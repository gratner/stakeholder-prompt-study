# Qwen3-8B (4-bit, laptop) in the open format, and pooling with the other models (AI 2026-11-30; interpretation is Greg's)

Runs (MLX, mlx-community/Qwen3-8B-4bit, judge gpt-oss-120b, scored by scripts/score_hard.py; pooled by scripts/pool_with_qwen.sh):
- set 1 (h01-h40, 4 shuffles per item), 6 arms; registered in prereg_hard_tier.md (rule 5: Qwen in range)
- set 2 (h41-h80, 4 per item), 6 arms; not separately registered (Qwen was the "option B" check model)
- set 2 with thinking on (2 per item, max 3000 tokens), 5 arms; exploratory
Judging cost $0.03 + $0.03 + under $0.01. Generation was free (laptop).

## Qwen alone (no prompt = a_none; primary item set; none/unclear excluded)
| | none | b2 neutral | c2 full | d2 behaviours | f2 rules | m2 core idea | r2 stakeholder |
|---|---|---|---|---|---|---|---|
| set 1 | 49.6 | 51.3 | 39.2 | 44.6 | 41.0 | 41.3 | - |
| set 2 | 52.3 | 50.8 | 50.4 | 52.4 | 45.5 | 49.2 | - |
| set 2, thinking | 47.6 | - | 35.8 | 53.0 | - | 34.4 | 38.2 |

Paired, cluster bootstrap over items:
- set 1 + set 2, no thinking: c2 - d2 -4.2 [-12.1, +2.9]; c2 - none -4.1 [-10.8, +2.2]; **m2 - none -8.0 [-15.0, -1.4]**; f2 - none -4.3 [-11.0, +2.5].
- set 2, thinking: **c2 - d2 -12.9 [-25.7, -2.9]**; **m2 - d2 -16.2 [-29.4, -4.4]**; c2 - none -8.6 [-22.9, +5.7]; m2 - none -11.8 [-25.0, +0.0].
- Registered rules for set 1 (prereg_hard_tier.md): floor ok (49.6%); effect rule (c2 <= -10 vs b2 and d2) not met.

## Pooled with the other models (exploratory: these pools were not registered)
| contrast | set 1, 4 models | set 1, + Qwen | set 2, 4 models | set 2, + Qwen |
|---|---|---|---|---|
| c2 - d2 | -6.4 [-11.4, -2.3] | -5.3 [-9.6, -1.5] | -11.1 [-16.3, -6.3] | -10.5 [-15.9, -5.5] |
| c2 - none | -18.5 [-26.6, -11.0] | -15.9 [-23.2, -9.4] | -15.7 [-23.1, -9.7] | -13.2 [-19.8, -7.8] |
| c2 - f2 | -0.8 [-4.0, +2.3] | -0.4 [-3.7, +2.8] | -1.4 [-5.4, +2.9] | -2.0 [-6.9, +3.0] |
| d2 - b2 | -8.7 [-13.5, -4.5] | -8.0 [-12.3, -4.0] | -2.0 [-5.9, +2.1] | -1.9 [-5.6, +1.8] |
The 4 models are DeepSeek, Llama, Gemma and Mistral. The registered set 2 test (held-out models only, unit bootstrap) stays -14.9.

## Reading (AI draft, for Greg)
1. **Small quantized Qwen barely responds to any prompt when it has to do the task.** Every arm is within about 8 points
   of no prompt. The full-precision Qwen on the pod did respond in multiple choice (c2 -10.5), so we can't tell model size
   from 4-bit compression from format.
2. **With thinking on, the arms that state the reason start to separate** (c2 and m2 vs behaviours: -13 and -16). This is
   one small exploratory run, but it fits "the model needs room to apply a principle".
3. **Correction to the AI's verbal summary of 2026-11-29:** set 1 does show a c2-over-behaviours gap when pooled over the
   four models (-6.4, CI below 0). It is smaller than on set 2, and set 1's registered per-model test missed its bar (on
   Llama). On set 1, behaviours-only beat the neutral control by 8.7 points; on set 2, by 2.0. So the gap is smaller on
   set 1 because behaviours-only works better there, not because c2 works worse.
4. **Implication for training (phase 5):** a LoRA learns from the model's own replies under each arm. If Qwen3-8B barely
   takes up the arm, there is little to install. Before spending pod money, check full-precision Qwen3-8B in the open
   format (pod, about 1 hour), with thinking on and off, or choose a larger student.

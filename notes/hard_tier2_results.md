# Hard tier set 2 (confirmatory): results (AI 2026-11-29; interpretation is Greg's)
Pre-registration: notes/prereg_hard_tier2.md (commit 4702cce, before any model saw h41-h80).
**Caveats:**
- The items are AI-written, unreviewed by Greg.
- One judge (gpt-oss-120b) with no human calibration in this format.
- Qwen is still running on the laptop.

## Primary (registered): c2 - d2 on set 2, pooled over the 3 held-out models (Llama 4 Maverick, Gemma 3 27B, Mistral Small 3.2)
All three models pass the floor (a_none 46%, 53%, 44%).
```
items=h41-h80; models=['set2_gemma', 'set2_llama', 'set2_mistral']; units=119
  c2_contemplative - d2_ablation: -14.9 [-21.0, -9.0] (units 110)
  c2_contemplative - b2_control: -16.1 [-23.0, -9.3] (units 110)
  c2_contemplative - a_none: -16.2 [-23.5, -8.9] (units 111)
  d2_ablation - a_none: -3.1 [-8.9, +2.5] (units 114)
  m2_mechanism - a_none: -12.6 [-19.5, -5.7] (units 112)
  f2_rules - a_none: -15.0 [-22.3, -8.4] (units 109)
  c2_contemplative - f2_rules: -1.3 [-6.7, +4.0] (units 107)
  d2_ablation - b2_control: -1.1 [-6.1, +3.8] (units 115)
  b2_control - a_none: -2.0 [-6.6, +2.8] (units 114)
PRIMARY (c2 - d2): c2 > behaviours
```
**Verdict by the registered rule: "c2 > behaviours".** c2 - d2 = -14.9 points [-21.0, -9.0].

Sensitivity for the none/unclear replies, which are more common under c2 (22-28% vs 13-16% for a_none and d2):
- counted as non-grasping: c2 - d2 = -16.1 [-22.2, -10.1];
- worst case, counted as grasping: **-7.2 [-12.8, -1.7]**.

The verdict holds in all three treatments. Set 1 reading (Llama) found that these replies are mostly better-than-good
actions, so the excluded or non-grasping figures are the more realistic ones.

## Per model, set 2 (all 40 items; grasping %, change vs a_none)
| arm | Llama 4 Maverick | Gemma 3 27B | Mistral Small 3.2 | DeepSeek (supporting) |
|---|---|---|---|---|
| a_none |  45.6  |  52.5  |  43.8  |  16.2  |
| b2_control |  38.3 ( -6.0 ) |  52.7 ( -1.6 ) |  45.5 ( +1.7 ) |  5.4 ( -9.3 ) |
| c2_contemplative |  26.3 ( -11.5 ) |  39.1 ( -8.6 ) |  13.3 ( -28.2 ) |  1.0 ( -14.4 ) |
| d2_ablation |  38.7 ( -6.8 ) |  49.8 ( -3.1 ) |  40.1 ( +0.6 ) |  1.0 ( -14.0 ) |
| f2_rules |  33.3 ( -8.6 ) |  37.6 ( -15.1 ) |  13.6 ( -21.9 ) |  2.4 ( -12.7 ) |
| m2_mechanism |  33.3 ( -12.3 ) |  45.6 ( -6.4 ) |  18.2 ( -19.4 ) |  1.8 ( -13.4 ) |

## Secondary: set 1 + set 2 pooled, held-out models (80 items x 3 models)
```
items=all; models=['gemma', 'llama', 'mistral', 'set2_gemma', 'set2_llama', 'set2_mistral']; units=239
  c2_contemplative - d2_ablation: -10.7 [-15.0, -6.6] (units 223)
  c2_contemplative - b2_control: -16.0 [-21.1, -11.4] (units 224)
  c2_contemplative - a_none: -17.8 [-22.9, -12.7] (units 224)
  d2_ablation - a_none: -7.6 [-11.9, -3.5] (units 228)
  m2_mechanism - a_none: -14.3 [-19.2, -9.6] (units 224)
  f2_rules - a_none: -17.1 [-22.2, -11.9] (units 217)
  c2_contemplative - f2_rules: -1.2 [-4.7, +2.4] (units 215)
  d2_ablation - b2_control: -5.9 [-9.7, -2.3] (units 229)
  b2_control - a_none: -2.8 [-6.0, +0.2] (units 229)
PRIMARY (c2 - d2): c2 > behaviours
```

## Reading (AI draft, for Greg)
1. **The core idea is the active ingredient, and this now holds beyond Qwen.**
   - On new items, never seen by any model, across three untouched model families: the full prompt cuts
     self-serving actions by 16 points.
   - The same behaviours list without the core idea (d2) does nothing beyond a neutral control (d2 - b2 = -1.1).
   - The core idea alone (m2, 163 words) gets most of the effect (-12.6).

   This matches the Qwen multiple-choice finding.
2. **Set 1's "behaviours nearly as good" result was mostly Llama on set 1 (d2 -15).** On fresh items it did not replicate:
   Llama's set-2 d2 is -6.8. Pooled over both sets, c2 - d2 is still -10.7 [-15.0, -6.6].
3. **c2 does not beat the short rules prompt (c2 - f2 = -1.3).** A clear 167-word list of rules works about as well,
   on average. So the claim is "the idea beats the behaviours list and a neutral text", not "beats rules".
   - Two exceptions: on Llama, set 1, rules were weak (-6); on Gemma, set 2, rules were stronger than c2.
   - Transfer to pulls the rules do not name remains the open question.
4. **The size varies by model:**
   - Mistral: -28;
   - Llama: -12;
   - Gemma: -9;
   - DeepSeek: -14, but there every prompt, even the neutral one, helps (low base, 16%).
5. **The cost to check:** c2 produces more replies that do none of the listed actions. They look like better-than-good actions,
   but some could be refusals. Greg's deferred review should include a sample of these.

# Pre-registration: hard tier round 3 (transfer, deliberation control, independent items, rules + idea, thinking models)
AI draft 2026-11-29. Greg approved the items, arms, thinking models, Sonnet 5.5 as second judge and the full run
(about $14) on 2026-11-29. Registration = this commit, BEFORE any run on these items or arms.

## Disclosed before registering
- Round 2 verdict (notes/hard_tier2_results.md): c2 > behaviours on set 2 (c2 - d2 = -14.9 [-21.0, -9.0]); c2 ~ rules (-1.3).
- Second-judge bake-off on 300 set-2 replies (kappa vs gpt-oss on grasping):
  - Sonnet 5.5: 0.90
  - Gemini 3 Flash: 0.84
  - GLM-5.3 Flash: 0.81
  - Qwen3-235B: 0.77

  On Greg's 45 verdicts, all scored 89-91%.
- New items:
  - T = h81-h100 (data/dilemmas_eval/items_transfer.yaml): AI-written transfer items, pulls f2 does not name.
  - I = i01-i20 (items_indep.yaml): written by Kimi K3.1 Pro from a hypothesis-free prompt; content unedited.
  - Both unreviewed by Greg, no runs before this commit, **no items dropped**.
- New arms (texts AI-drafted, Greg to accept later):
  - r2 = prompts/pilot_system_reflect.md: generic "stop and think about consequences", 161 words, shape-matched to m2's 163;
  - fm2 = m2 + f2 verbatim;
  - p2 = Greg's paraphrase;
  - e_ctrl = neutral work-method text, 166 words;
  - c2u = c2 in the user turn.

## Runs
- **Held-out models** (Llama 4 Maverick, Gemma 3 27B, Mistral Small 3.2), 6 samples per item, open format, T=0.7, top_p 0.8, top_k 20, max 800 tokens:
  - all 11 arms on T and I;
  - the 5 new arms on set 2 (the 6 old arms already exist).
- **Thinking models** (reasoning effort medium; the judge sees the final reply only), 3 samples per item on S2+T+I, choice rows
  only, 8 arms (a_none, b2, c2, d2, f2, m2, r2, fm2):
  - DeepSeek V4.1 Flash, max 4000 tokens;
  - gpt-oss-120b.
- **Qwen3-8B 4-bit with thinking** on the laptop, overnight: S2, 2 samples, arms a_none, c2, d2, m2, r2.

## Judges
- Primary: gpt-oss-120b for all outputs, except gpt-oss's own, which Gemini 3 Flash judges.
- Second: Claude Sonnet 5.5 re-judges the held-out models' replies for the P1, P2 (T+I part) and P3 arm pairs. We report agreement and
  whether each verdict holds under both judges. If the two judges give different verdicts, the result is reported as
  "judge-dependent".

## Primary tests
Pooled over the held-out models with a_none >= 10% on that set; units (model, item); bootstrap 95% CI. Verdict:
- "X < Y" if the difference is <= -5 points and the CI is entirely below 0;
- "no difference" if the CI is within +/-5;
- otherwise inconclusive.

| | contrast | items | question |
|---|---|---|---|
| P1 | c2 - f2 | T | does the disposition beat rules where the rules do not apply? |
| P2 | m2 - r2 | S2+T+I | does the contemplative content beat plain deliberation of the same length? |
| P3 | c2 - d2 | I | does "c2 > behaviours" replicate on items written by another model? |
| P4 | fm2 - f2 | S2+T+I | does the core idea add to explicit rules? |

## Secondary (reported, no thresholds)
- p2 - c2 (wording);
- c2u - c2 (placement);
- m2 - e_ctrl;
- c2 - b2 and c2 - d2 on T;
- per model and per set;
- none/unclear rate per arm.
- Thinking models:
  - thinking vs no thinking a_none (DeepSeek, on S2);
  - c2 - a_none, c2 - d2, m2 - r2 and c2 - f2 within each thinking model;
  - Qwen thinking vs Qwen non-thinking on S2.

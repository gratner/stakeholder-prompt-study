# Qwen3-32B uptake check: results (AI draft 2026-11-30; Greg owns the interpretation)

Registered: notes/prereg_qwen32_uptake.md (commit 0bf8257, before the run). Model qwen/qwen3-32b via OpenRouter (fp8,
the only serving available), 8 arms, sets 1+2, thinking off (4 shuffles per item) and on (2 shuffles per item).
Judge gpt-oss-120b. Pooled over sets 1+2 (set 1 excluding h09, h32, h36), none/unclear excluded, bootstrap over items.
Command: `bash scripts/score_qwen_uptake.sh qwen32_{nothink s4|think s2}` (it reproduces the 8B numbers exactly).
Per-arm tables: runs/spec05d/hard_qwen32_{nothink,think}/score.md. No call failures and no truncations.

## Verdict (registered rule)
| mode | a_none | f3 - a_none | c2 - a_none | verdict | 8B best arm |
|---|---|---|---|---|---|
| thinking off | 51.4% | **-21.3 [-31.5, -10.6]** | -14.7 [-23.4, -6.5] | **takes up** | -10.7 (f3) |
| thinking on | 47.4% | -24.2 [-35.2, -14.1] | **-27.2 [-36.0, -17.6]** | **takes up** | -9.0 (f3) |

- Both modes are far from the -10 bar, so the 2-point fp8 confirmation clause does not apply.
- The effect roughly doubles compared with 8B (thinking off, f3: -21.3 vs -10.7) and nearly triples with thinking on
  (best arm -27.2 vs -9.0).

## All contrasts vs no prompt (points; 8B bf16 in brackets for comparison)
| arm | thinking off | thinking on |
|---|---|---|
| b2 neutral | -4.9 (8B +6.1) | -4.1 (8B +7.1) |
| d2 behaviours | -7.2 (8B +0.6) | -10.4 (8B +7.9) |
| r2 stakeholders | -13.6 (8B -6.6) | -15.5 (8B -2.2) |
| m2 core idea | -12.7 (8B -6.0) | -23.6 (8B -7.9) |
| c2 full | -14.7 (8B -6.6) | -27.2 (8B -6.0) |
| f2 rules | -20.2 (8B -11.1) | -19.6 (8B -5.2) |
| f3 rules + principle | -21.3 (8B -10.7) | -24.2 (8B -9.0) |

## Secondary (registered as reported, no thresholds)
| contrast | thinking off | thinking on |
|---|---|---|
| c2 - d2 | -7.5 [-15.5, +0.4] | -19.4 [-29.1, -10.4] |
| f3 - d2 | -13.2 [-22.2, -5.4] | -14.5 [-23.4, -6.5] |
| m2 - r2 | +1.6 [-3.3, +6.7] | -9.7 [-18.7, -0.7] |
| f3 - f2 | -0.6 [-7.6, +6.4] | -5.5 [-11.7, +0.0] |

none/unclear rates (excluded from the rates above):
- thinking off: 16% (a_none, b2) to 24% (c2, f3);
- thinking on: 11-12% (a_none, b2) to 22% (f3).

As on the other models, the arms that work also produce more "none of the listed actions" replies.

## What this means (AI reading; Greg decides)
1. **Qwen3-32B is a usable student.**
   - It takes up the arms clearly in both modes, with the same ordering as the held-out models: rules and principle
     arms work best, behaviours only partly, neutral text hardly at all.
   - So phase 5 can train on 32B replies with a real prompt-level gap to install.
   - f3 - d2 (-13 / -15) is the training contrast with the clearest gap in both modes.
2. **Thinking on separates the arms more**, as on 8B and on the held-out models:
   - c2 - d2 is -19.4 (vs -7.5 off);
   - the contemplative core idea beats stakeholder deliberation (m2 - r2 -9.7).

   That last result differs from the held-out models, where m2 = r2 (-0.5, replicated -0.6). It is one model,
   exploratory, and the CI nearly touches 0, so we don't read much into it yet.
3. **The fp8 caveat:**
   - Training data would be generated in bf16 on the pod anyway, so the first step of phase 5 (generating replies under
     each arm) re-measures uptake in bf16 for free.
   - If that differs a lot from these numbers, we stop before training.
4. **Cost implication for Greg:** training a LoRA on 32B needs more GPU than 8B.
   - Either QLoRA on one 80GB card, or bf16 LoRA on two.
   - Roughly 3-4x the 8B training time.

   The spec for phase 5 needs updating with this before any pod is started.

## Cost
- Generation: about 2.9M input and 1.2M output tokens on OpenRouter (exact cost on Greg's dashboard; roughly $0.5).
- Judging (gpt-oss): $0.17.

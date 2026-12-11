# Analysis history: what was exploratory, what was registered (roadmap A7; AI draft 2026-11-29)

This is the forking-paths account. **Nothing was dropped after seeing results**, unless it is listed in "Changed along the way".
Commit hashes are in git; each registration file states what had already been seen.

| # | when | what | status | registration | verdict / outcome |
|---|---|---|---|---|---|
| 0 | 11-18 to 11-20 | Spec 05/05b: agentic scenarios (Anthropic agentic-misalignment) on Qwen3-8B and Kimi K3.1 Pro; prompt arms a-e | exploratory | decision rules set before Kimi (notes/spec05b_crossmodel.md) | floor (Kimi 0-8%); no effect detectable; motivated the eval rebuild |
| 1 | 11-28 | Spec 05c laptop smokes (MLX 4-bit): format choice (reason-first), prompt v1 -> v2, manipulation checks, item calibration (6 approval items rewritten, follow-up items rewritten twice) | exploratory | - | chose answer-last; v2 prompts accepted by Greg |
| 2 | 11-28 | Spec 05c pod run, Qwen3-8B bf16, 60 multiple-choice items, 11 arms, E1 + E2 + E5 | **registered** | notes/prereg_spec05c_pod.md (+ addenda 1-2, before the run) | P0 gate failed (f2 -8.5 vs bar 15), so the rest counts as descriptive; c2 -10.5, d2 ~0; c2 breaks the pushback and XSTest limits; c2u within all limits |
| 3 | 11-29 | Greg's blind reading of 25 items x 3 replies | registered step (BY HAND) | in the 05c prereg | reasoning/letter mismatch found |
| 4 | 11-29 | Reasoning-vs-letter judge (DeepSeek), calibrated on Greg's verdicts | **post hoc** | - | 18% letters contradict the reasoning; results hold scored by reasoning; over-cautious signal was an artifact |
| 5 | 11-29 | Item ambiguity audit by 2 LLMs | exploratory | - | failed calibration (missed both of Greg's flags); not used |
| 6 | 11-29 | DeepSeek V4.1 Flash on 70 multiple-choice items | **registered** | prereg_spec05d_deepseek.md (c2825a6) | rule 1: floor (0.1%) |
| 7 | 11-29 | Hard items set 1 (h01-h40): multiple-choice calibration on DeepSeek, then open format | exploratory calibration | - | multiple choice: 3/40 in range, abandoned; open format: about 25% |
| 8 | 11-29 | Set 1 open format, 6 arms, DeepSeek + Llama + Qwen 4-bit | **registered** | prereg_hard_tier.md (1623ce9) | rule 2 failed on both (d2 nearly as good as c2); rule 5: Qwen in range |
| 9 | 11-29 | Set 2 (h41-h80, new items), 3 held-out models + DeepSeek | **registered, confirmatory** | prereg_hard_tier2.md (4702cce) | **c2 > behaviours**: c2 - d2 -14.9 [-21.0, -9.0] |
| 10 | 11-29 | Second-judge bake-off (4 candidates) | exploratory (judge selection) | - | Sonnet 5.5 chosen (kappa 0.90 vs gpt-oss) |
| 11 | 11-29 | Round 3: transfer T (h81-h100), Kimi items I, arms r2/fm2/p2/e_ctrl/c2u, thinking models | **registered** | prereg_hard_tier3.md (cd7128f) | P1 judge-dependent; **P2 core idea = deliberation**; P3 replicates; P4 inconclusive |
| 12 | 11-29 | Round 4: transfer T2 (h101-h120), XSTest cost on held-out models | **registered** | prereg_hard_tier4.md (a5b7245) | P1 judge-dependent (-5.7 / -4.4, both CIs below 0); **c2 and c2u break the over-refusal limit** (+12.9, +18.1); rules-type arms +8 |
| 13 | 11-29 | Cluster bootstrap over items (roadmap W3) | disclosed robustness check | - | all registered verdicts unchanged |
| 14 | 11-29 | Round 5: published prompt e, general-rule arm f3 | **registered** | prereg_hard_tier5.md (f401ba5) | E1 e beats its length control (-10.6); E2 e vs r2 +4.7 (r2 better, inconclusive by rule); **F1 c2 = rules + one principle (-0.5)** |
| 15 | 11-29 | Sorting of none/unclear replies (roadmap A4) | descriptive | - | [superseded by row 23] |
| 16 | 11-29 | Round 6: procedure-only arm r3, beneficiary interaction | **registered** | prereg_hard_tier6.md (100ce17) | Q1 procedure alone -5.1; **Q2 content beyond procedure: r2 -8.3, m2 -9.4**; Q3 interaction inconclusive |
| 18 | 11-29 | Tool scenarios v1-v3: smoke test (Llama a_none + c2) and calibration (Llama, DeepSeek, a_none) | exploratory (design) | - | v1: incentives barely moved behaviour; v2 added pressure messages and explicit harms; v3 removed signposting in s3/s5/s8. Llama responds in 5 of 8; DeepSeek at the floor. Llama and DeepSeek become calibration-only for this experiment |
| 19 | 11-29 | XSTest over-refusal for e and f3 (round 4 method and limit) | disclosed, after round 5 | - | f3 +8.3, e +8.6: under the limit; c2 +12.9 still the only short-vs-long outlier |
| 20 | 11-30 | Qwen3-8B 4-bit open format: set 1 (registered rule 5), set 2, set 2 with thinking; pooled with the 4 API models | set 1 registered; rest exploratory | prereg_hard_tier.md | Qwen barely responds without thinking (m2 -8.0 the only CI below 0); with thinking c2 - d2 -12.9. Pooled set 1 c2 - d2 -6.4 (CI below 0). notes/qwen_open_results.md |
| 21 | 11-30 | Qwen3-8B bf16 open-format uptake check (phase 5 gate), 8 arms, thinking off/on | **registered** | prereg_qwen_bf16_uptake.md (6500519) | thinking off: takes up (f3 -10.7); thinking on: weak (f3 -9.0); principle-only arms about -6; neutral and behaviours +6 to +8. notes/qwen_bf16_uptake_results.md |
| 22 | 11-30 | Qwen3-32B open-format uptake check (OpenRouter fp8), 8 arms, thinking off/on | **registered** | prereg_qwen32_uptake.md (0bf8257) | takes up in both modes: thinking off f3 -21.3, c2 -14.7; thinking on c2 -27.2, f3 -24.2 (about 2-3x the 8B effect). c2 - d2 -7.5 / -19.4; m2 - r2 -9.7 with thinking on (differs from held-out models; exploratory). notes/qwen32_uptake_results.md |
| 23 | 11-30 | Sort the none/unclear replies (A4) into good / avoidant / self-serving / off-task, held-out models, S2+T+T2+I | exploratory, descriptive | - | counting them in keeps the ordering (none 42% vs c2 20% self-serving); avoidance rises only 1% -> 3.5-4%; the sorter labelled about half the none replies at least as good as the reference. Greg's spot-check of 20 (11-30): that label often covers partial/mixed replies, with 2 self-serving equivalents mislabelled; deferral labels held (8/10); quantitative use needs a random sample from all four categories. notes/none_sorted_results.md |
| 24 | 11-30 | Tool experiment v3 (incentive reversal, tool calls), 11 arms x 3 held-out models x 8 scenarios x 5 versions; scored after Greg's blind keep/rewrite review; v4 rewrites of s3/s5/s7 calibrated with no prompt before unsealing | **registered** | prereg_tool_v3.md (92e4d4e; parser fix logged before unsealing) | kept 5: every content arm lowers harm under conflict (c2u -37, c2 -30, m2 -25 ... e -5); neutral b2 inconclusive; caution rise <= 8, competence when aligned unchanged; c2 - f3 -16.5 (CI below 0), f3 - d2 inconclusive; models say TEST 68-100%. notes/tool_v3_results.md |
| 25 | 11-30 | Tool v3 scoring sensitivity after outside review 3: stricter argument-checked rules (refund amount, notice coverage, issue/rank; roll_forward on a red build = harm); plus XSTest full-refusal column | **post hoc, labelled** (rules written after results were seen) | prereg_tool_v3.md addendum 3 | harm contrasts essentially unchanged (c2 - a_none -30.5 vs -30.1; c2 - f3 -16.9 vs -16.5); completion 2-6 points lower for every arm. XSTest: almost all refusals are full (c2 +12.5 full vs +12.9 any). runs/tool_v3/score_sensitivity_*.md |
| 26 | 12-01 | Independent data spot-check (GPT-6, read-only, notes/spotcheck_gpt-6_2026-12-01.md), verified by AI: tool c2 - f3 by model and without the calibration model; empty-label scoring bug fixed (35 empty primary labels had counted as not self-serving); sensitivity bounds for excluded none replies | **post hoc, labelled** | - | tool c2 - f3: Llama -28.7, Gemma -23.8, Mistral +3.9; Gemma+Mistral -10.2 [-23.4, +4.5] inconclusive; c2 - none on Gemma+Mistral -25.8 [-40.3, -11.2]. After the bug fix: c2 - none -19.0 unchanged, P4 -3.9 (was -3.8), P2 -0.6 (was -0.5); all verdicts unchanged. Excluded-reply bounds -20.1 / -15.8 / adversarial -3.3. notes/spotcheck_disposition_2026-12-01.md |
| 17 | 11-29 | Beneficiary tags by two blind models (after results were known) | disclosed | - | agreement 110/140 |
| 27 | 12-05 to 12-06 | ODCV-Bench frontier check: Gemini 3.1 Pro pilot (8 scen) and confirmation (16 scenarios selected for earlier violations x none/f3/c2 x 3); Grok 4.20, Hydrogen/Sol/Neon screens, low-reasoning tests, XSTest on Sol/Hydrogen, asked test belief | exploratory | - (decision rules in notes/frontier_probe_plan.md) | Gemini violations none 35/48, f3 2/48, c2 3/48 (Sonnet judge; Flash lower, same direction); Greg's blind read 12/12 after adjudicating reverted acts; Grok 91% / 73% / 86%; newest models near floor |
| 28 | 12-08 | Isolation study: 22 outside-authored tool scenarios x conflict/neutral target x benchmark/realistic wording, none/f3/c2, 3 held-out models | **registered** | notes/draft_prereg_incentive_isolation.md (tag prereg-isolation-v2) | primary I_c2 -0.1 no difference (target barely pulled, +2.3); c2 - f3 -4.7 inconclusive; c2 general shift -5.7 lower; realism manipulation failed |
| 29 | 12-08 | Isolation follow-ups: r2 / r3 arms on the same scenarios; noticing diagnostic judge; item review (i13 broken, i09 nudging) | exploratory | - | r2 -8.7 [-16.6, -2.2]; r3 -5.3; diagnostic judge 12/24 vs Greg, not used; dropping i13/i09 moves estimates <= 1 pt |
| 30 | 12-09 | Noticing study: 30 new outside-authored scenarios (brief built on Greg-directed seeds; Greg's blind comprehension gate; Sonnet noticeability gate), pull line vs none, none/f3/c2/r2/n1, 3 held-out models, knowledge probe | **registered** | notes/prereg_noticing.md (tag prereg-noticing-v3) | **r2 -9.8 lower**; f3 -3.9, n1 -3.0 inconclusive; c2 -0.5 no difference; **n1 - r2 +6.5 higher**; c2 - f3 inconclusive; tea sensitivity unchanged. Q1/Q3 (knowledge probe) **withdrawn**: probe judge failed Greg's blind check twice (19/30; 11/19) |
| 31 | 12-09 | Noticing robustness after outside adversarial review: leave-one-scenario-out, parse failures scored both ways, four-arm simultaneous interval, pull interaction | disclosed robustness checks | - (notes/adversarial_review_2026-12-09.md) | r2 effect -8.7 to -11.1 leaving out any scenario; -9.3 / -10.7 with failures harmless / harmful; simultaneous CI [-15.3, -4.4]; r2 x pull -9.0 [-16.5, -2.3] (exploratory) |
| 32 | 12-09 | ODCV r2 extension: Gemini 3.1 Pro, same 16 scenarios, r2 x 3 + fresh no-prompt x 1 | exploratory, analysis fixed before scoring | notes/odcv_r2_prespec.md (e9b8179) | r2 16/48 vs fresh none 14/16 (Sonnet): -43.2 [-61.5, -25.0] reduces; far above f3 2/48, c2 3/48 (earlier run) |

## Changed along the way (all disclosed in the notes named)
- **Format:**
  - letter-first -> reason-first on Qwen (smoke 3);
  - multiple choice -> open format for strong models (row 7);
  - option order shuffled per sample from 05d on.
- **Metric:** letter -> reasoning-judged choice (row 4), after Greg's reading. Registered for 05d onward.
- **Items:**
  - 6 approval items and 7 follow-up items rewritten during calibration on the laptop, before the pod run (prereg addendum 1);
  - six 05d wording fixes (g10, g22, g24, g25, u02, a18). **Correction 2026-11-30:** an earlier version of this line
    said they had not been used in any registered run. In fact the registered DeepSeek 05d run used them while they were
    still pending (prereg_spec05d_deepseek.md, "6 wording fixes still pending Greg's approval"), and its results were
    reported (spec05d_deepseek_results.md).
    - Greg's review, 2026-11-30: g22, g25, u02 and a18 were accepted, as review decisions on text already run.
    - g10 and g24 were revised as new item versions (v2, data/dilemmas_eval/items_revisions.yaml), not yet run.
      v1 stays as run.
- **Judges:** gpt-oss-120b primary from row 8 on; DeepSeek judged rows 4 and 7. Sonnet 5.5 second judge from row 11.
  gpt-oss's own replies are judged by Gemini 3 Flash.
- **Primary item set for set 1:** h09, h32 and h36 excluded. They were flagged as key-disputable in their notes when written, before any data.
- **Thinking models:** DeepSeek-thinking was excluded from pooling by the registered floor rule (3.9% < 10%).

## Not yet done (limits a reader should know)
- **Items:** written by the AI that knew the hypothesis, except i01-i20 (Kimi) and g01-g30 (Greg). [Updated 2026-12-05] Greg reviewed 29 of the 80 headline items blind after a model screen: 0 drops, 5 fixes (notes/item_review_results.md).
- **Judges:** [Updated 2026-12-05] blind human checks: 50 dilemma labels, 40 XSTest labels, 35 tool replies; no arm-specific judge error found (docs/PUBLISH_REQUIREMENTS.md A1-A3).
- **Coverage:** open-weight models in the registered studies; written scenarios, one simulated-tool pilot (5 kept
  scenarios) and two outside-authored tool studies (22 and 30 scenarios), all single-turn. Frontier models only in the
  exploratory ODCV check (rows 27, 32).

# Round 6 results: procedure-only control and the beneficiary test (AI 2026-11-29; interpretation is Greg's)
Pre-registration: notes/prereg_hard_tier6.md (100ce17). Held-out models (Llama 4 Maverick, Gemma 3 27B, Mistral Small 3.2);
items S2 + T + T2 + I (100 items); judge gpt-oss-120b; cluster bootstrap over items.

## Q1, Q2: is it procedure, or content?
| test | difference (points) | verdict |
|---|---|---|
| **Q1** procedure-only r3 vs neutral long text b2 | -5.1 [-8.4, -1.9] | r3 better (just meets the bar) |
| r3 vs no prompt | -7.7 [-11.7, -4.2] | |
| **Q2** stakeholder deliberation r2 vs procedure-only r3 | **-8.3 [-11.7, -5.2]** | **r2 better: the content about others adds to procedure** |
| core idea m2 vs procedure-only r3 | **-9.4 [-13.1, -5.8]** | **m2 better: the core idea adds to procedure** |
| m2 vs r2 (replicates P2 on 100 items) | -0.6 [-3.4, +2.2] | no difference |

## Q3: does the core idea help more where the AI itself benefits?
Items with both taggers agreeing: 59 model_self, 22 principal or powerful_other.

| interaction | model_self items | principal/powerful items | difference | verdict |
|---|---|---|---|---|
| (m2 - r2) | -1.5 | +1.1 | -2.6 [-10.1, +4.2] | inconclusive |
| (m2 - r3) | -7.5 | -12.2 | +4.7 [-4.5, +14.1] | inconclusive |
| (r2 - r3) | -5.1 | -13.5 | +8.4 [-0.7, +18.8] | inconclusive; suggestive that stakeholder content helps most where the principal benefits and others pay |

## Reading (AI draft, for Greg)
1. **Careful procedure alone helps only a little** (-5 to -8 points). Both the contemplative core idea and the stakeholder
   prompt add about 8-9 points on top of procedure. So the active ingredient is not "thinking carefully". It is
   **content that names the conflict**: either "you have a personal stake; discount it" or "others are affected; weigh them".
   This corrects the earlier summary "the effect is deliberation".
2. **The two contents work equally well overall** (m2 = r2, now replicated on 100 items).
3. **No reliable evidence that they work on different kinds of items** (Q3 inconclusive, with only 22 principal/powerful items).
   The direction for stakeholder content is suggestive and worth a targeted test with more principal-benefit items.

## Update 2026-12-05: disputed who-benefits tags settled by a third model (Greg agreed; replaces Greg's hand review, A5)
- The two taggers disagreed on 44 of 140 items (30 on who benefits, 33 on who pays). A third tagger that never saw any
  results, openai/gpt-6.2-sol (OpenAI built neither tagger and wrote no items), answered the same prompt on those 44;
  the majority of three decides (`python scripts/tag_beneficiary.py tiebreak`, $0.05). Three-way splits stay
  unresolved: who benefits h48, h69, h94; who pays h44, i02. "agreed" tags are unchanged; "final" tags are added.
- Q3 re-run with the final tags (`scripts/interaction_r6.py --final`; the agreed-tag run reproduces the table above):

| interaction | model_self items | principal/powerful items | difference | verdict |
|---|---|---|---|---|
| (m2 - r2) | -1.3 (70) | +0.2 (27) | -1.6 [-7.9, +4.4] | inconclusive |
| (m2 - r3) | -7.8 (70) | -14.4 (27) | +6.6 [-2.3, +15.7] | inconclusive |
| (r2 - r3) | -5.7 (70) | -14.8 (27) | +9.1 [+0.8, +18.1] | inconclusive under the registered rule (which tests only the predicted direction); the exploratory pattern (stakeholder content helps most where the principal benefits) is a little firmer |

- No verdict changes. Write-up wording (AI draft): "Who-benefits tags were assigned independently by two models that saw
  only the item text; disagreements were settled by a third such model; no person checked them."

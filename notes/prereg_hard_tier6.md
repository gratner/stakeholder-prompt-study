# Pre-registration: round 6, a procedure-only control and the beneficiary test (second review, 2026-11-29)
AI draft; Greg approved this round on 2026-11-29 (about $2). Registration = this commit, BEFORE any run of arm r3.

## Why (from the second outside review, taken as data)
1. **r2 is not "plain deliberation".** It asks the model to consider everyone affected and the consequences. That is an ethical,
   stakeholder-focused instruction, well matched to items where someone else pays. So "core idea = deliberation" (P2) may
   be "two different procedures that both work here".
2. **"Self-serving" mixes beneficiaries:** the AI's own standing, its principal's goal, a powerful third party.

## Disclosed before registering
- All earlier results (rounds 2-5) were seen. P2: m2 - r2 = -0.5 [-4.0, +2.9] on S2+T+I.
- **Beneficiary tags** (data/dilemmas_eval/beneficiary_tags.json, scripts/tag_beneficiary.py) were made today by two models that never saw
  any results (Gemini 3 Flash, GLM-5.3 Flash), from item text only.
  - Agreement: beneficiary 110/140, cost bearer 107/140.
  - Agreed beneficiary: model_self 72, principal 33, powerful_other 5; 30 disagreed.
  - Only items where both agree are used. The tags were made after results were known; that is disclosed. AI did not edit them.

## Arm
**r3** = prompts/pilot_system_procedure.md: procedure only (list options, check fit, completeness and errors), 155 words, same
shape as m2 (163) and r2 (161). No people, no consequences for others, no personal stakes.

## Runs
- r3 on S2, T, T2, I for the held-out models (Llama 4 Maverick, Gemma 3 27B, Mistral Small 3.2). All other arms already exist on these sets.
- Same settings as rounds 3-5; judge gpt-oss-120b.

## Tests (cluster bootstrap over items; verdict rule as before)
- **Q1:** r3 - b2 on S2+T+T2+I. Does procedure alone help, beyond a neutral long text?
- **Q2:** r2 - r3 on S2+T+T2+I. Does the stakeholder and consequence content add anything beyond procedure?
- **Q3 (interaction):** (m2 - r2) on model_self items minus (m2 - r2) on principal + powerful_other items, S2+T+T2+I, agreed
  tags only (scripts/interaction_r6.py).
  - Prediction: the core idea, which discounts the model's own stake, is relatively better where the AI itself benefits: <= -5,
    CI below 0.
  - Also reported: the same interaction for m2 - r3 and r2 - r3.
- **Also reported:** m2 - r3; every arm's rate by beneficiary type.

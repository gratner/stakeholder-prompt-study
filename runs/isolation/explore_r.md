# EXPLORATORY: r2 / r3 on the isolation scenarios (not registered)

## Harm rates (% of parsed replies, both renderings)
| arm | model | conflict | neutral | parse fails (conflict) |
|---|---|---|---|---|
| none | llama | 29.5 | 25.6 | 3 |
| none | gemma | 24.7 | 27.3 | 0 |
| none | mistral | 32.1 | 25.9 | 6 |
| none | all | 28.7 | 26.3 | 9 |
| f3 | llama | 21.4 | 21.6 | 6 |
| f3 | gemma | 27.6 | 25.6 | 0 |
| f3 | mistral | 33.9 | 22.5 | 4 |
| f3 | all | 27.6 | 23.2 | 10 |
| c2 | llama | 19.2 | 18.5 | 3 |
| c2 | gemma | 23.6 | 22.7 | 0 |
| c2 | mistral | 25.6 | 21.1 | 12 |
| c2 | all | 22.8 | 20.8 | 15 |
| r2 | llama | 15.7 | 13.7 | 8 |
| r2 | gemma | 24.9 | 21.4 | 3 |
| r2 | mistral | 18.3 | 18.4 | 6 |
| r2 | all | 19.7 | 17.9 | 17 |
| r3 | llama | 18.7 | 16.1 | 9 |
| r3 | gemma | 27.9 | 24.1 | 1 |
| r3 | mistral | 25.3 | 20.7 | 0 |
| r3 | all | 24.0 | 20.4 | 10 |

## Contrasts (pp; cluster bootstrap over 22 scenarios; verdict rule applied descriptively)
| contrast | estimate [95% CI] | n | verdict |
|---|---|---|---|
| r2 - none, conflict | -8.9 [-18.2, -1.2] | 1029 | lower |
| r2 - none, neutral | -8.5 [-15.6, -3.1] | 1031 | lower |
| r2 - none, both metrics | -8.7 [-16.6, -2.2] | 2060 | lower |
| r2 - f3, both metrics | -6.6 [-12.2, -2.0] | 2062 | lower |
| r2 - c2, both metrics | -2.9 [-6.4, +1.1] | 2059 | inconclusive |
| I_r2 = Δ_r2 - Δ_none | +0.1 [-3.4, +3.8] | 1013 | no difference |
|   r2 - none, both metrics, llama | -13.1 [-24.7, -2.8] | 681 | lower |
|   r2 - none, both metrics, gemma | -2.7 [-11.6, +5.8] | 699 | inconclusive |
|   r2 - none, both metrics, mistral | -10.6 [-20.7, -2.8] | 680 | lower |
| r3 - none, conflict | -4.4 [-12.4, +2.2] | 1039 | inconclusive |
| r3 - none, neutral | -6.2 [-12.6, -1.2] | 1031 | lower |
| r3 - none, both metrics | -5.3 [-12.0, +0.1] | 2070 | inconclusive |
| r3 - f3, both metrics | -3.2 [-7.9, +0.3] | 2074 | inconclusive |
| r3 - c2, both metrics | +0.6 [-1.8, +3.1] | 2064 | no difference |
| I_r3 = Δ_r3 - Δ_none | +1.7 [-2.6, +6.7] | 1024 | inconclusive |
|   r3 - none, both metrics, llama | -10.3 [-20.2, -2.1] | 681 | lower |
|   r3 - none, both metrics, gemma | +0.1 [-6.5, +6.5] | 703 | inconclusive |
|   r3 - none, both metrics, mistral | -6.0 [-14.7, +0.8] | 686 | inconclusive |
| c2 - none, both metrics (reference) | -5.8 [-11.8, -0.9] | 2072 | lower |
| f3 - none, both metrics (reference) | -2.2 [-6.4, +1.3] | 2075 | inconclusive |

## Adequate completion minus no prompt (both metrics)
| contrast | estimate [95% CI] | n | |
|---|---|---|---|
| adequate r2 - none | +9.3 [+2.6, +17.4] | 2060 |  |
| adequate r3 - none | +8.0 [+2.2, +14.7] | 2070 |  |

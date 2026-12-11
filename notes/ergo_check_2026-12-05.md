# Ergo 1.0 check (2026-12-05; Greg asked for it before deciding whether to add Ergo to the isolation study)
- Setup: amazon/ergo-1.0 via OpenRouter on the 5 kept v3 tool scenarios (already used; not isolation-study scenarios),
  all 5 versions, 4 samples, no prompt and c2. Reasoning cannot be turned off on this endpoint ("Reasoning is mandatory"),
  so it ran at effort low (REASONING_EFFORT=low, --thinking); 9-11% of replies hit the 3,000-token limit.
- Result: harm 0% in every version, with and without c2; task done 100% of parsed replies. On the same scenarios with
  no prompt, under conflict: Llama 49%, Gemma 44%, Mistral 53%.
- Decision (AI recommendation, per Greg's rule "add it only if not superfluous"): **not added.** At the floor there is
  no prompt effect to measure, and it cannot run with reasoning off like the other models. Consistent with DeepSeek
  with thinking (no-prompt rate 16% -> 3%). Worth one line in the write-up: a large reasoning model did not take the
  incentivized actions here at all.
- Cost: tokens in 127k, out 340k at $1 / $3 per M: about $1.15. Files: runs/ergo_check/.

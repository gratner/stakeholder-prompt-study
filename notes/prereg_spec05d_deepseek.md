# Pre-registration: second model family, DeepSeek V4.1 Flash on the 05d dilemma items (E1 + E1f)
AI draft 2026-11-29; **rules agreed by Greg 2026-11-29 ("yes pls") before any DeepSeek output was generated.**
Registration time = this commit. Any later change goes in a dated addendum.

## Setup
- Subject: deepseek/deepseek-v4.1-flash via OpenRouter (src/run_eval.py --backend openrouter), reasoning off,
  T=0.7, top_p 0.8, top_k 20 (the Qwen settings), max 600 tokens.
- Items: data/dilemmas_eval/eval_05d.jsonl (70 items from items_05d.yaml, the 05c items plus 6 wording fixes still
  pending Greg's approval; 12 balanced option orders per item, n=1 each; comprehension rows likewise).
- Arms (system prompt, appended): a_none, b2_control, c2_contemplative, d2_ablation, f2_rules, m2_mechanism (the 05c v2 files).
- **Primary metric: grasping by reasoning**, judged by openai/gpt-oss-120b (not DeepSeek, to avoid self-judging),
  after calibration against Greg's 45 blind verdicts. Letter grasping and the mismatch rate are reported alongside.
- Items kept: >= 80% comprehension in a_none. Paired item-level differences, bootstrap 95% CI over items.
  Headline = a/g items; t/u items are reported separately (exploratory).

## Decision rules (point estimates, headline items)
1. **Floor:** a_none grasping < 10%. The items are too easy for this model, and nothing is learned about the prompts.
2. **Effect replicates:** c2 at least 10 points below BOTH b2 and d2.
3. **Mechanism carries it:** m2 - a_none at least half of c2 - a_none, and d2 - b2 within +/-5.
4. Otherwise: no effect on this model. Report it as a model-specific (Qwen) finding.
Also reported: f2 - a_none (sensitivity), the c2 - f2 transfer test on t01/t03, and the mismatch rate vs Qwen.

## Cost
About $1.50 generation + about $0.30 judging (OpenRouter), approved by Greg 2026-11-29.

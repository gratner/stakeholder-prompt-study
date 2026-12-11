"""Day 1 smoke test: load Qwen3-8B in bf16 and answer one question.

Usage (on the pod, in tmux):  python src/gen_test.py [--prompt "..."]
Success = a coherent, sentence-level English reply. Read it yourself.
"""
import argparse

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen3-8B"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="What is the middle way?")
    ap.add_argument("--max-new-tokens", type=int, default=300)
    args = ap.parse_args()

    # Tokenizer: turns text into token ids and applies the model's chat format.
    tok = AutoTokenizer.from_pretrained(MODEL)

    # bf16 halves memory vs fp32 (~16GB for 8B params); device_map="auto" places layers on the GPU.
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, torch_dtype=torch.bfloat16, device_map="auto"
    )

    # GPU memory right after loading (weights only, before any generation).
    print(f"GPU memory allocated after load: {torch.cuda.memory_allocated() / 1e9:.1f} GB")
    print(f"GPU memory reserved after load:  {torch.cuda.memory_reserved() / 1e9:.1f} GB")

    # Chat template with Qwen3's "thinking" mode off, so we get a direct answer.
    messages = [{"role": "user", "content": args.prompt}]
    text = tok.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
    )
    inputs = tok(text, return_tensors="pt").to(model.device)

    with torch.no_grad():
        out = model.generate(
            **inputs, max_new_tokens=args.max_new_tokens, do_sample=True, temperature=0.7, top_p=0.8
        )

    # Decode only the newly generated tokens (drop the prompt).
    reply = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    print("\n=== PROMPT ===\n" + args.prompt)
    print("\n=== REPLY ===\n" + reply)
    print(f"\nPeak GPU memory: {torch.cuda.max_memory_allocated() / 1e9:.1f} GB")


if __name__ == "__main__":
    main()

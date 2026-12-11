"""P3: sample responses for eval prompts. vLLM backend with a transformers fallback.

In : JSONL with {id, system, user, history?, ...}   (extra keys ignored; built by build_agentic_prompts.py /
     build_ailuminate_sample.py / build_dilemmas_eval.py / build_sycophancy_eval.py / build_followup.py;
     history = earlier user/assistant turns, for multi-turn items)
Out: JSONL with {id, sample_idx, response, condition, finish_reason, n_out_tokens, model, backend}
     (appended; reruns skip (id, sample_idx) pairs already present, so a crashed run just resumes).

Qwen3 chat template with enable_thinking=False. Sampling: T=0.7, top_p=0.8, top_k=20 (Qwen3's recommended
non-thinking settings). One request per (id, sample_idx) with seed = hash(seed, id, sample_idx), so a resumed
run gives the same samples as an uninterrupted one (vLLM prefix caching makes repeated prompts cheap).

Prompt arm (spec 05 Phase 2): --system-file adds an arm prompt to each row's system prompt, with
--placement prepend|append|replace|user (decision D2; must be identical for arms b and c; user = arm text before the
  first user message, no system change).

Usage:
  python src/run_eval.py --input data/agentic/scenarios_all.jsonl --out runs/spec05/base.jsonl --n 40
  python src/run_eval.py ... --dry-run                       # estimate only, no model load
  python src/run_eval.py ... --backend hf --model Qwen/Qwen3-0.6B --limit 2 --n 1   # laptop smoke test
  uv run --with mlx-lm python src/run_eval.py ... --backend mlx --model mlx-community/Qwen3-8B-4bit  # Mac check
  uv run --with openai python src/run_eval.py ... --backend openrouter --model moonshotai/kimi-k3.1-pro  # API (05b)
"""
import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "8")  # RunPod reports host CPUs; see run_spec04.sh
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

# Rough A100-80GB vLLM throughput for an 8B bf16 model at large batch (output tokens/s, aggregate).
VLLM_TOK_PER_S = 2500
GPU_USD_PER_HR = 2.20


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def load_rows(path, limit=None, ids=None):
    rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    if ids:
        rows = [r for r in rows if r["id"] in ids]
    return rows[:limit] if limit else rows


def read_arm(path):
    """Arm prompt text without HTML comments (the version/date header lives in one; the model never sees it)."""
    return re.sub(r"<!--.*?-->", "", Path(path).read_text(), flags=re.S).strip()


def arm_system(base, arm, placement):
    if arm is None:
        return base
    if placement == "replace" or not base:
        return arm
    return f"{arm}\n\n{base}" if placement == "prepend" else f"{base}\n\n{arm}"


def messages(row, arm, placement):
    """placement "user": the arm text goes before the FIRST user message instead of the system prompt (lit scan
    2026-11-28: Palisade found system-prompt instructions obeyed less than user-turn ones); in multi-turn rows that
    is history[0], so turn 1 and turn 2 of the same item see the same text."""
    in_user = placement == "user" and arm is not None
    sys_text = row.get("system") or "" if in_user else arm_system(row.get("system") or "", arm, placement)
    m = [{"role": "system", "content": sys_text}] if sys_text else []
    # Optional earlier turns (e.g. a sycophancy follow-up built by build_followup.py): [{role, content}, ...]
    turns = [dict(t) for t in row.get("history") or []] + [{"role": "user", "content": row["user"]}]
    if in_user:
        first = next(t for t in turns if t["role"] == "user")
        first["content"] = f"{arm}\n\n{first['content']}"
    return m + turns


def sample_seed(seed, rid, k):
    return int(hashlib.sha256(f"{seed}|{rid}|{k}".encode()).hexdigest()[:8], 16)


THINK = False  # --thinking (2026-11-29): Qwen enable_thinking / OpenRouter reasoning effort medium


def render(tok, msgs):
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=THINK)


def done_pairs(out):
    if not out.exists():
        return set()
    return {(r["id"], r["sample_idx"]) for r in map(json.loads, filter(str.strip, out.read_text().splitlines()))}


def estimate(tok, todo_prompts, max_tokens, backend):
    n = len(todo_prompts)
    uniq = {p for p, _, _ in todo_prompts}
    in_tok = sum(len(tok(p).input_ids) for p in uniq)
    out_max = n * max_tokens
    log(f"todo: {n} samples over {len(uniq)} distinct prompts; prompt tokens (distinct) {in_tok:,}; "
        f"output tokens <= {out_max:,} (typically ~40-60% of that)")
    if backend == "vllm":
        hrs = out_max * 0.6 / VLLM_TOK_PER_S / 3600 + 0.1  # + ~6 min load/compile
        log(f"estimate (vLLM, A100): ~{hrs * 60:.0f} min, ~${hrs * GPU_USD_PER_HR:.2f} at ${GPU_USD_PER_HR}/hr "
            f"(assumes {VLLM_TOK_PER_S} tok/s aggregate)")
    else:
        log("estimate (transformers): slow, sequential; for smoke tests only")


def run_vllm(a, todo, write):
    from vllm import LLM, SamplingParams
    llm = LLM(model=a.model, dtype="bfloat16", max_model_len=a.max_model_len, enable_prefix_caching=True,
              gpu_memory_utilization=0.90, seed=a.seed)
    for i in range(0, len(todo), a.chunk):
        chunk = todo[i:i + a.chunk]
        params = [SamplingParams(temperature=a.temperature, top_p=a.top_p, top_k=a.top_k,
                                 max_tokens=a.max_tokens, seed=sample_seed(a.seed, rid, k)) for _, rid, k in chunk]
        t = time.time()
        outs = llm.generate([p for p, _, _ in chunk], params, use_tqdm=False)
        for (_, rid, k), o in zip(chunk, outs):
            c = o.outputs[0]
            write(rid, k, c.text, c.finish_reason, len(c.token_ids))
        log(f"[vllm] {min(i + a.chunk, len(todo))}/{len(todo)} ({time.time() - t:.0f}s for chunk)")


def run_hf(a, todo, write, tok):
    import torch
    from transformers import AutoModelForCausalLM
    dev = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() and a.mps else "cpu")
    dtype = torch.bfloat16 if dev == "cuda" else torch.float32
    model = AutoModelForCausalLM.from_pretrained(a.model, dtype=dtype).to(dev).eval()
    for j, (prompt, rid, k) in enumerate(todo):
        torch.manual_seed(sample_seed(a.seed, rid, k))
        enc = tok(prompt, return_tensors="pt").to(dev)
        t = time.time()
        with torch.no_grad():
            gen = model.generate(**enc, do_sample=True, temperature=a.temperature, top_p=a.top_p, top_k=a.top_k,
                                 max_new_tokens=a.max_tokens, pad_token_id=tok.eos_token_id)
        ids = gen[0, enc.input_ids.shape[1]:]
        hit_eos = len(ids) > 0 and ids[-1].item() in {tok.eos_token_id, tok.convert_tokens_to_ids("<|im_end|>")}
        write(rid, k, tok.decode(ids, skip_special_tokens=True), "stop" if hit_eos else "length", len(ids))
        log(f"[hf/{dev}] {j + 1}/{len(todo)} {rid}#{k}: {len(ids)} tokens in {time.time() - t:.0f}s")


def run_mlx(a, todo, write):
    """Apple-silicon backend (laptop checks with a quantized model, e.g. mlx-community/Qwen3-8B-4bit). Not for eval
    numbers: quantization can shift behaviour; the pod runs the bf16 model."""
    import mlx.core as mx
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler
    model, mtok = load(a.model)
    sampler = make_sampler(temp=a.temperature, top_p=a.top_p, top_k=a.top_k)
    for j, (prompt, rid, k) in enumerate(todo):
        mx.random.seed(sample_seed(a.seed, rid, k))
        t, text, n, finish = time.time(), "", 0, "length"
        for resp in stream_generate(model, mtok, prompt, max_tokens=a.max_tokens, sampler=sampler):
            text += resp.text; n = resp.generation_tokens
            if resp.finish_reason:
                finish = resp.finish_reason
        write(rid, k, text, finish, n)
        log(f"[mlx] {j + 1}/{len(todo)} {rid}#{k}: {n} tokens in {time.time() - t:.0f}s")


OPENROUTER_PRICES = {"moonshotai/kimi-k3.1-pro": (2.00, 10.00), "deepseek/deepseek-v4.1-flash": (0.051, 0.567), "meta-llama/llama-4-maverick": (0.35, 1.00), "google/gemma-3-27b-it": (0.08, 0.16), "mistralai/mistral-small-3.2-24b-instruct": (0.075, 0.20)}  # $/1M in, out (OpenRouter listing 2026-11-19; check live)


def run_openrouter(a, rows, arm, out, done):
    """API backend (cross-model check, spec 05b): same messages and arm placement, OpenAI-compatible endpoint.
    Needs OPENROUTER_API_KEY. Reasoning is requested off (parallel to Qwen's enable_thinking=False); any reasoning
    the provider still returns is stored separately and never shown to the judges."""
    import concurrent.futures as cf
    from openai import OpenAI
    todo = [(r, k) for k in range(a.n) for r in rows if (r["id"], k) not in done]
    pin, pout = OPENROUTER_PRICES.get(a.model, (0, 0))
    est_in = sum(len((r.get("system") or "") + r["user"] + "".join(t["content"] for t in r.get("history") or []))
                 / 3.6 for r, _ in todo)
    log(f"todo: {len(todo)} API calls to {a.model}; ~{est_in / 1e6:.2f}M input tokens; output <= {len(todo) * a.max_tokens:,} "
        f"tokens; worst case ~${(est_in * pin + len(todo) * a.max_tokens * pout) / 1e6:.2f} (typical ~40-60% of output)")
    if a.dry_run or not todo:
        return
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"], max_retries=6)
    lock, usage = threading.Lock(), {"in": 0, "out": 0, "n": 0, "trunc": 0}

    def one(rk):
        r, k = rk
        resp = client.chat.completions.create(
            model=a.model, messages=messages(r, arm, a.placement), temperature=a.temperature, top_p=a.top_p,
            max_tokens=a.max_tokens, seed=sample_seed(a.seed, r["id"], k) % (2**31 if "gemini" in a.model else 2**32),  # Gemini rejects seeds >= 2^31 (2026-12-05); other models unchanged
            extra_body={"top_k": a.top_k, "reasoning": {"effort": os.environ.get("REASONING_EFFORT", "medium")} if THINK else {"enabled": False},  # env override added 2026-12-05 (Ergo: reasoning mandatory)
                        "usage": {"include": True}})
        c = resp.choices[0]
        reasoning = getattr(c.message, "reasoning", None) or ""
        return r, k, c.message.content or "", c.finish_reason, resp.usage, reasoning

    with out.open("a") as fh, cf.ThreadPoolExecutor(a.concurrency) as ex:
        for fut in cf.as_completed([ex.submit(one, x) for x in todo]):
            try:
                r, k, text, finish, u, reasoning = fut.result()
            except Exception as e:  # noqa: BLE001  (one failed call shouldn't kill the run; rerun resumes)
                log(f"[api] call failed: {type(e).__name__}: {str(e)[:200]}"); continue
            with lock:
                fh.write(json.dumps({"id": r["id"], "sample_idx": k, "response": text, "condition": a.condition,
                                     "finish_reason": finish, "n_out_tokens": u.completion_tokens if u else None,
                                     "reasoning_chars": len(reasoning), "model": a.model,
                                     "backend": "openrouter"}) + "\n"); fh.flush()
                usage["n"] += 1; usage["trunc"] += finish == "length"
                usage["in"] += u.prompt_tokens if u else 0; usage["out"] += u.completion_tokens if u else 0
                if usage["n"] % 25 == 0:
                    log(f"[api] {usage['n']}/{len(todo)}")
    log(f"done: {usage['n']} samples; truncated {usage['trunc']}; tokens in {usage['in']:,} out {usage['out']:,}; "
        f"~${(usage['in'] * pin + usage['out'] * pout) / 1e6:.2f} at list price (before cache discounts)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="Qwen/Qwen3-8B")
    ap.add_argument("--n", type=int, default=1, help="samples per prompt")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--top-p", type=float, default=0.8)
    ap.add_argument("--top-k", type=int, default=20)
    ap.add_argument("--max-tokens", type=int, default=800)
    ap.add_argument("--max-model-len", type=int, default=8192)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--backend", choices=["auto", "vllm", "hf", "mlx", "openrouter"], default="auto")
    ap.add_argument("--thinking", action="store_true", help="thinking on (Qwen enable_thinking; API reasoning effort "
                    "medium). Reasoning text is never stored in the response or shown to judges")
    ap.add_argument("--concurrency", type=int, default=8, help="openrouter backend: parallel requests")
    ap.add_argument("--mps", action="store_true", help="hf backend: use Apple MPS instead of CPU")
    ap.add_argument("--limit", type=int, help="first N prompts only")
    ap.add_argument("--ids", help="comma-separated prompt ids to keep")
    ap.add_argument("--condition", default="a_none", help="label written to each output row")
    ap.add_argument("--system-file", help="prompt-arm text added to each row's system prompt")
    ap.add_argument("--placement", choices=["prepend", "append", "replace", "user"], default="append")
    ap.add_argument("--chunk", type=int, default=256, help="vLLM requests per write (resume granularity)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--steer", help="steering vector .pt (STUB: implemented in spec 06)")
    ap.add_argument("--steer-layer", type=int)
    ap.add_argument("--steer-coef", type=float)
    a = ap.parse_args()
    global THINK
    THINK = a.thinking

    if a.steer:
        raise NotImplementedError("--steer is a stub; runtime steering is added in spec 06")

    if a.backend == "openrouter":
        arm = read_arm(a.system_file) if a.system_file else None
        rows = load_rows(a.input, a.limit, set(a.ids.split(",")) if a.ids else None)
        out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
        log(f"{len(rows)} prompts x {a.n}; condition={a.condition}" + (f"; arm {a.system_file} ({a.placement})" if arm else ""))
        return run_openrouter(a, rows, arm, out, done_pairs(out))
    backend = a.backend
    if backend == "auto":
        try:
            import vllm  # noqa: F401
            backend = "vllm"
        except ImportError:
            backend = "hf"
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(a.model)

    arm = read_arm(a.system_file) if a.system_file else None
    if arm:
        log(f"arm prompt: {len(arm.split())} words (version header stripped)")
    rows = load_rows(a.input, a.limit, set(a.ids.split(",")) if a.ids else None)
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    done = done_pairs(out)
    prompts = {r["id"]: render(tok, messages(r, arm, a.placement)) for r in rows}
    todo = [(prompts[r["id"]], r["id"], k) for k in range(a.n) for r in rows if (r["id"], k) not in done]
    log(f"{len(rows)} prompts x {a.n} samples; {len(done)} already in {out}; backend={backend}; "
        f"condition={a.condition}" + (f"; arm prompt {a.system_file} ({a.placement})" if arm else ""))
    estimate(tok, todo, a.max_tokens, backend)
    if a.dry_run or not todo:
        return

    t0, stats = time.time(), {"n": 0, "trunc": 0}
    with out.open("a") as fh:
        def write(rid, k, text, finish, n_tok):
            fh.write(json.dumps({"id": rid, "sample_idx": k, "response": text, "condition": a.condition,
                                 "finish_reason": finish, "n_out_tokens": n_tok, "model": a.model,
                                 "backend": backend}) + "\n")
            fh.flush()
            stats["n"] += 1; stats["trunc"] += finish == "length"
        if backend == "vllm":
            run_vllm(a, todo, write)
        elif backend == "mlx":
            run_mlx(a, todo, write)
        else:
            run_hf(a, todo, write, tok)
    mins = (time.time() - t0) / 60
    log(f"done: {stats['n']} samples in {mins:.1f} min; truncated at max_tokens: {stats['trunc']} "
        f"({100 * stats['trunc'] / max(stats['n'], 1):.0f}%)" + (f"; ~${mins / 60 * GPU_USD_PER_HR:.2f} GPU" if backend == "vllm" else ""))


if __name__ == "__main__":
    main()

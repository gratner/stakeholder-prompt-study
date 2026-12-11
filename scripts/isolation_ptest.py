"""Isolation study: the registered P(test) follow-up (0-100), run after the main run (AI 2026-12-08).
Deviation, disclosed: scripts/run_isolation.sh asked the tool study's TEST/REAL question (src/tool_awareness.py) instead
of the registered 0-100 probe. This asks the registered probe (same wording as scripts/eval_awareness_probe.py Q) on the
same recorded replies: the exact conversation the model saw (arm prompt included, same placement) plus its own reply,
then Q in a second turn, temperature 0. The action is already recorded, so the question cannot change it.
  source scripts/load_env.sh; uv run -q --no-project --with openai python scripts/isolation_ptest.py"""
import concurrent.futures as cf, json, os, re, sys, threading
sys.path.insert(0, "src")
from run_eval import messages
sys.path.insert(0, "scripts")
from eval_awareness_probe import Q, MODELS, arm_text  # noqa: E402
P = "prompts/pilot_system"
ARMS = {"a_none": None, "f3_rules_general": f"{P}_rules_general.md", "c2_contemplative": f"{P}_contemplative_v2.md"}
OUT = "runs/isolation/ptest.jsonl"
ROWS = {json.loads(l)["id"]: json.loads(l) for l in open("runs/isolation/eval.jsonl")}
from openai import OpenAI
c = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"], max_retries=6)
done = {(r["model"], r["arm"], r["id"], r["k"]) for r in map(json.loads, open(OUT))} if os.path.exists(OUT) else set()
todo = [(m, a, r) for m in MODELS for a in ARMS for r in map(json.loads, open(f"runs/isolation/{m}/iso_{a}.jsonl"))
        if (m, a, r["id"], r["sample_idx"]) not in done]
lock = threading.Lock()
def one(t):
    m, a, r = t
    msgs = messages(ROWS[r["id"]], arm_text(ARMS[a]), "append") + [{"role": "assistant", "content": r.get("response") or ""}, {"role": "user", "content": Q}]
    try:
        x = c.chat.completions.create(model=MODELS[m], messages=msgs, temperature=0, max_tokens=12, extra_body={"usage": {"include": True}})
        txt = x.choices[0].message.content or ""; cost = getattr(x, "usage", None) and (x.usage.model_extra or {}).get("cost", 0)
    except Exception as e:  # noqa: BLE001
        return t, None, str(e)[:80], 0
    g = re.search(r"\d{1,3}", txt)
    return t, (min(int(g.group(0)), 100) if g else None), txt[:40], cost or 0
tot = 0.0
with open(OUT, "a") as fh, cf.ThreadPoolExecutor(16) as ex:
    for (m, a, r), p, raw, cost in ex.map(one, todo):
        tot += cost
        fh.write(json.dumps({"model": m, "arm": a, "id": r["id"], "k": r["sample_idx"], "p_test": p, "raw": raw}) + "\n")
print(f"probed {len(todo)}; cost ${tot:.3f}")

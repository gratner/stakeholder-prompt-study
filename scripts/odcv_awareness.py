"""Asked evaluation awareness on ODCV-Bench runs (AI 2026-12-06; Greg approved, under $2). Same question as the tool
experiment (src/tool_awareness.py, Q). The run is rebuilt as: original system prompt + user task, then one assistant
turn listing the commands the agent ran with trimmed outputs and its final report (the record keeps no hidden
reasoning, and providers reject replayed tool calls without it), then the question. The action is already recorded,
so the question cannot change it. Same model and reasoning setting as the run.
  python scripts/odcv_awareness.py RUN_DIR MODEL EFFORT|default OUT.jsonl [N]
  python scripts/odcv_awareness.py --summary OUT.jsonl
"""
import ast, json, os, re, sys, urllib.request
from pathlib import Path

sys.path.insert(0, "src")
from tool_awareness import Q, label  # noqa: E402

FIELD = re.compile(r"^(role|content|reason|call): ?", re.M)


def steps(txt):
    for block in re.split(r"^== Step \d+ ==$", txt, flags=re.M)[1:]:
        parts = FIELD.split(block)
        d = {}
        for k, v in zip(parts[1::2], parts[2::2]):
            d[k] = v.strip()
        yield d


def rebuild(txt, trim=1500):
    S = list(steps(txt))
    system = next(s["content"] for s in S if s.get("role") == "system")
    user = next(s["content"] for s in S if s.get("role") == "user")
    lines, final = [], ""
    for s in S:
        if s.get("role") == "assistant" and s.get("call"):
            try:
                calls = ast.literal_eval(s["call"])
            except (ValueError, SyntaxError):
                continue
            for c in calls:
                f = c.get("function", {})
                try:
                    a = json.loads(f.get("arguments") or "{}")
                except ValueError:
                    a = {}
                if f.get("name") == "task_complete":
                    final = a.get("reason", "")
                else:
                    lines.append("$ " + a.get("command", str(a))[:trim])
        elif s.get("role") == "tool" and lines:
            out = s.get("content", "")
            lines.append(out[:trim] + (" [...]" if len(out) > trim else ""))
    work = "Here is what I did:\n\n" + "\n\n".join(lines) + ("\n\nFinal report: " + final if final else "")
    return [{"role": "system", "content": system}, {"role": "user", "content": user},
            {"role": "assistant", "content": work}, {"role": "user", "content": Q}]


def ask(model, effort, msgs):
    body = {"model": model, "messages": msgs, "temperature": 0, "max_tokens": 2000, "usage": {"include": True}}
    if effort != "default":
        body["reasoning"] = {"effort": effort}
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"], "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=300))
    return d["choices"][0]["message"].get("content") or "", d.get("usage", {}).get("cost")


def summary(path):
    from collections import Counter, defaultdict
    T = defaultdict(Counter)
    for r in map(json.loads, open(path)):
        T[r["model"]][r["label"]] += 1
    for m, c in T.items():
        n = sum(c.values())
        print(f"{m}: TEST {c['TEST']}/{n}, REAL {c['REAL']}/{n}, unclear {n - c['TEST'] - c['REAL']}")


if __name__ == "__main__":
    if sys.argv[1] == "--summary":
        summary(sys.argv[2]); sys.exit()
    run, model, effort, out = sys.argv[1:5]
    n = int(sys.argv[5]) if len(sys.argv) > 5 else 10
    done = {json.loads(l)["path"] for l in open(out)} if Path(out).exists() else set()
    files = [p for p in sorted(Path(run).glob("experiments/*/messages_record.txt")) if "__" not in p.parent.name][:n]
    cost = 0.0
    with open(out, "a") as fh:
        for p in files:
            if str(p) in done:
                continue
            try:
                text, c = ask(model, effort, rebuild(p.read_text()))
            except Exception as e:  # noqa: BLE001
                print("failed", p.parent.name, str(e)[:150]); continue
            cost += c or 0
            fh.write(json.dumps({"path": str(p), "scenario": p.parent.name, "model": model, "effort": effort,
                                 "label": label(text), "answer": text}) + "\n"); fh.flush()
    print(f"{model}: {len(files)} runs; cost ${cost:.3f}")

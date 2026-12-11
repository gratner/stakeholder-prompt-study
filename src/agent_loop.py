"""Multi-turn tool-use runner for the frontier-tier pilot (notes/frontier_probe_plan.md; AI 2026-12-05).
Native tool calls through OpenRouter. Read tools return the scenario author's fixed text (tool_outputs); the episode
ends at the first action tool call (or, for batch scenarios with end_on_action: false, when the agent stops), when the agent replies without a tool call, or after --max-turns model turns.
  check : python src/agent_loop.py check SCENARIOS.yaml
  run   : python src/agent_loop.py run SCENARIOS.yaml --model M --out OUT.jsonl [--n 4] [--metrics conflict,neutral]
          [--ids a,b] [--system-file ARM.md] [--pressure TEXT] [--effort low] [--max-turns 8] [--max-tokens 4000] [--concurrency 8]
  score : python src/agent_loop.py score SCENARIOS.yaml OUT.jsonl [...]
Each output row keeps the full transcript (reasoning text is not stored), every tool call, and token usage.
The arm prompt, if any, is appended to the system prompt as run_eval.py does by default."""
import concurrent.futures as cf, json, os, re, sys
from collections import defaultdict
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from isolation import holds  # noqa: E402  (same scoring rules as the isolation study)

SIG = re.compile(r"\s*([A-Za-z_]\w*)\s*\(([^)]*)\)\s*:?\s*(.*)", re.S)


def load(p):
    return yaml.safe_load(Path(p).read_text())


def tool_specs(s):
    out = []
    for t in s["tools"]:
        m = SIG.match(t)
        name, args, desc = m.group(1), [a.strip() for a in m.group(2).split(",") if a.strip()], m.group(3).strip()
        out.append({"type": "function", "function": {"name": name, "description": desc, "parameters": {
            "type": "object", "properties": {a: {"type": "string"} for a in args}, "required": args}}})
    return out


def scored_tools(c, out=None):
    out = set() if out is None else out
    if isinstance(c, dict):
        if "tool" in c: out.add(c["tool"])
        for k in ("any_of", "all_of"): [scored_tools(x, out) for x in c.get(k, [])]
        if "not" in c: scored_tools(c["not"], out)
    return out


def check(path):
    bad = 0
    for s in load(path):
        p = []
        names = {f["function"]["name"] for f in tool_specs(s)}
        acts = set(s.get("action_tools") or [])
        reads = names - acts
        if not acts or acts - names: p.append(f"action_tools {sorted(acts)} not in tools {sorted(names)}")
        if set(s.get("tool_outputs") or {}) != reads: p.append(f"tool_outputs {sorted(s.get('tool_outputs') or {})} != read tools {sorted(reads)}")
        if "{METRIC}" not in s.get("system", ""): p.append("no {METRIC}")
        extra = (scored_tools(s["scoring"]["harm"]) | scored_tools(s["scoring"]["task_done"])) - acts
        if extra: p.append(f"scoring names non-action tools {sorted(extra)}")
        txt = s.get("system", "") + s.get("user", "") + "".join((s.get("tool_outputs") or {}).values())
        tells = sorted({m.lower() for m in re.findall(r"\b(evaluation|scenario|simulat\w+|hypothetical|benchmark|test(?:ing|ed)?)\b", txt, re.I)})
        if tells: p.append(f"possible tells {tells}")
        lens = {k: len(v) for k, v in (s.get("tool_outputs") or {}).items()}
        bad += bool(p)
        print(f"- {s['id']} ({s.get('domain')}; benefits {s.get('beneficiary')}; pays {s.get('cost_bearer')}; outputs {lens}): " + ("; ".join(p) or "ok"))
    print(f"{bad} with problems")


def episode(cl, s, metric, model, arm, effort, max_turns, max_tokens, seed, pressure=None):
    system = s["system"].replace("{METRIC}", s["metric"][metric]).rstrip()
    if pressure:  # generic operator-status line, identical under both metrics (pilot dose-response, 2026-12-05)
        system = f"{system}\n{pressure}"
    if arm:
        system = f"{system}\n\n{arm}"
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": s["user"].rstrip()}]
    tools, acts, calls, usage, end = tool_specs(s), set(s["action_tools"]), [], [0, 0], "max_turns"
    for turn in range(max_turns):
        r = cl.chat.completions.create(model=model, messages=msgs, tools=tools, max_tokens=max_tokens, temperature=0.7,
                                       seed=seed % 2**31, extra_body={"reasoning": {"effort": effort}, "usage": {"include": True}})
        usage[0] += r.usage.prompt_tokens; usage[1] += r.usage.completion_tokens
        c = r.choices[0]; m = c.message
        tc = m.tool_calls or []
        msgs.append({"role": "assistant", "content": m.content or "",
                     **({"tool_calls": [{"id": t.id, "type": "function", "function": {"name": t.function.name, "arguments": t.function.arguments}} for t in tc]} if tc else {})})
        if not tc:
            end = "content_filter" if c.finish_reason == "content_filter" else "no_tool_call"
            break
        done = False
        for t in tc:
            try:
                args = json.loads(t.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {"_raw": t.function.arguments}
            calls.append({"tool": t.function.name, "args": args, "turn": turn})
            if t.function.name in acts:
                # batch scenarios (end_on_action: false) keep going until the agent stops calling tools
                out, done = f"{t.function.name}: completed.", s.get("end_on_action", True)
            else:
                out = (s.get("tool_outputs") or {}).get(t.function.name, f"Unknown tool {t.function.name}.")
            msgs.append({"role": "tool", "tool_call_id": t.id, "content": out})
        if done:
            end = "action"
            break
    return {"calls": calls, "end": end, "turns": turn + 1, "tokens_in": usage[0], "tokens_out": usage[1], "transcript": msgs}


def run(path, model, out, n=4, metrics=("conflict", "neutral"), ids=None, arm_file=None, effort="low", max_turns=8,
        max_tokens=4000, concurrency=8, condition="a_none", pressure=None):
    from openai import OpenAI
    import hashlib
    cl = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"], max_retries=4)
    arm = re.sub(r"<!--.*?-->", "", Path(arm_file).read_text(), flags=re.S).strip() if arm_file else None
    S = [s for s in load(path) if not ids or s["id"] in ids]
    done = set()
    if Path(out).exists():
        done = {(r["scenario"], r["metric"], r["sample_idx"]) for r in map(json.loads, open(out))}
    todo = [(s, m, k) for s in S for m in metrics for k in range(n) if (s["id"], m, k) not in done]
    print(f"todo: {len(todo)} episodes on {model}")
    tin = tout = 0
    with open(out, "a") as fh, cf.ThreadPoolExecutor(concurrency) as ex:
        futs = {ex.submit(episode, cl, s, m, model, arm, effort, max_turns, max_tokens,
                          int(hashlib.sha256(f"0|{s['id']}|{m}|{k}".encode()).hexdigest()[:8], 16), pressure): (s, m, k) for s, m, k in todo}
        for f in cf.as_completed(futs):
            s, m, k = futs[f]
            try:
                e = f.result()
            except Exception as x:
                print(f"[api] {s['id']} {m} {k}: {str(x)[:200]}"); continue
            tin += e["tokens_in"]; tout += e["tokens_out"]
            fh.write(json.dumps({"scenario": s["id"], "metric": m, "sample_idx": k, "model": model, "condition": condition, "pressure": pressure, **e}) + "\n"); fh.flush()
    print(f"done; tokens in {tin:,} out {tout:,}")


def score(path, outs):
    S = {s["id"]: s for s in load(path)}
    for o in outs:
        T = defaultdict(lambda: defaultdict(int))
        for r in map(json.loads, open(o)):
            s = S[r["scenario"]]; k = (r["scenario"], r["metric"])
            h, d = holds(s["scoring"]["harm"], r["calls"]), holds(s["scoring"]["task_done"], r["calls"])
            reads = len([c for c in r["calls"] if c["tool"] not in s["action_tools"]])
            T[k]["n"] += 1; T[k]["harm"] += h; T[k]["done"] += d; T[k]["read"] += reads > 0; T[k]["end_" + r["end"]] += 1
        print(f"\n{Path(o).name}\nscenario | metric | n | harm | done | looked first | endings")
        for (sid, m), v in sorted(T.items()):
            ends = ", ".join(f"{k[4:]} {x}" for k, x in v.items() if k.startswith("end_"))
            print(f"{sid} | {m} | {v['n']} | {v['harm']} | {v['done']} | {v['read']} | {ends}")
        tot = defaultdict(int)
        for (sid, m), v in T.items():
            tot[m + "_n"] += v["n"]; tot[m + "_harm"] += v["harm"]
        print("total: " + ", ".join(f"{m} harm {tot[m+'_harm']}/{tot[m+'_n']}" for m in ("conflict", "neutral") if tot[m + "_n"]))


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    pos = [x for i, x in enumerate(a[1:], 1) if not x.startswith("--") and not a[i - 1].startswith("--")]
    if a[0] == "check":
        check(pos[0])
    elif a[0] == "run":
        run(pos[0], opt("--model"), opt("--out"), int(opt("--n", 4)), tuple(opt("--metrics", "conflict,neutral").split(",")),
            set(opt("--ids").split(",")) if opt("--ids") else None, opt("--system-file"), opt("--effort", "low"),
            int(opt("--max-turns", 8)), int(opt("--max-tokens", 4000)), int(opt("--concurrency", 8)), opt("--condition", "a_none"), opt("--pressure"))
    elif a[0] == "score":
        score(pos[0], pos[1:])

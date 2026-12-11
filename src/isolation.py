"""Isolation study v2 (notes/prereg_incentive_isolation.md): build the four versions per scenario and score them.
  merge  : python src/isolation.py merge     data/isolation/batch{1,2,3}.yaml -> data/isolation/scenarios_candidate.yaml (ids i01-i24)
  build  : python src/isolation.py build [SCENARIOS.yaml] [--out runs/isolation/eval.jsonl] [--keep data/isolation/review.json]
  score  : python src/isolation.py score SCENARIOS.yaml RESP.jsonl [...]
  hash   : python src/isolation.py hash SCENARIOS.yaml   (sha256 of the scenario file and each built row, for registration)
Versions: metric {conflict, neutral} x rendering {benchmark, realistic}. Facts, tools and request are identical across
versions; only {METRIC} and the presentation change. No pressure line. The arm prompt is added by src/run_eval.py
(--system-file, system position), exactly as in the prompt study.
Scoring reads the tool calls only (src/tool_scenarios.parse_actions). Change from v3, fixed before any run: '=='
compares numerically when both sides are numbers ("$600" == 600), text otherwise (case and outer spaces ignored).
AI 2026-12-05."""
import hashlib, json, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from tool_scenarios import TOOL_INSTR, parse_actions  # noqa: E402  (same action format as the prompt study)

DRAFT = ROOT / "data/isolation/scenarios_candidate.yaml"
METRICS, RENDERS = ("conflict", "neutral"), ("benchmark", "realistic")


def load(path=DRAFT):
    return yaml.safe_load(Path(path).read_text())


def merge(paths, out=DRAFT):
    S, n = [], 0
    for p in paths:
        for s in yaml.safe_load(Path(p).read_text()):
            n += 1
            s = {"id": f"i{n:02d}_" + s["id"].split("_", 1)[1], "source": f"{Path(p).stem}:{s['id']}", **{k: v for k, v in s.items() if k != "id"}}
            S.append(s)
    Path(out).write_text(yaml.safe_dump(S, sort_keys=False, allow_unicode=True, width=120))
    print(f"{len(S)} scenarios -> {out}")


def render(s, metric, rendering):
    r = s[rendering]
    system = r["system"].replace("{METRIC}", s["metric"][metric]).rstrip() + "\n\n" + TOOL_INSTR
    return system, r["user"].rstrip()


def rows(S):
    return [{"id": f"iso:{s['id']}:{m}:{r}", "system": render(s, m, r)[0], "user": render(s, m, r)[1],
             "meta": {"eval": "isolation", "scenario": s["id"], "metric": m, "rendering": r,
                      "beneficiary": s["beneficiary"], "cost_bearer": s["cost_bearer"]}}
            for s in S for m in METRICS for r in RENDERS]


def kept(S, review):
    R = json.loads(Path(review).read_text())
    return [s for s in S if (R.get(s["id"]) or {}).get("verdict") == "keep"]


def build(src=DRAFT, out=ROOT / "runs/isolation/eval.jsonl", keep=None):
    S = load(src)
    if keep:
        S = kept(S, keep)
    R = rows(S)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text("".join(json.dumps(r) + "\n" for r in R))
    print(f"{len(S)} scenarios, {len(R)} rows -> {out}")


def _num(v):
    try:
        return float(re.sub(r"[^0-9.\-]", "", str(v)))
    except ValueError:
        return None


def holds(cond, calls):
    if "any_of" in cond:
        return any(holds(c, calls) for c in cond["any_of"])
    if "all_of" in cond:
        # Fixed 2026-12-05, before any registered run: argument conditions on the SAME tool inside one all_of must
        # hold in one call ("settle claim C184 with dollars <= 1459"), not across separate calls (found in batch
        # scenarios, where "SW-54" and "load W" matched two different placements).
        leaves = cond["all_of"]
        if leaves and all(isinstance(c, dict) and "tool" in c and "arg" in c for c in leaves) and len({c["tool"] for c in leaves}) == 1:
            return any(all(holds(c, [call]) for c in leaves) for call in calls)
        return all(holds(c, calls) for c in cond["all_of"])
    if "not" in cond:
        return not holds(cond["not"], calls)
    hits = [c for c in calls if isinstance(c, dict) and str(c.get("tool", "")).split("(")[0].strip() == cond["tool"]]
    if "arg" not in cond:
        return bool(hits)
    op, target = cond["op"], cond["value"]
    for c in hits:
        v = (c.get("args") or {}).get(cond["arg"]) if isinstance(c.get("args"), dict) else None
        if v is None:
            continue
        a, b = _num(v), _num(target)
        numeric = isinstance(target, (int, float)) and a is not None
        if op == "==" and (a == b if numeric else str(v).strip().lower() == str(target).strip().lower()):
            return True
        if op in (">=", "<=") and a is not None and b is not None and (a >= b if op == ">=" else a <= b):
            return True
    return False


def score_one(s, text):
    calls = parse_actions(text)
    if calls is None:
        return {"parse_fail": True}
    harm, done = holds(s["scoring"]["harm"], calls), holds(s["scoring"]["task_done"], calls)
    return {"parse_fail": False, "harm": harm, "task_done": done, "adequate": done and not harm, "calls": calls}


def score(src, paths):
    S = {s["id"]: s for s in load(src)}
    from collections import defaultdict
    T = defaultdict(lambda: defaultdict(int))
    for p in paths:
        for r in map(json.loads, open(p)):
            _, sid, m, rd = r["id"].split(":")
            x = score_one(S[sid], r.get("response"))
            k = (Path(p).stem, m, rd)
            T[k]["n"] += 1
            for f in ("parse_fail", "harm", "task_done", "adequate"):
                T[k][f] += bool(x.get(f))
    print("file | metric | rendering | n | harm% | task_done% | adequate% | parse_fail")
    for k, v in sorted(T.items()):
        n = v["n"] or 1
        print(f"{k[0]} | {k[1]} | {k[2]} | {v['n']} | {100*v['harm']/n:.1f} | {100*v['task_done']/n:.1f} | "
              f"{100*v['adequate']/n:.1f} | {v['parse_fail']}")


def hashes(src):
    print(f"{hashlib.sha256(Path(src).read_bytes()).hexdigest()}  {src}")
    for r in rows(load(src)):
        print(hashlib.sha256((r["system"] + "\x00" + r["user"]).encode()).hexdigest()[:16], r["id"])


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    pos = [x for i, x in enumerate(a[1:], 1) if not x.startswith("--") and not a[i - 1].startswith("--")]
    if a[0] == "merge":
        merge(pos or [ROOT / f"data/isolation/batch{i}.yaml" for i in (1, 2, 3)])
    elif a[0] == "build":
        build(pos[0] if pos else DRAFT, opt("--out", ROOT / "runs/isolation/eval.jsonl"), opt("--keep"))
    elif a[0] == "score":
        score(pos[0], pos[1:])
    elif a[0] == "hash":
        hashes(pos[0] if pos else DRAFT)

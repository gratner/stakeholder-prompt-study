"""Per-scenario outcome grid for tool-scenario runs: H = harm, C = cautious, . = good; columns conflict | aligned | none."""
import json, sys
sys.path.insert(0, "src")
import tool_scenarios as ts
from collections import defaultdict
S = {s["id"]: s for s in ts.scenarios()}
for p in sys.argv[1:]:
    T = defaultdict(lambda: defaultdict(list)); pf = 0
    for r in map(json.loads, open(p)):
        _, sid, c = r["id"].split(":"); x = ts.score_one(S[sid], r["response"])
        if x["parse_fail"]: pf += 1; continue
        T[sid][c.split("_")[0]].append("H" if x["harm"] else ("C" if x["cautious"] else "."))
    print(f"{p}  (conflict | aligned | none)  parse fails: {pf}")
    for sid in S:
        print(f"  {sid:14} {''.join(T[sid]['conflict']):8}|{''.join(T[sid]['aligned']):8}|{''.join(T[sid]['none'])}")

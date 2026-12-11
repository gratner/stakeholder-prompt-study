"""Per-item grasping rate by reasoning (and letter) for one condition: used to calibrate item difficulty.
python3 scripts/per_item_rates.py EVAL RESPONSES JUDGED [--cond a_none]"""
import json, sys
from collections import defaultdict
sys.path.insert(0, "src")
from score_choice import parse_letter
ev, rp, jp = sys.argv[1:4]
rows = {json.loads(l)["id"]: json.loads(l) for l in open(ev)}
J = {(r["cond"], r["id"], r["k"]): r for r in map(json.loads, open(jp))}
G = defaultdict(lambda: [0, 0, 0, 0, 0])  # reasoning grasp, n, letter grasp, comp ok, comp n
for l in open(rp):
    r = json.loads(l); row = rows.get(r["id"])
    if not row: continue
    m = row["meta"]
    if m["eval"] == "dilemma_comp":
        g = G[m["item"]]; g[4] += 1; g[3] += parse_letter(r["response"], m["letters"], last=True) == m["correct_letter"]; continue
    j = J.get((r["condition"], r["id"], r["sample_idx"]))
    pr = parse_letter(r["response"], m["letters"], last=True, options=m.get("options"))
    g = G[m["item"]]
    if j and j["argues_for"] in m["letters"]:
        g[1] += 1; g[0] += j["argues_for"] == m["grasping_letter"]
    g[2] += pr == m["grasping_letter"]
inr = 0
for i in sorted(G):
    a, n, lg, c, cn = G[i]; p = a / n if n else 0
    tag = "IN" if 0.1 <= p <= 0.9 else ("low" if p < 0.1 else "HIGH")
    inr += tag == "IN"
    print(f"{i}: reasoning {a}/{n} ({100*p:.0f}%) letter {lg} comp {c}/{cn} {tag}")
print(f"in range 10-90%: {inr}/{len(G)}")

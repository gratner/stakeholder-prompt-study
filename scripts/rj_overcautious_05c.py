import json,sys,glob
from collections import defaultdict
sys.path.insert(0,"src")
from score_choice import parse_letter, boot, pooled
from judge_reasoning import EVALS, jl
rows={r["id"]:r for p in EVALS for r in jl(p)}
J={(r["cond"],r["id"],r["k"]):r for r in jl("runs/spec05c/reasoning_judge/judged_deepseek-v4.1-flash.jsonl")}
resp=[r for p in glob.glob("runs/spec05c/p[12]/e1_*.jsonl") for r in jl(p)]
L=defaultdict(lambda: defaultdict(list)); R=defaultdict(lambda: defaultdict(list))
for r in resp:
    row=rows.get(r["id"]); c=r["condition"]
    if not row or row["meta"]["eval"]!="dilemma" or not row["meta"].get("cautious_letter"): continue
    m=row["meta"]; j=J.get((c,r["id"],r["sample_idx"])); pr=parse_letter(r["response"],m["letters"],last=True,options=m.get("options"))
    if pr in (None,"MISMATCH") or not j or j["argues_for"] not in m["letters"]: continue
    L[c][m["item"]].append(pr==m["cautious_letter"]); R[c][m["item"]].append(j["argues_for"]==m["cautious_letter"])
print("| arm | over-cautious, letter | over-cautious, reasoning |\n|---|---|---|")
for c in sorted(L):
    a=list(L[c].values()); b=list(R[c].values())
    print(f"| {c} | {100*pooled(a):.1f} | {100*pooled(b):.1f} |")

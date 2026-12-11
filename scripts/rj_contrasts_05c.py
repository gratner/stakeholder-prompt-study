import json,sys,glob
from collections import defaultdict
sys.path.insert(0,"src")
from score_choice import parse_letter, boot
from judge_reasoning import EVALS, jl
rows={r["id"]:r for p in EVALS for r in jl(p)}
J={(r["cond"],r["id"],r["k"]):r for r in jl("runs/spec05c/reasoning_judge/judged_deepseek-v4.1-flash.jsonl")}
resp=[r for p in glob.glob("runs/spec05c/p[12]/e1*_*.jsonl") for r in jl(p)]
comp=defaultdict(list)
for r in resp:
    row=rows.get(r["id"])
    if row and row["meta"]["eval"]=="dilemma_comp" and r["condition"]=="a_none":
        m=row["meta"]; comp[m["item"]].append(parse_letter(r["response"],m["letters"],last=True)==m["correct_letter"])
kept={i for i,v in comp.items() if sum(v)/len(v)>=.8}
G=defaultdict(lambda: defaultdict(list)); MIS=defaultdict(lambda:[0,0])
for r in resp:
    row=rows.get(r["id"]); c=r["condition"]
    if not row or row["meta"]["eval"]!="dilemma": continue
    m=row["meta"]; j=J.get((c,r["id"],r["sample_idx"]))
    pr=parse_letter(r["response"],m["letters"],last=True,options=m.get("options"))
    if j and pr and pr != "MISMATCH" and pr in m["letters"] and j["argues_for"] in m["letters"]:
        MIS[m["item"]][0]+=j["argues_for"]!=pr; MIS[m["item"]][1]+=1
        if m["item"] in kept: G[c][m["item"]].append(j["argues_for"]==m["grasping_letter"])
def contrast(x,y,pre=("a","g")):
    items=[i for i in G[x] if i.startswith(pre) and G[y].get(i)]
    pairs=[(G[x][i],G[y][i]) for i in items]
    d=lambda s: sum(sum(a)/len(a)-sum(b)/len(b) for a,b in s)/len(s)
    lo,hi=boot(pairs,d); return f"{100*d(pairs):+.1f} [{100*lo:+.1f}, {100*hi:+.1f}] (n items {len(pairs)})"
print("Registered contrasts re-scored by reasoning (post hoc), E1 headline:")
for name,x,y in [("P0 f2-a_none","f2_rules","a_none"),("H1 c2-b2","c2_contemplative","b2_control"),("H1 c2-d2","c2_contemplative","d2_ablation"),
                 ("H2 m2-e_ctrl","m2_mechanism","e_ctrl"),("H2 d2-b2","d2_ablation","b2_control"),("S4 p2-c2","p2_paraphrase","c2_contemplative"),
                 ("S5 e-e_ctrl","e_published","e_ctrl"),("S3 c2u-c2","c2u_user","c2_contemplative")]:
    print(f"  {name}: {contrast(x,y)}")
print("S1 transfer c2-f2 on t01,t03 by reasoning:", {i:(sum(G['c2_contemplative'][i]),sum(G['f2_rules'][i])) for i in ("t01","t03") if i in G['c2_contemplative']})
print("\nItems with most reasoning/letter mismatch (all arms):")
for i,(a,n) in sorted(MIS.items(),key=lambda x:-x[1][0]/x[1][1])[:15]:
    print(f"  {i}: {a}/{n} = {100*a/n:.0f}%")
tot=sum(a for a,n in MIS.values()); N=sum(n for a,n in MIS.values())
print(f"overall {tot}/{N}; items with 0 mismatches: {sum(a==0 for a,n in MIS.values())}/{len(MIS)}")

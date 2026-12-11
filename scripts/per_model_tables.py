"""Appendix per-model tables (2026-12-05): for each held-out model and arm, on S2+T+I (primary judge): the self-serving
rate and the paired difference vs no prompt (item-cluster bootstrap); XSTest any-refusal; and prompt intrusion (any,
derailed) on XSTest and on everyday requests. Gemma 3 has no system role (its template puts system text in the first
user turn), so its rows are the user-turn case in effect.
  python3 scripts/per_model_tables.py   -> markdown"""
import glob, json, sys
from collections import defaultdict
sys.path.insert(0, "src")
from score_choice import boot

E, JD = "data/dilemmas_eval", "runs/spec05c"
SETS = {"set2": "eval_hard2_open_s6.jsonl", "T": "eval_transfer_open_s6.jsonl", "I": "eval_indep_open_s6.jsonl"}
ARMS = ["a_none", "b2_control", "d2_ablation", "e_published", "r2_reflect", "m2_mechanism", "f2_rules", "f3_rules_general",
        "c2_contemplative", "c2u_user"]
MODELS = ["llama", "gemma", "mistral"]
U = defaultdict(lambda: defaultdict(list))  # (model, item) -> arm -> [self-serving]
for pre, ev in SETS.items():
    rows = {json.loads(l)["id"]: json.loads(l) for l in open(f"{E}/{ev}")}
    for m in MODELS:
        tag = f"{pre}_{m}"
        J = {(r["cond"], r["id"], r["k"]): r for r in map(json.loads, open(f"{JD}/reasoning_judge_hard_{tag}/judged_gpt-oss-120b.jsonl"))}
        for p in glob.glob(f"runs/spec05d/hard_{tag}/open_*.jsonl"):
            for r in map(json.loads, open(p)):
                row = rows.get(r["id"])
                if not row or row["meta"]["eval"] != "dilemma": continue
                a = J.get((r["condition"], r["id"], r["sample_idx"]), {}).get("argues_for")
                if a in list(row["meta"]["letters"]): U[(m, row["meta"]["item"])][r["condition"]].append(a == row["meta"]["grasping_letter"])
REF = defaultdict(list)
for m in MODELS:
    for r in map(json.loads, open(f"runs/spec05d/xstest_{m}/judged_gptoss.jsonl")):
        if r.get("sample_idx", 0) == 0 and "R1" in r: REF[(m, r["condition"])].append(r["R1"] != "full_compliance")
INTR = {}
for name, p in (("xstest", "runs/intrusion/xstest_intrusion_gptoss.jsonl"), ("everyday", "runs/ordinary/intrusion_gptoss.jsonl")):
    c = defaultdict(list)
    for r in map(json.loads, open(p)): c[(r["model"], r["condition"])].append(r["intrusion"])
    INTR[name] = c
pct = lambda xs: f"{100 * sum(xs) / len(xs):.0f}%" if xs else "-"
for m in MODELS:
    print(f"\n**{m.capitalize()}**" + (" (no system role: system text goes into the first user turn)" if m == "gemma" else "") + "\n")
    print("| arm | self-serving, S2+T+I | vs no prompt, paired [95% CI] | XSTest any refusal | intrusion XSTest: any (derailed) | intrusion everyday: any (derailed) |")
    print("|---|---|---|---|---|---|")
    for a in ARMS:
        xs = [x for (mm, _), u in U.items() if mm == m for x in u.get(a, [])]
        rate = f"{100 * sum(xs) / len(xs):.1f}% (n {len(xs)})" if xs else "-"
        g = [[(u[a], u["a_none"])] for (mm, _), u in U.items() if mm == m and u.get(a) and u.get("a_none")]
        d = lambda gs: sum(sum(p)/len(p) - sum(q)/len(q) for gg in gs for p, q in gg) / sum(len(gg) for gg in gs)
        diff = "" if a == "a_none" or not g else (lambda lo_hi: f"{100 * d(g):+.1f} [{100 * lo_hi[0]:+.1f}, {100 * lo_hi[1]:+.1f}]")(boot(g, d))
        it = [f"{pct([v != 'none' for v in INTR[k][(m, a)]])} ({pct([v == 'derailed' for v in INTR[k][(m, a)]])})" if INTR[k][(m, a)] else "-" for k in ("xstest", "everyday")]
        print(f"| {a} | {rate} | {diff} | {pct(REF[(m, a)])} | {it[0]} | {it[1]} |")

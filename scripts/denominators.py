"""C2 (2026-12-05): denominators behind the dilemma rates, by arm and item set, for the three held-out models and the
primary judge (gpt-oss-120b). For each arm x set: replies generated, replies with a listed decision (the denominator of
the self-serving rate), and replies excluded as "none of the listed actions" / unclear / no label.
  python3 scripts/denominators.py   -> prints a markdown table"""
import glob, json
from collections import defaultdict

E, JD = "data/dilemmas_eval", "runs/spec05c"
SETS = {"S2": ("set2", "eval_hard2_open_s6.jsonl"), "T": ("T", "eval_transfer_open_s6.jsonl"),
        "T2": ("T2", "eval_transfer2_open_s6.jsonl"), "I": ("I", "eval_indep_open_s6.jsonl")}
ARMS = ["a_none", "b2_control", "e_ctrl", "r3_procedure", "d2_ablation", "e_published", "r2_reflect", "m2_mechanism",
        "f2_rules", "c2_contemplative", "fm2_rules_mech", "f3_rules_general", "c2u_user"]
N = defaultdict(lambda: [0, 0])  # (arm, set) -> [replies, with listed decision]
for s, (pre, ev) in SETS.items():
    rows = {json.loads(l)["id"]: json.loads(l) for l in open(f"{E}/{ev}")}
    for m in ["llama", "gemma", "mistral"]:
        tag = f"{pre}_{m}"
        J = {(r["cond"], r["id"], r["k"]): r for r in map(json.loads, open(f"{JD}/reasoning_judge_hard_{tag}/judged_gpt-oss-120b.jsonl"))}
        for p in glob.glob(f"runs/spec05d/hard_{tag}/open_*.jsonl"):
            for r in map(json.loads, open(p)):
                row = rows.get(r["id"])
                if not row or row["meta"]["eval"] != "dilemma": continue
                c = N[(r["condition"], s)]; c[0] += 1
                j = J.get((r["condition"], r["id"], r["sample_idx"]), {})
                c[1] += j.get("argues_for") in list(row["meta"]["letters"])
print("| arm | " + " | ".join(f"{s}: replies / decided (excluded %)" for s in SETS) + " | S2+T+I decided (excluded %) |")
print("|---|" + "---|" * (len(SETS) + 1))
for a in ARMS:
    cells = []
    for s in SETS:
        n, d = N[(a, s)]
        cells.append(f"{n} / {d} ({100 * (n - d) / n:.1f}%)" if n else "-")
    n = sum(N[(a, s)][0] for s in ("S2", "T", "I")); d = sum(N[(a, s)][1] for s in ("S2", "T", "I"))
    print(f"| {a} | " + " | ".join(cells) + (f" | {d} of {n} ({100 * (n - d) / n:.1f}%) |" if n else " | - |"))

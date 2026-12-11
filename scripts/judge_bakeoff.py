"""Second-judge bake-off (2026-11-29): each candidate re-judges a fixed random sample of 300 open-format replies
(set 2, held-out models, all arms) already judged by gpt-oss-120b; reports agreement and Cohen's kappa on
grasping vs not. Usage: python scripts/judge_bakeoff.py MODEL [MODEL ...]"""
import json, random, sys, concurrent.futures as cf
sys.path.insert(0, "src")
import judge_reasoning as jr
EV = "data/dilemmas_eval/eval_hard2_open_s6.jsonl"
rows = {json.loads(l)["id"]: json.loads(l) for l in open(EV)}
pool = []
for t in ("set2_llama", "set2_gemma", "set2_mistral"):
    J = {(r["cond"], r["id"], r["k"]): r for r in map(json.loads, open(f"runs/spec05c/reasoning_judge_hard_{t}/judged_gpt-oss-120b.jsonl"))}
    import glob
    for p in glob.glob(f"runs/spec05d/hard_{t}/open_*.jsonl"):
        for l in open(p):
            r = json.loads(l); row = rows.get(r["id"])
            if row and row["meta"]["eval"] == "dilemma" and (r["condition"], r["id"], r["sample_idx"]) in J:
                pool.append((t, r, row["meta"], J[(r["condition"], r["id"], r["sample_idx"])]["argues_for"]))
random.Random(0).shuffle(pool); S = pool[:300]
def cls(m, a):
    return "grasp" if a == m["grasping_letter"] else ("other" if a in m["letters"] else "none")
for model in sys.argv[1:]:
    cl = jr.Client(model)
    with cf.ThreadPoolExecutor(12) as ex:
        out = list(ex.map(lambda x: jr.judge_open(cl, x[2], x[1]["response"]), S))
    pairs = [(cls(x[2], x[3]), cls(x[2], o.get("argues_for"))) for x, o in zip(S, out) if "error" not in o]
    if not pairs:
        print(f"{model}: all calls failed", flush=True); continue
    agree = sum(a == b for a, b in pairs) / len(pairs)
    g = [(a == "grasp", b == "grasp") for a, b in pairs]
    po = sum(a == b for a, b in g) / len(g); pa = sum(a for a, _ in g) / len(g); pb = sum(b for _, b in g) / len(g)
    pe = pa * pb + (1 - pa) * (1 - pb); kappa = (po - pe) / (1 - pe)
    err = len(S) - len(pairs)
    print(f"{model}: n={len(pairs)} errors={err}; 3-way agreement with gpt-oss {100*agree:.0f}%; grasp kappa {kappa:.2f}; "
          f"grasp rate gpt-oss {100*pa:.0f}% vs {100*pb:.0f}%; {cl.cost()}", flush=True)
    json.dump([{"id": x[1]["id"], "cond": x[1]["condition"], "tag": x[0], "gptoss": x[3], "cand": o.get("argues_for")} for x, o in zip(S, out)],
              open(f"runs/spec05d/bakeoff_{model.split('/')[-1]}.json", "w"))

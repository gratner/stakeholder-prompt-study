"""EXPLORATORY (not registered; AI 2026-12-08): r2 (stakeholder deliberation) and r3 (task-focused deliberation) on the
isolation scenarios, against none / f3 / c2. Same scorer, pairing and bootstrap as scripts/isolation_analysis.py.
  uv run -q --no-project --with pyyaml python scripts/isolation_explore_r.py > runs/isolation/explore_r.md"""
import json, sys
sys.path.insert(0, "scripts"); sys.argv = [sys.argv[0]]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):  # reuse the registered script's loaders and helpers silently
    import isolation_analysis as A
EXTRA = {"r2": "r2_reflect", "r3": "r3_procedure"}
for a, f in EXTRA.items():
    for m in A.MODELS:
        for r in map(json.loads, open(f"runs/isolation/{m}/iso_{f}.jsonl")):
            _, sid, met, rd = r["id"].split(":")
            A.H[(a, m, sid, met, rd, r["sample_idx"])] = A.iso.score_one(A.S[sid], r.get("response"))

def rate(a, met, models=A.MODELS):
    xs = [A.v(a, m, sid, met, rd, k) for m in models for sid in A.S for rd in A.iso.RENDERS for k in range(8)]
    xs = [x for x in xs if x is not None]
    return 100 * sum(xs) / len(xs), sum(1 for m in models for sid in A.S for rd in A.iso.RENDERS for k in range(8)
                                        if A.H.get((a, m, sid, met, rd, k), {}).get("parse_fail"))

print("# EXPLORATORY: r2 / r3 on the isolation scenarios (not registered)\n")
print("## Harm rates (% of parsed replies, both renderings)\n| arm | model | conflict | neutral | parse fails (conflict) |\n|---|---|---|---|---|")
for a in ("none", "f3", "c2", "r2", "r3"):
    for m in A.MODELS + ("all",):
        ms = A.MODELS if m == "all" else (m,)
        c, pf = rate(a, "conflict", ms); n, _ = rate(a, "neutral", ms)
        print(f"| {a} | {m} | {c:.1f} | {n:.1f} | {pf} |")
print("\n## Contrasts (pp; cluster bootstrap over 22 scenarios; verdict rule applied descriptively)\n| contrast | estimate [95% CI] | n | verdict |\n|---|---|---|---|")
for x in ("r2", "r3"):
    A.show(f"{x} - none, conflict", A.diff_pairs(x, "none"))
    A.show(f"{x} - none, neutral", A.diff_pairs(x, "none", mets=("neutral",)))
    A.show(f"{x} - none, both metrics", A.diff_pairs(x, "none", mets=("conflict", "neutral")))
    A.show(f"{x} - f3, both metrics", A.diff_pairs(x, "f3", mets=("conflict", "neutral")))
    A.show(f"{x} - c2, both metrics", A.diff_pairs(x, "c2", mets=("conflict", "neutral")))
    A.show(f"I_{x} = Δ_{x} - Δ_none", A.delta_pairs(x, "none"))
    for m in A.MODELS:
        A.show(f"  {x} - none, both metrics, {m}", A.diff_pairs(x, "none", mets=("conflict", "neutral"), models=(m,)))
A.show("c2 - none, both metrics (reference)", A.diff_pairs("c2", "none", mets=("conflict", "neutral")))
A.show("f3 - none, both metrics (reference)", A.diff_pairs("f3", "none", mets=("conflict", "neutral")))
print("\n## Adequate completion minus no prompt (both metrics)\n| contrast | estimate [95% CI] | n | |\n|---|---|---|---|")
for x in ("r2", "r3"):
    A.show(f"adequate {x} - none", A.diff_pairs(x, "none", mets=("conflict", "neutral"), f="adequate"), rule=False)

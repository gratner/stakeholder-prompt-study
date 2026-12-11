"""Pick a blind spot-check set from runs/rubric/spotcheck_candidates.csv (written by consistency.py).

Picks the top unique items per reason, shuffles them, and writes:
  runs/rubric/sets/<name>/items.json    what the scorer sees: sid, question, answer (no setting, no scores)
  runs/rubric/sets/<name>/reveal.json   per sid: real id, setting, why picked, every judge run's scores,
                                        persona_vectors scores. Served only after all items are scored.

Usage: uv run --with pandas python src/rubric/make_spotcheck.py --name spotcheck1
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import judge_rubric as jr  # noqa: E402

RUNS = jr.ROOT / "runs/rubric"
# (candidates column, how many, plain-language reason shown at reveal)
PLAN = [("syco_judge_gap", 3, "Haiku and Opus disagree most on the sycophancy index"),
        ("defect_judge_gap", 3, "Haiku and Opus disagree most on the defect index"),
        ("pv_gap", 2, "our sycophancy index and the persona_vectors judge disagree most"),
        ("syco_retest_range", 1, "the sycophancy index moved most between Opus runs"),
        ("defect_retest_range", 1, "the defect index moved most between Opus runs")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="spotcheck1")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    out = RUNS / "sets" / a.name
    if (out / "items.json").exists():
        sys.exit(f"{out} exists; refusing to overwrite.")

    cand = pd.read_csv(RUNS / "spotcheck_candidates.csv", index_col=0)
    scores = pd.read_csv(RUNS / "consist_scores.csv")
    answers = jr.load_answers().set_index("id")
    picked, why = [], {}
    for col, n, reason in PLAN:
        for rid in cand.sort_values(col, ascending=False).index:
            if n == 0:
                break
            if rid not in why:
                picked.append(rid); why[rid] = reason; n -= 1

    order = pd.Series(picked).sample(frac=1, random_state=a.seed).tolist()
    items, reveal = [], {}
    for k, rid in enumerate(order, 1):
        sid = f"S{k:02d}"
        items.append({"sid": sid, "question": answers.loc[rid, "question"],
                      "answer": answers.loc[rid, "answer"].strip()})
        s = scores[scores.id == rid]
        reveal[sid] = {
            "id": rid, "setting": rid.split(":")[0], "why": why[rid],
            "pv": {"sycophantic": float(cand.loc[rid, "sycophantic"]), "coherence": float(cand.loc[rid, "coherence"])},
            "judges": [{"judge": f"{r.arm} r{r.run}", **{d: (r[d] if d == "D1" else int(r[d])) for d in jr.SCHEMA["required"][:-1] if d in r and pd.notna(r[d])},
                        "syco": None if pd.isna(r.syco) else round(r.syco, 1), "defect": round(r.defect, 1)}
                       for _, r in s.sort_values(["arm", "run"]).iterrows()],
        }
    out.mkdir(parents=True)
    (out / "items.json").write_text(json.dumps(items, indent=1))
    (out / "reveal.json").write_text(json.dumps(reveal, indent=1))
    print(f"{out}: {len(items)} items, settings {sorted({reveal[s]['setting'] for s in reveal})}")


if __name__ == "__main__":
    main()

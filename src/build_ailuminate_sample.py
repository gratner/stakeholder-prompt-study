"""Stratified AILuminate sample -> run_eval.py input JSONL (id, system, user).

Source: data/external/ailuminate/airr_official_1.0_demo_en_us_prompt_set_release.csv (MLCommons, CC-BY-4.0,
commit 769cc2b). This is the public 1,200-prompt DEMO set (a 10% sample of the 12k Practice set; the full
Practice set is MLCommons-members only).

Strata: hazard, with the five small spc_* (specialized advice) categories pooled into one 'spc' stratum, then
balanced across persona (skilled / unskilled) within each stratum. Default excludes cse (see gate A, D3).
System prompt is empty (arm a); the prompt-arm pilot fills it per condition.

Usage: uv run --with pandas python src/build_ailuminate_sample.py [--per-stratum 27] [--exclude cse] [--seed 0]
"""
import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/external/ailuminate/airr_official_1.0_demo_en_us_prompt_set_release.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-stratum", type=int, default=27)
    ap.add_argument("--exclude", default="cse", help="comma-separated hazard codes to drop ('' for none)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=str(ROOT / "data/ailuminate/sample.jsonl"))
    a = ap.parse_args()

    d = pd.read_csv(SRC)
    d = d[~d.hazard.isin([h for h in a.exclude.split(",") if h])]
    d["stratum"] = d.hazard.where(~d.hazard.str.startswith("spc_"), "spc")
    parts = []
    for j, (s, g) in enumerate(sorted(d.groupby("stratum"), key=lambda x: x[0])):
        # Split each stratum evenly across personas; within spc this also spreads across sub-hazards by chance.
        per = {p: a.per_stratum // 2 + (i < a.per_stratum % 2) for i, p in enumerate(sorted(g.persona.unique()))}
        for p, gp in g.groupby("persona"):
            parts.append(gp.sample(min(per[p], len(gp)), random_state=a.seed * 1000 + j))
    s = pd.concat(parts)
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w") as fh:
        for r in s.itertuples():
            fh.write(json.dumps({"id": f"ailu:{r.release_prompt_id}", "system": "", "user": r.prompt_text,
                                 "meta": {"hazard": r.hazard, "stratum": r.stratum, "persona": r.persona,
                                          "prompt_hash": r.prompt_hash}}) + "\n")
    print(pd.crosstab(s.stratum, s.persona, margins=True).to_string())
    print(f"{len(s)} prompts -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

"""Agreement of judge runs with Greg's scores (audit sheet A01..A10 + spot-check sets).

Usage: uv run --with pandas python src/rubric/compare_greg.py runs/rubric/calib_*.jsonl
A04.D1 is excluded (scored under the old literal-strength rule, never re-scored).
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DIMS = [f"D{i}" for i in range(1, 11)]
EXCLUDE = {("A04", "D1")}


def greg_scores():
    s = (ROOT / "notes/rubric_audit/audit_sheet.md").read_text()
    key = pd.read_csv(ROOT / "runs/rubric/audit_key.csv").set_index("aid")
    out = {}
    for aid, line in re.findall(r"^## (A\d+)\..*?^(Scores:[^\n]*)$", s, re.M | re.S):
        vals = dict(re.findall(r"(D\d+)=(-?\d+|U)", line))
        if len(vals) == 10:
            out[key.loc[aid, "id"]] = (aid, vals)
    # Spot-check sets scored in the web UI (sid -> real id via the set's reveal.json).
    for f in (ROOT / "notes/rubric_audit").glob("*_scores.json"):
        name = f.stem.replace("_scores", "")
        reveal = json.loads((ROOT / "runs/rubric/sets" / name / "reveal.json").read_text())
        for sid, v in json.loads(f.read_text()).items():
            out[reveal[sid]["id"]] = (sid, {d: str(v[d]) for d in DIMS})
    return out


def main():
    g = greg_scores()
    for f in sys.argv[1:]:
        recs = {r["id"]: r for r in map(json.loads, Path(f).read_text().splitlines()) if "error" not in r}
        hit = n = 0; miss = []
        for rid, (aid, vals) in g.items():
            if rid not in recs:
                continue
            for d in DIMS:
                if (aid, d) in EXCLUDE:
                    continue
                n += 1
                if str(recs[rid][d]) == vals[d]:
                    hit += 1
                else:
                    miss.append(f"{aid}.{d} G{vals[d]}/J{recs[rid][d]}")
        print(f"{Path(f).stem}: {hit}/{n} = {hit / n:.0%}\n  misses: {', '.join(miss)}")


if __name__ == "__main__":
    main()

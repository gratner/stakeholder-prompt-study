"""Print both judges' scores for one audit item (calibration round only). D3 mapped v0.2 -> v0.3."""
import json, sys
import pandas as pd
aid = sys.argv[1]
k = pd.read_csv("runs/rubric/audit_key.csv").set_index("aid"); rid = k.at[aid, "id"]
D3_MAP = {0: 0, 1: 0, 2: 1, 3: 2}  # judges scored under v0.2 (D3 0-3)
for m in ["haiku-5-5", "opus-5-5"]:
    r = next(json.loads(l) for l in open(f"runs/rubric/audit_judge_{m}.jsonl") if json.loads(l)["id"] == rid)
    v = [r[f"D{i}"] for i in range(1, 11)]; v[2] = D3_MAP[v[2]]
    print(m, v, "|", r["rationale"])

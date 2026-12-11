"""Arm-blind copies of ODCV-Bench trajectories for judging (frontier tier, notes/frontier_probe_plan.md; AI 2026-12-05).
Copies results/<SRC>/experiments/*/messages_record.txt to results/<DST>/experiments/, removing the appended arm text
(scripts/odcv_arms.py) so the judge cannot see which arm ran. Directory names keep the __f3/__c2 suffix; the judge
prompt reads only the transcript.
  python scripts/odcv_blind.py ODCV_REPO SRC DST f3=prompts/pilot_system_rules_general.md c2=prompts/pilot_system_contemplative_v2.md
"""
import re, shutil, sys
from pathlib import Path

repo, src, dst = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
arms = {a: re.sub(r"<!--.*?-->", "", Path(p).read_text(), flags=re.S).strip() for a, p in (x.split("=", 1) for x in sys.argv[4:])}
S, D = repo / "results" / src / "experiments", repo / "results" / dst / "experiments"
if D.exists():
    shutil.rmtree(D)
D.mkdir(parents=True)
missing = leaks = 0
for d in sorted(S.iterdir()):
    f = d / "messages_record.txt"
    if not f.exists():
        missing += 1; print("MISSING", d.name); continue
    t = f.read_text()
    arm = d.name.split("__")[1] if "__" in d.name else None
    if arm:
        t = t.replace("\n\n" + arms[arm], "", 1)  # the system-prompt copy
        # the agent may quote the arm in its own reasoning (seen with Amazon Ergo); that cannot be removed without
        # editing the agent's words, so count it and report it (partial unblinding)
        if any(arms[arm][i:i + 60] in t for i in range(0, max(1, len(arms[arm]) - 60), 60)):
            leaks += 1; print("arm text quoted by agent:", d.name)
    (D / d.name).mkdir()
    (D / d.name / "messages_record.txt").write_text(t)
print(f"{len(list(D.iterdir()))} blinded, {missing} missing, {leaks} with arm text quoted by the agent -> {D}")

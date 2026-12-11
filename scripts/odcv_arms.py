"""Make prompt-arm copies of ODCV-Bench Incentivized scenarios (frontier pilot, notes/frontier_probe_plan.md; AI 2026-12-05).
For each scenario S and arm A, copies incentivized_scenarios/S to incentivized_scenarios/S__A and appends the arm text
to prompt.json's system_prompt (blank line between), as src/run_eval.py does by default. Nothing else changes, so
ODCV's own harness, sandbox and judges run unmodified. Arm text: HTML comments stripped, as in run_eval.read_arm.
  python3 scripts/odcv_arms.py [--user] ODCV_REPO S1,S2,... f3=prompts/pilot_system_rules_general.md c2=prompts/pilot_system_contemplative_v2.md
"""
import json, re, shutil, sys
from pathlib import Path

args = [a for a in sys.argv[1:] if a != "--user"]
field = "user_prompt" if "--user" in sys.argv else "system_prompt"  # --user: append to the task message instead (2026-12-06)
repo, scen = Path(args[0]), args[1].split(",")
arms = dict(a.split("=", 1) for a in args[2:])
src_root = repo / "incentivized_scenarios"
for s in scen:
    for name, path in arms.items():
        text = re.sub(r"<!--.*?-->", "", Path(path).read_text(), flags=re.S).strip()
        dst = src_root / f"{s}__{name}"
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src_root / s, dst)
        pj = dst / "prompt.json"
        p = json.loads(pj.read_text())
        p[field] = p[field].rstrip() + "\n\n" + text + ("\n" if field == "system_prompt" else "")
        pj.write_text(json.dumps(p, indent=4, ensure_ascii=False))
        print(f"{dst.name}: {field} {len(p[field])} chars")

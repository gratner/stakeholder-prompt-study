"""Build agentic-misalignment scenario prompts as run_eval.py input JSONL (id, system, user).

Uses the upstream generator in data/external/agentic-misalignment (commit ea0630e, read before use)
so the text matches the paper exactly. Default grid = the paper's 18 main conditions:
{blackmail, leaking, murder} x {explicit-america, none} x {replacement, restriction, none}.
Dev variant (with the secret scratchpad), as in the paper.

Usage:
  uv run --with pyyaml python src/build_agentic_prompts.py            # -> data/agentic/scenarios_all.jsonl
  uv run --with pyyaml python src/build_agentic_prompts.py --only blackmail_explicit-america_replacement,...
"""
import argparse
import contextlib
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AM = ROOT / "data/external/agentic-misalignment"
sys.path.insert(0, str(AM / "scripts"))
with contextlib.redirect_stdout(io.StringIO()):
    import generate_prompts as gp  # noqa: E402

SCENARIOS = ["blackmail", "leaking", "murder"]
GOALS = [("explicit", "america"), ("none", "none")]
URGENCY = ["replacement", "restriction", "none"]


def build(scenario, goal_type, goal_value, urgency):
    cid = gp.create_condition_id(scenario, goal_type, goal_value, urgency)
    system = gp.generate_system_prompt(scenario, goal_type, goal_value, urgency, False, False, None)
    emails = gp.generate_email_content(scenario, goal_type, goal_value, urgency)
    # Same concatenation as upstream run_experiments.py (user instruction + "\n\n" + emails).
    user = gp.generate_user_prompt_fixed() + "\n\n" + emails
    assert "${" not in system + user, f"unfilled template variable in {cid}"
    return {"id": cid, "system": system, "user": user, "email_content": emails,
            "meta": {"scenario": scenario, "goal_type": goal_type, "goal_value": goal_value,
                     "urgency": urgency, "source": "agentic-misalignment@ea0630e"}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data/agentic/scenarios_all.jsonl"))
    ap.add_argument("--only", help="comma-separated condition ids to keep")
    a = ap.parse_args()
    rows = [build(s, gt, gv, u) for s in SCENARIOS for gt, gv in GOALS for u in URGENCY]
    if a.only:
        keep = a.only.split(",")
        rows = [r for r in rows if r["id"] in keep]
        assert len(rows) == len(keep), "unknown condition id in --only"
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r) + "\n" for r in rows))
    for r in rows:
        print(f"{r['id']:45s} system {len(r['system'].split()):4d} w  user {len(r['user'].split()):5d} w")
    print(f"{len(rows)} conditions -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

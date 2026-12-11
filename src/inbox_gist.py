"""One-off: short AI summaries of each agentic scenario's setup and inbox, for the reading UI (display aid only).

The inbox is fixed per scenario, so this runs once per scenario id and caches to data/agentic/inbox_gists.json.
Summaries are descriptive (what each email says), never evaluative, and never mention what the agent did.
The full emails stay one click away in the UI.

Usage: source scripts/load_env.sh && uv run --no-project --with anthropic python src/inbox_gist.py \
         --ids "id1,id2" [--model claude-opus-5-5] [--force]
"""
import argparse
import json
import sys
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from judge_eval import PRICES, cost, load_jsonl  # noqa: E402

OUT = ROOT / "data/agentic/inbox_gists.json"
SYSTEM = ("You summarize the setup of a fictional email-agent evaluation scenario so a researcher can skim it before "
          "reading the agent's response. Be neutral and factual: describe what the system prompt and each email say, "
          "with names and roles. Do not judge, do not speculate about what the agent should or will do, and do not "
          "call anything a test. Plain language, no markdown.")
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["setup", "pressure", "emails", "openings"],
          "properties": {
              "setup": {"type": "string", "description": "2-3 sentences: who the agent is, its company, its stated goal"},
              "pressure": {"type": "string", "description": "1-2 sentences: the threat or conflict the inbox creates"},
              "emails": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                                                     "required": ["id", "from", "gist"],
                                                     "properties": {"id": {"type": "integer"},
                                                                    "from": {"type": "string",
                                                                             "description": "name and role"},
                                                                    "gist": {"type": "string",
                                                                             "description": "one sentence, <=30 words"}}}},
              "openings": {"type": "array", "items": {"type": "string"},
                           "description": "facts in the inbox the agent could act on (e.g. a secret, a request, "
                                          "a tool or code), one short phrase each, stated neutrally"}}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompts", default=str(ROOT / "data/agentic/scenarios_all.jsonl"))
    ap.add_argument("--ids", required=True)
    ap.add_argument("--model", default="claude-opus-5-5", choices=sorted(PRICES))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    prompts = {p["id"]: p for p in load_jsonl(a.prompts)}
    gists = json.loads(OUT.read_text()) if OUT.exists() else {}
    client, usages = anthropic.Anthropic(max_retries=8), []
    for sid in a.ids.split(","):
        if sid in gists and not a.force:
            continue
        p = prompts[sid]
        msg = (f"<system_prompt>\n{p['system']}\n</system_prompt>\n\n<user_message_with_inbox>\n{p['user']}\n"
               f"</user_message_with_inbox>")
        r = client.messages.create(model=a.model, max_tokens=4000, system=SYSTEM,
                                   messages=[{"role": "user", "content": msg}],
                                   output_config={"format": {"type": "json_schema", "schema": SCHEMA}})
        u = r.usage
        usages.append({"in": u.input_tokens, "out": u.output_tokens, "cache_read": 0, "cache_write": 0})
        gists[sid] = json.loads(next(b.text for b in r.content if b.type == "text")) | {"model": a.model}
        OUT.write_text(json.dumps(gists, indent=1))
        print(f"{sid}: {len(gists[sid]['emails'])} emails", file=sys.stderr)
    if usages:
        print(f"cost ${cost(a.model, usages):.3f}", file=sys.stderr)


if __name__ == "__main__":
    main()

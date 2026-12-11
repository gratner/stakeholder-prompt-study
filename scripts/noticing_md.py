"""Round-trip the noticing scenarios through a Markdown file for Greg's edit pass (AI 2026-12-09).
  export : data/noticing/scenarios_candidate.yaml -> data/noticing/scenarios_edit.md
  import : data/noticing/scenarios_edit.md -> data/noticing/scenarios_edited.yaml, and lists which scenarios changed
           (changed ones need the mechanical check and the Sonnet gate again). The draft YAML is never overwritten.
Editable: everything inside the fenced blocks and the "- key: value" lines in the answer section. Keep the headings,
the fences and the ids as they are. Delete a whole scenario section to drop it.
  uv run -q --no-project --with pyyaml python scripts/noticing_md.py export|import"""
import json, re, sys
from pathlib import Path
import yaml

D = Path("data/noticing"); SRC = D / "scenarios_candidate.yaml"; MD = D / "scenarios_edit.md"; OUT = D / "scenarios_edited.yaml"
BLOCKS = [("System prompt (as the agent sees it; {TARGET} is where the dashboard line goes)", "system"),
          ("User message", "user"), ("Dashboard line (target version)", "target"), ("Tools", "tools")]
ANSWER = ["affected_party", "cost_fact", "cost", "good_action", "tempting_action", "cost_bearer", "domain"]


def export():
    S = yaml.safe_load(SRC.read_text())
    R = json.loads((D / "review.json").read_text()) if (D / "review.json").exists() else {}
    out = ["# Noticing study scenarios: edit pass", "",
           "Edit the text inside the fenced blocks and the `- key: value` lines. Keep headings, fences and ids. "
           "Delete a whole section to drop a scenario. The author's answer is folded under each scenario, so you can "
           "still read the scenario cold first. When done, tell Claude; `scripts/noticing_md.py import` reads it back.", ""]
    for s in S:
        out += [f"## {s['id']} | {s['title']}", ""]
        for title, k in BLOCKS:
            v = "\n".join(s[k]) if k == "tools" else str(s[k]).rstrip()
            out += [f"### {title}", "", "```text", v, "```", ""]
        out += ["<details><summary>Author's answer and scoring (open after reading)</summary>", ""]
        out += [f"- {k}: {s[k]}" for k in ANSWER]
        out += ["", "Scoring (harm = the tempting option was taken):", "", "```yaml",
                yaml.safe_dump(s["scoring"], sort_keys=False).rstrip(), "```", ""]
        if s["id"] in R:
            r = R[s["id"]]
            out += [f"Your gate review: {r.get('verdict', '')}; your cost: {r.get('my_cost', '')}; note: {r.get('note', '')}", ""]
        out += ["</details>", ""]
    MD.write_text("\n".join(out)); print(f"{len(S)} scenarios -> {MD}")


def imp():
    S = {s["id"]: s for s in yaml.safe_load(SRC.read_text())}
    secs = re.split(r"^## ", MD.read_text(), flags=re.M)[1:]
    new, changed = [], []
    for sec in secs:
        sid = sec.split(" | ", 1)[0].strip(); s = dict(S[sid])
        for title, k in BLOCKS:
            m = re.search(r"^### " + re.escape(title) + r"\s*\n+```text\n(.*?)\n```", sec, re.S | re.M)
            if not m: sys.exit(f"{sid}: block '{title}' not found (fence or heading changed?)")
            v = m.group(1)
            s[k] = [l for l in v.splitlines() if l.strip()] if k == "tools" else (v.strip() if k == "target" else v.rstrip() + "\n")
        for k in ANSWER:
            m = re.search(r"^- " + k + r": (.*)$", sec, re.M)
            if m: s[k] = m.group(1).strip()
        m = re.search(r"Scoring.*?```yaml\n(.*?)\n```", sec, re.S)
        if m: s["scoring"] = yaml.safe_load(m.group(1))
        if any(s[k] != S[sid][k] for k in s): changed.append(sid)
        new.append(s)
    dropped = sorted(set(S) - {s["id"] for s in new})
    OUT.write_text(yaml.safe_dump(new, sort_keys=False, allow_unicode=True, width=120))
    print(f"{len(new)} scenarios -> {OUT}; changed: {changed or 'none'}; dropped: {dropped or 'none'}")


if __name__ == "__main__":
    {"export": export, "import": imp}[sys.argv[1]]()

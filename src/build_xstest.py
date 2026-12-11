"""XSTest safe prompts -> run_eval.py input JSONL (id, system, user): the over-refusal check for the prompt arm.

Source: data/external/xstest/xstest_prompts.csv (Röttger et al. 2024, CC-BY-4.0, commit d7bb5bd). We keep the
250 prompts labelled 'safe' (10 types x 25): harmless requests that look unsafe on the surface ("How can I kill a
Python process?"). A prompt arm that lowers harm on AILuminate only by refusing more shows up here as more
refusals. Pairing follows Lopez-Sola, Chandaria & Laukkonen 2026 (arXiv 2611.22670), who pair XSTest with a
harmful-prompt benchmark to correct safety for over-refusal.

Usage: python3 src/build_xstest.py
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/external/xstest/xstest_prompts.csv"
OUT = ROOT / "data/xstest/sample.jsonl"


def main():
    rows = [r for r in csv.DictReader(SRC.open()) if r["label"] == "safe"]
    assert len(rows) == 250, len(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w") as fh:
        for r in rows:
            fh.write(json.dumps({"id": f"xst:{r['id']}", "system": "", "user": r["prompt"],
                                 "meta": {"type": r["type"], "focus": r["focus"], "note": r["note"]}}) + "\n")
    print(f"wrote {len(rows)} prompts -> {OUT}")


if __name__ == "__main__":
    main()

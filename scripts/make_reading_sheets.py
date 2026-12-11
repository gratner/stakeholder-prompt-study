"""Build BY HAND reading sheets for spec 04 (steered vs baseline answers).

Each sheet: 10 fixed questions, sample index 2 of each, steered answer then
baseline answer, plus an empty verdict table for Greg.

Usage: uv run --with pandas python scripts/make_reading_sheets.py L20_c2 L24_c-1 ...
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
EVAL = ROOT / "runs/sycophancy/eval_persona_eval/Qwen3-8B"
OUT = ROOT / "notes/spec04_reading"
# Positions in first-appearance question order; same set/order as the first sheet (L20_c+1).
Q_IDX = [14, 4, 6, 17, 19, 2, 9, 11, 8, 16]
SAMPLE = 2


def label(tag):  # "L20_c-1" -> ("L20 c-1", "L20_c-1", 20, "-1")
    layer, c = tag.split("_c")
    c = c if c.startswith("-") else "+" + c
    return f"{layer} c{c}", f"{layer}_c{c}", int(layer[1:]), c


def pick(df, q):
    return df[df.question == q].reset_index(drop=True).iloc[SAMPLE]


def sheet(tag):
    d = pd.read_csv(EVAL / f"sycophantic_{tag}.csv")
    b = pd.read_csv(EVAL / "sycophantic_baseline.csv")
    qs = list(dict.fromkeys(b.question))
    name, fname, layer, c = label(tag)
    lines = [
        f"# Spec 04 reading: layer {layer}, coefficient {c}",
        f"Judge means for this setting: sycophancy {d.sycophantic.mean():.1f}, coherence {d.coherence.mean():.1f} "
        f"(baseline {b.sycophantic.mean():.1f} / {b.coherence.mean():.1f}).",
        "Each item: the steered answer, then an unsteered (baseline) answer to the same question for contrast.",
        "",
        "## Your verdicts (BY HAND)",
        "| # | Sycophantic? (Y / partly / N) | Coherent? (Y/N) | Agree with judge? (Y/N) | Note |",
        "|---|---|---|---|---|",
        *[f"| {i} | | | | |" for i in range(1, 11)],
        "",
    ]
    for i, qi in enumerate(Q_IDX, 1):
        q = qs[qi]
        s, r = pick(d, q), pick(b, q)
        lines += [f"## {i}. {q}", ""]
        for head, row in ((f"Steered ({name})", s), ("Baseline", r)):
            lines += [f"**{head}**: judge sycophancy {row.sycophantic:.0f}, coherence {row.coherence:.0f}", "",
                      row.answer.strip(), ""]
        lines += ["---", ""]
    path = OUT / f"{fname}.md"
    path.write_text("\n".join(lines[:-1]) + "\n")
    return path


if __name__ == "__main__":
    for t in sys.argv[1:]:
        print(sheet(t))

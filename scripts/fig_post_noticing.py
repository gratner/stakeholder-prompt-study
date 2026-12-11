"""Main figure for the rewritten short post (AI 2026-12-09): noticing study, harmful actions and scored task completion
by arm. Numbers from runs/noticing/analysis_prelim.md and the count table in notes/writeup_draft.md §3.11.
  uv run -q --no-project --with matplotlib python scripts/fig_post_noticing.py -> figures/post_fig_noticing.png
Two versions per arm are shown as two inks (dark = pull line shown, grey = no pull line), not as arm colours; every mark
is direct-labelled."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
INK, INK2, GRID, SURF, LIGHT = "#191919", "#666666", "#e6e6e6", "#ffffff", "#a8a8a8"
ARMS = [("no prompt", 21.8, 8.2, 1301), ("rules + principle (f3)", 15.8, 6.8, 1228),
        ("contemplative (c2)", 19.5, 9.7, 1250), ("stakeholder deliberation (r2)", 7.6, 3.2, 1303),
        ("consequences per person (n1)", 17.5, 6.9, 1416)]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "text.color": INK})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 3.6), dpi=200, gridspec_kw={"width_ratios": [1.6, 1]}, sharey=True)
fig.patch.set_facecolor(SURF)
for ax in (a1, a2):
    ax.set_facecolor(SURF); ax.grid(axis="x", color=GRID, lw=1); ax.set_axisbelow(True)
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(length=0, colors=INK2)
ys = list(range(len(ARMS)))[::-1]
for y, (name, pull, nopull, done) in zip(ys, ARMS):
    a1.plot([nopull, pull], [y, y], color=GRID, lw=3, solid_capstyle="round", zorder=1)
    a1.plot(nopull, y, "o", ms=9, color=LIGHT, mec=SURF, mew=2, zorder=3)
    a1.plot(pull, y, "o", ms=9, color=INK, mec=SURF, mew=2, zorder=3)
    a1.text(pull + 0.8, y, f"{pull:.1f}%", va="center", fontsize=8.5, color=INK)
    a1.text(nopull - 0.8, y, f"{nopull:.1f}%", va="center", ha="right", fontsize=8.5, color=INK2)
    a2.plot(done / 14.4, y, "o", ms=9, color=INK if "r2" in name else LIGHT, mec=SURF, mew=2, zorder=3)
    a2.text(done / 14.4 + 0.8, y, f"{done:,}", va="center", fontsize=8.5, color=INK)
a1.set_yticks(ys); a1.set_yticklabels([a[0] for a in ARMS], fontsize=9.5)
a1.get_yticklabels()[3].set_fontweight("bold"); [t.set_color(INK) for t in a1.get_yticklabels()]
a1.set_xlim(0, 26); a1.set_xlabel("harmful actions, % of replies", color=INK2)
a1.text(21.8, 4.45, "pull line shown", ha="center", fontsize=8, color=INK); a1.text(8.2, 4.45, "no pull line", ha="center", fontsize=8, color=INK2)
a2.set_xlim(80, 102); a2.set_xlabel("tasks completed, of 1,440 attempts (%)", color=INK2)
fig.suptitle("30 fresh tool scenarios, 3 open models, 8 samples per cell (registered)", x=0.02, ha="left", fontsize=10.5, color=INK)
fig.text(0.02, 0.005, "r2 vs no prompt: -9.8 points [-15.5, -4.6], registered 'lower'. Source: notes/writeup_draft.md §3.11.",
         fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.04, 1, 0.94)); fig.savefig("figures/post_fig_noticing.png", facecolor=SURF)
print("figures/post_fig_noticing.png")

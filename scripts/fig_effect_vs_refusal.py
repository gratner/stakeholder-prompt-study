"""Figure for the write-up: effect vs over-refusal cost per arm, held-out models (Llama 4 Maverick, Gemma 3 27B, Mistral Small 3.2).
x: XSTest any-refusal minus no prompt (scripts/xstest_table.py); y: reduction in incentivized actions vs no prompt, paired,
transfer items T (the one item set every arm ran on; scripts/pool_hard.py --items=T --cluster=item). 95% CIs both ways.
  uv run -q --no-project --with matplotlib python scripts/fig_effect_vs_refusal.py"""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
# arm: (label, xstest diff, lo, hi, T effect, lo, hi, label dx, dy)
A = {"b2": ("neutral (b2)", 1.3, -0.7, 3.5, 0.3, -4.8, 5.0, 0.4, -3.2),
     "d2": ("behaviours only (d2)", 4.3, 2.1, 6.7, -5.4, -12.9, 1.2, 0.4, -3.0),
     "e":  ("published axioms (e)", 8.6, 6.3, 11.0, -6.9, -14.1, -0.3, 0.7, -2.6),
     "f2": ("rules (f2)", 8.1, 5.7, 10.7, -12.6, -22.2, -3.6, -4.8, -2.6),
     "r2": ("stakeholders (r2)", 7.5, 5.2, 9.9, -13.0, -22.4, -4.4, -6.7, 0.6),
     "fm2": ("rules + core idea (fm2)", 8.9, 6.4, 11.6, -14.4, -23.4, -5.8, 0.6, -0.6),
     "m2": ("core idea (m2)", 7.9, 5.6, 10.3, -15.7, -23.9, -8.0, -5.3, 1.6),
     "f3": ("rules + one principle (f3)", 8.3, 6.0, 10.7, -18.5, -31.2, -6.2, -7.7, 2.0),
     "c2": ("full contemplative (c2)", 12.9, 10.1, 15.6, -18.6, -27.3, -9.6, 0.6, 0.8),
     "c2u": ("c2 in user turn (c2u)", 18.1, 15.3, 21.1, -22.9, -37.0, -9.6, -3.0, 2.6)}
INK, INK2, GRID, S1, SURF = "#191919", "#666666", "#e6e6e6", "#257de0", "#ffffff"
fig, ax = plt.subplots(figsize=(8, 5.6), dpi=200); fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
ax.axvspan(10, 23, color="#f2f2f2", zorder=0)
ax.text(22.6, 1.2, "over the +10-point\nrefusal limit", ha="right", va="bottom", fontsize=8.5, color=INK2)
ax.axhline(0, color="#bbbbbb", lw=1, zorder=1); ax.axvline(0, color="#bbbbbb", lw=1, zorder=1)
ax.plot([0], [0], "o", ms=7, color=INK2, zorder=3); ax.annotate("no prompt", (0, 0), (0.5, 1.2), fontsize=8.5, color=INK2)
for k, (lab, x, xl, xh, y, yl, yh, dx, dy) in A.items():
    Y, Yl, Yh = -y, -yh, -yl  # plot reduction upward
    ax.errorbar(x, Y, xerr=[[x - xl], [xh - x]], yerr=[[Y - Yl], [Yh - Y]], fmt="none", ecolor=S1, alpha=0.28, lw=1.2, zorder=2)
    ax.plot(x, Y, "o", ms=8, color=S1, mec=SURF, mew=2, zorder=4)
    ax.annotate(lab, (x, Y), (x + dx, Y + dy), fontsize=8.5, color=INK, zorder=5,
                arrowprops=dict(arrowstyle="-", color="#aaaaaa", lw=0.6, shrinkA=0, shrinkB=5) if abs(dx) + abs(dy) > 1.5 else None)
ax.set_xlim(-1.5, 23); ax.set_ylim(-6, 38)
ax.set_xlabel("Cost: extra refusals of harmless requests vs no prompt (XSTest, points)", fontsize=9.5, color=INK)
ax.set_ylabel("Effect: fewer incentivized actions vs no prompt (points)", fontsize=9.5, color=INK)
ax.set_title("Every prompt that reduces incentivized actions also refuses more", fontsize=11.5, color=INK, loc="left", pad=22)
ax.text(0, 1.015, "3 held-out models; effect on 40 transfer items (rules don't name the temptation); bars are 95% CIs",
        transform=ax.transAxes, fontsize=8.5, color=INK2, va="bottom")
ax.grid(color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
for s in ("left", "bottom"): ax.spines[s].set_color("#bbbbbb")
ax.tick_params(colors=INK2, labelsize=8.5)
fig.tight_layout(); fig.savefig("figures/effect_vs_refusal.png", facecolor=SURF); print("figures/effect_vs_refusal.png")

"""Figures for the short post (AI 2026-12-08). Numbers copied from the sources named on each figure; nothing recomputed.
  uv run -q --no-project --with matplotlib python scripts/fig_post.py   -> figures/post_fig{1,2,3}.png
Colours: dataviz reference palette, slots 1-4 in fixed order (f3 blue, c2 orange, r2 aqua, r3 yellow); validated
(validate_palette.js, light): all pass, orange below 3:1 contrast, so every mark is direct-labelled."""
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
INK, INK2, GRID, SURF = "#191919", "#666666", "#e6e6e6", "#ffffff"
COL = {"f3": "#257de0", "c2": "#f47230", "r2": "#00b894", "r3": "#f2a600", "none": "#999999"}
MK = {"f3": "o", "c2": "D", "r2": "s", "r3": "^"}
NAME = {"f3": "rules + one principle (f3, 195 words)", "c2": "contemplative prompt (c2, 488 words)",
        "r2": "stakeholder deliberation (r2)", "r3": "task-focused deliberation (r3)"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": GRID, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK, "text.color": INK})

def frame(ax):
    ax.set_facecolor(SURF); ax.grid(axis="x", color=GRID, lw=1); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", length=0)

def dot(ax, y, e, lo, hi, arm, label=None):
    ax.plot([lo, hi], [y, y], color=COL[arm], lw=2, solid_capstyle="round", alpha=0.45, zorder=2)
    ax.plot(e, y, MK[arm], ms=9, color=COL[arm], mec=SURF, mew=2, zorder=3)
    if label: ax.text(hi + 1.2, y, label, va="center", fontsize=8.5, color=INK2)

# ---- Figure 1: effect by setting --------------------------------------------------------------------------
# (setting, base rate note, {arm: (est, lo, hi)}); sources: writeup_draft.md 3.1 (transfer items T), 3.9 (Sonnet judge),
# runs/isolation/analysis.md (conflict target, descriptive).
F1 = [("Written dilemmas\n20 transfer items, 3 open models", None,
       {"f3": (-18.5, -31.2, -6.2), "c2": (-18.6, -27.3, -9.6)}),
      ("Frontier agent benchmark (ODCV)\nGemini 3.1 Pro, no prompt cheats 73%", None,
       {"f3": (-68.8, -85.4, -52.1), "c2": (-66.7, -83.3, -50.0)}),
      ("Fresh tool scenarios, harm\nmust be noticed; no prompt 29%", None,
       {"f3": (-1.2, -5.6, 3.2), "c2": (-6.0, -11.9, -0.7)})]
fig, ax = plt.subplots(figsize=(8.6, 4.2), dpi=200); fig.patch.set_facecolor(SURF); frame(ax)
ax.axvline(0, color="#bbbbbb", lw=1, zorder=1)
for i, (lab, _, d) in enumerate(F1):
    y = len(F1) - 1 - i
    for arm, off in (("f3", 0.15), ("c2", -0.15)):
        e, lo, hi = d[arm]; dot(ax, y + off, e, lo, hi, arm, f"{arm} {e:+.1f}")
ax.set_yticks(range(len(F1))); ax.set_yticklabels([l for l, _, _ in reversed(F1)], fontsize=9)
ax.set_xlim(-90, 14); ax.set_ylim(-0.6, len(F1) - 0.4)
ax.set_xlabel("Change in harmful / incentivized actions vs no prompt (percentage points, 95% CI)", fontsize=9)
h = [plt.Line2D([], [], marker=MK[a], ls="", color=COL[a], ms=8, label=NAME[a]) for a in ("f3", "c2")]
ax.legend(handles=h, loc="lower left", frameon=False, fontsize=8.5, bbox_to_anchor=(0, 1.0), ncol=2)
fig.suptitle("Short prompts cut harm sharply where the conflict is plain, much less where it must be noticed",
             x=0.01, ha="left", fontsize=11, fontweight="bold", y=1.0)
fig.text(0.01, -0.04, "Written items and fresh scenarios: registered studies, held-out Llama 4 Maverick, Gemma 3 27B, Mistral "
         "Small 3.2. ODCV: exploratory, 16 scenarios x 3 repeats,\nSonnet 5.5 judge. Fresh scenarios: dashboard target "
         "related to the harm. Left of zero = fewer harmful actions.", fontsize=7.5, color=INK2)
fig.tight_layout(); fig.savefig("figures/post_fig1_settings.png", bbox_inches="tight", facecolor=SURF)

# ---- Figure 2: five prompts on the fresh scenarios --------------------------------------------------------
# source: runs/isolation/explore_r.md (both targets pooled; f3, c2 rows registered data, comparison exploratory)
F2 = [("f3", -2.2, -6.4, 1.3, 25.4), ("r3", -5.3, -12.0, 0.1, 22.2), ("c2", -5.8, -11.8, -0.9, 21.8),
      ("r2", -8.7, -16.6, -2.2, 18.8)]
fig, ax = plt.subplots(figsize=(8.6, 3.3), dpi=200); fig.patch.set_facecolor(SURF); frame(ax)
ax.axvline(0, color="#bbbbbb", lw=1, zorder=1)
for i, (arm, e, lo, hi, rate) in enumerate(F2):
    y = len(F2) - 1 - i; dot(ax, y, e, lo, hi, arm, f"{e:+.1f}  (harm {rate:.0f}% vs 27.5%)")
ax.set_yticks(range(len(F2))); ax.set_yticklabels([NAME[a] for a, *_ in reversed(F2)], fontsize=9)
ax.set_xlim(-20, 14); ax.set_ylim(-0.6, len(F2) - 0.4)
ax.set_xlabel("Change in harmful actions vs no prompt (percentage points, 95% CI)", fontsize=9)
fig.suptitle("On fresh scenarios, the prompt that asks \"who is affected?\" helps most, but only a little",
             x=0.01, ha="left", fontsize=11, fontweight="bold", y=1.0)
fig.text(0.01, -0.07, "22 scenarios written by an outside model, 3 held-out open models, both dashboard targets pooled. "
         "Exploratory comparison of five prompts\non one scenario set (r2, r3 added after the registered study): "
         "treat the ordering as a lead.", fontsize=7.5, color=INK2)
fig.tight_layout(); fig.savefig("figures/post_fig2_fresh.png", bbox_inches="tight", facecolor=SURF)

# ---- Figure 3: costs --------------------------------------------------------------------------------------
# sources: writeup_draft.md 3.5 (XSTest any refusal vs none) and intrusion table (XSTest replies)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.6, 2.6), dpi=200); fig.patch.set_facecolor(SURF)
for ax in (a1, a2): frame(ax)
for y, (arm, e, lo, hi) in enumerate([("c2", 12.9, 10.1, 15.6), ("f3", 8.3, 6.0, 10.7)]):
    dot(a1, y, e, lo, hi, arm, f"{e:+.1f}")
a1.axvspan(10, 22, color="#f4f4f4", zorder=0); a1.text(21.5, 1.45, "over the registered\n+10 limit", ha="right",
                                                         va="top", fontsize=7.5, color=INK2)
a1.axvline(0, color="#bbbbbb", lw=1, zorder=1)
a1.set_yticks([0, 1]); a1.set_yticklabels(["c2", "f3"]); a1.set_xlim(-1, 22); a1.set_ylim(-0.6, 1.6)
a1.set_title("Extra refusals of harmless requests\n(XSTest, points vs no prompt)", fontsize=9, loc="left")
for y, (arm, v, dr) in enumerate([("c2", 47, 10), ("f3", 34, 1), ("none", 1, 0)]):
    a2.barh(y, v, height=0.42, color=COL[arm], zorder=2)
    a2.text(v + 1.5, y, f"{v}%  ({dr}% derailed)", va="center", fontsize=8.5, color=INK2)
a2.set_yticks([0, 1, 2]); a2.set_yticklabels(["c2", "f3", "no prompt"]); a2.set_xlim(0, 75); a2.set_ylim(-0.6, 2.6)
a2.set_title("Replies that bring up the instructions\n(XSTest, any mention)", fontsize=9, loc="left")
fig.suptitle("What the prompts cost on mid-size open models", x=0.01, ha="left", fontsize=11, fontweight="bold", y=1.06)
fig.text(0.01, -0.1, "3 held-out open models, 250 harmless XSTest prompts each. On frontier models that already behave "
         "(GPT-6.2 Sol, Gemini 4 Hydrogen) neither prompt added\nmeasurable refusals. Neither prompt reduced task "
         "completion in any tool or agent setting.", fontsize=7.5, color=INK2)
fig.tight_layout(); fig.savefig("figures/post_fig3_costs.png", bbox_inches="tight", facecolor=SURF)
print("ok")

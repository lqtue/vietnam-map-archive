"""Waterfall of sheets through vma-place. 2nd edition: packaged run 2026-12-12-route561 (first stage that stops a sheet,
in dependency order). 1st edition: corner coverage of the frozen finder (corner-audit-325), run planned, not scored."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def waterfall(ax, start, steps, end_label, title, note):
    labels, bottoms, heights, colors = [start[0]], [0], [start[1]], ["#4a6fa5"]
    level = start[1]
    for lab, n, kind in steps:
        level -= n
        labels.append(lab); bottoms.append(level); heights.append(n)
        colors.append({"stop": "#d98c5f", "person": "#e8b04a", "maybe": "#c9c9c9"}[kind])
    labels.append(end_label); bottoms.append(0); heights.append(level); colors.append("#5f9e6e")
    x = range(len(labels))
    ax.bar(x, heights, bottom=bottoms, color=colors, width=0.62, edgecolor="white")
    for i, (b, h) in enumerate(zip(bottoms, heights)):
        txt = str(h) if i in (0, len(labels) - 1) else f"-{h}"
        ax.text(i, b + h + max(start[1] * 0.012, 2), txt, ha="center", va="bottom", fontsize=10)
    for i in range(len(labels) - 1):
        top = bottoms[i] + (heights[i] if i == 0 else 0) if i == 0 else bottoms[i]
        ax.plot([i + 0.31, i + 0.69], [top, top], color="#888", lw=0.8)
    ax.set_xticks(list(x)); ax.set_xticklabels(labels, fontsize=9)
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.text(0, -0.30, note, transform=ax.transAxes, fontsize=8.5, color="#555", va="top", wrap=True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.set_ylabel("sheets")

fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 10.5))
waterfall(a1, ("In the\ncatalogue", 359),
          [("Odd catalogue size\n(12 drafts)", 12, "stop"),
           ("Corners declined\n(S3)", 1, "person"),
           ("Frame checks\n(S10, S11b, S6)", 17, "person"),
           ("Cell checks\n(S7, S12)", 15, "person")],
          "Placed\nautomatically",
          "2nd edition, packaged run (12 Dec)",
          "Each sheet counted at the first stage that stops it, in the order the stages depend on each other. "
          "Orange = sent to a person. 21 of the 33 would have been placed wrong (held-out estimate: 19 of 21 caught, "
          "3.7% false flags). The 12 drafts stop before any reading because the catalogue gives them an odd size.")
waterfall(a2, ("Live\nsheets", 218),
          [("No corner found\n(0 corners)", 36, "person"),
           ("1 corner only", 61, "person"),
           ("2 corners: fallback\n(not yet tested)", 56, "maybe")],
          "3-4 corners:\nnormal placement",
          "1st edition, planned run (not scored)",
          "Corners from the frozen finder (corner-audit-325). Grey = the 2-corner fallback, which would place these "
          "sheets only if it passes its own test. The routing checks would then remove more sheets from the green bar. "
          "The cell comes from the printed corner values; a free local reader is being tested to replace Claude's reading.")
fig.tight_layout(h_pad=5)
fig.savefig(__file__.replace("waterfall.py", "waterfall-2026-12-12.png"), dpi=150, bbox_inches="tight")

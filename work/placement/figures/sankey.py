"""Sankey of sheets through vma-place. 2nd edition: packaged run 2026-12-12-route561 (first stage that stops a sheet;
harm = would be placed wrong, run 7 in-sample). 1st edition: run 2026-12-13-stage-1st-v10b (packaged), first stage that stops a sheet."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

def sankey(ax, nodes, flows, title, note, scale, GAP=0.035):
    """nodes: name -> (column, colour); flows: (src, dst, n). Nodes stack top-down per column in given order."""
    W = 0.12
    cols = {}
    for n, (c, _) in nodes.items(): cols.setdefault(c, []).append(n)
    size = {n: max(sum(f[2] for f in flows if f[1] == n), sum(f[2] for f in flows if f[0] == n)) for n in nodes}
    pos = {}
    for c, ns in cols.items():
        y = 1.0
        for n in ns:
            h = size[n] * scale; pos[n] = [c, y - h, y]; y -= h + GAP
    out_y = {n: pos[n][2] for n in nodes}; in_y = {n: pos[n][2] for n in nodes}
    for s, d, v in flows:
        h = v * scale
        x0, x1 = pos[s][0] + W, pos[d][0]
        y0t, y1t = out_y[s], in_y[d]; out_y[s] -= h; in_y[d] -= h
        t = np.linspace(0, 1, 50); k = 3 * t**2 - 2 * t**3
        xs = x0 + (x1 - x0) * t
        top = y0t + (y1t - y0t) * k; bot = top - h
        ax.add_patch(Polygon(np.r_[np.c_[xs, top], np.c_[xs[::-1], bot[::-1]]], closed=True,
                             color=nodes[d][1], alpha=0.35, lw=0))
    for n, (c, y0, y1) in pos.items():
        ax.add_patch(Rectangle((c, y0), W, y1 - y0, color=nodes[n][1]))
        right = c == max(cols)
        ax.text(c + (W + 0.03 if right or c > 0 else W + 0.03), (y0 + y1) / 2, f"{n}  ({size[n]})",
                va="center", ha="left", fontsize=9.5)
    ax.set_xlim(-0.05, max(cols) + 1.25); ax.set_ylim(min(p[1] for p in pos.values()) - 0.05, 1.08)
    ax.axis("off"); ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.text(0, -0.04, note, transform=ax.transAxes, fontsize=8.5, color="#555", va="top", wrap=True)

BLUE, GREEN, ORANGE, RED, GREY, PINK = "#4a6fa5", "#5f9e6e", "#e8b04a", "#c0504d", "#b5b5b5", "#a64d79"
fig, (a1, a2) = plt.subplots(2, 1, figsize=(12, 12), gridspec_kw={"height_ratios": [1.15, 1]})
sankey(a1, {
    "In the catalogue": (0, BLUE),
    "Read by the pipeline": (1, BLUE), "Drafts (odd size)": (1, ORANGE),
    "Placed automatically": (2, GREEN), "Frame checks": (2, ORANGE), "Cell checks": (2, ORANGE), "Corners declined": (2, ORANGE),
    "Published with measured error": (3, GREEN), "To a person: would be wrong": (3, RED), "To a person: fine (false flag)": (3, GREY)},
    [("In the catalogue", "Read by the pipeline", 347), ("In the catalogue", "Drafts (odd size)", 12),
     ("Read by the pipeline", "Placed automatically", 314), ("Read by the pipeline", "Frame checks", 17),
     ("Read by the pipeline", "Cell checks", 15), ("Read by the pipeline", "Corners declined", 1),
     ("Placed automatically", "Published with measured error", 314),
     ("Frame checks", "To a person: would be wrong", 13), ("Frame checks", "To a person: fine (false flag)", 4),
     ("Cell checks", "To a person: would be wrong", 8), ("Cell checks", "To a person: fine (false flag)", 7),
     ("Corners declined", "To a person: fine (false flag)", 1)],
    "2nd edition, packaged run (12 Dec)",
    "Each sheet counted at the first stage that stops it. 'Would be wrong' = automatic placement more than 50 m off or in the "
    "wrong cell (21 sheets, all 7 misfiled among them). These counts are in-sample; held out, the router catches 19 of 21 with "
    "3.7% false flags. The 12 drafts stop before reading, because the catalogue gives them an odd size, and go to a person.", 1 / 470, GAP=0.075)
sankey(a2, {
    "Live sheets": (0, BLUE),
    "3-4 corners": (1, GREEN), "2 corners": (1, GREEN), "0 or 1 corner": (1, ORANGE),
    "Placed automatically": (2, GREEN), "Placed from a person's typed values": (2, GREEN), "Frame checks: to a person": (2, ORANGE),
    "Cell not read: to a person": (2, ORANGE), "Print contradicts catalogue or frame: to a person": (2, ORANGE),
    "Too few corners: to a person": (2, ORANGE)},
    [("Live sheets", "3-4 corners", 215), ("Live sheets", "2 corners", 2), ("Live sheets", "0 or 1 corner", 1),
     ("3-4 corners", "Placed automatically", 150), ("3-4 corners", "Placed from a person's typed values", 37),
     ("2 corners", "Placed from a person's typed values", 1),
     ("3-4 corners", "Frame checks: to a person", 16), ("2 corners", "Frame checks: to a person", 1),
     ("3-4 corners", "Print contradicts catalogue or frame: to a person", 11), ("3-4 corners", "Cell not read: to a person", 1),
     ("0 or 1 corner", "Too few corners: to a person", 1)],
    "1st edition: packaged run v0.10 (corner finder v2, reader v11, typed corner values) (13 Dec, development)",
    "188 placed (150 automatically, 38 from a person's typed values: 20 cells, 18 frames of odd sheets), 30 to a person. The 11 contradictions: "
    "3 half-sheet pairs exchanged in the catalogue, Kralanh (E), Kralanh (W), Pnom Koulen (E), Battambang (E) (a false-origin misread), Thakhek (misprint). "
    "Gate: blind harm test on 30 automatic sheets, 0 harmed.", 1 / 260)
fig.tight_layout(h_pad=4)
fig.savefig(__file__.replace("sankey.py", "sankey-2026-12-13.png"), dpi=150, bbox_inches="tight")

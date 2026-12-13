"""Each processing step with its check (a gate). Sheets that pass a gate go right to the next step; sheets it stops go
down to a person. 2nd edition: packaged run 2026-12-12-route561, each sheet counted at the first gate that stops it;
'wrong' = automatic placement >50 m off or in the wrong cell (in-sample). 1st edition: run 2026-12-12-route325-v5."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BLUE, LIGHT, ORANGE, PALE, GREEN, GREY = "#4a6fa5", "#eef3fb", "#d9902f", "#fbe9cf", "#5f9e6e", "#9a9a9a"

def box(ax, x, y, w, h, text, fc, ec, ls="-", color="black", size=9, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.03", fc=fc, ec=ec, ls=ls, lw=1.3))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=color, fontweight="bold" if bold else "normal")

def arrow(ax, x0, y0, x1, y1, color, label=None, lpos="above"):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, shrinkA=0, shrinkB=0))
    if label:
        dy = 0.13 if lpos == "above" else -0.13
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, label, ha="center", va="bottom" if dy > 0 else "top",
                fontsize=9.5, fontweight="bold", color=GREEN)

def draw(ax, start, steps, end_text, title, note):
    """steps: (step text, check text, stopped, stopped detail, active)."""
    X = 3.0; W = 2.5
    box(ax, -X, 1.9, 1.9, 0.9, f"{start}\nsheets", "white", BLUE, bold=True, size=10)
    level = start
    for i, (step, check, stopped, detail, active) in enumerate(steps):
        x = i * X
        arrow(ax, x - X + (0.95 if i == 0 else W / 2), 1.9, x - W / 2, 1.9, GREEN, str(level))
        box(ax, x, 1.9, W, 0.9, f"Step {i + 1}\n{step}", LIGHT, BLUE)
        arrow(ax, x, 1.45, x, 1.05, BLUE if active else GREY)
        ec = "#a64d79" if active == "warn" else (ORANGE if active else GREY)
        box(ax, x, 0.55, W, 0.95, f"Check\n{check}", "white" if active else "#f6f6f6", ec,
            ls="-" if active else "--", color="black" if active else "#777", size=8.5)
        if active == "warn":
            arrow(ax, x, 0.07, x, -0.45, "#a64d79")
            box(ax, x, -0.95, W, 0.9, detail, "#f4e1ec", "#a64d79", size=8.5)
        elif stopped:
            arrow(ax, x, 0.07, x, -0.45, ORANGE)
            box(ax, x, -0.95, W, 0.9, f"{stopped} to a person\n{detail}" if detail else f"{stopped} to a person",
                PALE, ORANGE, size=8.5)
        elif not active:
            ax.text(x, -0.1, detail or "built, not yet in the run", ha="center", va="top", fontsize=8, color="#777", style="italic")
        # pass line from check back up to the main row
        level -= stopped
    xe = len(steps) * X
    arrow(ax, xe - X + W / 2, 1.9, xe - 1.1, 1.9, GREEN, str(level))
    box(ax, xe, 1.9, 2.2, 0.9, f"{level}\n{end_text}", "#e3f0e6", GREEN, bold=True, size=10)
    ax.set_xlim(-X - 1.2, xe + 1.3); ax.set_ylim(-1.6, 2.6); ax.axis("off"); ax.set_aspect("equal")
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.text(0, -0.02, note, transform=ax.transAxes, fontsize=8.5, color="#555", va="top", wrap=True)

fig, (a1, a2) = plt.subplots(2, 1, figsize=(16, 10.5))
draw(a1, 359, [
        ("Take in the record", "catalogue size\nsensible?", 12, "drafts, not scored", True),
        ("Find the corners", "all four found?\n(S3)", 1, "1 fine", True),
        ("Measure the frame", "sides match, shape fits?\n(S10, S11b, S6)", 17, "13 would be wrong, 4 fine", True),
        ("Read the cell", "print matches catalogue?\n(S7, S12)", 15, "8 would be wrong, 7 fine", True),
        ("Place the sheet", "neighbours join?\n(join check)", 0, "warning, not validated\n(26% false warnings)", "warn"),
        ("Shared shift", "relief agrees?", 0, "18 warnings\n(far-off sheets)", "warn")],
     "placed\nautomatically", "2nd edition: packaged run v4 (13 Dec; same routing as 12 Dec)",
     "Green numbers = sheets passing to the next step. Purple = warnings written on the record; they do not send a sheet to a person. Each sheet counts at the first check that stops it. 'Would be wrong' = "
     "the automatic placement would be more than 50 m off or in the wrong cell: 21 sheets, all caught here (in-sample; held out, "
     "19 of 21 with 3.7% false flags). After the last step, a blind test on a random sample measures the error that remains "
     "(about 200 m).")
draw(a2, 218, [
        ("Find the corners", "at least 2 corners?\n(S3; finder v2)", 1, "0 or 1 corner found", True),
        ("Measure the frame", "sides, shape, scale fit?\n(S10, S11b, S14)", 17, "not scored for harm", True),
        ("Read the cell", "reader v11 fixes the\ncatalogue cell? (S15)", 50, "42 not read,\n8 print contradicts catalogue", True),
        ("Confirm cell by relief", "relief prefers the\ncell? (failed 13 Dec)", 0, "failed its test, not used", False),
        ("Place the sheet", "3-4 corners, or the\n2-corner fallback", 0, None, True)],
     "placed\nautomatically", "1st edition: run v0.7 (13 Dec, development)",
     "Corner finder v2 answers 97% of corners (test: 7 of 382 wrong after blind clicks, bound 3.4%), so only 1 sheet stops at the corners "
     "(97 before). All 150 placed have 3 or 4 corners. The cell reader (v11) reads all four corners and takes the up value from the sibling half, since a half sheet prints only half the labels (0 planted cells through; development). The scale check now accepts both scan batches (117.9 and 121.5 px/km; changed after seeing run v0.3). The cell reader is now the main stop. Harm is not scored: "
     "the definition for this edition is still open. Why fewer than the 2nd edition: there the catalogue cell is kept unless ticks, margin or diagram "
     "contradict it; here no such witness exists, so the print must confirm the cell. The relief check (dashed) failed: 1 of 658 planted cells through.")
fig.tight_layout(h_pad=3)
fig.savefig(__file__.replace("steps_checks.py", "steps-checks-2026-12-13.png"), dpi=150, bbox_inches="tight")

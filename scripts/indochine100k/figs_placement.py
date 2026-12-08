#!/usr/bin/env python3
"""Figures for the placement preprint (docs/paper-placement/draft.md). Data only: no scan pixels, so no rights check.
Country outlines: Natural Earth 1:50m (public domain), ~/Work/Data/natural-earth/ne_50m_admin_0_countries.zip.

    python3 figs_placement.py      # -> docs/paper-placement/figures/figure{1..6}.png (named by figure number in the paper; local, not committed)"""
import json, math, re, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from matplotlib.colors import LogNorm

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import place_grid_325 as pg

REPO = HERE.parents[2]
T = REPO / "work/indochine-100k"
OUT = REPO / "docs/paper-placement/figures"
NE = Path.home() / "Work/Data/natural-earth/ne_50m_admin_0_countries.zip"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#8a8a8a", "axes.linewidth": 0.6, "xtick.color": "#666666", "ytick.color": "#666666",
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "axes.labelcolor": "#191919", "text.color": "#191919"})
# One scheme for all five figures (dataviz skill; pair and ramp checked with validate_palette.js, 7 Dec):
# blue = from the print (our result), orange = catalogue / before / withdrawn, greys = context. Text stays in text inks.
INK, INK2, GRID, LAND, COAST = "#191919", "#666666", "#d9d9d9", "#f2f2f2", "#bdbdbd"
NEW, OLD = "#257de0", "#f47230"
GREY = "#9a9a9a"
RAMP = [(150, "#84b9f3", "up to 150 m"), (300, "#257de0", "150-300 m"), (600, "#0e3d7e", "300-600 m"), (1e9, OLD, "over 600 m (bad-sheet mark)")]
J = lambda p: json.loads((T / p).read_text())
W25 = Path.home() / "Work/Projects/vietnam-map-archive/.claude/worktrees/placement-25k/work/indochine-25k"   # 1:25k blind test (branch placement-25k)
LIVE_NOW = J("first-325/live-after-write-2026-12-07.json")     # both editions as live after 7 Dec (2nd: public rows)
LIVE_OLD = J("first-325/live-before-write-2026-12-07.json")


def box(ax, xy, w, h, text, fc="white", ec=INK, bold=False, size=8.5):
    ax.add_patch(FancyBboxPatch(xy, w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1))
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center", fontsize=size, weight="bold" if bold else None, wrap=True)


def arrow(ax, a, b, c=INK, ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10, color=c, lw=1, linestyle=ls))


def fig1():
    """Method, shown on one sheet: Kralanh (W), 1st edition, which the catalogue placed 78 km east.
    Scan pixels: IGN via Nakala, CC BY 4.0 (credit in the caption)."""
    import geopandas as gpd
    from PIL import Image
    sid = "3f82b037-dfbf-41d4-bb81-2b87874238bc"
    im = Image.open(T / f"offgrid-325/pictures/{sid}.jpg").convert("RGB")
    fr = json.loads((T / "offgrid-325/found-snapped.json").read_text())[sid]["frame"]
    old = next(r for r in LIVE_OLD["first"] if r["id"] == sid)["bbox"]
    new = next(r for r in LIVE_NOW["first"] if r["id"] == sid)["bbox"]
    f = plt.figure(figsize=(12, 3.4))
    top, h = 0.80, 0.74                      # every panel hangs from the same top line
    xs = [(0.01, 0.15), (0.205, 0.20), (0.45, 0.22), (0.72, 0.27)]
    axs = [f.add_axes([x, top - h, w, h]) for x, w in xs]
    steps = [("1", "Find the four corners", "inner neatline; finder or hand clicks"),
             ("2", "Read the corner", "printed: 300 km W, 350 km S of the origin"),
             ("3", "That names one cell", "Bonne grid, cells 37.5 x 50 km"),
             ("4", "Place it on the ground", "inverse Bonne + one shift (+480 m E, -26 m N)")]
    for (x, w), (n, t, sub) in zip(xs, steps):
        f.text(x, top + 0.095, f"{n}  {t}", fontsize=10, weight="bold", va="bottom")
        f.text(x, top + 0.03, sub, fontsize=7.5, color=INK2, va="bottom")
    ax = axs[0]; ax.imshow(im); ax.axis("off"); ax.set_anchor("N")
    for c in fr.values():
        ax.plot(*c, "o", ms=7, mfc="none", mec=NEW, mew=1.8)
    ax = axs[1]; x, y = fr["top left"]; ax.imshow(im.crop((int(x) - 110, int(y) - 90, int(x) + 150, int(y) + 130))); ax.axis("off"); ax.set_anchor("N")
    ax.plot(110, 90, "o", ms=10, mfc="none", mec=NEW, mew=1.8)
    ax = axs[2]; ax.set_anchor("N")
    for gx in np.arange(-412.5, -149, 37.5):
        ax.plot([gx, gx], [-500, -250], color=GRID, lw=0.6)
    for gy in range(-500, -249, 50):
        ax.plot([-412.5, -150], [gy, gy], color=GRID, lw=0.6)
    ax.add_patch(Rectangle((-300, -400), 37.5, 50, fc="#cce3fd", ec=NEW, lw=1.8, zorder=3))
    ax.add_patch(Rectangle((-222.2, -400.4), 37.5, 50, fc="none", ec=OLD, lw=1.6, ls="--", zorder=3))
    ax.annotate("", (-261, -375), (-205, -375), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1), zorder=4)
    ax.text(-281.25, -405, "printed\ncell", fontsize=7.5, va="top", ha="center")
    ax.text(-203.5, -405, "catalogue\n(78 km east)", fontsize=7.5, va="top", ha="center")
    ax.set_xlim(-412.5, -150); ax.set_ylim(-500, -250); ax.set_aspect(1)
    ax.set_xlabel("Bonne x (km)", fontsize=7.5); ax.set_ylabel("Bonne y (km)", fontsize=7.5); ax.tick_params(labelsize=7)
    ax = axs[3]; ax.set_anchor("N")
    land = gpd.read_file(f"zip://{NE}"); land.plot(ax=ax, color=LAND, edgecolor=COAST, lw=0.6)
    for r in LIVE_NOW["first"]:
        b = r.get("bbox")
        if b and 101.8 < b[0] < 105.5 and 12.2 < b[1] < 15:
            ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fc="none", ec=GREY, lw=0.4))
    cx = (fr["top left"][0], fr["bottom right"][0]); cy = (fr["top left"][1], fr["bottom right"][1])
    ax.imshow(im.crop((int(cx[0]), int(cy[0]), int(cx[1]), int(cy[1]))), extent=(new[0], new[2], new[1], new[3]), zorder=3)
    ax.add_patch(Rectangle((new[0], new[1]), new[2] - new[0], new[3] - new[1], fc="none", ec=NEW, lw=1.6, zorder=4))
    ax.add_patch(Rectangle((old[0], old[1]), old[2] - old[0], old[3] - old[1], fc="none", ec=OLD, lw=1.6, ls="--", zorder=4))
    ax.annotate("", ((new[0] + new[2]) / 2 + 0.12, (new[1] + new[3]) / 2), ((old[0] + old[2]) / 2 - 0.1, (old[1] + old[3]) / 2),
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1), zorder=5)
    ax.text((old[0] + old[2]) / 2, old[1] - 0.03, "catalogue", fontsize=7.5, ha="center", va="top")
    ax.text((new[0] + new[2]) / 2, new[1] - 0.03, "placed", fontsize=7.5, ha="center", va="top")
    ax.set_xlim(102.75, 104.4); ax.set_ylim(13.2, 14.2); ax.set_aspect(1 / math.cos(math.radians(13.7)))
    ax.tick_params(labelsize=7); ax.set_xticks([103, 103.5, 104]); ax.set_xlabel("°E", fontsize=7.5); ax.set_ylabel("°N", fontsize=7.5, rotation=0, labelpad=8)
    f.savefig(OUT / "figure1.png", dpi=220, bbox_inches="tight", pad_inches=0.08); plt.close(f)


def _blind_2nd():
    txt = (T / "blind-561/score.txt").read_text()
    miss = {m.group(1).strip(): int(m.group(2)) for m in re.finditer(r"^(.+?)\s+\d points\s+published\s+(\d+) m\s+before\s+(\d+)", txt, re.M)}
    before = {m.group(1).strip(): int(m.group(3)) for m in re.finditer(r"^(.+?)\s+\d points\s+published\s+(\d+) m\s+before\s+(\d+)", txt, re.M)}
    left = re.search(r"left \(under 2 points\): (\[.*?\])", txt).group(1)
    return miss, before, json.loads(left.replace("'", '"'))


def _centre(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def _cell_centre(c):          # grid-faults cells carry the 700 / 1000 km false origin
    return pg.ll(c[0] - 700 + 18.75, c[1] - 1000 + 25)


def _bin(v):
    return next(c for lim, c, _ in RAMP if v <= lim)


def fig2():
    """Both editions on the ground: every placed sheet, the blind-test sheets binned by error, left sheets, faults."""
    import geopandas as gpd
    from matplotlib.lines import Line2D
    land = gpd.read_file(f"zip://{NE}")
    f, axs = plt.subplots(1, 2, figsize=(10, 6.8), sharey=True, gridspec_kw={"wspace": 0.05})
    m2, _, left2 = _blind_2nd()
    g1 = J("grid-test-325/score.json")
    m1 = {s["id"]: s["candidate_m"] for s in g1["sheets"]}
    old1 = {r["id"]: r for r in LIVE_OLD["first"]}
    panels = [("2nd edition (1947-59)", "27 sheets scored, 8 left", LIVE_NOW["second"], lambda r: m2.get(r["name"]), lambda r: r["name"] in left2),
              ("1st edition (1900-47)", "20 sheets scored, 8 left", LIVE_NOW["first"], lambda r: m1.get(r["id"]), lambda r: r["name"] in g1["left"])]
    for ax, (title, sub, rows, miss, isleft) in zip(axs, panels):
        land.plot(ax=ax, color=LAND, edgecolor=COAST, lw=0.5)
        for r in rows:
            b = r.get("bbox")
            if not b: continue
            v = miss(r)
            ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fc=_bin(v) if v else "white",
                                   ec="white" if v else "#c8c8c8", lw=0.8 if v else 0.3, zorder=3 if v else 2))
            if isleft(r):
                c = _centre(b); ax.plot(*c, marker="x", color=INK2, ms=5, mew=1.3, zorder=4)
        ax.set_title(title, fontsize=10, loc="left", weight="bold", pad=18)
        ax.text(0, 1.012, sub, transform=ax.transAxes, fontsize=8, color=INK2, va="bottom")
        ax.set_xlim(101.4, 110.2); ax.set_ylim(8.2, 23.6); ax.set_aspect(1 / math.cos(math.radians(16)))
        ax.set_xlabel("longitude (°E)")
    axs[0].set_ylabel("latitude (°N)")
    seen = {}
    for r in J("grid-faults-561.json"):
        seen.setdefault(r["name"], {})[r["from"]] = r["cell"]
    for name, d in seen.items():
        if name.startswith("Phu Diên Châu"):            # a misprint on the map, not a filing fault (not moved)
            continue
        a, b = _cell_centre(d["stored record"]), _cell_centre(d["printed ticks"])
        axs[0].annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, shrinkA=0, shrinkB=0), zorder=5)
        axs[0].plot(*a, "o", ms=3.5, mfc="white", mec=INK, mew=1, zorder=5)
    newc = {r["id"]: r for r in LIVE_NOW["first"]}
    for i, r in old1.items():
        if r.get("bbox") and newc.get(i, {}).get("bbox"):
            a, b = _centre(r["bbox"]), _centre(newc[i]["bbox"])
            if math.hypot((a[0] - b[0]) * 107, (a[1] - b[1]) * 111) > 20:
                axs[1].annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, shrinkA=0, shrinkB=0), zorder=5)
                axs[1].plot(*a, "o", ms=3.5, mfc="white", mec=INK, mew=1, zorder=5)
    h = [Rectangle((0, 0), 1, 1, fc=c, ec="white") for _, c, _ in RAMP]
    lab = [l for *_, l in RAMP]
    h += [Rectangle((0, 0), 1, 1, fc="white", ec="#c8c8c8"), Line2D([], [], ls="", marker="x", color=INK2, mew=1.3),
          Line2D([], [], color=INK, marker=">", ms=5, lw=1.2)]
    lab += ["placed, not drawn for the test", "left: under 2 points found", "filing fault: catalogue cell (o) to printed cell"]
    f.legend(h, lab, loc="lower center", ncol=4, fontsize=7.5, frameon=False, title="Blind-test error, median per sheet",
             title_fontsize=8, bbox_to_anchor=(0.5, -0.04))
    f.savefig(OUT / "figure3.png", dpi=220, bbox_inches="tight", pad_inches=0.08); plt.close(f)


def fig3():
    """The east shift, from three witnesses that share no input, against the sourced part."""
    o = J("origin-shift-561.json"); t = J("terrain-pool-read-561.json")["summary"]["pooled_all_accepted"]
    s25 = json.loads((W25 / "score.json").read_text())
    pl = json.loads((W25 / "placement-A.json").read_text())
    lat25 = float(np.median([np.mean([g["lonlat"][1] for g in pl[x["id"]]["gcps"]]) for x in s25["sheets"]]))
    e25 = s25["best_median_shift_m"][0] / (30.87 * math.cos(math.radians(lat25)))      # 505 m at 20.5 N = 17.5"
    rows = [("Heights, GLO-30: automatic (127 sheets)", t["east_arcsec"][0], t["east_arcsec"][1:]),
            ("Features, round 1 (41 points)", -o["round1"]["median_arcsec_east"], [-x for x in o["round1"]["ci95"]]),
            ("Features, round 2, fresh sheets (18 points)", -o["round2"]["median_arcsec_east"], [-x for x in o["round2"]["ci95"]]),
            ("1:25,000, blind, other series (10 sheets)", e25, None)]
    f, ax = plt.subplots(figsize=(7.5, 3.3))
    src = o["corr_arcsec"]
    ax.axvspan(0, src, color="#eef4fa"); ax.axvline(src, color=NEW, lw=1.2)
    sgi = 0.848 * 15  # SGI 1931 p. 19: "0 seconde de temps 848, soit 400 metres environ"
    ax.axvspan(src, sgi, color="#f4f8fc"); ax.axvline(sgi, color=NEW, lw=1.0, ls="--")
    ax.text(src / 2, 3.75, "sourced: origin longitude\n11.25\" (Survey of India 1948, solid)\n12.72\" (SGI 1931, dashed)", ha="center", va="top", fontsize=7.5, color=INK2)
    ax.text(sgi + 0.25, 3.75, "unsourced\nremainder", va="top", fontsize=7.5, color=GREY)
    for i, (lab, v, ci) in enumerate(rows):
        y = 3 - i
        if ci:
            ax.plot(sorted(ci), [y, y], color=INK, lw=1.5); ax.plot(v, y, "o", color=INK, ms=5)
            ax.text(max(ci) + 0.3, y, f"{v:.2f}\"", va="center", fontsize=8)
        else:
            ax.plot(v, y, "o", mfc="white", mec=INK, mew=1.4, ms=6)
            ax.text(v + 0.5, y, f"{v:.1f}\" (fitted on the blind points; no interval)", va="center", fontsize=7.5, color=INK2)
        ax.text(-0.3, y, lab, ha="right", va="center", fontsize=8)
    ax.axhline(0.5, color=GRID, lw=0.6)
    ax.set_xlim(0, 27); ax.set_ylim(-0.6, 3.9); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("sheets sit west of the ground by (arc-seconds of longitude; 95% intervals)")
    sec = ax.secondary_xaxis("top", functions=(lambda s: s * 30.9 * math.cos(math.radians(16)), lambda m: m / (30.9 * math.cos(math.radians(16)))))
    sec.set_xlabel("metres at 16° N")
    f.savefig(OUT / "figure2.png", dpi=220, bbox_inches="tight"); plt.close(f)


def fig4():
    """Blind tests: each sheet's error before and after, both editions, with the 600 m mark and the left sheets."""
    from matplotlib.lines import Line2D
    m2, b2, left2 = _blind_2nd()
    g1 = J("grid-test-325/score.json")
    sets = [("2nd edition", "old placement, then as published", [(b2[n], m2[n]) for n in m2], 586, 201, len(left2), "4 of 27"),
            ("1st edition", "no shift, then +480 / -26 m", [(s["unshifted_m"], s["candidate_m"]) for s in g1["sheets"]], 562, g1["median_candidate_m"], len(g1["left"]), f"{g1['over_600']} of 20")]
    s25 = json.loads((W25 / "score.json").read_text())
    sets.append(("1:25,000 (other series)", "print only, then + the 1:100,000 shift", [(x["A_m"], x["B_m"]) for x in s25["sheets"]],
                 s25["median_A_m"], s25["median_B_m"], len(s25["left"]), f"{sum(x['B_m'] > 600 for x in s25['sheets'])} of {len(s25['sheets'])}"))
    f, axs = plt.subplots(1, 3, figsize=(11.5, 4.2), sharey=True, gridspec_kw={"wspace": 0.12})
    for ax, (title, sub, pairs, mb, ma, nleft, over) in zip(axs, sets):
        ax.axhline(600, color=INK2, lw=0.8, ls=(0, (4, 3)), zorder=1)
        ax.text(1.06, 600 * 1.06, "600 m mark", fontsize=7, color=INK2, va="bottom")
        for a, b in sorted(pairs, key=lambda p: p[1] < p[0]):
            c = NEW if b < a else OLD
            ax.plot([0, 1], [a, b], color=c, lw=0.9, alpha=0.55 if b < a else 0.95, zorder=2)
            ax.plot([0, 1], [a, b], "o", color=c, ms=3, mec="white", mew=0.5, zorder=3)
        ax.plot([0, 1], [mb, ma], color=INK, lw=2.4, zorder=4, solid_capstyle="round")
        ax.text(-0.06, mb, f"{mb} m", fontsize=8, ha="right", va="center", weight="bold")
        ax.text(1.06, ma, f"{ma} m", fontsize=8, ha="left", va="center", weight="bold")
        ax.set_yscale("log"); ax.set_xticks([0, 1], ["before", "after"]); ax.set_xlim(-0.3, 1.75)
        ax.set_title(title, fontsize=10, loc="left", weight="bold", pad=16)
        ax.text(0, 1.01, sub, transform=ax.transAxes, fontsize=8, color=INK2, va="bottom")
        ax.text(1.06, 35, f"over 600 m: {over}\nleft: {nleft} sheet{'s' if nleft != 1 else ''},\nnot shown", fontsize=7.5, color=INK2, va="center")
        ax.yaxis.grid(True, color=GRID, lw=0.5, which="major"); ax.set_axisbelow(True)
    axs[0].set_ylabel("sheet error against today (m, log scale)")
    axs[0].text(0.06, 75000, "two sheets filed\n~75 km off", fontsize=7, color=INK2, va="center")
    f.legend([Line2D([], [], color=NEW), Line2D([], [], color=OLD), Line2D([], [], color=INK, lw=2.4)],
             ["closer after", "further after", "median"], loc="lower center", ncol=3, fontsize=7.5, frameon=False, bbox_to_anchor=(0.5, -0.06))
    f.savefig(OUT / "figure4.png", dpi=220, bbox_inches="tight", pad_inches=0.08); plt.close(f)


def fig5():
    """The withdrawn fix: a sheet's own height shift passed point tests inside the sheet and tore its join."""
    f, axs = plt.subplots(1, 2, figsize=(8.4, 3.9), gridspec_kw={"wspace": 0.02})
    W, Hh = 6, 4
    cases = [("Shared shift: the sheets meet", NEW, 0.0, 0.0), ("Own height shift: the join tears", OLD, 1.3, -0.54)]
    for ax, (title, col, dx, dy) in zip(axs, cases):
        ax.add_patch(Rectangle((0, 0), W, Hh, fc=LAND, ec=INK2, lw=0.8))
        ax.text(0.2, Hh - 0.25, "Lao-Bao (W)\nground survey", fontsize=7.5, va="top")
        if dx:
            ax.add_patch(Rectangle((0, -Hh), W, Hh, fc="none", ec=GREY, lw=0.8, ls=(0, (3, 2))))
            ax.text(0.65, -2.3, "where it\nshould sit", fontsize=7, color=INK2, va="center", ha="center", rotation=90)
        ax.add_patch(Rectangle((dx, -Hh + dy), W, Hh, fc="white", ec=col, lw=1.6))
        ax.text(dx + 0.2, -Hh + dy + 0.25, "Haute-Sé Kong (W)", fontsize=7.5, va="bottom")
        ax.plot([2.5, 2.8, 3.0], [2.6, 1.1, 0], color=INK, lw=1.8, solid_capstyle="round")
        ax.plot(np.array([3.0, 3.3, 3.1]) + dx, np.array([0, -1.5, -3]) + dy, color=INK, lw=1.8, solid_capstyle="round")
        if dx:
            ax.annotate("", (3.0 + dx, dy), (3.0, 0), arrowprops=dict(arrowstyle="-|>", color=OLD, lw=1.4, shrinkA=0, shrinkB=0))
            ax.text(W + dx + 0.3, dy - 0.3, "river jumps\n1.26-1.35 km E,\n540 m S", fontsize=7.5, va="top", ha="left")
        else:
            ax.plot(3.0, 0, "o", ms=7, mfc="none", mec=NEW, mew=1.6)
            ax.text(W + 0.3, 0, "river crosses\nthe join within\n12-105 m", fontsize=7.5, va="center")
        ax.set_title(title, fontsize=10, loc="left", weight="bold")
        ax.set_xlim(-0.3, 9.6); ax.set_ylim(-5.0, 4.3); ax.set_aspect(1); ax.axis("off")
    f.text(0.02, 0.0, "The own shift had passed two point tests inside the sheet; only the join showed the tear, and every own shift was withdrawn.\n"
           "Schematic: the offsets are to scale relative to each other; the sheets (37.5 x 50 km) are not.", fontsize=7, color=INK2, va="top")
    f.savefig(OUT / "figure6.png", dpi=220, bbox_inches="tight", pad_inches=0.08); plt.close(f)


def figflow():
    """The second edition through the pipeline: what the machine did, what went to a person, with counts.
    Every number is a claim-ledger row (corners, faults, height fit, feature rounds, blind test)."""
    f, ax = plt.subplots(figsize=(12, 3.7))
    ax.set_xlim(0, 12); ax.set_ylim(0, 3.75); ax.axis("off")
    MFC = "#e3effc"
    ax.text(0.0, 2.75, "machine", fontsize=9, weight="bold", color=NEW, va="center")
    ax.text(0.0, 0.95, "person", fontsize=9, weight="bold", color=INK2, va="center")
    ax.plot([0.75, 11.95], [1.82, 1.82], color=GRID, lw=0.8, ls=(0, (2, 2)))
    cols = [("1  Corners", "finder proposes the\nfour corners\n348 sheets", "310 sheets: no person",
             "shape check flags 38:\nclicked, 187 answers,\n11 min"),
            ("2  Cell", "read the printed km;\ncheck the lattice\n291 standard sheets", "7 filing faults found",
             "yes before each\nfault is fixed"),
            ("3  Shift", "fit relief to modern\nheights vs 24 decoys\n131 hilly sheets", "127 accepted, 4 refused:\n+514 E, -27 N m",
             "confirm by features\nclicked on OSM\n41 + 18 points"),
            ("4  Correct", "one shift for\nthe edition,\nfixed before testing", "",
             "look at the joins\nbefore any\nsheet moves"),
            ("5  Audit", "random draw (seeded);\nhidden-offset page;\nscoring", "",
             "blind clicks: 35 tried,\n27 scored, 8 left\nmedian 201 m: pass")]
    w, gap, x0 = 1.95, 0.27, 0.85
    for i, (head, mach, out, pers) in enumerate(cols):
        x = x0 + i * (w + gap)
        ax.text(x, 3.72, head, fontsize=9.5, weight="bold", va="top")
        ax.add_patch(FancyBboxPatch((x, 2.1), w, 1.3, boxstyle="round,pad=0.02,rounding_size=0.06", fc=MFC, ec=NEW, lw=1))
        ax.text(x + 0.1, 3.3, mach, fontsize=7.6, va="top")
        if out:
            ax.text(x + 0.1, 2.18, out, fontsize=7.3, va="bottom", color=NEW, weight="bold")
        ax.add_patch(FancyBboxPatch((x, 0.45), w, 1.0, boxstyle="round,pad=0.02,rounding_size=0.06", fc="white", ec=INK2, lw=1))
        ax.text(x + 0.1, 1.35, pers, fontsize=7.6, va="top")
        ax.add_patch(FancyArrowPatch((x + w * 0.85, 2.08), (x + w * 0.85, 1.47), arrowstyle="-|>", mutation_scale=9,
                                     color=INK2, lw=0.9, linestyle=(0, (3, 2))))
        if i < len(cols) - 1:
            ax.add_patch(FancyArrowPatch((x + w + 0.02, 2.75), (x + w + gap - 0.02, 2.75), arrowstyle="-|>", mutation_scale=10, color=INK, lw=1))
    ax.text(x0, 0.12, "Dashed arrows: a refusal, a flag or a decision goes to the person; nothing is filled in by a guess. "
            "Second edition (series 561), 348 placed sheets.", fontsize=7, color=INK2, va="bottom")
    f.savefig(OUT / "figure5.png", dpi=220, bbox_inches="tight", pad_inches=0.08); plt.close(f)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in (fig1, figflow, fig2, fig3, fig4, fig5):
        fn(); print(fn.__name__, "ok")

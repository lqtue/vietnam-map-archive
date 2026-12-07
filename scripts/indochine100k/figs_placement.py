#!/usr/bin/env python3
"""Figures for the placement preprint (docs/paper-placement/draft.md). Data only: no scan pixels, so no rights check.
Country outlines: Natural Earth 1:50m (public domain), ~/Work/Data/natural-earth/ne_50m_admin_0_countries.zip.

    python3 figs_placement.py      # -> docs/paper-placement/figures/fig{1..5}.png (local, not committed)"""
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
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
INK, GREY, OLD, NEW, BAD = "#222222", "#9a9a9a", "#c0392b", "#1f6fb2", "#e67e22"
J = lambda p: json.loads((T / p).read_text())
LIVE_NOW = J("first-325/live-after-write-2026-12-07.json")     # both editions as live after 7 Dec (2nd: public rows)
LIVE_OLD = J("first-325/live-before-write-2026-12-07.json")


def box(ax, xy, w, h, text, fc="white", ec=INK, bold=False, size=8.5):
    ax.add_patch(FancyBboxPatch(xy, w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1))
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center", fontsize=size, weight="bold" if bold else None, wrap=True)


def arrow(ax, a, b, c=INK, ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10, color=c, lw=1, linestyle=ls))


def fig1():
    """Method: the catalogue route against the print route, and where each witness and check comes in."""
    f, ax = plt.subplots(figsize=(9, 4.6)); ax.set_xlim(0, 10); ax.set_ylim(0, 5.2); ax.axis("off")
    ax.text(0.05, 4.95, "Catalogue route (before)", weight="bold", color=OLD)
    for i, t in enumerate(["Catalogue corners\n(grades)", "North-up box", "Placed sheet"]):
        box(ax, (0.1 + i * 2.3, 4.0), 1.9, 0.7, t, ec=OLD)
        if i: arrow(ax, (0.1 + i * 2.3 - 0.4, 4.35), (0.1 + i * 2.3, 4.35), OLD)
    ax.text(7.1, 4.35, "carries the 1902 origin error\nand every filing slip;\npasses its own checks", color=OLD, va="center", fontsize=8)
    ax.text(0.05, 3.45, "Print route (this paper)", weight="bold", color=NEW)
    steps = ["Frame corners\n(finder v3 or\nhand clicks)", "km printed\nat the corners", "Bonne cell\n37.5 x 50 km", "Inverse Bonne\n(Clarke 1880)",
             "One shift\n+480 to +514\nm east", "Thin-plate\nwarp, 5 x 5"]
    for i, t in enumerate(steps):
        box(ax, (0.1 + i * 1.65, 2.3), 1.45, 0.95, t, ec=NEW)
        if i: arrow(ax, (0.1 + i * 1.65 - 0.2, 2.77), (0.1 + i * 1.65, 2.77), NEW)
    ax.text(2.5, 2.15, "the print exposes 11 filing faults", ha="center", va="top", fontsize=7.5, color=NEW)
    box(ax, (5.05, 1.25), 3.0, 0.9, "Witnesses that share no input\nOSM clicks · GLO-30 heights · 1947 report\nset the shift (no test point used)", fc="#eef4fa", ec=NEW, size=7.8)
    arrow(ax, (7.3, 2.15), (7.3, 2.3), NEW)
    box(ax, (0.1, 0.3), 4.6, 1.15, "Checks that could fail (rules written first)\n· join look before any sheet moves\n· blind ground test: random sheets,\n  hidden offset, scored once", fc="#f6f6f6", size=8)
    arrow(ax, (4.7, 0.87), (8.35, 0.87), INK, "--")
    ax.text(6.5, 0.97, "judge the live placement", ha="center", fontsize=7.5)
    box(ax, (8.35, 0.3), 1.6, 1.15, "Live\n2nd: 360 rows\n1st: 219 of 220", fc="#eef4fa", ec=NEW)
    arrow(ax, (9.12, 2.3), (9.12, 1.45), NEW)
    f.savefig(OUT / "fig1.png", dpi=200, bbox_inches="tight"); plt.close(f)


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


def fig2():
    """Both editions on the ground: every placed sheet, the blind-test sheets coloured by miss, left sheets, faults."""
    import geopandas as gpd
    land = gpd.read_file(f"zip://{NE}")
    f, axs = plt.subplots(1, 2, figsize=(10, 6.6), sharey=True)
    norm, cmap = LogNorm(50, 2500), plt.get_cmap("viridis_r")
    m2, _, left2 = _blind_2nd()
    g1 = J("grid-test-325/score.json")
    m1 = {s["id"]: s["candidate_m"] for s in g1["sheets"]}
    old1 = {r["id"]: r for r in LIVE_OLD["first"]}
    panels = [("2nd edition (1947-59): blind test, 27 sheets", LIVE_NOW["second"], lambda r: m2.get(r["name"]), lambda r: r["name"] in left2),
              ("1st edition (1900-47): blind test, 20 sheets", LIVE_NOW["first"], lambda r: m1.get(r["id"]), lambda r: r["name"] in g1["left"])]
    for ax, (title, rows, miss, isleft) in zip(axs, panels):
        land.plot(ax=ax, color="#f3f1ea", edgecolor="#b5b0a2", lw=0.5)
        for r in rows:
            b = r.get("bbox")
            if not b: continue
            v = miss(r)
            ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fc=cmap(norm(v)) if v else "none",
                                   ec=GREY if not v else "none", lw=0.3, alpha=0.95 if v else 1, zorder=2))
            if isleft(r):
                c = _centre(b); ax.plot(*c, marker="x", color=OLD, ms=5, mew=1.4, zorder=4)
        ax.set_title(title, fontsize=9.5, loc="left"); ax.set_xlim(101.4, 110.2); ax.set_ylim(8.2, 23.6); ax.set_aspect(1 / math.cos(math.radians(16)))
        ax.set_xlabel("longitude (°E)")
    axs[0].set_ylabel("latitude (°N)")
    # faults: filed position -> printed position
    for r in J("grid-faults-561.json"):
        pass
    seen = {}
    for r in J("grid-faults-561.json"):
        seen.setdefault(r["name"], {})[r["from"]] = r["cell"]
    for name, d in seen.items():
        if name.startswith("Phu Diên Châu"):            # a misprint on the map, not a filing fault (not moved)
            continue
        a, b = _cell_centre(d["stored record"]), _cell_centre(d["printed ticks"])
        axs[0].annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=OLD, lw=1.3), zorder=5)
    newc = {r["id"]: r for r in LIVE_NOW["first"]}
    for i, r in old1.items():
        if r.get("bbox") and newc.get(i, {}).get("bbox"):
            a, b = _centre(r["bbox"]), _centre(newc[i]["bbox"])
            if math.hypot((a[0] - b[0]) * 107, (a[1] - b[1]) * 111) > 20:
                axs[1].annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=OLD, lw=1.3), zorder=5)
    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = f.colorbar(sm, ax=axs, shrink=0.55, pad=0.02); cb.set_label("blind-test miss, median per sheet (m)")
    axs[1].plot([], [], "x", color=OLD, label="left (under 2 points found)")
    axs[1].plot([], [], color=OLD, marker=">", label="filing fault: catalogue cell -> printed cell")
    axs[1].add_patch(Rectangle((0, 0), 0, 0, fc="none", ec=GREY, label="placed sheet (not drawn in the test)"))
    axs[1].legend(loc="lower left", fontsize=7.5, frameon=False)
    f.savefig(OUT / "fig2.png", dpi=200, bbox_inches="tight"); plt.close(f)


def fig3():
    """The east shift, from three witnesses that share no input, against the sourced part."""
    o = J("origin-shift-561.json"); t = J("terrain-pool-read-561.json")["summary"]["pooled_all_accepted"]
    rows = [("OSM clicks, round 1 (n = 41)", -o["round1"]["median_arcsec_east"], [-x for x in o["round1"]["ci95"]]),
            ("OSM clicks, round 2, fresh sheets (n = 18)", -o["round2"]["median_arcsec_east"], [-x for x in o["round2"]["ci95"]]),
            ("Heights, GLO-30 (127 sheets)", t["east_arcsec"][0], t["east_arcsec"][1:])]
    f, ax = plt.subplots(figsize=(7.5, 2.8))
    src = o["corr_arcsec"]
    ax.axvspan(0, src, color="#eef4fa"); ax.axvline(src, color=NEW, lw=1.2)
    ax.text(src / 2, 2.75, "sourced: 1902 origin longitude\n11.25\" (Survey of India 1947)", ha="center", va="top", fontsize=7.5, color=NEW)
    ax.text(src + 0.25, 2.75, "unsourced\nremainder", va="top", fontsize=7.5, color=GREY)
    for i, (lab, v, ci) in enumerate(rows):
        y = 2 - i
        ax.plot(sorted(ci), [y, y], color=INK, lw=1.5); ax.plot(v, y, "o", color=INK, ms=5)
        ax.text(-0.3, y, lab, ha="right", va="center", fontsize=8)
        ax.text(max(ci) + 0.3, y, f"{v:.2f}\"", va="center", fontsize=8)
    ax.set_xlim(0, 27); ax.set_ylim(-0.6, 2.9); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("sheets sit west of the ground by (arc-seconds of longitude; 95% intervals)")
    sec = ax.secondary_xaxis("top", functions=(lambda s: s * 30.9 * math.cos(math.radians(16)), lambda m: m / (30.9 * math.cos(math.radians(16)))))
    sec.set_xlabel("metres at 16° N")
    f.savefig(OUT / "fig3.png", dpi=200, bbox_inches="tight"); plt.close(f)


def fig4():
    """Blind tests: each sheet's miss before and after, both editions, with the 600 m mark and the left sheets."""
    m2, b2, left2 = _blind_2nd()
    g1 = J("grid-test-325/score.json")
    sets = [("2nd edition\nold placement -> published", [(b2[n], m2[n]) for n in m2], 586, 201, len(left2), "4 of 27"),
            ("1st edition\nunshifted -> +480 / -26 m", [(s["unshifted_m"], s["candidate_m"]) for s in g1["sheets"]], 562, g1["median_candidate_m"], len(g1["left"]), f"{g1['over_600']} of 20")]
    f, axs = plt.subplots(1, 2, figsize=(8.5, 4), sharey=True)
    for ax, (title, pairs, mb, ma, nleft, over) in zip(axs, sets):
        for a, b in pairs:
            ax.plot([0, 1], [a, b], color=NEW if b < a else OLD, lw=0.8, alpha=0.7)
            ax.plot([0, 1], [a, b], "o", color=NEW if b < a else OLD, ms=2.5)
        ax.plot([0, 1], [mb, ma], color=INK, lw=2.2)
        ax.axhline(600, color=BAD, ls="--", lw=1); ax.text(1.05, 600, "600 m mark", color=BAD, fontsize=7.5, va="center")
        ax.set_yscale("log"); ax.set_xticks([0, 1], ["before", "after"]); ax.set_xlim(-0.2, 1.45); ax.set_title(title, fontsize=9, loc="left")
        ax.text(1.05, 60, f"median {ma} m\nover 600 m: {over}\nleft: {nleft} sheets\n(not shown)", fontsize=7.5, va="center")
    axs[0].set_ylabel("sheet miss against today (m, log scale)")
    axs[0].plot([], [], color=NEW, label="closer after"); axs[0].plot([], [], color=OLD, label="further after"); axs[0].plot([], [], color=INK, lw=2.2, label="median")
    axs[0].legend(loc="upper right", fontsize=7.5, frameon=False)
    axs[0].text(0.02, 80000, "two sheets filed ~75 km off", fontsize=7, color=GREY)
    f.savefig(OUT / "fig4.png", dpi=200, bbox_inches="tight"); plt.close(f)


def fig5():
    """The withdrawn fix: a sheet's own height shift passed point tests inside the sheet and tore its join."""
    f, axs = plt.subplots(1, 2, figsize=(8, 3.6), sharey=True)
    for ax, (title, dx, dy, note) in zip(axs, [("Shared shift: sheets meet", 0.06, -0.03, "river meets\nwithin 12-105 m"),
                                               ("Own height shift: the join tears", 1.3, -0.54, "lower sheet lands\n1.26-1.35 km east,\n540 m south\nof the join")]):
        ax.add_patch(Rectangle((0, 0), 6, 4, fc="#f3f1ea", ec=INK, lw=1)); ax.text(0.2, 3.6, "Lao-Bao (W), ground survey", fontsize=7.5)
        ax.add_patch(Rectangle((dx, -4 + dy), 6, 4, fc="#eef4fa", ec=NEW, lw=1)); ax.text(dx + 0.2, -3.7 + dy, "Haute-Sé Kong (W)", fontsize=7.5, color=NEW)
        ax.plot([2.5, 2.8, 3.0], [2.5, 1.0, 0], color="#3b7dd8", lw=2)
        ax.plot(np.array([3.0, 3.3, 3.1]) + dx, np.array([0, -1.5, -3]) + dy, color="#3b7dd8", lw=2)
        ax.set_title(title, fontsize=9, loc="left"); ax.text(7.7, -0.3, note, fontsize=7.5, va="center")
        ax.set_xlim(-0.5, 13); ax.set_ylim(-4.8, 4.4); ax.set_aspect(1); ax.axis("off")
    f.text(0.02, 0.0, "The own shift passed two point tests inside the sheet; only the join showed the tear, and it was withdrawn. "
           "Schematic: offsets drawn to scale, sheets (37.5 x 50 km) not.", fontsize=7, color=GREY)
    f.savefig(OUT / "fig5.png", dpi=200, bbox_inches="tight"); plt.close(f)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in (fig1, fig2, fig3, fig4, fig5):
        fn(); print(fn.__name__, "ok")

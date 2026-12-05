#!/usr/bin/env python3
"""The 12 second-edition drafts the old pipeline refused for an unusual catalogue size.
Run from the main checkout root:  python3 <wt>/scripts/indochine100k/new12_561.py fetch
fetch: one half-size picture a sheet, from tiles.maparchive.vn only -> work/indochine-100k/new12-561/. Writes nothing else."""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "work/core")]
W = HERE.parents[2] / "work/indochine-100k"
OUT = Path("work/indochine-100k/new12-561")


def sheets():
    d = json.loads((W / "first-325/live.json").read_text())          # holds both editions' rows
    return sorted((r for r in d["second"] if not r["is_georeferenced"]), key=lambda r: r["name"])


def fetch():
    os.environ["VMA_TILES_R2"] = "1"
    import requests
    from vma_core import iiif as T
    real, seen = requests.get, [0]
    def only_tiles(url, **kw):                                        # never the Worker
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        seen[0] += 1
        return real(url, **kw)
    requests.get = only_tiles
    OUT.mkdir(parents=True, exist_ok=True)
    todo = sheets()
    assert len(todo) == 12, len(todo)
    for i, r in enumerate(todo):
        sid, base = r["id"], r["iiif_image"]
        out = OUT / f"{sid}.jpg"
        if out.exists():
            continue
        assert base.startswith("https://iiif.maparchive.vn/iiif/"), base
        info = T.get_image_info(base)
        im = T.fetch_crop_level0(base, 0, 0, info["width"], info["height"], info["width"] // 2, max_workers=6)
        im.convert("RGB").save(out, quality=88)
        (OUT / f"{sid}.size").write_text(f"{info['width']} {info['height']}")
        print(f"{i + 1}/12 {r['name'].split(' — ')[-1][:34]:34s} scan {info['width']}x{info['height']} | requests so far {seen[0]}", flush=True)
    print("done; requests to the tiles host:", seen[0])


def corners():
    """The frozen finder on the half pictures enlarged twice; seeds read by eye (new12-corner-seeds.json)."""
    import numpy as np
    from PIL import Image
    import refine_corner_561 as F
    seeds = json.loads((W / "new12-corner-seeds.json").read_text())["seeds"]
    win = OUT / "win"
    win.mkdir(exist_ok=True)
    F.WIN, F.stored = win, lambda s: seeds[s]
    out = {}
    for sid, cs in seeds.items():
        im = Image.open(OUT / f"{sid}.jpg").convert("RGB")
        out[sid] = {}
        for c, (x, y) in cs.items():
            hx, hy = x // 2 - 150, y // 2 - 150
            im.crop((hx, hy, hx + 300, hy + 300)).resize((600, 600), Image.LANCZOS).save(win / f"{sid}_{c}.png")
            (win / f"{sid}_{c}.json").write_text(json.dumps([2 * hx, 2 * hy]))
            px, why = F.refine_one(sid, c)
            out[sid][c] = {"px": [round(float(v), 1) for v in px], "why": why, "from_seed_px": round(float(np.hypot(px[0] - x, px[1] - y)), 1)}
    (W / "new12-corners.json").write_text(json.dumps(out, indent=1))
    S, names = 300, {r["id"]: r["name"].split(" — ")[-1][:28] for r in sheets()}
    from PIL import ImageDraw
    for n in range(3):
        ids = list(seeds)[4 * n:4 * n + 4]
        board = Image.new("RGB", (4 * (S + 6), len(ids) * (S + 22)), "black")
        d = ImageDraw.Draw(board)
        for row, sid in enumerate(ids):
            d.text((6, row * (S + 22) + 4), f"{names[sid]}  NW NE SE SW", fill="white")
            for k, c in enumerate(("NW", "NE", "SE", "SW")):
                x0, y0 = json.loads((win / f"{sid}_{c}.json").read_text())
                px, py = out[sid][c]["px"]
                cx, cy = int(px - x0), int(py - y0)
                tile = Image.open(win / f"{sid}_{c}.png").crop((cx - 50, cy - 50, cx + 50, cy + 50)).resize((S, S), Image.NEAREST)
                td = ImageDraw.Draw(tile)
                for a, b in (((150, 110), (150, 140)), ((150, 160), (150, 190)), ((110, 150), (140, 150)), ((160, 150), (190, 150))):
                    td.line([a, b], fill=(255, 0, 255))
                board.paste(tile, (k * (S + 6), row * (S + 22) + 20))
        board.save(OUT / f"check-corners-{n}.png")
    far = {s[:8]: {c: v["from_seed_px"] for c, v in d.items() if v["from_seed_px"] > 25} for s, d in out.items()}
    print("corners:", sum(len(v) for v in out.values()), "| moved more than 25 px from the seed:", {k: v for k, v in far.items() if v})


def place():
    """Frames, the three checks and a trial file. Writes new12-trial.json only; nothing is sent anywhere."""
    import numpy as np
    import grid_cells_561 as G
    import grid_trial_561 as R
    import corners_all_561 as A
    C4 = ("NW", "NE", "SE", "SW")
    C = json.loads((W / "new12-corners.json").read_text())
    marks = json.loads((W / "new12-marks.json").read_text())["marks"]
    stored = {s: R.G.sheet(s)["corners"] for s in A.IDS}
    (w0, h0), _ = A.standard_medians(stored)
    hand = json.loads((W / "corners-hand-561.json").read_text())
    (w1, h1), _ = A.standard_medians(hand)
    kx, ky = R.KX * w0 / w1, R.KY * h0 / h1                     # metres per full scan pixel, as for the other 348
    names = {r["id"]: r["name"].split(" — ")[-1][:40] for r in sheets()}
    # kilometre sheets: the corner values as printed, and where their printed grade lines cross the edges (full px)
    PRINTED = {"Cao-Bang (W)": (700.0, 737.5, 1600.0, 1653.0), "Cao-Bang (E)": (737.5, 775.0, 1600.0, 1653.0),
               "Khong-Sédone (E)": (659.0, 700.0, 800.0, 850.0), "Sisophon (W)": (320.0, 362.5, 600.0, 650.0)}
    LINES = {"Cao-Bang (W)": {"top": [(115.4, 4648.7)], "bottom": [(115.4, 4668.1)]},
             "Cao-Bang (E)": {"top": [(115.8, 4608.2)], "bottom": [(115.8, 4634.9)]},
             "Khong-Sédone (E)": {"top": [(114.6, 613.9)], "bottom": [(114.6, 602.8)], "left": [(17.0, 6448.6)], "right": [(17.0, 6447.2)]},
             "Sisophon (W)": {"left": [(15.0, 5895.7)], "right": [(15.0, 5978.3)]}}
    M115 = {"Ban Soukhouma": "E", "Paksé": "E", "Khong-Sédone (E)": "E", "Cao-Bang (W)": "W"}    # edge printed 115 grades

    def at(lon=None, lat=None, x=None, y=None):
        """The grid point (km) of a meridian at northing y, or of a parallel at easting x."""
        if lon is not None:
            lats = np.linspace(8, 25, 4000)
            X, Y = G.FWD.transform(np.full(lats.shape, lon * G.GRADE + G.PARIS), lats)
            la = np.interp(y * 1000, Y, lats)
            return G.FWD.transform(lon * G.GRADE + G.PARIS, la)[0] / 1000
        lons = np.linspace(98, 112, 4000)
        X, Y = G.FWD.transform(lons, np.full(lons.shape, lat * G.GRADE))
        lo = np.interp(x * 1000, X, lons)
        return G.FWD.transform(lo, lat * G.GRADE)[1] / 1000

    def affine(q, w, h):
        P = np.array([q[c] for c in C4], float)
        K = np.array([[0, h], [w, h], [w, 0], [0, 0]], float)
        return np.linalg.lstsq(np.c_[P, np.ones(4)], K, rcond=None)[0]

    def ground(M):
        """Scan pixel -> lon, lat: M gives grid km, the conversion takes metres; then the shared shift."""
        def f(px):
            k_ = np.c_[px, np.ones(len(px))] @ M
            lon, lat = R.G.INV.transform(k_[:, 0] * 1000, k_[:, 1] * 1000)
            return np.c_[lon + R.SHIFT[0] / (111320 * np.cos(np.radians(lat))), lat + R.SHIFT[1] / 110574]
        return f

    # this code must give back a published standard sheet: same corners and frame in, same ground points out
    published = json.loads((W / "grid-trial-561-hand.4f8a9adeaf0d.json").read_text())["sheets"]
    standard = [t for t in published if t["rule"] == "standard cell"]
    worst = 0.0
    for t in standard:
        x0, x1, y0, y1 = t["frame_km"]
        M = affine(t["corners"], x1 - x0, y1 - y0) + np.array([[0, 0], [0, 0], [x0, y0]])
        got = ground(M)(np.array([g["pixel"] for g in t["gcps"]], float))
        d = got - np.array([g["lonlat"] for g in t["gcps"]])
        worst = max(worst, float(np.hypot(d[:, 0] * 107000, d[:, 1] * 110574).max()))
    print(f"reproduces {len(standard)} published standard sheets to {worst:.1f} m")
    assert worst < 20, "this code does not place as the published code does"

    def snap(v, base, step):
        line = base + step * round((v - base) / step)
        return line if abs(v - line) <= 0.15 else v

    out = []
    for sid, cs in C.items():
        name = names[sid]
        q = {c: cs[c]["px"] for c in C4}
        P = {c: np.array(q[c], float) for c in C4}
        w = (np.linalg.norm(P["NE"] - P["NW"]) + np.linalg.norm(P["SE"] - P["SW"])) / 2 * kx / 1000
        h = (np.linalg.norm(P["SW"] - P["NW"]) + np.linalg.norm(P["SE"] - P["NE"])) / 2 * ky / 1000
        m = marks.get(sid, {})
        # own scale: observed spacing of consecutive marks against the grid spacing of the same grades
        ratios = []
        for edge, ms in m.items():
            ax, k = (1, kx) if edge in ("top", "bottom") else (2, ky)
            for a, b in zip(ms, ms[1:]):
                step = abs(b[0] - a[0]) * 0.9
                lat = 18.0 if "Thakhek" in name or "Vientiane" in name else 14.5
                if edge in ("top", "bottom"):
                    km = step * 111.32 * np.cos(np.radians(lat))
                else:
                    km = step * 110.7
                ratios.append(abs(b[ax] - a[ax]) * k / 1000 / km)
        scale = float(np.median(ratios)) if ratios else 1.0
        used = scale if abs(scale - 1) > 0.01 else 1.0
        w, h = w / used, h / used
        if name in PRINTED:
            x0, x1, y0, y1 = PRINTED[name]
            rule, setting = "printed kilometres", []
            size_gap = [round(float(w - (x1 - x0)), 2), round(float(h - (y1 - y0)), 2)]
            raw = None
        else:
            Mx = affine(q, w, h)
            rel = lambda pt: np.r_[pt, 1] @ Mx
            top = min(m["top"], key=lambda r: r[1])
            left = max(m["left"], key=lambda r: r[2])
            x0, y0 = 600.0, 800.0
            for _ in range(30):
                rx, ry = rel(top[1:])
                x0 = at(lon=top[0], y=y0 + ry) - rx
                rx, ry = rel(left[1:])
                y0 = at(lat=left[0], x=x0 + rx) - ry
            raw = (x0, x0 + w, y0, y0 + h)
            x0, x1 = snap(raw[0], 25, 37.5), snap(raw[1], 25, 37.5)
            y0, y1 = snap(raw[2], 0, 50), snap(raw[3], 0, 50)
            rule, setting = "printed marks", [("top", top[0]), ("left", left[0])]
            size_gap = None
        M = affine(q, x1 - x0, y1 - y0) + np.array([[0, 0], [0, 0], [x0, y0]])
        km = lambda pt: np.r_[pt, 1] @ M
        misses = []                                             # check 1: (what, metres along the grid)
        if name in PRINTED:
            for edge, ls in LINES[name].items():
                a, b = {"top": ("NW", "NE"), "bottom": ("SW", "SE"), "left": ("NW", "SW"), "right": ("NE", "SE")}[edge]
                ax = 0 if edge in ("top", "bottom") else 1
                for v, pos in ls:
                    f = (pos - q[a][ax]) / (q[b][ax] - q[a][ax])
                    X, Y = km([q[a][0] + f * (q[b][0] - q[a][0]), q[a][1] + f * (q[b][1] - q[a][1])])
                    d = X - at(lon=v, y=Y) if ax == 0 else Y - at(lat=v, x=X)
                    misses.append((edge, v, float(d * 1000)))
        else:
            for edge, ms in m.items():
                for v, px, py in ms:
                    if (edge, v) in setting:
                        continue
                    X, Y = km([px, py])
                    d = X - at(lon=v, y=Y) if edge in ("top", "bottom") else Y - at(lat=v, x=X)
                    misses.append((edge, v, float(d * 1000)))
        m115 = None
        if name in M115:
            m115 = round(float(((x1 if M115[name] == "E" else x0) - 700) * 1000))
        f = ground(M)                                            # M in km from here
        gap, nine, ll = R.warp_gap(f, q)
        # read from each title block, 5 December 2026
        STATUS = {"Klong Klun": "provisional edition, sketched from air photos", "Thakhek": "provisional edition, sketched from air photos",
                  "Vientiane Ban Keun (W)": "provisional edition, sketched from air photos",
                  "Vientiane Ban Keun": "provisional edition, mixed sources", "Khong-Sédone (E)": "regular survey, stamped provisional publication"}
        out.append({"sheet": sid, "name": name, "printed_status": STATUS.get(name, "regular survey"), "rule": rule, "corners": q, "frame_km": [round(float(v), 3) for v in (x0, x1, y0, y1)],
                    "own_scale": round(scale, 4), "own_scale_used": used != 1.0, "size_minus_printed_km": size_gap, "measured_sides_km": [round(float(v), 3) for v in raw] if raw else None,
                    "warp_gap_m": round(gap, 1),
                    "marks_checked": len(misses), "mark_miss_m_median": round(float(np.median([abs(v[2]) for v in misses]))) if misses else None,
                    "mark_miss_m_max": round(float(max(abs(v[2]) for v in misses))) if misses else None,
                    "misses": [[a, b, round(c)] for a, b, c in misses], "meridian115_m": m115,
                    "gcps": [{"pixel": [round(float(v)) for v in px], "lonlat": [round(float(a), 6) for a in p_]} for px, p_ in zip(nine, ll)]})
    # check 3: neighbours among the placed 348 and among these 12
    placed = json.loads((W / "grid-trial-561-hand.4f8a9adeaf0d.json").read_text())["sheets"]
    live = json.loads((W / "first-325/live.json").read_text())["second"]
    live_ids = {r["id"] for r in live if r["is_georeferenced"]}
    others = [(t["name"], t["frame_km"], "placed", t["sheet"]) for t in placed if t["sheet"] in live_ids]
    others += [(t["name"], t["frame_km"], "new", t["sheet"]) for t in out]
    for t in out:
        ax0, ax1, ay0, ay1 = t["frame_km"]
        nb = []
        for name, (bx0, bx1, by0, by1), kind, sid in others:
            if sid == t["sheet"]:
                continue
            along_y = min(ay1, by1) - max(ay0, by0)
            along_x = min(ax1, bx1) - max(ax0, bx0)
            for side, g, along in (("W", ax0 - bx1, along_y), ("E", bx0 - ax1, along_y), ("S", ay0 - by1, along_x), ("N", by0 - ay1, along_x)):
                if along > 5 and abs(g) <= 2:
                    nb.append([side, name, kind, round(float(g) * 1000)])
        t["neighbours"] = nb
        bad = []
        if t["mark_miss_m_max"] is not None and t["mark_miss_m_max"] > 150:
            bad.append("marks")
        if t["meridian115_m"] is not None and abs(t["meridian115_m"]) > 150:
            bad.append("meridian 115")
        if any(abs(n[3]) > 150 for n in nb):
            bad.append("neighbour")
        t["verdict"] = "fails: " + ", ".join(bad) if bad else ("unchecked" if t["marks_checked"] < 2 and not nb else "passes")
    (W / "new12-trial.json").write_text(json.dumps({"shift_m": list(R.SHIFT), "m_per_px": [kx, ky], "sheets": out}, indent=1))
    for t in out:
        print(f"{t['name'][:24]:24s} {t['verdict']:22s} frame {t['frame_km']}  marks {t['marks_checked']:2d} median {t['mark_miss_m_median']} max {t['mark_miss_m_max']} m"
              f" | 115: {t['meridian115_m']} | scale {t['own_scale']}{' USED' if t['own_scale_used'] else ''}"
              f" | neighbours {[(n[0], n[1][:14], n[3]) for n in t['neighbours']]}")


def check_file():
    """The published trial plus these 12 (marked new), for serve_trial_561.py --new12. Puts the 12 pictures where it looks."""
    import shutil
    base = json.loads((W / "grid-trial-561-hand.4f8a9adeaf0d.json").read_text())
    new = json.loads((W / "new12-trial.json").read_text())["sheets"]
    cache = Path("work/indochine-100k/trial-cache")
    cache.mkdir(exist_ok=True)
    for t in new:
        for ext in ("jpg", "size"):
            shutil.copy(OUT / f"{t['sheet']}.{ext}", cache / f"{t['sheet']}.{ext}")
        base["sheets"].append({"sheet": t["sheet"], "name": t["name"], "rule": t["rule"], "provisional": False, "new": True,
                               "corners": t["corners"], "frame_km": t["frame_km"], "gcps": t["gcps"]})
    (W / "new12-check-trial.json").write_text(json.dumps(base))
    print(len(base["sheets"]), "sheets in the check file")


def annotations():
    """One annotation file a sheet for scripts/georef_write.mjs: the 9 points, thin-plate spline (the site draws a
    second-order polynomial as first order), the frame corners as the mask. Writes publish-new12/<map id>.json."""
    sys.path.insert(0, str(HERE.parents[1] / "lib"))
    import numpy as np
    from scipy.interpolate import RBFInterpolator
    import georef_annotation as A
    rows = {r["id"]: r for r in sheets()}
    out = W / "publish-new12"
    out.mkdir(exist_ok=True)
    trial = json.loads((W / "new12-trial.json").read_text())["sheets"]
    assert len(trial) == 12 == len(rows)
    for t in trial:
        sid = t["sheet"]
        w, h = map(int, (OUT / f"{sid}.size").read_text().split())
        mask = np.array([t["corners"][c] for c in ("NW", "NE", "SE", "SW")], float)
        assert (mask >= 0).all() and (mask[:, 0] <= w).all() and (mask[:, 1] <= h).all(), t["name"]
        px = np.array([g["pixel"] for g in t["gcps"]], float)
        ll = np.array([g["lonlat"] for g in t["gcps"]], float)
        assert 97 < ll[:, 0].min() and ll[:, 0].max() < 111 and 7 < ll[:, 1].min() and ll[:, 1].max() < 24, t["name"]
        # the spline through the 9 points against a fit of the same points that is linear, at the frame corners and sides
        spline = RBFInterpolator(px, ll, kernel="thin_plate_spline", degree=1)
        lin = np.linalg.lstsq(np.c_[px, np.ones(len(px))], ll, rcond=None)[0]
        probe = np.vstack([mask, (mask + np.roll(mask, 1, 0)) / 2, mask.mean(0)])
        d = spline(probe) - np.c_[probe, np.ones(len(probe))] @ lin
        gap = float(np.hypot(d[:, 0] * 107000, d[:, 1] * 110574).max())
        assert gap < 100, (t["name"], gap)
        ann = A.annotation(rows[sid]["iiif_image"].rstrip("/"), w, h, [(g["pixel"], g["lonlat"]) for g in t["gcps"]], mask, {"type": "thinPlateSpline"})
        (out / f"{sid}.json").write_text(json.dumps(ann, ensure_ascii=False))
        print(f"{t['name'][:24]:24s} {w}x{h}  spline within {gap:5.1f} m of a straight fit")
    print(len(trial), "files ->", out)


if __name__ == "__main__":
    {"fetch": fetch, "corners": corners, "place": place, "check-file": check_file, "annotations": annotations}[sys.argv[1]]()

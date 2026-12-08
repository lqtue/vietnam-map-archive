#!/usr/bin/env python3
"""1:25,000 Tonkin & Thanh Hoa half-sheets: blind test of the 1st-edition 1:100k shift. Rule: docs/research/blind-test-25k.md.
Page, click store and scoring are blind_561's (as grid_test_325 uses them). Nothing is written to the site.

    python3 blind_25k.py draw      # once: catalogue snapshot (read-only) + the random order
    python3 blind_25k.py fetch     # pictures + frame-corner crops of the first sheets, from R2 tiles
    python3 blind_25k.py frame     # find each sheet's printed frame corners (pixels) -> frames.json
    python3 blind_25k.py place     # frames.json + printed values (values.json) -> placement A per sheet
    python3 blind_25k.py serve     # click page, http://127.0.0.1:8807
    python3 blind_25k.py score
Run from the worktree root with the OCR venv (it has PIL, numpy, scipy, requests):
    VMA_TILES_R2=1 ~/Work/Projects/vietnam-map-archive/work/ocr/.venv/bin/python scripts/indochine25k/blind_25k.py <step>"""
import hashlib, json, os, random, statistics as st, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts/indochine100k"))
sys.path.insert(0, str(Path.home() / "Work/Projects/vietnam-map-archive/work/core"))
W = ROOT / "work/indochine-25k"
SERIES = "110bfdfb-6c13-469f-9531-129805787f92"
SEED, N, PORT = 20261208, 10, 8807
FETCH = 16                     # the 10 drawn + 6 reserves
SHIFT = (480.0, -26.0)         # 1st-edition 1:100k value, grid-test-325.md; fixed before the draw
PARIS, GRADE = 2.3372291667, 0.9
MAIN_ENV = Path.home() / "Work/Projects/vietnam-map-archive/.env"


def env():
    e = dict(l.split("=", 1) for l in MAIN_ENV.read_text().splitlines() if "=" in l and not l.lstrip().startswith("#"))
    return e["PUBLIC_SUPABASE_URL"].strip().strip('"'), e["SUPABASE_SERVICE_KEY"].strip().strip('"')


def draw():
    import requests
    out = W / "draw.json"
    assert not out.exists(), "the draw is made once"
    u, k = env()
    r = requests.get(f"{u}/rest/v1/maps", headers={"apikey": k, "Authorization": f"Bearer {k}"}, timeout=60,
                     params={"select": "id,slug,name,year,sheet_number,sheet_half,iiif_image,source_url",
                             "series_id": f"eq.{SERIES}", "status": "eq.public", "limit": "1000"})
    r.raise_for_status()
    rows = sorted(r.json(), key=lambda x: x["slug"])
    W.mkdir(parents=True, exist_ok=True)
    (W / "catalogue.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    order = random.Random(SEED).sample(rows, len(rows))
    out.write_text(json.dumps({"seed": SEED, "rows": len(rows),
                               "catalogue_sha": hashlib.sha256((W / "catalogue.json").read_bytes()).hexdigest()[:12],
                               "order": [{"sheet": x["id"], "slug": x["slug"], "name": x["name"]} for x in order]},
                              indent=1, ensure_ascii=False))
    print(f"{len(rows)} public half-sheets")
    for i, x in enumerate(order[:FETCH], 1):
        print(f"{i:2d} {x['slug']}  {x['name']}  {x['year']}  sheet {x['sheet_number']} {x['sheet_half']}")


def order():
    return json.loads((W / "draw.json").read_text())["order"]


def fetch():
    from vma_core.iiif import fetch_crop, _cached_info
    P = W / "pictures"; C = W / "corners"
    P.mkdir(exist_ok=True); C.mkdir(exist_ok=True)
    sizes = json.loads((W / "sizes.json").read_text()) if (W / "sizes.json").exists() else {}
    for o in order()[:FETCH]:
        sid = o["sheet"]; b = f"https://iiif.maparchive.vn/iiif/{sid}"
        i = _cached_info(b); w, h = i["width"], i["height"]
        sizes[sid] = [w, h]
        if not (P / f"{sid}.jpg").exists():
            fetch_crop(b, 0, 0, w, h, size=w // 2).save(P / f"{sid}.jpg", quality=90)
        print(o["slug"], w, h)
    (W / "sizes.json").write_text(json.dumps(sizes, indent=1))


def frame():
    """Printed frame corners: at each corner, the innermost of the long straight dark lines of the frame (the neatline).
    Lines are found in a 40%-by-40% corner window of the half-size picture; a frame line darkens over half the window."""
    from PIL import Image, ImageDraw
    sizes = json.loads((W / "sizes.json").read_text())
    out, tiles = {}, []
    for o in order()[:FETCH]:
        sid = o["sheet"]
        im = Image.open(W / "pictures" / f"{sid}.jpg").convert("L")
        g = np.asarray(im, float)
        k = sizes[sid][0] / g.shape[1]
        H, Wd = g.shape
        def first_cluster(prof, th, rev):
            idx = np.flatnonzero(prof > th)
            if not len(idx):
                return None
            idx = idx[::-1] if rev else idx
            run = [idx[0]]
            for i in idx[1:]:
                if abs(i - run[-1]) > 3:
                    break
                run.append(i)
            return float(np.median(run))
        def walk(prof, start, rev, gap=25, th=.45):
            """from the thick line inward: frame lines follow each other closely; the last one is the neatline"""
            last = int(start)
            rng = range(int(start) - 1, -1, -1) if rev else range(int(start) + 1, len(prof))
            for i in rng:
                if abs(i - last) > gap:
                    break
                if prof[i] > th:
                    last = i
            return last
        c = {}
        thick = g < 120
        for name in ("NW", "NE", "SW", "SE"):
            rn, rw = name[0] == "S", name[1] == "E"        # search from the bottom / from the right
            # 1. the thick outer line: in a 40% window at this corner
            ys = slice(int(.6 * H), H) if rn else slice(0, int(.4 * H))
            xs = slice(int(.6 * Wd), Wd) if rw else slice(0, int(.4 * Wd))
            ty = first_cluster(thick[ys, xs].mean(1), .5, rn)
            tx = first_cluster(thick[ys, xs].mean(0), .5, rw)
            thinw = g[ys, xs] < 190
            cut = {}
            if ty is None:      # cut edge (no thick border): the first long thin line coming in from the paper
                ty = first_cluster(thinw.mean(1), .45, rn); cut["y"] = True
            if tx is None:
                tx = first_cluster(thinw.mean(0), .45, rw); cut["x"] = True
            if ty is None or tx is None:
                c[name] = None
                continue
            ty += ys.start; tx += xs.start
            # 2. thin lines, in a window that starts at the thick corner and runs 30% along each side
            y0, y1 = (int(ty - .3 * H), int(ty)) if rn else (int(ty), int(ty + .3 * H))
            x0, x1 = (int(tx - .3 * Wd), int(tx)) if rw else (int(tx), int(tx + .3 * Wd))
            thin = g[max(0, y0):y1, max(0, x0):x1] < 190
            ny = ty if cut.get("y") else walk(thin.mean(1), (ty - max(0, y0)), rn) + max(0, y0)
            nx = tx if cut.get("x") else walk(thin.mean(0), (tx - max(0, x0)), rw) + max(0, x0)
            c[name] = [round((nx + .5) * k, 1), round((ny + .5) * k, 1)]
        ok = all(c.values())
        if ok:
            wt = np.hypot(*np.subtract(c["NE"], c["NW"])); wb = np.hypot(*np.subtract(c["SE"], c["SW"]))
            hl = np.hypot(*np.subtract(c["SW"], c["NW"])); hr = np.hypot(*np.subtract(c["SE"], c["NE"]))
            c["check"] = {"width_px": [round(wt), round(wb)], "height_px": [round(hl), round(hr)], "h_over_w": round((hl + hr) / (wt + wb), 3)}
        out[sid] = {"slug": o["slug"], **c}
        print(o["slug"], c.get("check"))
        rgb = Image.open(W / "pictures" / f"{sid}.jpg").convert("RGB")
        for name in ("NW", "NE", "SW", "SE"):
            if c[name] is None:
                continue
            x, y = c[name][0] / k, c[name][1] / k
            t = rgb.crop((int(x - 40), int(y - 40), int(x + 40), int(y + 40))).resize((160, 160))
            d = ImageDraw.Draw(t); d.line((80, 0, 80, 160), fill=(255, 0, 0)); d.line((0, 80, 160, 80), fill=(255, 0, 0))
            tiles.append(t)
    sheet = Image.new("RGB", (160 * 8, 160 * ((len(tiles) + 7) // 8)), "white")
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % 8) * 160, (i // 8) * 160))
    sheet.save(W / "frames-check.jpg", quality=88)
    (W / "frames.json").write_text(json.dumps(out, indent=1))


def deg(g_lon, g_lat):
    return [g_lon * GRADE + PARIS, g_lat * GRADE]


def place():
    """Placement A: the four frame corners at their printed grade values, as printed (no datum change)."""
    F = json.loads((W / "frames-checked.json").read_text())        # corners and card values, after Tuệ's yes/no
    out = {}
    for sid, f in F.items():
        if not all(f.get(c) for c in ("NW", "NE", "SE", "SW")) or "values flagged" in " ".join(f["how"].values()):
            continue
        v = dict(f["values"])
        if v.get("E") is None and v.get("W") is not None:
            # E longitude not printed (Lach Truong): from the frame's own scale. The printed height (N - S grades of
            # latitude) gives metres per px; the frame width in metres -> grades of longitude at the mid latitude.
            import math
            hpx = (np.hypot(*np.subtract(f["SW"], f["NW"])) + np.hypot(*np.subtract(f["SE"], f["NE"]))) / 2
            wpx = (np.hypot(*np.subtract(f["NE"], f["NW"])) + np.hypot(*np.subtract(f["SE"], f["SW"]))) / 2
            m_per_px = (v["N"] - v["S"]) * GRADE * 110574 / hpx
            lat = (v["N"] + v["S"]) / 2 * GRADE
            v["E"] = v["W"] + wpx * m_per_px / (GRADE * 111320 * math.cos(math.radians(lat)))
            f.setdefault("notes", []).append(f"E = {v['E']:.4f} G from the frame scale, not printed")
        g = [(f["NW"], deg(v["W"], v["N"])), (f["NE"], deg(v["E"], v["N"])),
             (f["SW"], deg(v["W"], v["S"])), (f["SE"], deg(v["E"], v["S"]))]
        out[sid] = {"slug": f["slug"], "gcps": [{"px": p, "lonlat": ll} for p, ll in g], "notes": f.get("notes", []), "values": v}
    (W / "placement-A.json").write_text(json.dumps(out, indent=1))
    print(len(out), "placed")


def annotation(r):
    pts = " ".join(f"{round(g['px'][0])},{round(g['px'][1])}" for g in r["gcps"][:2] + r["gcps"][3:] + r["gcps"][2:3])
    return {"items": [{"target": {"selector": {"type": "SvgSelector", "value": f'<svg><polygon points="{pts}" /></svg>'}},
                       "body": {"transformation": {"type": "polynomial", "options": {"order": 1}},
                                "features": [{"properties": {"resourceCoords": g["px"]},
                                              "geometry": {"coordinates": g["lonlat"]}} for g in r["gcps"]]}}]}


def adapt():
    import blind_561 as B
    A = json.loads((W / "placement-A.json").read_text())
    names = {o["sheet"]: o["name"] for o in order()}
    sizes = json.loads((W / "sizes.json").read_text())
    B.OUT, B.PICS, B.POINTS, B.PORT, B.SPARE = W, W / "pictures", W / "points.json", PORT, 0
    B.SEED = f"25k:{SEED}"
    B.published = lambda sid: annotation(A[sid])
    B.sheet_names = lambda: names
    B.sheet_sizes = lambda: sizes
    B.sheet_base = lambda sid: None
    ids = [o["sheet"] for o in order() if o["sheet"] in A]
    B.queue = lambda points=None: ids[:N] + (ids[N:N + sum(1 for v in (points or {}).get("sheets", {}).values()
                                                            if v.get("done") and len(v["pairs"]) < 2)] if points else [])
    return B, A


def serve():
    B, _ = adapt()
    B.serve()


def score():
    B, A = adapt()
    P = B.load_points()
    sheets = []
    for sid in B.queue(P):
        v = P["sheets"].get(sid)
        if not v or len(v["pairs"]) < 2:
            continue
        lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
        at = B.warp(B.published(sid))([p["pixel"] for p in v["pairs"]])
        e = (lon - at[:, 0]) * 111320 * np.cos(np.radians(lat))
        n = (lat - at[:, 1]) * 110574
        a, b = np.hypot(e, n), np.hypot(e - SHIFT[0], n - SHIFT[1])
        sheets.append({"id": sid, "name": v["name"], "points": len(b), "B_m": float(np.median(b)), "A_m": float(np.median(a)),
                       "e": list(map(float, e)), "n": list(map(float, n))})
    left = [v["name"] for v in P["sheets"].values() if v.get("done") and len(v["pairs"]) < 2]
    out = {"scored_sheets": len(sheets), "left": left}
    if sheets:
        bm = float(np.median([s["B_m"] for s in sheets]))
        closer = sum(s["B_m"] < s["A_m"] for s in sheets)
        out.update(median_B_m=round(bm), median_A_m=round(float(np.median([s["A_m"] for s in sheets]))), B_closer_on=closer,
                   best_median_shift_m=[round(st.median(x for s in sheets for x in s["e"])), round(st.median(x for s in sheets for x in s["n"]))])
        if len(sheets) < N:
            out["verdict"] = f"no verdict: {len(sheets)} of {N} sheets scored"
        elif closer >= 8 and bm <= 150:
            out["verdict"] = "pass: the shift carries"
        elif closer <= 5:
            out["verdict"] = "kill: the shift does not carry"
        else:
            out["verdict"] = "unclear"
    out["sheets"] = [{kk: (round(v) if isinstance(v, float) else v) for kk, v in s.items() if kk not in ("e", "n")} for s in sheets]
    (W / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({kk: v for kk, v in out.items() if kk != "sheets"}, ensure_ascii=False))


S_WIN = 480


def cornerwin():
    """Click windows around each rough corner (frames.json), full resolution, from R2 tiles. No jitter needed: the
    rough corner is not the answer (it sits in the frame strip), and nothing here is a ground test."""
    from vma_core.iiif import fetch_crop
    F = json.loads((W / "frames.json").read_text())
    sizes = json.loads((W / "sizes.json").read_text())
    C = W / "corner-crops"; C.mkdir(exist_ok=True)
    win, i = [], 0
    for o in order()[:FETCH]:
        sid = o["sheet"]; f = F[sid]; w, h = sizes[sid]
        for name in ("NW", "NE", "SE", "SW"):
            if f.get(name):
                cx, cy = f[name]
            else:       # no rough corner: fall back to 6% / 9% in from the scan edge
                cx = .06 * w if name[1] == "W" else .94 * w
                cy = .09 * h if name[0] == "N" else .91 * h
            x0 = int(min(max(0, cx - S_WIN / 2), w - S_WIN)); y0 = int(min(max(0, cy - S_WIN / 2), h - S_WIN))
            p = C / f"{i}.png"
            if not p.exists():
                fetch_crop(f"https://iiif.maparchive.vn/iiif/{sid}", x0, y0, S_WIN, S_WIN, size=S_WIN).save(p)
            win.append({"i": i, "sheet": sid, "slug": o["slug"], "corner": name, "x0": x0, "y0": y0})
            i += 1
    (W / "corner-windows.json").write_text(json.dumps({"windows": win}, indent=1))
    print(len(win), "windows")


def corners():
    """Tuệ clicks the neatline corners. Page and handler are corner_clicks_561's."""
    import corner_clicks_561 as K
    from http.server import ThreadingHTTPServer
    K.DRAW, K.ANSWERS, K.CROPS = W / "corner-windows.json", W / "corner-answers.json", W / "corner-crops"
    port = 8808
    print(f"http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), K.H).serve_forever()


def clicked_frames():
    """corner-answers.json -> frames.json corners in scan pixels (window origin + click). Keeps the rough ones apart."""
    win = {w["i"]: w for w in json.loads((W / "corner-windows.json").read_text())["windows"]}
    ans = json.loads((W / "corner-answers.json").read_text())
    F = {}
    for k, a in ans.items():
        w = win[int(k)]
        F.setdefault(w["sheet"], {"slug": w["slug"]})[w["corner"]] = (
            [round(w["x0"] + a["x"], 1), round(w["y0"] + a["y"], 1)] if a["status"] == "click" else None)
    (W / "frames-clicked.json").write_text(json.dumps(F, indent=1))
    full = [s for s, v in F.items() if all(v.get(c) for c in ("NW", "NE", "SE", "SW"))]
    print(len(full), "sheets with four clicked corners")


def checked():
    """Tuệ's yes/no sitting (check_page_25k.py) -> frames-checked.json, the corners placement uses.
    y = the proposal is the corner; n + click = the click is the corner; v = crosshair right, values wrong (the sheet
    waits for a value fix); s or no answer = unresolved. A yes on a planted crosshair is never used: that corner is
    unresolved and counted. Values come from cards.json, never from a planted display."""
    items = {i["id"]: i for i in json.loads((W / "check-items.json").read_text())}
    ans = json.loads((W / "check-answers.json").read_text())
    plants = {p["id"]: p for p in json.loads((W / "check-plants.json").read_text())["planted"]}
    wins = {(w["slug"], w["corner"]): w for w in json.loads((W / "check-windows.json").read_text())["windows"]}
    cards = {c["slug"]: c for c in (lambda c: c if isinstance(c, list) else list(c.values()))(json.loads((W / "cards.json").read_text()))}
    out, log = {}, {"plants_accepted": [], "plants_caught": [], "unresolved": [], "values_flagged": []}
    for iid, it in items.items():
        if it["kind"] != "corner":
            continue
        a = ans.get(str(iid)) or {}
        w = wins[(it["slug"], it["corner"])]
        sh = out.setdefault(w["sheet"], {"slug": it["slug"], "values": cards[it["slug"]]["values_grades"], "how": {}})
        planted = iid in plants and plants[iid]["kind"] == "crosshair next line out"
        if planted:
            (log["plants_accepted"] if a.get("answer") == "y" else log["plants_caught"]).append(iid)
        if a.get("answer") == "y" and not planted:
            sh[it["corner"]] = [w["x0"] + it["x"], w["y0"] + it["y"]]; sh["how"][it["corner"]] = "proposal, yes"
        elif a.get("answer") == "n" and a.get("x") is not None:
            sh[it["corner"]] = [w["x0"] + a["x"], w["y0"] + a["y"]]; sh["how"][it["corner"]] = "clicked"
        elif a.get("answer") == "v":
            sh[it["corner"]] = [w["x0"] + it["x"], w["y0"] + it["y"]]; sh["how"][it["corner"]] = "proposal, values flagged"
            log["values_flagged"].append([it["slug"], it["corner"]])
        else:
            sh[it["corner"]] = None; log["unresolved"].append([it["slug"], it["corner"], a.get("answer")])
    for iid, p in plants.items():          # value-digit and letter plants: caught or accepted, for the anchoring count
        got = (ans.get(str(iid)) or {}).get("answer")
        if p["kind"] != "crosshair next line out" and got:          # unasked plants (a later sitting) count neither way
            (log["plants_accepted"] if got == "y" else log["plants_caught"]).append(iid)
    (W / "frames-checked.json").write_text(json.dumps(out, indent=1))
    (W / "checked-log.json").write_text(json.dumps(log, indent=1))
    ready = [v["slug"] for v in out.values() if all(v.get(c) for c in ("NW", "NE", "SE", "SW"))]
    print(f"{len(ready)} of {len(out)} sheets have four corners; plants accepted {len(log['plants_accepted'])} "
          f"of {len(plants)}; unresolved {len(log['unresolved'])}; values flagged {len(log['values_flagged'])}")


if __name__ == "__main__":
    {"draw": draw, "fetch": fetch, "frame": frame, "place": place, "serve": serve, "score": score, "cornerwin": cornerwin, "corners": corners, "clicked": clicked_frames, "checked": checked}[sys.argv[1]]()

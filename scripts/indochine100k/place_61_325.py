#!/usr/bin/env python3
"""1st edition (series 325): place the 61 unplaced sheets from clicked grade-line crossings.
Rule: docs/research/place-61-325.md (written before any picture was fetched). Nothing is written to the site.

    python3 <wt>/scripts/indochine100k/place_61_325.py prep                      # list.json: the 61, no network
    VMA_TILES_R2=1 python3 <wt>/scripts/indochine100k/place_61_325.py fetch      # half-size pictures, tiles host only
Run from the main checkout root."""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve()
W = HERE.parents[2] / "work/indochine-100k/place-61-325"
LIVE = HERE.parents[2] / "work/indochine-100k/first-325/live.json"
WRONG_IMAGE = {"6b244862"}                      # Cap St. Jacques (E): the scan is another sheet (Muong Hun Xieng Hung Ouest)
FAULTS = {("84", "W"), ("84", "E"), ("85", "E"), ("88", "E"), ("159", "E")}   # values from the print, not nearest node


def prep():
    d = json.loads(LIVE.read_text())
    rows = [r for r in d["first"] if not r["is_georeferenced"]]
    out = [dict(id=r["id"], name=r["name"], number=str(r["sheet_number"]), half=r["sheet_half"], year=r["year"],
                base=r["iiif_image"], wrong_image=r["id"][:8] in WRONG_IMAGE,
                fault=(str(r["sheet_number"]), r["sheet_half"]) in FAULTS) for r in rows]
    W.mkdir(parents=True, exist_ok=True)
    (W / "list.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(len(out), "sheets;", sum(o["wrong_image"] for o in out), "wrong image;", sum(o["fault"] for o in out), "fault list")


def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1: pictures come from the tiles host only"
    import requests
    from PIL import Image
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
    from vma_core import iiif as T
    real, count = requests.get, [0]

    def only_tiles(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        count[0] += 1
        return real(url, *a, **k)

    requests.get = only_tiles
    get = T._vma_get

    def only_tiles_session(url, *a, **k):
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        return get(url, *a, **k)

    T._vma_get = only_tiles_session
    P = W / "pictures"
    P.mkdir(parents=True, exist_ok=True)
    for n, o in enumerate(json.loads((W / "list.json").read_text()), 1):
        if o["wrong_image"]:
            continue
        out = P / f"{o['id']}.jpg"
        if out.exists():
            continue
        info = T.get_image_info(o["base"])
        w, h = info["width"], info["height"]
        stats = {}
        im = T.fetch_crop_level0(o["base"], 0, 0, w, h, w // 2, stats=stats, max_workers=6)   # half size: about 150 requests a sheet
        assert stats.get("coverage") == 1.0, (o["id"], "tiles missing", stats)
        im.convert("RGB").save(out, quality=90)
        (P / f"{o['id']}.size").write_text(json.dumps([w, h]))
        print(f"{n} | {o['name']} {w}x{h} | requests so far: {count[0]}", flush=True)


# ---- click page: one grade-line crossing at a time ---------------------------------------------------------------

import math, threading, io, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np

PARIS, GRADE = 2.337229166666667, 0.9
POINTS = W / "points.json"
PORT, WIN_W, WIN_H, MAXPTS = 8804, 1100, 800, 4
LOCK = threading.Lock()


import functools


@functools.lru_cache(None)
def geo_boxes():
    """Catalogue box (west, south, east, north in degrees) for each half sheet and each whole cell."""
    G = HERE.parents[2] / "work/indochine-100k/grid-325"
    def pts(a, acc):
        if isinstance(a[0], (int, float)):
            acc.append(a)
        else:
            for b in a:
                pts(b, acc)
    out = {}
    for name in ("halves", "cells"):
        for f in json.loads((G / f"{name}.geojson").read_text())["features"]:
            if f["geometry"]:
                acc = []
                pts(f["geometry"]["coordinates"], acc)
                x, y = [a[0] for a in acc], [a[1] for a in acc]
                out[f["properties"]["grid_id"]] = (min(x), min(y), max(x), max(y))
    return out


def margins():
    """Median place of the printed frame inside the picture, from the 159 sheets placed from their grade lines:
    (x_west, y_north, x_east, y_south) as fractions of picture width and height. Only used to aim the first window."""
    d = json.loads(LIVE.read_text())
    v = []
    for r in d["first"]:
        if r["is_georeferenced"] and r["id"] in d["ann"]:
            t = d["ann"][r["id"]]["items"][0]["target"]
            w, h = t["source"]["width"], t["source"]["height"]
            sel = t["selector"]["value"].split('points="')[1].split('"')[0].split()
            p = np.array([[float(a) for a in s.split(",")] for s in sel])
            v.append([p[:, 0].min() / w, p[:, 1].min() / h, p[:, 0].max() / w, p[:, 1].max() / h])
    return np.median(np.array(v), 0).tolist()


# Sheets whose catalogue box is wrong or narrower than the sheet: line values read from the print (6 Dec), with where each line
# sits as a fraction of the picture (read by eye from a reduced copy; only used to aim the window, not for the fit).
OVERRIDE = {
    "5b2d3c2f": dict(lon=[(119.0, .39), (119.2, .85)], lat=[(15.0, .83), (15.2, .495), (15.4, .165)]),                # Poulo-Gambir
    "365cd561": dict(lon=[(119.0, .40), (119.2, .85)], lat=[(14.6, .66), (14.8, .325)]),                              # Tuy-Hoa (Paris lines)
    "d1704060": dict(lon=[(111.4, .335), (111.6, .62), (111.8, .91)], lat=[(19.8, .934), (20.0, .72), (20.2, .50), (20.4, .287)]),  # Vientiane
}


def crossings(sheet):
    ov = OVERRIDE.get(sheet["id"][:8])
    if ov:
        return [(x, y, PARIS + GRADE * x, GRADE * y) for x, _ in ov["lon"] for y, _ in ov["lat"]]
    """All crossings of two printed grade lines (Paris grades, 0.2 g) inside the catalogue box:
    (lon grade, lat grade, lon degrees, lat degrees)."""
    b = sheet["box"]
    gl = [round(0.2 * k, 1) for k in range(math.ceil((b[0] - PARIS) / GRADE / 0.2 - 1e-9), math.floor((b[2] - PARIS) / GRADE / 0.2 + 1e-9) + 1)]
    ga = [round(0.2 * k, 1) for k in range(math.ceil(b[1] / GRADE / 0.2 - 1e-9), math.floor(b[3] / GRADE / 0.2 + 1e-9) + 1)]
    return [(x, y, PARIS + GRADE * x, GRADE * y) for x in gl for y in ga]


def aim(sheet, pairs, size, mg):
    """Where to look for the next crossing: from clicks so far if any, else from the catalogue box and median frame place."""
    w, h = size
    b = sheet["box"]
    if len(pairs) >= 3:
        X = np.array([[p["lon"], p["lat"], 1] for p in pairs])
        A = np.linalg.lstsq(X, np.array([p["px"] for p in pairs]), rcond=None)[0]
        return lambda lon, lat: [float(v) for v in np.array([lon, lat, 1]) @ A]
    ov = OVERRIDE.get(sheet["id"][:8])
    x0, y0, x1, y1 = mg[0] * w, mg[1] * h, mg[2] * w, mg[3] * h
    if ov:
        fx = np.polyfit([PARIS + GRADE * v for v, _ in ov["lon"]], [f * w for _, f in ov["lon"]], 1)
        fy = np.polyfit([GRADE * v for v, _ in ov["lat"]], [f * h for _, f in ov["lat"]], 1)
        base = lambda lon, lat: [float(np.polyval(fx, lon)), float(np.polyval(fy, lat))]
    else:
        base = lambda lon, lat: ([x0 + (lon - b[0]) / (b[2] - b[0]) * (x1 - x0), y0 + (b[3] - lat) / (b[3] - b[1]) * (y1 - y0)])
    if not pairs:
        return base
    off = np.mean([np.array(p["px"]) - base(p["lon"], p["lat"]) for p in pairs], 0)
    if len(pairs) == 1:
        return lambda lon, lat: [float(v) for v in np.array(base(lon, lat)) + off]
    # two clicks: scale and turn from the two points
    a, c = pairs[0], pairs[1]
    za = complex(*np.array(base(a["lon"], a["lat"])))
    zc = complex(*np.array(base(c["lon"], c["lat"])))
    ya, yc = complex(*a["px"]), complex(*c["px"])
    m = (yc - ya) / (zc - za) if abs(zc - za) > 1 else 1
    return lambda lon, lat: (lambda z: [z.real, z.imag])(ya + m * (complex(*base(lon, lat)) - za))


def order(cr, sheet, size, mg):
    """Centre-most crossing first, then the one farthest from those chosen."""
    f = aim(sheet, [], size, mg)
    pos = [np.array(f(c[2], c[3])) for c in cr]
    ctr = np.array(size) / 2
    first = int(np.argmin([np.hypot(*(p - ctr)) for p in pos]))
    chosen = [first]
    while len(chosen) < len(cr):
        rest = [i for i in range(len(cr)) if i not in chosen]
        chosen.append(max(rest, key=lambda i: min(np.hypot(*(pos[i] - pos[j])) for j in chosen)))
    return [cr[i] for i in chosen]


def load_all():
    L = json.loads((W / "list.json").read_text())
    boxes, out = geo_boxes(), []
    for o in L:
        if o["wrong_image"] or o["fault"] or not (W / "pictures" / f"{o['id']}.size").exists():
            continue
        k = f"325:{o['number']}:{o['half']}" if o["half"] in ("W", "E") else f"325:{o['number']}"
        if k not in boxes:
            continue
        o = dict(o, box=boxes[k], size=json.loads((W / "pictures" / f"{o['id']}.size").read_text()))
        cr = crossings(o)
        if len(set(c[0] for c in cr)) < 2 or len(set(c[1] for c in cr)) < 2:
            o["unfittable"] = True                       # fewer than 2 lines on an axis: not placed by this method
        out.append(o)
    return out


def get_points():
    return json.loads(POINTS.read_text()) if POINTS.exists() else {"sheets": {}, "log": []}


def save(P):
    POINTS.write_text(json.dumps(P, indent=1, ensure_ascii=False))


def current(sheets, P, mg):
    """The next job: (sheet, crossing, aimed pixel, number done, number of sheets) or None."""
    todo = [s for s in sheets if not s.get("unfittable") and not P["sheets"].get(s["id"], {}).get("done")]
    if not todo:
        return frame_job(sheets, P, mg)
    s = todo[0]
    rec = P["sheets"].setdefault(s["id"], {"name": s["name"], "pairs": [], "skipped": [], "done": False})
    size = [v // 2 for v in s["size"]]
    cr = [c for c in order(crossings(s), s, size, mg) if (c[0], c[1]) not in {(p["g"][0], p["g"][1]) for p in rec["pairs"]}
          and [c[0], c[1]] not in rec["skipped"]]
    if rec.get("redo"):                                 # crossings to click again: asked first, whatever the cap
        want = [c for c in crossings(s) if [c[0], c[1]] in rec["redo"]]
        cr = want or cr
    elif len(rec["pairs"]) >= MAXPTS:
        cr = []
    if not cr:
        rec["done"] = True
        return current(sheets, P, mg)
    f = aim(s, [dict(p, px=p["px"]) for p in rec["pairs"]], size, mg)
    c = cr[0]
    return s, c, f(c[2], c[3]), rec, size


CORNERS = ["top left", "top right", "bottom right", "bottom left"]


def frame_job(sheets, P, mg):
    """After all crossings: the four corners of the printed frame (inner line of the double rule), one sheet at a time.
    Aimed from the median frame place in the 159 placed sheets, moved by the clicks already made on this sheet."""
    only = json.loads((W / "corner-test.json").read_text()) if (W / "corner-test.json").exists() and not (W / "corner-test-score.json").exists() else None
    for s in sheets:
        rec = P["sheets"].get(s["id"])
        if only is not None and s["id"] not in only:    # finder test: only the drawn sheets, aimed as before (never by the finder)
            continue
        if not rec or len(rec["pairs"]) < 3 or rec.get("frame_done"):
            continue
        fr = rec.setdefault("frame", {})
        w, h = s["size"][0] // 2, s["size"][1] // 2
        base = {"top left": (mg[0] * w, mg[1] * h), "top right": (mg[2] * w, mg[1] * h),
                "bottom right": (mg[2] * w, mg[3] * h), "bottom left": (mg[0] * w, mg[3] * h)}
        for c in CORNERS:
            if c in fr or c in rec.get("frame_skipped", []):
                continue
            off = np.mean([np.array(fr[k]) - base[k] for k in fr], 0) if fr else np.zeros(2)
            xy = np.array(base[c]) + off
            return s, ("corner", c), xy, rec, [w, h]
        rec["frame_done"] = True
    return None


def serve():
    from PIL import Image
    mg = margins()
    if not POINTS.exists():
        save(get_points())
    HTML = (HERE.parent / "place_61_page_325.html").read_text()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, kind):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            u = self.path.split("?")[0]
            q = dict(kv.split("=") for kv in self.path.split("?")[1].split("&")) if "?" in self.path else {}
            if u == "/":
                return self.send(200, HTML.encode(), "text/html; charset=utf-8")
            if u == "/state":
                with LOCK:
                    sheets = load_all()                  # pictures may still be arriving
                    P = get_points()
                    job = current(sheets, P, mg)
                    save(P)
                    n_done = sum(1 for s in sheets if P["sheets"].get(s["id"], {}).get("done"))
                    if not job:
                        return self.send(200, json.dumps({"end": True, "done": n_done}).encode(), "application/json")
                    s, c, xy, rec, size = job
                    x0 = int(min(max(xy[0] - WIN_W / 2, 0), max(size[0] - WIN_W, 0)))
                    y0 = int(min(max(xy[1] - WIN_H / 2, 0), max(size[1] - WIN_H, 0)))
                    if "dx" in q:
                        x0 = int(min(max(float(q["x"]) + float(q["dx"]), 0), max(size[0] - WIN_W, 0)))
                        y0 = int(min(max(float(q["y"]) + float(q["dy"]), 0), max(size[1] - WIN_H, 0)))
                    corner = c[1] if c[0] == "corner" else None
                    if corner:
                        only = json.loads((W / "corner-test.json").read_text()) if (W / "corner-test.json").exists() and not (W / "corner-test-score.json").exists() else None
                        left = sum(1 for t in sheets if len(P["sheets"].get(t["id"], {}).get("pairs", [])) >= 3
                                   and not P["sheets"][t["id"]].get("frame_done") and (only is None or t["id"] in only))
                    else:
                        left = sum(1 for t in sheets if not t.get("unfittable") and not P["sheets"].get(t["id"], {}).get("done"))
                    return self.send(200, json.dumps({
                        "sid": s["id"], "name": s["name"], "n": n_done + 1, "of": len([t for t in sheets if not t.get("unfittable")]),
                        "mode": "corner" if corner else "cross", "left": left, "corner": corner, "have": len(rec.get("frame", {})) if corner else len(rec["pairs"]),
                        "line_lon": 0 if corner else c[0], "line_lat": 0 if corner else c[1], "x0": x0, "y0": y0, "w": WIN_W, "h": WIN_H,
                        "aim": [xy[0] - x0, xy[1] - y0], "aim_abs": [xy[0], xy[1]], "size": size}).encode(), "application/json")
            if u == "/crop":
                im = Image.open(W / "pictures" / f"{q['sid']}.jpg").convert("RGB")
                x0, y0 = int(q["x"]), int(q["y"])
                buf = io.BytesIO()
                im.crop((x0, y0, x0 + WIN_W, y0 + WIN_H)).save(buf, "JPEG", quality=90)
                return self.send(200, buf.getvalue(), "image/jpeg")
            if u == "/thumb":
                im = Image.open(W / "pictures" / f"{q['sid']}.jpg").convert("RGB")
                im.thumbnail((360, 460))
                buf = io.BytesIO()
                im.save(buf, "JPEG", quality=80)
                return self.send(200, buf.getvalue(), "image/jpeg")
            self.send(404, b"", "text/plain")

        def do_POST(self):
            assert self.path == "/act"
            a = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            with LOCK:
                sheets = load_all()
                P = get_points()
                job = current(sheets, P, mg)
                if not job:
                    return self.send(200, b"{}", "application/json")
                s, c, xy, rec, size = job
                now = datetime.datetime.now().isoformat(timespec="seconds")
                if c[0] == "corner":
                    if a["do"] == "click":
                        rec["frame"][c[1]] = [a["x"], a["y"]]
                    elif a["do"] == "skip":
                        rec.setdefault("frame_skipped", []).append(c[1])
                    elif a["do"] == "undo" and rec["frame"]:
                        rec["frame"].popitem()
                    elif a["do"] in ("leave", "enough"):
                        rec["frame_done"] = True
                    save(P)
                    return self.send(200, b"{}", "application/json")
                if a["do"] == "click":
                    if rec.get("redo"):
                        rec["redo"] = [r for r in rec["redo"] if r != [c[0], c[1]]]
                    rec["pairs"].append({"g": [c[0], c[1]], "lon": c[2], "lat": c[3], "px": [a["x"], a["y"]], "t": now})
                elif a["do"] == "skip":
                    rec["skipped"].append([c[0], c[1]])
                    if rec.get("redo"):
                        rec["redo"] = [r for r in rec["redo"] if r != [c[0], c[1]]]
                elif a["do"] == "undo" and rec["pairs"]:
                    rec["pairs"].pop()
                elif a["do"] == "enough" and len(rec["pairs"]) >= 3:
                    rec["done"] = True
                elif a["do"] == "leave":
                    rec["done"], rec["left"] = True, True
                save(P)
            self.send(200, b"{}", "application/json")

    print(f"http://127.0.0.1:{PORT}/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


def fit():
    """Fit each clicked sheet (picture pixel -> lon, lat, first order) and judge it by the rule's bars: residual at most 30 m
    with 4 or more points; 3 points fit exactly and are 'unchecked'. Also: where the picture's centre lands against the
    catalogue box centre (should be within 5 km, else a wrong grid value is likely)."""
    P = get_points()["sheets"]
    boxes = geo_boxes()
    L = {o["id"]: o for o in json.loads((W / "list.json").read_text())}
    out = {}
    for sid, rec in P.items():
        o, pr = L[sid], rec["pairs"]
        k = f"325:{o['number']}:{o['half']}" if o["half"] in ("W", "E") else f"325:{o['number']}"
        r = {"name": o["name"], "points": len(pr)}
        if len(pr) < 3:
            r["status"] = "left" if rec.get("left") else "too few points"
        else:
            X = np.array([[p["px"][0], p["px"][1], 1] for p in pr])
            Y = np.array([[p["lon"], p["lat"]] for p in pr])
            A = np.linalg.lstsq(X, Y, rcond=None)[0]
            R = X @ A - Y
            m = np.hypot(R[:, 0] * 111320 * math.cos(math.radians(Y[:, 1].mean())), R[:, 1] * 110574)
            size = json.loads((W / "pictures" / f"{sid}.size").read_text())
            c = np.array([size[0] / 4, size[1] / 4, 1]) @ A                    # picture centre (half-size pixels)
            b = boxes[k]
            bc = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            off = math.hypot((c[0] - bc[0]) * 111320 * math.cos(math.radians(bc[1])), (c[1] - bc[1]) * 110574)
            r.update(resid_max_m=round(float(m.max()), 1), resid_rms_m=round(float(np.sqrt((m ** 2).mean())), 1),
                     centre_vs_box_km=round(off / 1000, 2), affine=A.tolist(), size=size)
            r["status"] = ("unchecked (3 points)" if len(pr) == 3 else "pass" if m.max() <= 30 else "residual over 30 m")
            if off > 5000:
                r["status"] += "; centre over 5 km from box"
        out[sid] = r
    (W / "fit.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    import collections
    print(collections.Counter(v["status"] for v in out.values()))
    for v in out.values():
        if v["status"] != "pass":
            print(v["name"], v["points"], v["status"], v.get("resid_max_m"), v.get("centre_vs_box_km"))


if __name__ == "__main__":
    {"prep": prep, "fetch": fetch, "serve": serve, "fit": fit}[sys.argv[1]]()

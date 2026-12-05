#!/usr/bin/env python3
"""1st edition (series 325): ground check of the live placement against a shifted candidate.
Rule: docs/research/first-edition-325.md, written before any point was clicked. Nothing is written to the site.

    python3 <wt>/scripts/indochine100k/first_325.py prep    # twins, suspects, the random sample (no network)
    python3 <wt>/scripts/indochine100k/first_325.py fetch   # the 20 pictures from tiles.maparchive.vn
    python3 <wt>/scripts/indochine100k/first_325.py serve   # click page, http://127.0.0.1:8802
    python3 <wt>/scripts/indochine100k/first_325.py score
Run from the main checkout root, after first_325_live.mjs."""
import io, json, math, os, random, statistics as st, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "work/core"))
W = HERE.parents[2] / "work/indochine-100k/first-325"
CACHE = W / "pictures"
SHIFT = (480.0, -26.0)          # east, north m: what the 2nd edition's grade-line placement needed (option C)
SEED, N, PORT, FAR_KM = 325, 20, 8802, 20
KNOWN_FAULTS = {("85", "W"), ("88", "W")}


def metres(a, b):
    """(east, north) from lon/lat a to lon/lat b."""
    return ((b[0] - a[0]) * 111320 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 110574)


def load():
    return json.loads((W / "live.json").read_text())


def corners(ann):
    """[(pixel, lonlat)] of the four printed corners, in the order NW NE SE SW."""
    f = ann["items"][0]["body"]["features"]
    assert len(f) == 4
    return [(x["properties"]["resourceCoords"], x["geometry"]["coordinates"]) for x in f]


def prep():
    d = load()
    twin = {(str(r["sheet_number"]), r["sheet_half"]): r for r in d["second"] if r["bbox"]}
    centre = lambda r: ((r["bbox"][0] + r["bbox"][2]) / 2, (r["bbox"][1] + r["bbox"][3]) / 2)
    suspects, eligible = [], []
    for r in d["first"]:
        if r["status"] != "public" or r["id"] not in d["ann"]:
            continue
        key = (str(r["sheet_number"]), r["sheet_half"])
        t = twin.get(key)
        off = metres(centre(r), centre(t)) if t else None
        far = off is not None and math.hypot(*off) > FAR_KM * 1000
        if far or key in KNOWN_FAULTS:
            suspects.append({"id": r["id"], "name": r["name"], "sheet": f"{key[0]} {key[1]}",
                             "to_2nd_edition_km": None if off is None else [round(v / 1000, 1) for v in off]})
        else:
            eligible.append(r["id"])
    sample = random.Random(SEED).sample(sorted(eligible), N)
    unplaced = [r["id"] for r in d["first"] if not r["is_georeferenced"]]
    out = {"read_at": d["read_at"], "shift_m": SHIFT, "seed": SEED, "eligible": len(eligible), "sample": sample,
           "suspects": suspects, "unplaced": unplaced}
    (W / "plan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"eligible {len(eligible)} | sample {len(sample)} | suspects {len(suspects)} | unplaced {len(unplaced)}")
    for s in suspects:
        print("  suspect:", s["sheet"], s["name"].split(" — ")[-1], s["to_2nd_edition_km"])


def fetch():
    assert os.environ.get("VMA_TILES_R2") == "1", "set VMA_TILES_R2=1: pictures come from the tiles host only"
    from vma_core import iiif as T
    import requests
    real, seen = requests.get, [0]
    def only_tiles(url, **kw):                      # refuse anything but the tiles host (never the Worker)
        assert url.startswith("https://tiles.maparchive.vn/"), f"refused: {url}"
        seen[0] += 1
        return real(url, **kw)
    requests.get = only_tiles
    CACHE.mkdir(parents=True, exist_ok=True)
    d, plan = load(), json.loads((W / "plan.json").read_text())
    rows = {r["id"]: r for r in d["first"]}
    for i, sid in enumerate(plan["sample"][:int(sys.argv[2]) if len(sys.argv) > 2 else None]):
        out = CACHE / f"{sid}.jpg"
        if out.exists():
            continue
        base = rows[sid]["iiif_image"]
        assert base.startswith("https://iiif.maparchive.vn/iiif/"), base      # anything else would skip the R2 route
        info = T.get_image_info(base)
        im = T.fetch_crop_level0(base, 0, 0, info["width"], info["height"], info["width"] // 2, max_workers=6)
        im.convert("RGB").save(out, quality=88)
        (CACHE / f"{sid}.size").write_text(f"{info['width']} {info['height']}")
        print(f"{i + 1}/{len(plan['sample'])} {rows[sid]['name'][-30:]} | requests to the tiles host so far: {seen[0]}", flush=True)


R = 6378137.0
merc = lambda lon, lat: (R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
unmerc = lambda x, y: (math.degrees(x / R), math.degrees(2 * math.atan(math.exp(y / R)) - math.pi / 2))


def warped(sid, ann):
    """(webp bytes, {bounds, corners}) of the sheet in its LIVE placement."""
    src = Image.open(CACHE / f"{sid}.jpg").convert("RGB")
    k = src.width / int((CACHE / f"{sid}.size").read_text().split()[0])
    c = corners(ann)
    mx = np.array([merc(*ll) for _, ll in c])
    px = np.array([p for p, _ in c], float) * k
    A = np.linalg.lstsq(np.c_[mx, np.ones(4)], px, rcond=None)[0].T          # mercator -> picture pixel
    (x0, y0), (x1, y1) = mx.min(0), mx.max(0)
    ow = src.width
    oh = max(2, round(ow * (y1 - y0) / (x1 - x0)))
    sx, sy = (x1 - x0) / ow, (y1 - y0) / oh
    coef = (A[0, 0] * sx, -A[0, 1] * sy, A[0, 0] * x0 + A[0, 1] * y1 + A[0, 2],
            A[1, 0] * sx, -A[1, 1] * sy, A[1, 0] * x0 + A[1, 1] * y1 + A[1, 2])
    rgb = src.transform((ow, oh), Image.AFFINE, coef, resample=Image.BILINEAR)
    mask = Image.new("L", (ow, oh), 0)
    ImageDraw.Draw(mask).polygon([((x - x0) / sx, (y1 - y) / sy) for x, y in mx], fill=255)
    rgb.putalpha(mask)
    buf = io.BytesIO()
    rgb.save(buf, "WEBP", quality=85)
    sw, ne = unmerc(x0, y0), unmerc(x1, y1)
    return buf.getvalue(), {"bounds": [[sw[1], sw[0]], [ne[1], ne[0]]], "corners": [[ll[1], ll[0]] for _, ll in c]}


def serve():
    d, plan = load(), json.loads((W / "plan.json").read_text())
    rows = {r["id"]: r for r in d["first"]}
    points = W / "points.json"
    page = (HERE.parent / "measure_page_561.html").read_text()
    hint = " (the right side shows the height under your mouse)"        # this server has no heights
    assert hint in page
    page = page.replace(hint, "").encode()
    made = {}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, body, kind="application/json", code=200):
            if not isinstance(body, bytes):
                body = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/", "/measure"):
                return self.send(page, "text/html; charset=utf-8")
            if path == "/api/order":
                return self.send([{"id": s, "name": rows[s]["name"].split(" — ")[-1], "aside": i}
                                  for i, s in enumerate(plan["sample"])])
            if path == "/api/points":
                return self.send(json.loads(points.read_text()) if points.exists() else {})
            if path == "/api/height":
                return self.send({"m": None})
            if path.startswith("/ov/live/"):
                sid, ext = path.rsplit("/", 1)[1].split(".")
                if sid not in plan["sample"] or not (CACHE / f"{sid}.jpg").exists():
                    return self.send({"error": "no picture"}, code=404)
                if sid not in made:
                    made[sid] = warped(sid, d["ann"][sid])
                return self.send(made[sid][0], "image/webp") if ext == "webp" else self.send(made[sid][1])
            self.send({"error": "not found"}, code=404)

        def do_POST(self):
            if self.path != "/api/points":
                return self.send({"error": "not found"}, code=404)
            j = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            assert j["id"] in plan["sample"]
            all_ = json.loads(points.read_text()) if points.exists() else {}
            all_[j["id"]] = {"name": j["name"], "pairs": j["pairs"]}
            points.write_text(json.dumps(all_, indent=1, ensure_ascii=False))
            self.send({"ok": True})

    print(f"http://127.0.0.1:{PORT}/measure", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()


def score():
    plan = json.loads((W / "plan.json").read_text())
    P = json.loads((W / "points.json").read_text())
    sheets, live, cand, moves = [], [], [], []
    for sid in plan["sample"]:
        pairs = P.get(sid, {}).get("pairs", [])
        if len(pairs) < 4:
            continue
        a, b = [], []
        for p in pairs:                                   # page stores [lat, lon]
            e, n = metres(p["old_live"][::-1], p["modern"][::-1])
            moves.append((e, n))
            a.append(math.hypot(e, n))
            b.append(math.hypot(e - SHIFT[0], n - SHIFT[1]))
        live += a
        cand += b
        sheets.append({"id": sid, "name": P[sid]["name"], "live_m": round(st.median(a)), "candidate_m": round(st.median(b))})
    closer = sum(s["candidate_m"] < s["live_m"] for s in sheets)
    p90 = lambda v: round(float(np.percentile(v, 90)))
    out = {"scored_sheets": len(sheets), "points": len(live), "candidate_closer_on": closer}
    if sheets:
        out.update(median_live_m=round(st.median(live)), median_candidate_m=round(st.median(cand)),
                   p90_live_m=p90(live), p90_candidate_m=p90(cand),
                   best_median_shift_m=[round(st.median(e for e, _ in moves)), round(st.median(n for _, n in moves))])
    out["verdict"] = ("no verdict: fewer than 16 sheets" if len(sheets) < 16 else
                      "pass" if closer >= 0.75 * len(sheets) and out["median_live_m"] - out["median_candidate_m"] >= 150 else "fail")
    out["sheets"] = sheets
    (W / "score.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out.items() if k != "sheets"}))


if __name__ == "__main__":
    {"prep": prep, "fetch": fetch, "serve": serve, "score": score}[sys.argv[1]]()

"""One page to look over the trial placement (grid-trial-561.json) before anything goes live. 127.0.0.1 only.
Run from the main checkout root:
  python3 <worktree>/scripts/indochine100k/serve_trial_561.py              -> http://127.0.0.1:8799/
  python3 <worktree>/scripts/indochine100k/serve_trial_561.py --missing    count sheets with no picture on this machine
  python3 <worktree>/scripts/indochine100k/serve_trial_561.py --fetch batch|first|all   download those pictures (R2 domain only)
  (batch = only the first-batch sheets; first adds their neighbours)
Each sheet is warped from the file's own 9 points with an order-2 fit, so what is shown is what the file would publish.
Pictures come from scans already on this machine; the server itself never downloads. Marks go to
work/indochine-100k/trial-check-561.json (TRIAL_STATE=dir to try the page without touching it), each with the
trial file's sha. Do not run as a blind accuracy test: the reader sees the placement."""
import hashlib, io, json, math, os, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
from pyproj import Transformer
HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
D = Path("work/indochine-100k")
TRIAL = HERE.parents[2] / "work/indochine-100k/grid-trial-561.json"
CHECK = TRIAL.with_name("corners-all-check-561.json")
MOVED_CORNERS = set()                            # sheets whose trim moved when the refined corners were adopted
HAND_CHECK = TRIAL.with_name("corners-hand-check-561.json")
if HAND_CHECK.exists():                          # refined corners with the hand-clicked sheets on top
    CHECK = HAND_CHECK
    TRIAL = TRIAL.with_name("grid-trial-561-hand.json")
    MOVED_CORNERS = {m["sheet"] for m in json.loads(CHECK.read_text())["moved_over_12px"]}
elif CHECK.exists() and json.loads(CHECK.read_text())["adopt"]:
    TRIAL = TRIAL.with_name("grid-trial-561-refined.json")
    MOVED_CORNERS = {m["sheet"] for m in json.loads(CHECK.read_text())["moved_over_12px"]}
NEW12 = "--new12" in sys.argv                    # the 12 odd-sized drafts beside their placed neighbours; own marks file
if NEW12:
    TRIAL = TRIAL.with_name("new12-check-trial.json")
RAW = TRIAL.read_bytes(); SHA = hashlib.sha256(RAW).hexdigest()[:12]
T561 = json.loads(RAW); SHEETS = {s["sheet"]: s for s in T561["sheets"]}
SHIFT = T561["shift_m"]
MERC = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
BACK = Transformer.from_crs("EPSG:3857", "EPSG:4326", always_xy=True)
BONNE = "+proj=bonne +lat_1=17.1 +lon_0=105.8372291667 +x_0=700000 +y_0=1000000 +ellps=clrk80ign +units=m +no_defs"
INV = Transformer.from_crs(BONNE, "+proj=longlat +ellps=clrk80ign +no_defs", always_xy=True)
CACHE = D / "trial-cache"
STATE = Path(os.environ.get("TRIAL_STATE", D)); MARKS = STATE / ("new12-check-561.json" if NEW12 else "trial-check-561.json")
LOCK = threading.Lock()
NAMES = {"efee6216": "Plei Ku (E)", "af1c3c1f": "Huong Khé (E)", "2b6b8fad": "Prey Veng (W)"}      # printed titles
MOVED = ["cd980a1a", "5923ac6c", "5c06d0d8", "4d762955", "583fa8fd", "79ee184d", "efee6216"]
LAOS = ["Attopeu (W)", "Attopeu (E)", "Haute-Sé Kong (W)", "Haute Sé Kong (E)", "Ban Phone (E)"]
REASON = ["moved to the cell its own print names", "the stored corners miss the frame", "long side taken from the old record",
          "south Laos: known to sit about 1 km off", "its points disagree", "ordinary sheet"]

def group(s):
    if s.get("new"): return 0
    if s["sheet"][:8] in MOVED: return 0
    if s["rule"].startswith("corner"): return 1
    if s["provisional"]: return 2
    if "shift_m" in s or s["name"] in LAOS: return 3
    if s["name"] in ("Kompong Som (W)", "Russey Chrum (W)"): return 4
    return 5

def queue():
    def key(s):
        x0, _, y0, _ = s["frame_km"]
        return (group(s), -y0, x0)                   # inside a group: north to south, west to east
    return [s["sheet"] for s in sorted(SHEETS.values(), key=key)]

def covers(a, b):
    A, B = a["frame_km"], b["frame_km"]
    return min(A[1], B[1]) - max(A[0], B[0]) > 5 and min(A[3], B[3]) - max(A[2], B[2]) > 5

def neighbours(sid):
    me = SHEETS[sid]
    near = [o for o in SHEETS.values() if o["sheet"] != sid and min(me["frame_km"][1], o["frame_km"][1]) - max(me["frame_km"][0], o["frame_km"][0]) > -1
            and min(me["frame_km"][3], o["frame_km"][3]) - max(me["frame_km"][2], o["frame_km"][2]) > -1 and not covers(me, o)]
    whole = {o["sheet"] for o in near if o["frame_km"][1] - o["frame_km"][0] > 70 and any(covers(o, p) for p in near if p is not o)}
    return [o["sheet"] for o in near if o["sheet"] not in whole]

def outline(s, n=12):
    """The printed frame as [lat, lon] points."""
    x0, x1, y0, y1 = s["frame_km"]; t = np.linspace(0, 1, n)
    x = np.r_[x0 + (x1 - x0) * t, np.full(n, x1), x1 - (x1 - x0) * t, np.full(n, x0)]
    y = np.r_[np.full(n, y1), y1 - (y1 - y0) * t, np.full(n, y0), y0 + (y1 - y0) * t]
    lon, lat = INV.transform(x * 1000, y * 1000)
    e, n = s.get("shift_m", SHIFT)
    return np.c_[lat + n / 110574, lon + e / (111320 * np.cos(np.radians(lat)))]

def source(sid):
    """(path, full-scan pixels per picture pixel) of a scan already on this machine, or None."""
    p = D / "terrain-561" / f"{sid}.png"
    if p.exists(): return p, 3.0
    for folder, name, size in ((CACHE, f"{sid}.jpg", f"{sid}.size"), (D / "approve-cache", f"{sid}.sharp.jpg", f"{sid}.size"),
                               (D / "approve-cache", f"{sid}.jpg", f"{sid}.size")):
        if (folder / name).exists() and (folder / size).exists():
            return folder / name, int((folder / size).read_text().split()[0]) / Image.open(folder / name).width
    return None

def basis(p, c, s, order):
    x, y = ((p - c) / s).T
    return np.stack([x ** i * y ** (k - i) for k in range(order + 1) for i in range(k + 1)], axis=1)

def warp(sid, width=1100):
    """(png bytes, [[south, west], [north, east]]) of the framed map in web mercator."""
    CACHE.mkdir(exist_ok=True)
    s = SHEETS[sid]; ol = outline(s)
    mx, my = MERC.transform(ol[:, 1], ol[:, 0])
    x0, x1, y0, y1 = mx.min(), mx.max(), my.min(), my.max()
    sw, ne = BACK.transform(x0, y0), BACK.transform(x1, y1)
    bounds = [[sw[1], sw[0]], [ne[1], ne[0]]]
    out = CACHE / f"{sid}.{SHA}.webp"
    if out.exists(): return out.read_bytes(), bounds
    src, k = source(sid)
    px = np.array([g["pixel"] for g in s["gcps"]], float)
    geo = np.c_[MERC.transform(*np.array([g["lonlat"] for g in s["gcps"]]).T)]
    c, sc = px.mean(0), 3000.0
    F = np.linalg.lstsq(basis(px, c, sc, 2), geo, rcond=None)[0]                 # pixel -> mercator, as published
    lo, hi = px.min(0) - 400, px.max(0) + 400
    dense = np.stack(np.meshgrid(np.linspace(lo[0], hi[0], 25), np.linspace(lo[1], hi[1], 25)), -1).reshape(-1, 2)
    g = basis(dense, c, sc, 2) @ F; gc, gs = g.mean(0), 30000.0
    B = np.linalg.lstsq(basis(g, gc, gs, 3), dense, rcond=None)[0]               # mercator -> pixel, for drawing
    w = width; h = max(2, round(w * (y1 - y0) / (x1 - x0)))
    xx, yy = np.meshgrid(x0 + (np.arange(w) + .5) * (x1 - x0) / w, y1 - (np.arange(h) + .5) * (y1 - y0) / h)
    pix = basis(np.c_[xx.ravel(), yy.ravel()], gc, gs, 3) @ B / k
    im = np.asarray(Image.open(src).convert("RGB"))
    rgb = np.stack([map_coordinates(im[..., i], [pix[:, 1], pix[:, 0]], order=1, cval=255).reshape(h, w) for i in range(3)], -1)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon([((a - x0) / (x1 - x0) * w, (y1 - b) / (y1 - y0) * h) for a, b in zip(mx, my)], fill=255)
    pic = Image.fromarray(rgb.astype(np.uint8)); pic.putalpha(mask); pic.save(out, "WEBP", quality=85)
    return out.read_bytes(), bounds

def record(sid):
    return json.loads((D / f"{sid}.json").read_text())

def info(sid):
    s = SHEETS[sid]
    live = record(sid).get("wgs84")
    return {"id": sid, "name": NAMES.get(sid[:8], s["name"]), "group": group(s), "reason": "new placement" if s.get("new") else REASON[group(s)],
            "frame": outline(s).round(6).tolist(), "today": [[live[c][1], live[c][0]] for c in ("NW", "NE", "SE", "SW")] if live else [],
            "picture": source(sid) is not None, "near": neighbours(sid)}

def marks():
    return json.loads(MARKS.read_text()) if MARKS.exists() else {}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, kind, body):
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        path = self.path.split("?")[0]; parts = path.strip("/").split("/")
        try:
            if path == "/": return self.send(200, "text/html; charset=utf-8", (HERE.parent / "trial_page_561.html").read_bytes())
            if path == "/api/queue": return self.send(200, "application/json", json.dumps({"sha": SHA, "queue": ORDER, "sheets": INFO, "marks": marks()}).encode())
            if parts[0] == "img" and parts[1] in SHEETS and source(parts[1]):
                with LOCK: body, b = warp(parts[1])
                if parts[2:] == ["bounds"]: return self.send(200, "application/json", json.dumps(b).encode())
                return self.send(200, "image/webp", body)
            return self.send(404, "text/plain", b"no")
        except Exception as e:
            return self.send(500, "text/plain", f"{type(e).__name__}: {e}".encode())
    def do_POST(self):
        if self.headers.get("Host", "").split(":")[0] not in ("127.0.0.1", "localhost") or self.headers.get("Content-Type") != "application/json":
            return self.send(403, "text/plain", b"no")
        q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path != "/api/mark" or q.get("id") not in SHEETS or q.get("mark") not in ("ok", "flag"):
            return self.send(400, "text/plain", b"bad")
        with LOCK:
            m = marks(); m[q["id"]] = {"mark": q["mark"], "t": time.strftime("%Y-%m-%dT%H:%M:%S"), "trial_sha": SHA}
            tmp = MARKS.with_suffix(".tmp"); tmp.write_text(json.dumps(m, indent=1)); tmp.replace(MARKS)
        self.send(200, "application/json", b"{}")

def fetch(which):
    os.environ["VMA_TILES_R2"] = "1"
    sys.path.insert(0, str(HERE.parents[2] / "work/core"))
    from vma_core import iiif as V
    count = [0]; get = V._vma_get
    def only_r2(u, *a, **k):
        assert u.startswith("https://tiles.maparchive.vn/"), u; count[0] += 1; return get(u, *a, **k)
    V._vma_get = only_r2
    CACHE.mkdir(exist_ok=True)
    todo = missing(which)
    for n, sid in enumerate(todo):
        base = f"https://iiif.maparchive.vn/iiif/{sid}"; i = V.get_image_info(base); st = {}
        im = V.fetch_crop_level0(base, 0, 0, i["width"], i["height"], i["width"] // 4, stats=st, max_workers=6)
        if st.get("coverage", 0) < 1: print("incomplete, skipped", sid); continue
        im.convert("RGB").save(CACHE / f"{sid}.jpg", quality=88); (CACHE / f"{sid}.size").write_text(f"{i['width']} {i['height']}")
        if n % 10 == 0: print(f"{n + 1}/{len(todo)}  requests {count[0]}", flush=True)
    print("done", len(todo), "sheets,", count[0], "requests")

def missing(which):
    first = [s for s in queue() if group(SHEETS[s]) < 5]
    if which == "batch": ids = first
    elif which == "first": ids = list(dict.fromkeys(first + [n for s in first for n in neighbours(s)]))
    elif which == "all": ids = queue()
    else: sys.exit(f"unknown set {which!r}: batch, first or all")
    return [s for s in ids if source(s) is None]

if __name__ == "__main__":
    if "--missing" in sys.argv:
        first = [s for s in queue() if group(SHEETS[s]) < 5]
        print("first batch", len(first), "of which no picture:", sum(source(s) is None for s in first),
              "| with neighbours, no picture:", len(missing("first")), "| all:", len(missing("all")))
    elif "--fetch" in sys.argv:
        fetch(sys.argv[sys.argv.index("--fetch") + 1])
    else:
        port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8799
        ORDER = queue(); INFO = {s: info(s) for s in ORDER}
        assert len(ORDER) == (360 if NEW12 else 348), len(ORDER)
        if NEW12: ORDER = [s for s in ORDER if SHEETS[s].get("new")]
        print(f"http://127.0.0.1:{port}/  trial {SHA}  marks {MARKS}", flush=True)
        ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()

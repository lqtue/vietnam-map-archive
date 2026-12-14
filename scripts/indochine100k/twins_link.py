"""Link 1st- and 2nd-edition sheets of the Indochina 1:100,000 by frame overlap, name as a second witness
(rule: docs/research/twin-check-325.md). Writes work/indochine-100k/twins-325-561.json.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/twins_link.py
Frames: 1st edition = the frame the twin fit was built around (rect_live); 2nd edition = the refined trial frame."""
import json, re, unicodedata
from pathlib import Path
from vma_place import route_325 as R
W = Path(__file__).resolve().parents[2] / "work/indochine-100k"

def iou(a, b):
    ix = max(0, min(a[1], b[1]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[2], b[2])); i = ix * iy
    A = (a[1] - a[0]) * (a[3] - a[2]); B = (b[1] - b[0]) * (b[3] - b[2]); return i / (A + B - i) if i else 0

def norm(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower(); return re.sub(r"[^a-z()]", "", n)

def main():
    S = R.sheets()
    t = json.loads((W / "grid-trial-561-refined.json").read_text())["sheets"]
    two = [(s["name"], [(s["frame_km"][0] - 700) * 1000, (s["frame_km"][1] - 700) * 1000,
                        (s["frame_km"][2] - 1000) * 1000, (s["frame_km"][3] - 1000) * 1000]) for s in t]
    links = {}
    for sid, s in S.items():
        r = s["rect_live"]; a = [r["NW"][0], r["NE"][0], r["SW"][1], r["NW"][1]]
        m = sorted(((iou(a, b), n) for n, b in two), reverse=True)
        best = [(round(v, 3), n) for v, n in m if v > 0.05][:3]
        k = "same cell (IoU>0.9)" if best and best[0][0] > 0.9 else "partial overlap" if best else "no twin"
        links[s["name"]] = dict(sheet=sid, rect_m=a, twins=best, kind=k)
    for n, v in links.items():
        tw = v["twins"][0][1] if v["twins"] else None
        v["name_agrees"] = None if tw is None else norm(tw) == norm(n)
    (W / "twins-325-561.json").write_text(json.dumps(links, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()

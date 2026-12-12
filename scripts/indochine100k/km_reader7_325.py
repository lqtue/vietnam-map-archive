"""Corner-km reader v7 (1st edition): v6 plus the printed corner longitude in grades as a witness for the across axis.
Rule: docs/research/km-reader-local-325.md, 'Reader v7'."""
import json, re
from pathlib import Path
from pyproj import Proj
import km_reader5_325 as V5
from km_reader3_325 import odd_frame
STEP = V5.STEP
_P = json.loads((Path(__file__).resolve().parents[2] / "work/placement/vma_place/profiles/indochine-100k-1st.json").read_text())
PROJ = Proj(_P["grid"]["projection"])
GRADE = re.compile(r"^\.?(1[01]\d)[G69g,.]?([0-9]0)['\"`′″]*$")
TOL, WINDOW = 0.05, 1.0

def grades(texts):
    out = set()
    for t in texts:
        m = GRADE.match(t.replace(" ", ""))
        if m: out.add(int(m.group(1)) + int(m.group(2)) / 100)
    return out

def lon_g(e):
    lon, lat = PROJ(e[0] * 1000, e[1] * 1000, inverse=True)
    return (lon - 2.33722917) / 0.9

def sheet(cs):
    """cs: list of (texts, expect) per top corner (signed km) -> 'fixed' | 'disagree' | 'decline' | 'odd frame'."""
    if any(odd_frame(t) for t, _ in cs): return "odd frame"
    ok = [False, False]
    for t, e in cs:
        v, res = V5.decide(t, e)
        if v == "disagree": return "disagree"
        for i in (0, 1):
            if res[i] is not None and res[i] == abs(e[i]) and not (0 < abs(e[i]) <= STEP[i]): ok[i] = True
        L = lon_g(e)
        for gv in grades(t):
            d = abs(gv - L)
            if d <= TOL: ok[0] = True
            elif d <= WINDOW: return "disagree"
    return "fixed" if all(ok) else "decline"

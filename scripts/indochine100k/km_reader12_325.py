"""Corner-km reader v12 (1st edition): v11 + a printed latitude label in grades fixes the up axis in the mirror zone.
Rule: docs/research/km-reader-local-325.md, 'Reader v12'. sheet() takes a dict corner -> (texts, expect) or a list."""
import re
import km_reader10_325 as V10
import km_reader11_325 as V11
from km_reader3_325 import odd_frame
from km_reader7_325 import PROJ
STEP = V10.STEP
TOL, FAR = 0.05, 0.3
LAT = re.compile(r"^\.?([12]\d)[G69g]?([0-9]0)?['\"`′″]*$")
base, half = V11.base, V11.half

def lats(texts):
    out = set()
    for t in texts:
        m = LAT.match(t.replace(" ", ""))
        if m: out.add(int(m.group(1)) + (int(m.group(2)) / 100 if m.group(2) else 0))
    return out

def lat_g(e):
    lon, lat = PROJ(e[0] * 1000, e[1] * 1000, inverse=True); return lat / 0.9

def own(cs):
    """v10 per-sheet decision with the latitude witness added for the up axis."""
    if any(odd_frame(t) for t, _ in cs): return "odd frame"
    ok = [False, False]
    for t, e in cs:
        v, res = V10.decide(t, e)
        if v == "disagree": return "disagree"
        for i in (0, 1):
            if res[i] is not None and res[i] == abs(e[i]) and not (0 < abs(e[i]) <= STEP[i]): ok[i] = True
        if 0 < abs(e[1]) <= STEP[1]:
            L, M = lat_g(e), lat_g([e[0], -e[1]])
            if any(abs(g - L) <= TOL and abs(g - M) > FAR for g in lats(t)): ok[1] = True
    return "fixed" if all(ok) else "decline"

def sheet(cs, sib=None):
    lst = list(cs.values()) if isinstance(cs, dict) else cs
    v = own(lst)
    if v != "decline" or not sib or not isinstance(cs, dict): return v
    return V11.sheet(cs, sib)

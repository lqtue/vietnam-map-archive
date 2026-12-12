"""Corner-km reader v9b (1st edition): v6 + a printed grade label alone fixes the across axis in the mirror zone.
Rule: docs/research/km-reader-local-325.md, 'Reader v9b'."""
import km_reader5_325 as V5
from km_reader3_325 import odd_frame
from km_reader7_325 import grades, lon_g
STEP = V5.STEP
TOL, FAR = 0.05, 0.3

def sheet(cs):
    if any(odd_frame(t) for t, _ in cs): return "odd frame"
    ok = [False, False]
    for t, e in cs:
        v, res = V5.decide(t, e)
        if v == "disagree": return "disagree"
        for i in (0, 1):
            if res[i] is not None and res[i] == abs(e[i]) and not (0 < abs(e[i]) <= STEP[i]): ok[i] = True
        if 0 < abs(e[0]) <= STEP[0]:
            L, M = lon_g(e), lon_g([-e[0], e[1]])
            if any(abs(g - L) <= TOL and abs(g - M) > FAR for g in grades(t)): ok[0] = True
    return "fixed" if all(ok) else "decline"

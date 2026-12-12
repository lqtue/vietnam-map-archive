"""Corner-km reader v9 (1st edition): v6 + the printed corner longitude (grades) fixes the across sign in the mirror zone.
Rule: docs/research/km-reader-local-325.md, 'Reader v9'."""
import km_reader5_325 as V5
from km_reader3_325 import odd_frame
from km_reader7_325 import grades, lon_g
STEP = V5.STEP
TOL, FAR = 0.05, 0.3

def across_by_longitude(t, e, res):
    """Mirror-zone across axis: K read equals |x| and a grade label confirms the sign."""
    if not (0 < abs(e[0]) <= STEP[0]) or res[0] is None or res[0] != abs(e[0]): return False
    L, M = lon_g(e), lon_g([-e[0], e[1]])
    return any(abs(g - L) <= TOL and abs(g - M) > FAR for g in grades(t))

def sheet(cs):
    if any(odd_frame(t) for t, _ in cs): return "odd frame"
    ok = [False, False]
    for t, e in cs:
        v, res = V5.decide(t, e)
        if v == "disagree": return "disagree"
        for i in (0, 1):
            if res[i] is not None and res[i] == abs(e[i]) and not (0 < abs(e[i]) <= STEP[i]): ok[i] = True
        if across_by_longitude(t, e, res): ok[0] = True
    return "fixed" if all(ok) else "decline"

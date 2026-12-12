"""Corner-km reader v5 = v4, minus the bare-number fallback, plus a mirror zone (development, 12 Dec)."""
import km_reader3_325 as V3
from km_reader3_325 import sheet, odd_frame, numbers  # noqa: F401
STEP = (37.5, 50.0)

def decide(texts, expect):
    found = numbers(texts); res = []
    for i in (0, 1):
        e = abs(expect[i]); cands = {abs(e + k * STEP[i]) for k in (-2, -1, 0, 1, 2)}
        other = abs(expect[1 - i])
        hit = (cands & found) - ({other} if other != e else set())
        res.append(hit.pop() if len(hit) == 1 else None)
    if res[0] is not None and res[0] == res[1]: return "decline", [None, None]
    exp = [abs(expect[0]), abs(expect[1])]
    if any(r is not None and r != e for r, e in zip(res, exp)): return "disagree", res
    if all(r is not None and r == e for r, e in zip(res, exp)):
        if any(0 < abs(expect[i]) <= STEP[i] for i in (0, 1)): return "decline", res   # mirror zone
        return "agree", res
    return "decline", res

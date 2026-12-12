"""Corner-km reader v6 (1st edition): v5 per-corner reading, axes pooled across the two top corners.
Rule: docs/research/km-reader-local-325.md, 'Reader v6'."""
import km_reader5_325 as V5
from km_reader3_325 import odd_frame
STEP = V5.STEP

def sheet(cs):
    """cs: list of (texts, expect) per corner -> 'fixed' | 'disagree' | 'decline' | 'odd frame'."""
    if any(odd_frame(t) for t, _ in cs): return "odd frame"
    ok = [False, False]
    for t, e in cs:
        v, res = V5.decide(t, e)
        if v == "disagree": return "disagree"
        for i in (0, 1):
            if res[i] is not None and res[i] == abs(e[i]) and not (0 < abs(e[i]) <= STEP[i]): ok[i] = True
    return "fixed" if all(ok) else "decline"

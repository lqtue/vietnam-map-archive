"""Corner-km reader v10 (1st edition): v6 + K look-alikes (a number followed by a K-like glyph) accepted only when equal to the
expected value exactly. Rule: docs/research/km-reader-local-325.md, 'Reader v10'."""
import re
import km_reader5_325 as V5
from km_reader3_325 import odd_frame
STEP = V5.STEP
GL = "πΠ≤≦年元而Φε"
LK = re.compile(r"^\.?(\d{2,3})([.,]5)?(?:[%s]|H)$|^\.?(\d{3})5$" % GL)

def lookalikes(texts):
    out = set()
    for t in texts:
        m = LK.match(t.replace(" ", ""))
        if not m: continue
        if m.group(1): out.add(float(m.group(1)) + (0.5 if m.group(2) else 0))
        else: out.add(float(m.group(3)))
    return out

def decide(texts, expect):
    v, res = V5.decide(texts, expect)
    if v == "disagree": return v, res
    exp = [abs(expect[0]), abs(expect[1])]; res = list(res); lk = lookalikes(texts)
    if exp[0] != exp[1]:
        for i in (0, 1):
            if res[i] is None and not (0 < exp[i] <= STEP[i]) and exp[i] in lk and exp[i] not in V5.numbers(texts): res[i] = exp[i]
    if res[0] is not None and res[0] == res[1]: return "decline", [None, None]
    return v, res

def sheet(cs):
    if any(odd_frame(t) for t, _ in cs): return "odd frame"
    ok = [False, False]
    for t, e in cs:
        v, res = decide(t, e)
        if v == "disagree": return "disagree"
        for i in (0, 1):
            if res[i] is not None and res[i] == abs(e[i]) and not (0 < abs(e[i]) <= STEP[i]): ok[i] = True
    return "fixed" if all(ok) else "decline"

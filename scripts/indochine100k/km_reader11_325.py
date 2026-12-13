"""Corner-km reader v11 (1st edition): v10, plus the sibling half supplies the up value when the half's own print gives the
across value. Rule: docs/research/km-reader-local-325.md, 'Reader v11'. Corners are passed as dicts corner -> (texts, expect)."""
import re
import km_reader10_325 as V10
STEP = V10.STEP
ROW = {"NW": "top", "NE": "top", "SW": "bottom", "SE": "bottom"}

def base(n): return re.sub(r"[\s\-]", "", re.sub(r"\((W|E)\)", "", n)).lower()
def half(n):
    m = re.search(r"\((W|E)\)", n); return m and m[1]

def reads(cs):
    """-> (across values read, {row: up values read}, any corner disagrees); sign-zone values are left out."""
    a, u, dis = set(), {"top": set(), "bottom": set()}, False
    for c, (t, e) in cs.items():
        v, res = V10.decide(t, e)
        if v == "disagree": dis = True
        if res[0] is not None and not (0 < abs(res[0]) <= STEP[0]): a.add(res[0])
        if res[1] is not None and not (0 < abs(res[1]) <= STEP[1]): u[ROW[c]].add(res[1])
    return a, u, dis

def sheet(cs, sib=None):
    v = V10.sheet(list(cs.values()))
    if v != "decline" or not sib: return v
    a, _, dis = reads(cs)
    if dis or not any(abs(e[0]) in a for t, e in cs.values()): return "decline"
    claim = {}
    for c, (t, e) in cs.items(): claim.setdefault(ROW[c], abs(e[1]))
    sexp = {}
    for c, (t, e) in sib.items(): sexp.setdefault(ROW[c], abs(e[1]))
    _, su, sdis = reads(sib)
    if sdis: return "decline"
    hits = [r for r in ("top", "bottom") if su[r]]
    if not hits: return "decline"
    for r in hits:
        if len(su[r]) != 1: return "decline"
        x = next(iter(su[r]))
        if x != sexp.get(r) or x != claim.get(r, claim.get("top", 0) - (50 if r == "bottom" else -50) if claim else None): return "decline"
    return "fixed"

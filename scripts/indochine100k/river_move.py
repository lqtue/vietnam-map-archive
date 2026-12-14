"""Simulate moving every live sheet by the river check's answer (rule: docs/research/river-move.md). Nothing is moved.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/river_move.py
Run from the vma-indochine root. Local data only."""
import collections, json
import numpy as np
from scipy import ndimage as ndi
import river_check as RC
import river_sweep as RS
from click_audit import match, ST, HALF

M, B, RT, R, CELL = RC.M, RC.B, RC.RT, RC.R, RC.CELL
POLICIES = {"all": 0, "over 300 m": 300, "over 600 m": 600}

def main():
    out = RC.W / "move.json"; assert not out.exists(), "scored once"
    L, lines, box, pics = RS.load()
    S = {r["sheet"]: r for r in json.loads((RC.W / "sweep.json").read_text())}
    off = {s: np.array([r["east"], r["north"]], float) for s, r in S.items() if "off" in r}
    ext = {}
    for sid, r in S.items():
        ann = L[r["ed"]]["ann"][sid]
        xy = RT.bonne(B.warp(ann)(np.array([f["properties"]["resourceCoords"] for f in ann["items"][0]["body"]["features"]], float)))
        ext[sid] = (xy[:, 0].min(), xy[:, 0].max(), xy[:, 1].min(), xy[:, 1].max())
    pairs = []                                                   # (a, b, side of a, lo, hi)
    for a, x in ext.items():
        for b, y in ext.items():
            if a == b or S[a]["ed"] != S[b]["ed"]: continue
            for side, gap, lo, hi in (("E", y[0] - x[1], max(x[2], y[2]), min(x[3], y[3])), ("N", y[2] - x[3], max(x[0], y[0]), min(x[1], y[1]))):
                if abs(gap) < 3000 and hi - lo >= 10000: pairs.append((a, b, side, lo, hi))
    print("sheets", len(S), "answered", len(off), "neighbour pairs", len(pairs), flush=True)
    # local matches just inside each side of every edge
    want = collections.defaultdict(list)                         # sheet -> [(pair index, 0|1, ground centre)]
    for i, (a, b, side, lo, hi) in enumerate(pairs):
        k = max(1, int((hi - lo) / 12000))
        for t in lo + (hi - lo) * (np.arange(k) + .5) / k:
            for n, sid in enumerate((a, b)):
                inward = -6000 if n == 0 else 6000
                edge = (ext[a][1] if side == "E" else ext[a][3])
                want[sid].append((i, n, (edge + inward, t) if side == "E" else (t, edge + inward)))
    local = collections.defaultdict(list)
    for j, (sid, reqs) in enumerate(want.items(), 1):
        if sid not in pics: continue
        blue, inside, (x0, y1) = RC.on_ground(L[S[sid]["ed"]]["ann"][sid], pics[sid]); ny, nx = blue.shape
        fine = blue - ndi.gaussian_filter(blue, ST["detail"]); fine = np.where(inside, np.clip(fine, 0, None), 0).astype(np.float32)
        near = np.where((box[:, 0] < x0 + nx * CELL + 3000) & (box[:, 2] > x0 - 3000) & (box[:, 1] < y1 + 3000) & (box[:, 3] > y1 - ny * CELL - 3000))[0]
        ref = ndi.gaussian_filter(RC.draw_lines([lines[k] for k in near], box[near], (x0, y1), blue.shape), ST["blur"]) if len(near) else None
        if ref is None: continue
        for i, n, (X, Y) in reqs:
            cx, cy = int((X - x0) / CELL), int((y1 - Y) / CELL)
            ys, xs = slice(max(0, cy - HALF), min(ny, cy + HALF)), slice(max(0, cx - HALF), min(nx, cx + HALF))
            if ys.stop - ys.start < HALF or xs.stop - xs.start < HALF: continue
            w = match(fine[ys, xs], inside[ys, xs], ref[ys.start:ys.stop + 2 * R, xs.start:xs.stop + 2 * R])
            if w is not None: local[(i, n)].append(w)
        if j % 100 == 0: print("edges:", j, "of", len(want), "sheets", flush=True)
    edge = {i: (np.median(local[(i, 0)], 0), np.median(local[(i, 1)], 0)) for i in range(len(pairs)) if local[(i, 0)] and local[(i, 1)]}
    # clicks
    held = {(r["name"], r["ed"]) for r in json.loads((RC.W / "score.json").read_text())["held"]}
    fresh = {r["sheet"] for r in json.loads((RC.W / "sweep-test.json").read_text())["rows"]}
    clicks = {}
    for folder in ("blind-561", "harm-test-325", "grid-test-325", "blind-mixed", "blind-print"):
        for sid, v in json.loads((M.ROOT / folder / "points.json").read_text())["sheets"].items():
            if len(v["pairs"]) < 2 or sid not in off or not (sid in fresh or (S[sid]["name"], S[sid]["ed"]) in held): continue
            ann = L[S[sid]["ed"]]["ann"][sid]; pix = np.array([p["pixel"] for p in v["pairs"]], float); lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
            clicks[sid] = RT.bonne(B.warp(ann)(pix)) - RT.bonne(np.c_[lon, lat])
    res = {}
    for name, T in POLICIES.items():
        mv = {s: e for s, e in off.items() if np.hypot(*e) > T}
        e = lambda s: mv.get(s, np.zeros(2))
        rows = [(S[s]["name"], float(np.median(np.hypot(*v.T))), float(np.median(np.hypot(*(v - e(s)).T)))) for s, v in clicks.items() if T == 0 or s in mv]
        A = dict(sheets=len(rows))
        if rows:
            b, a = np.array([r[1] for r in rows]), np.array([r[2] for r in rows])
            A.update(median_now=round(float(np.median(b))), median_moved=round(float(np.median(a))), over_600_now=int((b > 600).sum()), over_600_moved=int((a > 600).sum()),
                     better_50=int((b - a > 50).sum()), worse_50=int((a - b > 50).sum()), sheets_list=[dict(name=n, now=round(x), moved=round(y)) for n, x, y in rows if abs(x - y) > 200])
            A["mark"] = "no verdict: fewer than 25 sheets" if len(rows) < 25 else bool(np.median(b) - np.median(a) >= 30 and (a > 600).sum() <= (b > 600).sum() and A["better_50"] >= 2 * A["worse_50"])
        gap = np.array([np.hypot(*(e(a) - e(b))) for a, b, *_ in pairs])
        both = np.array([np.hypot(*(e(a) - e(b))) for a, b, *_ in pairs if a in off and b in off])
        Bm = dict(pairs=len(pairs), moved_edges=int(((gap > 0)).sum()), over_100=int((gap > 100).sum()), over_300=int((gap > 300).sum()), over_600=int((gap > 600).sum()),
                  both_answer=len(both), both_over_300=int((both > 300).sum()), mark=bool((gap > 300).mean() <= .05))
        now = np.array([np.hypot(*(m - n)) for i, (m, n) in edge.items()])
        after = np.array([np.hypot(*((m - e(pairs[i][0])) - (n - e(pairs[i][1])))) for i, (m, n) in edge.items()])
        C = dict(edges=len(now), median_now=round(float(np.median(now))), median_moved=round(float(np.median(after))), over_300_now=int((now > 300).sum()), over_300_moved=int((after > 300).sum()),
                 mark=bool(np.median(after) <= np.median(now) and (after > 300).sum() <= (now > 300).sum()))
        touched = [k for k, i in enumerate(edge) if pairs[i][0] in mv or pairs[i][1] in mv]
        C["moved_edges_only"] = dict(edges=len(touched), median_now=round(float(np.median(now[touched]))), median_moved=round(float(np.median(after[touched])))) if touched else None
        res[name] = dict(sheets_moved=len(mv), A_ground=A, B_frames=Bm, C_rivers=C, supported=A.get("mark") is True and Bm["mark"] and C["mark"])
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for k, v in res.items():
        print(f"== move {k}: {v['sheets_moved']} sheets | supported: {v['supported']}")
        print("  A", {a: b for a, b in v["A_ground"].items() if a != "sheets_list"})
        print("  B", v["B_frames"]); print("  C", v["C_rivers"])

if __name__ == "__main__":
    main()

"""Stage 4 gate: machine join score. Rule: ../gates/join-score.md (committed before the first run).

A join picture holds three windows centred on the shared edge. For each window: a strip on each side of the edge,
their darkness profiles along the edge (slow trend removed), and the shift at which they agree best. A tear along the
edge shows as that shift. Gaps or overlaps across the edge are not measured."""
from __future__ import annotations
import json, random
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter1d

COMPONENT, VERSION = "join-score", "1.0.0"
TILE, GAP, M_PER_PX = 400, 10, 12.5
STRIP, CLEAR, MAXLAG = 12, 3, 60
MIN_CORR, MIN_SD, FLAG_M = 0.3, 2.0, 150.0
ROUNDS = ["join-325", "join2-325", "join3-325", "join4-325", "join5-325", "join6-325", "join7-325"]


def tiles(view: Image.Image) -> list[np.ndarray]:
    a = np.asarray(view.convert("RGB"), float)
    out = []
    for k in range(3):
        t = a[:, k * (TILE + GAP):k * (TILE + GAP) + TILE].copy()
        red = (t[..., 0] > 150) & (t[..., 1] < 90) & (t[..., 2] < 90)      # the painted edge ticks
        g = t.mean(2)
        g[red] = np.median(g)
        out.append(g)
    return out


def along(g: np.ndarray, side: str) -> np.ndarray:
    """Turn a window so the edge is vertical at the centre column and 'along the edge' is axis 0."""
    return g if side in ("E", "W") else g.T


def profiles(g: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    c = g.shape[1] // 2
    left = 255 - g[:, c - CLEAR - STRIP:c - CLEAR].mean(1)
    right = 255 - g[:, c + CLEAR:c + CLEAR + STRIP].mean(1)
    hp = lambda p: p - uniform_filter1d(p, 41)
    return hp(left), hp(right)


def best_shift(p: np.ndarray, q: np.ndarray) -> tuple[int, float]:
    best = (0, -1.0)
    n = len(p)
    for lag in range(-MAXLAG, MAXLAG + 1):
        a = p[max(0, lag):n + min(0, lag)]
        b = q[max(0, -lag):n - max(0, lag)]
        if a.std() == 0 or b.std() == 0:
            continue
        r = float(np.corrcoef(a, b)[0, 1])
        if r > best[1]:
            best = (lag, r)
    return best


def window_score(g: np.ndarray) -> dict:
    p, q = profiles(g)
    if p.std() < MIN_SD or q.std() < MIN_SD:
        return {"counted": False, "why": "no ink"}
    lag, r = best_shift(p, q)
    if r < MIN_CORR:
        return {"counted": False, "why": "weak match", "corr": round(r, 3)}
    return {"counted": True, "shift_m": abs(lag) * M_PER_PX, "corr": round(r, 3)}


def pair_score(windows: list[np.ndarray]) -> dict:
    ws = [window_score(g) for g in windows]
    got = [w["shift_m"] for w in ws if w["counted"]]
    if not got:
        return {"score_m": None, "flag": None, "windows": ws}
    s = float(np.median(got))
    return {"score_m": s, "flag": s > FLAG_M, "windows": ws}


def tear(g: np.ndarray, px: int) -> np.ndarray:
    """Move the far half of a window along the edge by px (a planted tear)."""
    t = g.copy()
    c = g.shape[1] // 2
    t[:, c:] = np.roll(g[:, c:], px, axis=0)
    return t


def load(data: Path) -> list[dict]:
    pairs = []
    for rd in ROUNDS:
        d = Path(data) / rd
        side = {p["key"]: p["side"] for p in json.loads((d / "pairs.json").read_text())}
        ans = json.loads((d / "answers.json").read_text())
        for key, a in ans.items():
            v = d / "views" / f"{key}.jpg"
            if v.exists() and a.get("a"):
                pairs.append({"round": rd, "key": key, "side": side[key], "answer": a["a"], "view": v})
    return pairs


def gate(data: str, seed: int = 20261208) -> dict:
    """The gate as the rule says. Deterministic: verify reruns it."""
    pairs = load(Path(data))
    rng = random.Random(seed)
    rows = []
    for p in pairs:
        ws = [along(g, p["side"]) for g in tiles(Image.open(p["view"]))]
        row = {"round": p["round"], "key": p["key"], "answer": p["answer"], "clean": pair_score(ws)["score_m"]}
        if p["answer"] == "y":
            sign = rng.choice((-1, 1))
            for m in (300, 1000):
                row[f"tear_{m}"] = pair_score([tear(g, sign * round(m / M_PER_PX)) for g in ws])["score_m"]
        rows.append(row)
    y = [r for r in rows if r["answer"] == "y"]
    scored = [r for r in y if r["clean"] is not None]
    flag = lambda v: v is not None and v > FLAG_M
    out = {
        "pairs": len(rows), "answers": {a: sum(r["answer"] == a for r in rows) for a in ("y", "n", "s")},
        "y_cant_tell": len(y) - len(scored),
        "false_flags": sum(flag(r["clean"]) for r in scored),
        "tear_1000_flagged": sum(flag(r["tear_1000"]) for r in scored if r["tear_1000"] is not None),
        "tear_1000_scored": sum(r["tear_1000"] is not None for r in scored),
        "tear_300_flagged": sum(flag(r["tear_300"]) for r in scored if r["tear_300"] is not None),
        "tear_300_scored": sum(r["tear_300"] is not None for r in scored),
        "n_pairs": [{"key": r["key"], "score_m": r["clean"]} for r in rows if r["answer"] == "n"],
        "s_pairs": [{"key": r["key"], "score_m": r["clean"]} for r in rows if r["answer"] == "s"],
    }
    k = len(scored)
    parts = {
        "coverage": out["y_cant_tell"] <= 0.3 * len(y),
        "false_flags": k > 0 and out["false_flags"] <= 0.10 * k,
        "tear_1000": out["tear_1000_scored"] > 0 and out["tear_1000_flagged"] >= 0.9 * out["tear_1000_scored"],
        "tear_300": out["tear_300_scored"] > 0 and out["tear_300_flagged"] >= 0.7 * out["tear_300_scored"],
    }
    out["parts"] = parts
    out["verdict"] = "pass" if all(parts.values()) else "fail"
    return out

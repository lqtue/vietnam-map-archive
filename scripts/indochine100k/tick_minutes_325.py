"""Exploratory (2026-12-02): minutes-only labels (`40'`, no grade) on series 325. Not a gate; nothing here is frozen.

Run from the main checkout's work/indochine-100k (PYTHONPATH=<worktree>/scripts/indochine100k):
  ../ocr/.venv-train/bin/python <this> read  <set dir>      -> <set dir>/minutes-reads.json
  python3                       <this> count <set dir> [all|even|even-lat]  -> prints the sheet count, writes <set dir>/placed-cand-min-<variant>.json

Read: v3 (tick-nn3, enhance, candidates_v2) on the full crop, with the lexicon widened by ten minute forms "00".."90".
A crop accepts minutes m when one chain gives "m0" a margin >= TAU over every other entry (the other nine minutes, every full
and whole form of the axis) and passes the guard G against the free read. Each m is tested, so an off-target minutes read is seen.

Count (per sheet, per axis), the candidate reader's rule (tick_sheet_count_325.py) plus minutes:
- a crop confirms its tick by a full read (cand accepts exactly the target), or by minutes equal to the target's minutes when
  the target is not a whole grade;
- the axis needs >= 1 tick confirmed by a full read (a minutes read cannot see a whole-grade offset: 24.4 and 23.4 both print
  40') and >= 2 distinct confirmed ticks;
- refused when any crop on the axis accepts an off-target full value (cand) or off-target minutes.
Frozen files (tick_stack_join.py, tick_stack_score.py) are not touched; cand reads come from <set>/stack-reads.json.

Kill rule, set before the first count (docs/research/tick-325-minutes.md): stop if any minutes accept is wrong against a held
label (gate A/B checked labels) or against Claude's dev labels, or if fewer than 13 of the 26 minutes-only sheets are gained."""
import json, sys
from collections import defaultdict
from pathlib import Path

TAU, G, TB = 3.0, -1.0, 4.0
MIN = [f"{m}0" for m in range(10)]
step, S = sys.argv[1], Path(sys.argv[2])
VAR = sys.argv[3] if len(sys.argv) > 3 else "all"  # count variants, tuned after the kill (exploratory): all | even | even-lat
EVEN = {"20", "40", "60", "80"}  # series 325 ticks step 0.2 grade: an odd minute is never printed, so it is ignored, not accepted
draw = json.loads((S / "draw.json").read_text())

if step == "read":
    import numpy as np, torch
    from PIL import Image
    from tick_nn import load, lexicon, label_region, tensor, decode, VOCAB
    from tick_v3 import enhance_im
    from tick_score_v2 import candidates_v2, _CTC
    net = load("tick-nn3/weights.pt"); out = {}

    @torch.no_grad()
    def read(im, axis):
        g = np.array(enhance_im(im).convert("L"))
        texts = [t for _, _, t in lexicon(axis)] + MIN; nm = len(MIN)
        flat = torch.tensor([VOCAB.index(c) + 1 for t in texts for c in t], dtype=torch.long)
        lens = torch.tensor([len(t) for t in texts], dtype=torch.long)
        best = {}
        for ch in candidates_v2(g, axis):
            lp = net(tensor(label_region(g, ch))[None])[:, 0]; T = lp.shape[0]
            loss = _CTC(lp[:, None, :].expand(T, len(texts), lp.shape[1]), flat, torch.full((len(texts),), T, dtype=torch.long),
                        lens, blank=0, reduction="none", zero_infinity=False)
            s = -loss
            free = decode(lp)[0]
            if free:
                ft = torch.tensor([VOCAB.index(c) + 1 for c in free], dtype=torch.long)
                lf = -_CTC(lp[:, None, :], ft[None], torch.tensor([T]), torch.tensor([len(free)]), blank=0, reduction="none", zero_infinity=False)[0].item()
            else:
                lf = float("inf")  # empty free read: guard fails
            for k in range(nm):
                i = len(texts) - nm + k
                rest = s.clone(); rest[i] = float("-inf")
                m, gd = (s[i] - rest.max()).item(), s[i].item() - lf
                if gd >= G and m > best.get(MIN[k], -1e9):
                    best[MIN[k]] = round(m, 3)
        return best

    for n, o in enumerate(draw):
        p = S / "crops" / o["crop"]
        if not p.exists():
            continue
        out[o["crop"]] = read(Image.open(p).convert("RGB"), o["axis"])
        if n % 100 == 0:
            print(n, flush=True)
    (S / "minutes-reads.json").write_text(json.dumps(out))
    print("read", len(out))

elif step == "count":
    WT = Path(__file__).resolve().parents[2] / "work/indochine-100k"
    r = json.loads((S / "stack-reads.json").read_text()); mr = json.loads((S / "minutes-reads.json").read_text())
    fault = set(json.loads((WT / "tick-325-split.json").read_text())["excluded"])
    labels = {}
    for f, src in (("tick-labels-325-blind300-checked.json", "tick-325-blind"), ("tick-labels-325-lon-v2-claude.json", "tick-325-lon-v2"),
                   ("tick-labels-325b-checked.json", "tick-325b")):
        for o in json.loads((WT / f).read_text()):
            labels[(src, o["crop"])] = (o["status"], o.get("label"))
    dev = WT / "tick-325-minutes-dev-claude.json"  # Claude's by-eye minutes labels: development only, never test labels
    devl = {(d["src"], d["crop"]): d["minutes"] for d in json.loads(dev.read_text())} if dev.exists() else {}
    A = set("14d25f66 19d4396c 1cc1b0aa 2bb8c8a2 3c89705e 3d8d5d6c 427427a1 45d39f7a 4891053d 49d28930 58bb9367 5ba27947 5cbd1eeb "
            "6bc2c66d 74b3514d 7e18a262 85cce041 a5e4cf58 a73229cf bd2fc4d2 c8af856b c8d3e7fa c92d6c6c d51c7031 e31a3d7e f6dad58d".split())

    def cand(e):
        a = e["accepted"] if len(set(e["accepted"])) <= 1 else []
        full = {round(v, 2) for v in e["full"]}
        return {round(v, 2) for v in a if round(v, 2) in full or e["score_box"].get(str(v), -1e9) >= TB}

    mins = lambda v: f"{int(round(v * 10)) % 10}0"
    ax = defaultdict(lambda: {"full": set(), "min": set(), "bad": 0}); report = defaultdict(list); minacc = []
    for o in draw:
        e = r.get(o["crop"]); m = mr.get(o["crop"])
        if e is None or m is None:
            continue
        t = round(float(o["target"]), 2); k = (o["sheet"], o["axis"]); a = cand(e)
        macc = {x for x, sc in m.items() if sc >= TAU}
        if VAR != "all":
            macc &= EVEN
        if VAR == "even-lat" and o["axis"] != "latitude":
            macc = set()
        whole = mins(t) == "00"
        if a == {t}:
            ax[k]["full"].add(t)
        elif a:
            ax[k]["bad"] += 1
        if macc:
            minacc.append((o, macc))
            if not whole and macc == {mins(t)}:
                if a != {t}:
                    ax[k]["min"].add(t)
            elif not (a == {t} and macc <= {mins(t)}):
                ax[k]["bad"] += 1; report["min off-target"].append((o["sheet"][:8], o["axis"], t, sorted(macc), o["crop"][-30:]))
    # checks against labels: every minutes accept on a labelled crop
    for o, macc in minacc:
        lk = (o["src"], o["crop"]); t = round(float(o["target"]), 2)
        if lk in labels:
            st, L = labels[lk]
            if st == "label":
                ok = macc == {mins(L)}
                report["held label: min accept right" if ok else "held label: min accept WRONG"].append((lk[0], o["crop"][-30:], L, sorted(macc)))
            elif st == "none":
                report["held label none: min accept WRONG"].append((lk[0], o["crop"][-30:], sorted(macc)))
            else:
                report["held label cut (unknown)"].append((lk[0], o["crop"][-30:], t, sorted(macc)))
        if lk in devl:
            ok = devl[lk] is not None and macc == {devl[lk]}
            report["dev label: right" if ok else "dev label: WRONG"].append((o["crop"][-30:], devl[lk], sorted(macc)))
    good = lambda s, a_: len(ax[(s, a_)]["full"]) >= 1 and len(ax[(s, a_)]["full"] | ax[(s, a_)]["min"]) >= 2 and ax[(s, a_)]["bad"] == 0
    base = lambda s, a_: len(ax[(s, a_)]["full"]) >= 2
    sheets = {s for s, _ in ax}
    placed = {s for s in sheets if good(s, "latitude") and good(s, "longitude")}
    before = set(json.loads((S / "placed-cand.json").read_text()))
    lost = before - placed; gained = placed - before
    print(f"minutes accepts: {len(minacc)} crops; sheets placed {len(placed)}/{len(sheets)} (was {len(before)}); gained {len(gained)}, "
          f"of them in the 26 minutes-only sheets {len({s[:8] for s in gained} & A)}; lost {len(lost)}; fault sheets placed {len(placed & fault)}")
    for k, v in report.items():
        print(f"{k}: {len(v)}")
        if "WRONG" in k or "off-target" in k or "lost" in k:
            for x in v:
                print("   ", x)
    print("lost:", sorted(s[:8] for s in lost))
    print("gained:", sorted(s[:8] for s in gained))
    json.dump(sorted(placed), open(S / f"placed-cand-min-{VAR}.json", "w"))
    json.dump([[o["src"], o["crop"], o["sheet"], o["axis"], o["target"], sorted(m)] for o, m in minacc], open(S / "minutes-accepts.json", "w"))

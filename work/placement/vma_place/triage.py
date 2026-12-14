"""Triage cards for one corpus (CORPUS.md "Triage"): one card per sheet of every series, saying what the sheet is and
which parts apply. Version 1 writes today's two chains as rules on the card; `check` asks whether the cards reproduce the
corpus run (same parts, and the typing page exactly where the run used it). A rule changes only after v1 reproduces."""
from __future__ import annotations
import json, re
from collections import Counter
from .paths import W

VERSION = "triage-v1"
FLOOR_1ST = 0.0788                                  # twin-check-325.md (refit v2)

def _half(name):
    m = re.search(r"\((W|E)\)\s*$", name); return f"half {m.group(1)}" if m else "whole"

def _twin_floor(D, placed_names):
    """Floor for the reverse twin by the same rule as the 1st edition's: highest wrong-cell score on placed sheets + 0.005."""
    wrong = [v["score"] for n in placed_names if n in D and D[n]["cands"]["0,0"]["score"] is not None
             for k, v in D[n]["cands"].items() if k != "0,0" and v["score"] is not None]
    return (max(wrong) + 0.005) if wrong else None

def _verdict(c, F):
    sc = {k: v["score"] for k, v in c.items() if v["score"] is not None}; own = sc.get("0,0"); nbs = [k for k in sc if k != "0,0"]
    if own is not None and own >= F and len(nbs) >= 5 and all(own > sc[k] for k in nbs): return "confirm"
    if any(sc[k] >= F and (own is None or sc[k] > own) for k in nbs): return "contradict"
    return "silent"

def cards(runs: dict) -> list[dict]:
    from . import route_325 as RT
    r2 = json.loads((runs["indochine-100k-2nd"] / "routing.json").read_text())
    r1 = json.loads((runs["indochine-100k-1st"] / "routing.json").read_text())
    trial = json.loads((W / "grid-trial-561-v2.json").read_text())["sheets"]
    scout = json.loads((W / "scout-cards-561.json").read_text())
    dfit = json.loads((W / "diagram-fit-561.json").read_text())
    rev = json.loads((W / "twin-check-561.json").read_text())
    links = json.loads((W / "twins-325-561.json").read_text())
    cells = json.loads((W / "cells-325.json").read_text())
    S1 = {v["name"]: v for v in RT.sheets().values()}
    sc1 = json.loads((W / "scout-cards-325.json").read_text()) if (W / "scout-cards-325.json").exists() else {}
    placed2 = {v["sheet"] for v in r2["placed"].values()}
    F2 = _twin_floor(rev, [t["name"] for t in trial if t["sheet"] in placed2])
    out = []
    # 2nd edition: style "ticks"
    for t in trial:
        n, sid = t["name"], t["sheet"]; sc = scout.get(n, {})
        prov = str(sc.get("provisional_edition")) == "True"
        shape = ("odd size" if t["rule"].startswith(("long frame", "scan size")) else _half(n))
        wit = [w for w, ok in (("diagram number", bool(dfit.get(n))), ("printed number", bool(sc.get("number")))) if ok]
        tw = rev.get(n); tv = _verdict(tw["cands"], F2) if (tw and F2) else "no fit"
        out.append(dict(edition="2nd", name=n, sheet=sid, style="ticks", style_source="catalogue series (stand-in for the scout)",
                        shape=shape, provisional=prov, frame_rule=t["rule"], own_print=wit, twin_verdict=tv,
                        lineage={k: sc.get(k) for k in ("survey_kinds", "survey_scales", "years", "updated", "missions")} if sc else None,
                        parts=dict(corners="refined finder", witnesses="ticks, grid ruler, relief, diagram, misfile checks",
                                   cell_rule="trust the catalogue unless contradicted", typing=None)))
    # 1st edition: style "k-labels"
    for n, s in S1.items():
        l = links.get(n, {}); c = cells.get(n, {}); v = c.get("verdict")
        no_cell = s.get("record_nw") is None
        odd = (not no_cell) and (s.get("record_wkm") or 37.5) != 37.5
        shape = "no catalogue cell" if no_cell else "odd size" if odd else _half(n)
        tv = RT.twin_verdict(s) if not no_cell else "no catalogue cell"
        n_ok = sum(1 for a in s["audit"].values() if a.get("ok") and a.get("new"))
        if n_ok < RT.P["checks"]["S3_min_corners"]: typing = "none: to a person (corner check first)"
        elif v in ("fixed", "disagree") or tv in ("confirm", "contradict"): typing = None
        elif v == "odd frame" or no_cell or odd: typing = "frame"
        else: typing = "cell"
        sid1 = next(x["sid"] for x in s["audit"].values()); k = sc1.get(sid1, {})
        out.append(dict(edition="1st", name=n, sheet=sid1, style="k-labels",
                        style_source="read from the margin (scout)" if k.get("style") == "k-labels" else "catalogue series (margin labels not read)",
                        shape=shape, provisional=None, printed_number=k.get("number"), edition_year=k.get("edition_year"),
                        own_print=(["K labels read"] if v in ("fixed", "disagree") else []) + (["printed number"] if k.get("number") else []), cell_reader=v,
                        twin=dict(name=(l.get("twins") or [[None, None]])[0][1], kind=l.get("kind"), name_agrees=l.get("name_agrees")),
                        twin_verdict=tv, lineage={"years": k.get("years"), "survey": k.get("survey_lines"), "edition": k.get("edition_lines")} if k else None,
                        parts=dict(corners="U-Net finder", witnesses="corner-value reader, twin",
                                   cell_rule="must be confirmed (print, or twin above the floor)", typing=typing)))
    return out

def check(cards_: list[dict], runs: dict) -> dict:
    """v1 must reproduce the run: a card sends a sheet to a typing page exactly when the run still rests on that page.
    The run rests on a page when the sheet was typed there and neither the print nor the twin decided the cell first."""
    from . import route_325 as RT
    typed_cell = json.loads((W / "km-type-325/score.json").read_text())["sheets"]
    typed_odd = json.loads((W / "km-type-odd-325/score.json").read_text())["sheets"]
    cells = json.loads((W / "cells-325.json").read_text())
    S1 = {v["name"]: v for v in RT.sheets().values()}
    def actual(n):
        v = cells.get(n, {}).get("verdict")
        decided = v in ("fixed", "disagree") or (S1[n].get("record_nw") is not None and RT.twin_verdict(S1[n]) in ("confirm", "contradict"))
        if n in typed_cell and not decided: return "cell"
        if n in typed_odd and not decided: return "frame"
        return None
    superseded = sorted(n for n in S1 if (n in typed_cell or n in typed_odd) and actual(n) is None)
    norm = lambda t: None if (t or "").startswith("none") else t
    rows = [(c["name"], norm(c["parts"]["typing"]), actual(c["name"])) for c in cards_ if c["edition"] == "1st"]
    untyped = sorted(r[0] for r in rows if r[1] and not r[2] and r[0] not in typed_cell and r[0] not in typed_odd)
    mism = [r for r in rows if r[1] != r[2] and r[0] not in untyped]
    return dict(version=VERSION, cards=len(cards_), by_edition=dict(Counter(c["edition"] for c in cards_)),
                typing_predicted=dict(Counter(r[1] for r in rows)), typing_actual=dict(Counter(r[2] for r in rows)),
                typed_before_the_twin_now_superseded=superseded,
                needs_typing_but_never_typed=untyped, mismatches=mism, reproduces=not mism)

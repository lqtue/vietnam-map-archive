"""Second step of why_off.py: the patch rule (tested in docs/research/blind-test-windows.md) and a draft label for each live public
2nd-edition sheet. Nothing is sent anywhere.
  PYTHONPATH=work/placement:scripts/indochine100k python3 scripts/indochine100k/why_off_labels.py
Run from the vma-indochine root."""
import collections, csv, json
import numpy as np
import blind_mixed as M

B, RT = M.B, M.RT
RW = M.ROOT / "river-check"

def clicked(ann):
    miss = {}
    for f in ("blind-561", "harm-test-325", "blind-print", "blind-mixed", "blind-flags", "blind-neighbours", "blind-windows"):
        for s, v in json.loads((M.ROOT / f / "points.json").read_text())["sheets"].items():
            if s not in ann or len(v["pairs"]) < 2: continue
            pix = np.array([p["pixel"] for p in v["pairs"]], float); lat, lon = np.array([p["modern"] for p in v["pairs"]], float).T
            miss[s] = float(np.median(np.hypot(*(RT.bonne(B.warp(ann[s])(pix)) - RT.bonne(np.c_[lon, lat])).T))), f
    return miss

def half_over(ws):
    """At least 2 windows answer and half or more of them say over 600 m."""
    got = [w for w in ws if w is not None]
    return len(got) >= 2 and 2 * sum(np.hypot(*w) > 600 for w in got) >= len(got)

def main():
    L = json.loads((M.ROOT / "live-compare/live.json").read_text())["2nd"]
    W = json.loads((RW / "windows-all.json").read_text())
    S = {r["sheet"]: r for r in json.loads((RW / "sweep.json").read_text()) if r["ed"] == "2nd"}
    cards = json.loads((M.ROOT / "scout-cards-561.json").read_text())
    miss = clicked(L["ann"]); rows = []
    K = json.loads((M.REPO / "docs/research/survey-checked-561.json").read_text())      # read by eye; overrides the margin reader
    for r in L["rows"]:
        if r["status"] != "public": continue
        s = r["id"]; v = S.get(s); name = v["name"] if v else None
        kinds = set(cards.get(name, {}).get("survey_kinds", []))
        survey = "ground survey" if kinds & M.SURVEY else "no ground survey" if kinds else "not stated"
        survey = "ground survey" if name in K["ground"] else "rough ground work" if name in K["rough_ground"] else survey
        off = v.get("off") if v else None; win = half_over(W.get(s, [])); m = miss.get(s)
        why = [w for w, on in (("no ground survey", survey == "no ground survey"), ("rivers flag it", off is not None and off > 600),
                               ("measured over 600 m", bool(m) and m[0] > 600), ("river patches say far off", win)) if on]
        label = "position warning" if why else "no problem found" if survey == "ground survey" and off is not None and off <= 300 else "not checked"
        rows.append(dict(sheet=s, name=name, label=label, why="; ".join(why), survey=survey, river_m="" if off is None else off,
                         patch_rule="fires" if win else "", clicked_miss_m="" if m is None else round(m[0]), clicked_in="" if m is None else m[1]))
    with open(RW / "labels-2nd.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("live public 2nd-edition sheets:", len(rows), dict(collections.Counter(r["label"] for r in rows)))
    fire = [r for r in rows if r["patch_rule"]]
    print("window rule fires on", len(fire), "| of them by survey:", dict(collections.Counter(r["survey"] for r in fire)),
          "| never clicked:", sum(r["clicked_miss_m"] == "" for r in fire), "| warned by this rule alone:", sum(r["why"] == "river patches say far off" for r in fire))

if __name__ == "__main__":
    main()

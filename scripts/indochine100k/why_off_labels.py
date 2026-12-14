"""Second step of why_off.py (development): the window rule found on clicked sheets, and a draft label for each live public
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
    for f in ("blind-561", "harm-test-325", "blind-print", "blind-mixed", "blind-flags", "blind-neighbours"):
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
    for r in L["rows"]:
        if r["status"] != "public": continue
        s = r["id"]; v = S.get(s); name = v["name"] if v else None
        kinds = set(cards.get(name, {}).get("survey_kinds", []))
        survey = "ground survey" if kinds & M.SURVEY else "no ground survey" if kinds else "not stated"
        off = v.get("off") if v else None; win = half_over(W.get(s, [])); m = miss.get(s)
        why = [w for w, on in (("no ground survey", survey == "no ground survey"), ("rivers flag it", off is not None and off > 600),
                               ("measured over 600 m", bool(m) and m[0] > 600)) if on]
        label = "position warning" if why else "no problem found" if survey == "ground survey" and off is not None and off <= 300 else "not checked"
        rows.append(dict(sheet=s, name=name, label=label, why="; ".join(why), survey=survey, river_m="" if off is None else off,
                         windows_rule_untested="fires" if win else "", clicked_miss_m="" if m is None else round(m[0]), clicked_in="" if m is None else m[1]))
    with open(RW / "labels-2nd.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("live public 2nd-edition sheets:", len(rows), dict(collections.Counter(r["label"] for r in rows)))
    fire = [r for r in rows if r["windows_rule_untested"]]
    print("window rule fires on", len(fire), "| of them by survey:", dict(collections.Counter(r["survey"] for r in fire)),
          "| never clicked:", sum(r["clicked_miss_m"] == "" for r in fire), "| outside every warning:", sum(r["label"] != "position warning" for r in fire))
    for label, keep in (("all clicked", lambda r: True), ("without the sheets the river check flagged", lambda r: r["why"].find("rivers flag") < 0),
                        ("random samples only", lambda r: r["clicked_in"] in ("blind-561", "blind-print"))):
        c = [r for r in rows if r["clicked_miss_m"] != "" and keep(r)]
        bad = [r for r in c if r["clicked_miss_m"] > 600]; good = [r for r in c if r["clicked_miss_m"] <= 300]
        print(f"  {label:44} catches {sum(bool(r['windows_rule_untested']) for r in bad):2} of {len(bad):2} bad, fires on {sum(bool(r['windows_rule_untested']) for r in good)} of {len(good)} good")

if __name__ == "__main__":
    main()

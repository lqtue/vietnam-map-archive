"""Checks of reader v13 (rule: docs/research/km-reader-local-325.md, 'Reader v13'): the v10/v11 checks, unchanged, run on
texts augmented with the tight second read's "<number>K" tokens (work/indochine-100k/km-tight-325.json).
-> work/indochine-100k/km-plant13-325.json. Run once."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).parent; REPO = HERE.parents[1]; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(REPO / "work/placement"))
import km_reader10_325 as V10
VERSION = sys.argv[1] if len(sys.argv) > 1 else "13"
TAG = "" if VERSION == "13" else VERSION[2:]
TIGHT = json.loads((REPO / "work/indochine-100k/km-tight-325.json").read_text())
KLIKE = {"K", "k", "K.", "k."} | set(V10.GL)

import km_reader3_325 as V3
JOINED = re.compile(r"^\.?(\d{1,3}(?:[.,]5)?)(?:[Kk]|[%s])\.?$" % V10.GL)
def _val(s): return float(s.replace(",", "."))
def tokens(boxes):
    out = []
    for b in boxes or []:
        num = b[0].replace(" ", "").lstrip("."); rest = [t.replace(" ", "") for t in b[1:]]
        cand = []
        if any(t.lstrip(".") == num for t in rest) and any(t in KLIKE for t in rest): cand.append(num)
        if VERSION == "13b":
            cand += [m.group(1) for m in (JOINED.match(t) for t in rest) if m]
        for c in cand:
            if VERSION == "13" or V3.on_lattice(_val(c)): out.append(c + "K")
    return out

def rel(p):
    p = Path(p); return str(p.relative_to(REPO)) if p.is_absolute() else str(p)

W = "work/indochine-100k"
AUG = {}
def aug_file(path, keyfn):
    d = json.loads(Path(REPO / path).read_text())
    AUG[str((REPO / path).resolve())] = json.dumps({k: v + tokens(TIGHT.get(keyfn(k))) for k, v in d.items()}, ensure_ascii=False)
aug_file(f"{W}/km-reader-325-ocr-server.json", rel)
for b in ("2", "3", "4"): aug_file(f"{W}/km-read-blind{b}-325/ocr.json", lambda k, b=b: f"{W}/km-read-blind{b}-325/crops/{k}")
aug_file(f"{W}/km-cells-325/gpu/texts-gpu.json", lambda k: f"{W}/km-cells-325/crops/{k[2:]}")
aug_file(f"{W}/km-cells-325/bottom/texts-gpu.json", lambda k: f"{W}/km-cells-325/bottom/crops/{k[2:]}")
_rt, _wt = Path.read_text, Path.write_text
Path.read_text = lambda self, *a, **k: AUG.get(str(self.resolve()), None) or _rt(self, *a, **k)
REDIRECT = {}
def _w(self, data, *a, **k):
    tgt = REDIRECT.get(self.name, self); return _wt(tgt, data, *a, **k)
Path.write_text = _w
import os; os.chdir(REPO)
import km_plant10_325 as P10
REDIRECT["km-plant10-v10-325.json"] = REPO / f"{W}/km-plant13{TAG}-typed-325.json"
P10.run("10")
REDIRECT["km-plant11-325.json"] = REPO / f"{W}/km-plant13{TAG}-sibling-325.json"
import runpy; runpy.run_path(str(HERE / "km_plant11_325.py"), run_name="__main__")
a = json.loads(_rt(REPO / f"{W}/km-plant13{TAG}-typed-325.json")); b = json.loads(_rt(REPO / f"{W}/km-plant13{TAG}-sibling-325.json"))
res = dict(typed_and_run_failures=a["counted_failures"], sibling_swap_plants=b["plants"], fixed_v13=b["v11"], newly_fixed_vs_v10=b["newly_fixed"],
           tight_tokens=sum(len(tokens(v)) for v in TIGHT.values()), verdict="pass" if a["counted_failures"] == 0 and b["plants"] == 0 else "FAIL")
_wt(REPO / f"{W}/km-plant13{TAG}-325.json", json.dumps(res, indent=1, ensure_ascii=False)); print(json.dumps(res, indent=1, ensure_ascii=False))

"""v3 baseline on the series-325 crop set, from the cached reads (no new reading). Needs torch: work/ocr/.venv-train.
Frozen v3 settings: READER=nnlex3 NN_NOWHOLE=1 NN_TAU=3 NN_G=-1 NN_WIN=1.0 (tick-whole-guard.md, flag off).
python3 local_models_325_v3.py -> local-models-325/v3-baseline.json"""
import json
import sys

sys.path.insert(0, "/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k")
from tick_score_v2 import accept_v2  # noqa: E402
import local_models_325 as L  # noqa: E402

TAU, G, WIN = 3.0, -1.0, 1.0


def v3_accepts(rows):
    acc, cache = {}, {}
    for r in rows:
        if r["set"] not in cache:
            cache[r["set"]] = json.loads(L.READS[r["set"]].read_text())
        e = cache[r["set"]][r["crop"]]
        A = []
        for v in r["U"]:
            if abs(v - r["target"]) > WIN + 1e-9:  # window rule, as false_accept.py acc()
                continue
            if accept_v2(e, v, TAU, G, whole=False):
                A.append(v)
        acc[r["crop"]] = A
    return acc


if __name__ == "__main__":
    rows = L.universe(L.crop_set())
    acc = v3_accepts(rows)
    tab, per = L.score(rows, acc)
    print(json.dumps(tab, indent=1))
    fa = [(per[c]["label"], per[c]["accepted"]) for c in per if per[c]["false_accept"]]
    print("false-accept crops:", len(fa), fa)
    print("off-target:", [(r["crop"], r["target"], r["label"]) for r in rows if r["label"] is not None and abs(r["label"] - r["target"]) >= L.TOL])
    L.OUT.mkdir(parents=True, exist_ok=True)
    (L.OUT / "v3-baseline.json").write_text(json.dumps({"table": tab, "per_crop": per}, indent=0, ensure_ascii=False))

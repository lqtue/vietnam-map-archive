"""Test 1 table (no torch). Reads local-models-325/{v3-baseline,paddle-det-rec,paddle-v3-boxes}.json.
Writes local-models-325/test1-rows.json and prints the rows."""
import json

import local_models_325 as L

rows = L.universe(L.crop_set())
base = json.loads((L.OUT / "v3-baseline.json").read_text())["per_crop"]
pad = json.loads((L.OUT / "paddle-det-rec.json").read_text())
pv3 = json.loads((L.OUT / "paddle-v3-boxes.json").read_text())

def fa_list(acc):
    per = L.score(rows, acc)[1]
    return [(r["crop"], r["label"], per[r["crop"]]["accepted"]) for r in rows if per[r["crop"]]["false_accept"]]

result = {}
# 1. v3 on the full crop (baseline, same scorer)
full = {r["crop"]: base[r["crop"]]["accepted"] for r in rows}
result["v3 full crop (baseline)"] = L.score(rows, full)[0]
# 2. PP-OCRv5 det + v3: any box OR the full crop
union = {r["crop"]: sorted(set(full[r["crop"]]) | set(pv3[r["crop"]]["box"])) for r in rows}
result["PP-OCRv5 det + v3 (box OR full)"] = L.score(rows, union)[0]
# 2b. boxes only (what the detector adds)
result["PP-OCRv5 det + v3, boxes only"] = L.score(rows, {c: v["box"] for c, v in pv3.items()})[0]
# 3. PP-OCRv5 rec: free read over the box texts, strict parse, accept if exactly one value
free_box = {}
for r in rows:
    vals = L.free_values([b["rec_text"] for b in pad[r["crop"]]["boxes"]])
    free_box[r["crop"]] = vals if len(vals) == 1 else []
result["PP-OCRv5 rec (free read)"] = L.score(rows, free_box)[0]
# 3b. rec on the full crop only (secondary)
free_full = {r["crop"]: (L.free_values([pad[r["crop"]]["rec_full_text"]]) if L.free_values([pad[r["crop"]]["rec_full_text"]]) else []) for r in rows}
result["PP-OCRv5 rec, full crop (secondary)"] = L.score(rows, free_full)[0]

for k, v in result.items():
    print(f"{k:42s} correct {v['correct']}/{v['labelled']}  FA crops {v['fa_crops']}/{v['scored']} "
          f"(labelled {v['fa_labelled']}, no-label {v['fa_no_label']})  95% UB {v['fa_bound95']:.4f}")
L.OUT.mkdir(exist_ok=True)
(L.OUT / "test1-rows.json").write_text(json.dumps(result, indent=1))
print("free read FA crops:", fa_list(free_box))
print("union FA crops:", fa_list(union))

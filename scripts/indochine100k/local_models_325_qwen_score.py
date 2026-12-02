"""Test 2 scoring (free read, fallback). No torch. Reads local-models-325/qwen-free-{325,calib}.json,
writes local-models-325/test2-rows.json. A free read accepts its parsed value if the strict parser gives one value."""
import json
import sys

sys.path.insert(0, "/Users/airm1/Work/Projects/vma-indochine/scripts/indochine100k")
import local_models_325 as L  # noqa: E402

rows = L.universe(L.crop_set())
raw = json.loads((L.OUT / "qwen-free-325.json").read_text())
acc = {r["crop"]: ([raw[r["crop"]]["parsed"]] if raw[r["crop"]]["parsed"] is not None else []) for r in rows}
tab, per = L.score(rows, acc)
res = {"Qwen3-VL-4B free read (strict parse)": tab}
print(json.dumps(tab, indent=1))
fa = [(r["crop"], r["label"], per[r["crop"]]["accepted"]) for r in rows if per[r["crop"]]["false_accept"]]
print("false-accept crops:", len(fa))
for x in fa:
    print("  ", x)
noparse = sum(1 for c in raw.values() if c["parsed"] is None)
print("unparsed replies:", noparse, "of", len(raw))
secs = [c["secs"] for c in raw.values()]
print("mean s/crop", round(sum(secs) / len(secs), 2))
calib = json.loads((L.OUT / "qwen-free-calib.json").read_text())
cfa = sum(1 for c in calib.values() if c["parsed"] is not None and (c["label"] is None or abs(c["parsed"] - c["label"]) >= L.TOL))
ccor = sum(1 for c in calib.values() if c["label"] is not None and c["parsed"] is not None and abs(c["parsed"] - c["label"]) < L.TOL)
print(f"calibration (series 561, 100 crops): correct {ccor}, crops with a wrong parsed value or a value on a no-label crop {cfa}")
res["calibration_561_100"] = {"correct": ccor, "wrong_or_no_label_parsed": cfa}
(L.OUT / "test2-rows.json").write_text(json.dumps(res, indent=1))

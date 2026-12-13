"""Run the tight second read (ocr_tight_worker.py) on Colab over every crop the v13 checks use.
-> work/indochine-100k/km-tight-325.json  {source path: [[bare number, tight texts...], ...]}"""
import json, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; W = REPO / "work/indochine-100k"
sys.path.insert(0, str(REPO / "work/placement"))
from vma_place.ocr import SETTINGS, COLAB_SETUP
SRC = {"dev": W / "offgrid-325/printkm", "b1": W / "km-read-blind-325/crops", "b2": W / "km-read-blind2-325/crops",
       "b3": W / "km-read-blind3-325/crops", "b4": W / "km-read-blind4-325/crops", "top": W / "km-cells-325/crops",
       "bot": W / "km-cells-325/bottom/crops"}
OUT = W / "km-tight-325.json"; S = "vmatight"
run = lambda *a, **k: subprocess.run(["colab", *a], capture_output=True, text=True, **k)
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp); (tmp / "img").mkdir(); back = {}
    for tag, d in SRC.items():
        for f in sorted(d.glob("*.jpg")):
            n = f"{tag}__{f.name}"; shutil.copy(f, tmp / "img" / n); back[n] = str(f.relative_to(REPO))
    (tmp / "settings.json").write_text(json.dumps(SETTINGS["corner-km-v1"]))
    shutil.copy(REPO / "work/placement/vma_place/ocr_tight_worker.py", tmp / "ocr_tight_worker.py")
    with tarfile.open(tmp / "job.tgz", "w:gz") as t:
        for n in ("img", "settings.json", "ocr_tight_worker.py"): t.add(tmp / n, arcname=n)
    print("crops", len(back), flush=True)
    run("new", "-s", S, "--gpu", "T4", check=True)
    try:
        run("upload", "-s", S, str(tmp / "job.tgz"), "/content/job.tgz", check=True)
        launch = ("import subprocess\nsubprocess.Popen('cd /content && tar xzf job.tgz && (" + COLAB_SETUP +
                  ") > setup.log 2>&1 && nohup python ocr_tight_worker.py settings.json img tight.json gpu > job.log 2>&1', shell=True)\nprint('launched')\n")
        run("exec", "-s", S, "--timeout", "120", input=launch, check=True)
        poll = "import subprocess\nprint(subprocess.run('tail -c 300 /content/job.log', shell=True, capture_output=True, text=True).stdout)\n"
        for _ in range(240):
            time.sleep(30); o = run("exec", "-s", S, "--timeout", "60", input=poll).stdout
            print(o.strip()[-120:], flush=True)
            if "DONE" in o: break
            if "Traceback" in o: raise RuntimeError(o[-1500:])
        run("download", "-s", S, "/content/tight.json", str(tmp / "tight.json"), check=True)
    finally:
        run("stop", "-s", S)
    R = json.loads((tmp / "tight.json").read_text())
    OUT.write_text(json.dumps({back[k]: v for k, v in R.items()}, ensure_ascii=False)); print("saved", len(R))

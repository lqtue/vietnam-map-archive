"""One OCR switch (PACKAGE.md step 3): read(images, settings, device) with device 'cpu' (this Mac) or 'colab' (a T4).
Both run ocr_worker.py with the same frozen settings. Texts are cached per image (sha256 of the bytes + settings name),
so a crop is read once. The Colab path uploads the crops and brings back text only; the VM is stopped after each job.
GPU texts are not identical to CPU texts (tested 12 Dec: same reads on typed crops), so the cache keeps them apart."""
from __future__ import annotations
import hashlib, json, os, shutil, subprocess, tarfile, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "cache" / "ocr"
VENV = Path.home() / "Work/Projects/vietnam-map-archive/work/ocr/.venv-local-vlm/bin/python"
SETTINGS = {  # frozen: the corner-value readers v3-v5 were tested with exactly these
    "corner-km-v1": {"det": "PP-OCRv5_server_det", "rec": "PP-OCRv5_server_rec", "upscale": 3,
                     "autocontrast_sharpen": True, "rotations": [0, 90, 270]},
    "margin-v1": {"det": "PP-OCRv5_mobile_det", "rec": "PP-OCRv5_mobile_rec", "upscale": 1, "rotations": [0], "boxes": True},
    "margin-side-v1": {"det": "PP-OCRv5_mobile_det", "rec": "PP-OCRv5_mobile_rec", "upscale": 1, "rotations": [90, 270]},  # sideways frame labels
}
COLAB_SETUP = ("pip -q install paddlepaddle-gpu==3.3.1 -i https://www.paddlepaddle.org.cn/packages/stable/cu126/ ; "
               "pip -q install paddleocr==3.7.0 paddlex==3.7.2 ; pip -q uninstall -y torch ; "
               "rm -rf /usr/local/lib/python3*/dist-packages/torch")   # the setup that worked on 12 Dec


def _key(p: Path, settings: str, device: str) -> str:
    return f"{settings}.{'gpu' if device == 'colab' else 'cpu'}.{hashlib.sha256(p.read_bytes()).hexdigest()[:20]}"


def read(images: list[Path], settings: str = "corner-km-v1", device: str = "cpu", session: str = "vmaocr") -> dict:
    """Returns {image path: [texts]}. Reads only images not already in the cache."""
    CACHE.mkdir(parents=True, exist_ok=True)
    keys = {p: _key(Path(p), settings, device) for p in images}
    todo = [p for p, k in keys.items() if not (CACHE / f"{k}.json").exists()]
    if todo:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp); (tmp / "img").mkdir()
            for p in todo: shutil.copy(p, tmp / "img" / f"{keys[p]}{Path(p).suffix}")
            (tmp / "settings.json").write_text(json.dumps(SETTINGS[settings]))
            out = tmp / "texts.json"
            if device == "cpu":
                r = subprocess.run([str(VENV), str(HERE / "ocr_worker.py"), str(tmp / "settings.json"), str(tmp / "img"),
                                    str(out), "cpu"], capture_output=True, text=True)
                if r.returncode: raise RuntimeError(r.stderr[-2000:])
            elif device == "colab":
                _colab(tmp, session)
            else:
                raise ValueError(device)
            for f, T in json.loads(out.read_text()).items():
                (CACHE / f"{Path(f).stem}.json").write_text(json.dumps(T, ensure_ascii=False))
    return {str(p): json.loads((CACHE / f"{keys[p]}.json").read_text()) for p in images}


def _colab(tmp: Path, session: str):
    """Upload crops + worker, run on a T4, download texts, stop the VM. Asks nothing: the caller has the person's yes."""
    with tarfile.open(tmp / "job.tgz", "w:gz") as t:
        for n in ("img", "settings.json"): t.add(tmp / n, arcname=n)
        t.add(HERE / "ocr_worker.py", arcname="ocr_worker.py")
    import time
    # every call has a local limit: `colab exec --timeout` once hung for 55 min after the VM had finished
    run = lambda *a, limit=900, **k: subprocess.run(["colab", *a], capture_output=True, text=True, timeout=limit, **k)
    run("new", "-s", session, "--gpu", "T4", check=True)
    try:
        run("upload", "-s", session, str(tmp / "job.tgz"), "/content/job.tgz", check=True)
        launch = ("import subprocess\nsubprocess.Popen('cd /content && tar xzf job.tgz && (" + COLAB_SETUP +
                  ") > setup.log 2>&1 && nohup python ocr_worker.py settings.json img texts.json gpu > job.log 2>&1', "
                  "shell=True)\nprint('launched')\n")
        run("exec", "-s", session, "--timeout", "120", input=launch, check=True)
        poll = "import subprocess\nprint(subprocess.run('tail -c 300 /content/job.log', shell=True, capture_output=True, text=True).stdout)\n"
        deadline = time.time() + 7200                          # up to 2 h on the clock
        while time.time() < deadline:
            time.sleep(30)
            try: o = run("exec", "-s", session, "--timeout", "60", limit=120, input=poll).stdout
            except subprocess.TimeoutExpired: continue         # a stuck poll: ask again
            if "DONE" in o: break
            if "Traceback" in o or "Error" in o: raise RuntimeError(o[-1500:])
        else:
            raise RuntimeError("Colab OCR did not finish in 2 h")
        run("download", "-s", session, "/content/texts.json", str(tmp / "texts.json"), check=True)
    finally:
        run("stop", "-s", session)

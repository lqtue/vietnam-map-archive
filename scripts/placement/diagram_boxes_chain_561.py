#!/usr/bin/env python3
"""Diagram box reads as one stage: diagram_box_ocr_561.py (OCR each box) then diagram_split_561.py (split merged boxes),
run in this process so the tracer sees every read. Both rewrite work/indochine-100k/diagram-box-reads-561.json, so they
are one stage. Starts from scratch: removes the output and its .presplit copy first. Run from the repo root with
work/ocr/.venv-local-vlm: python <this> <name->id json>. Reproduced byte for byte 13 Dec (tools/repro_561.py notes)."""
import runpy, sys
from pathlib import Path
here = Path(__file__).parent; W = Path("work/indochine-100k")
for f in (W / "diagram-box-reads-561.json", W / "diagram-box-reads-561.presplit.json"): f.unlink(missing_ok=True)
ids = sys.argv[1]
sys.argv = [str(here / "diagram_box_ocr_561.py"), ids]; runpy.run_path(sys.argv[0], run_name="__main__")
sys.argv = [str(here / "diagram_split_561.py")]; runpy.run_path(sys.argv[0], run_name="__main__")

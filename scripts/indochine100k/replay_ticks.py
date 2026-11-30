"""Re-read the saved tick crops with the current local reader. No network.

python3 replay_ticks.py <attempts.csv> [axis]   (crops sit beside the csv)
Counts a read as accepted only within 0.015 grade of the expected tick value,
the same rule the audit uses."""
import csv
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

from tick_reader import read_grade

src = Path(sys.argv[1])
axis = sys.argv[2] if len(sys.argv) > 2 else None
n = Counter()
for r in csv.DictReader(src.open()):
    if not r["crop"] or (axis and r["axis"] != axis):
        continue
    v = read_grade(Image.open(src.parent / "crops" / r["crop"]), r["axis"])
    key = "empty" if v is None else "accepted" if abs(v - float(r["target"])) <= 0.015 else "rejected"
    n[r["axis"], key] += 1
for k in sorted(n):
    print(*k, n[k])

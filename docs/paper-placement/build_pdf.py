"""Build the EarthArXiv PDF from draft.md: cover statement + ORCID, captions folded into figures.
python3 build_pdf.py -> build/paper.pdf (git-ignored; needs pandoc + tectonic and figures/ from figs_placement.py)."""
import re, pathlib, subprocess
H = pathlib.Path(__file__).parent; B = H / "build"; B.mkdir(exist_ok=True)
src = (H / "draft.md").read_text()
title = re.search(r"^# (.+)$", src, re.M).group(1)
body = "## Abstract" + src.split("## Abstract", 1)[1]
body = re.sub(r"!\[Figure \d+\]\(([^)]+)\)\s*\n\s*\n\*Figure \d+\.\s*(.*?)\*\s*\n",
              lambda m: f"![{' '.join(m.group(2).split())}]({m.group(1)})\n\n", body, flags=re.S)
head = f"""---
title: "{title}"
author: "Lê Quang Tuệ — Vietnam Map Archive (maparchive.vn) — ORCID: https://orcid.org/0009-0006-5863-6011"
date: "Preprint, December 2026"
geometry: margin=2.3cm
fontsize: 10.5pt
mainfont: "Times New Roman"
header-includes: |
  \\usepackage{{fancyhdr}}\\pagestyle{{fancy}}\\fancyhead[L]{{\\footnotesize Non-peer-reviewed preprint submitted to EarthArXiv}}\\fancyhead[R]{{\\footnotesize Lê, Human-in-the-loop georeferencing of the Indochina 1:100,000 series}}
  \\usepackage{{xurl}}
  \\usepackage{{float}}\\floatplacement{{figure}}{{H}}
---

**This is a non-peer-reviewed preprint submitted to EarthArXiv.** It has not been submitted to a journal.

"""
(B / "paper.md").write_text(head + body)
link = B / "figures"
if not link.exists(): link.symlink_to(H / "figures")
subprocess.run(["pandoc", "paper.md", "-o", "paper.pdf", "--pdf-engine=tectonic", "-V", "colorlinks=true"], cwd=B, check=True)
assert not re.search(r"^#+ ", subprocess.run(["pdftotext", "paper.pdf", "-"], cwd=B, capture_output=True, text=True).stdout, re.M), "raw heading in PDF"
print(B / "paper.pdf")

# Supplement: same engine, its own PDF (build/supplement.pdf)
sup = (H / "supplement.md").read_text()
st = re.search(r"^# (.+)$", sup, re.M).group(1)
(B / "supplement.md").write_text(f"""---
title: "{st}"
author: "Lê Quang Tuệ — Vietnam Map Archive"
geometry: margin=2.3cm
fontsize: 10.5pt
mainfont: "Times New Roman"
---

""" + sup.split("\n", 1)[1])
subprocess.run(["pandoc", "supplement.md", "-o", "supplement.pdf", "--pdf-engine=tectonic", "-V", "colorlinks=true"], cwd=B, check=True)

# Tick harvest: how often the edge-read code finds and reads a printed tick

Written before the run.

PREDICTION: at least 60% of sheets get at least 2 accepted ticks per axis (what the audit needs).

KILL LINE: under 30% of sheets means the crop/tick-finding stage, not the OCR, is the main problem. Stop tuning OCR and report.

Note: read_printed stops at the first failed tick of a pair, so the attempts are what the audit
would try, not every tick on every sheet.

# Position warnings on maparchive.vn (15 December 2026, Tuệ's yes)

117 public 2nd-edition sheets got a second paragraph in `maps.description`, starting "Position warning:". It shows on the
sheet page and in the map view's info panel. No map was moved. All 117 were read back as written; two live pages checked.

Reasons, from `why_off_labels.py`: printed source note with no ground survey; river check or patch rule; hand-checked
points over 600 m. Before writing, all 108 "no ground survey" notes were read by eye; 12 were wrong or unsure and lost
that reason (`survey-checked-561.json`).

Undo and the old texts: `~/Work/Projects/vma-snapshots/261215-position-warnings/` (`warn.py --undo`, `before.json`).

Not done: the 1st edition; a "not checked" label on the other sheets.

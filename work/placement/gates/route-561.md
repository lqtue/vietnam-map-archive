# Gate: route-561 (2nd edition, packaged run) — written 12 Dec 2026 before the packaged run

The packaged run places the sheets the frozen flagger (run 7) leaves unflagged, from the automatic chain
(automatic corners, catalogue cell, recorded frame, pooled +514 / -27 m, 9 points, thin-plate spline), and routes every
flagged sheet to a person with its reasons. Nothing goes live.

Checks (all from the run's own outputs; in-sample, so they test the packaging, not the flagger's accuracy):
- (a) every placed (unflagged) sheet lies within 50 m of its published position at the four corners and the centre;
- (b) all 7 misfiled 2nd-edition sheets are routed to a person;
- (c) every sheet a person fixed by hand is either routed, or placed within 50 m (follows from a);
- (d) on the blind-test sheets that are placed, no sheet's blind error changes by more than 5 m from the published one;
- (e) `vma-place verify` reproduces the gate.
Pass = (a)-(e). Report: sheets placed, sheets routed, reasons. The honest accuracy of the routing is the held-out CV
figure (19 of 21), not this gate.

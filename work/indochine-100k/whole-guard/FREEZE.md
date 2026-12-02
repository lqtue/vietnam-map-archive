Frozen 2026-12-02 before any flag-on read of gate 3 or series 325.
Params: top 0.0, bot 2.2, side 0.5, right 1.5, thr 140, max_ink 0.03 (x h^2).
Rule as written in whole_guard_tune.py: zero false accepts on validation (all integers within 1.0 grade; label and erased
crops) and gates 1-2; then most whole-grade-only labels read on gates 1+2. That picked max_ink 0.1 (18 of 24). Amended
before freezing, after looking at ink margins on the attack crops (whole_guard_margin.py): at 0.1 a chain without a
detected second line sat at 242 px against a limit of 240, so max_ink is capped at 0.03 (4x margin or more on the
attack crops with cover and no second line, except val 6e9b..._R_latitude_21.0 chain 3: 68 against 52). Among points with
max_ink 0.03, region ties went to the larger region (top 0, bot 2.2), then side 0.5 / right 1.5 / thr 140 (17 of 24).
Recorded on gates 1+2 at the frozen point: 17 of 24 whole-grade-only labels correct, 0 false accepts.

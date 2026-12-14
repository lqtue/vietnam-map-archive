"""One vocabulary for why a sheet goes to a person (UNIFY.md phase B). Both editions write the same stages.

The stages come in this order; a stopped sheet is filed under the first stage that stopped it, and keeps every
old signal string, unchanged, under `signals`."""
from __future__ import annotations

STAGES = ["catalogue size", "corner check", "frame checks", "cell checks"]
# the leading token of a signal string -> the common stage. "catalogue size" has no signal today (the 2nd edition
# refuses draft and odd-size catalogue sheets upstream); a series that writes one adds its token here.
STAGE_OF = {"S3": "corner check",
            "S6": "frame checks", "S16": "frame checks", "S10": "frame checks", "S11b": "frame checks", "S14": "frame checks",
            "S7": "cell checks", "S12": "cell checks", "S13": "cell checks", "S15": "cell checks",
            "S17": "cell checks"}      # S17 no frame of its own (1st edition, 0.5.0): the frame is the cell step's output (S16 = 2nd edition hand list)
HOW = {None: "automatic", "twin confirms": "twin cell", "typed by a person": "typed cell",
       "frame typed by a person": "typed frame"}


def to_person(signals: list[str]) -> dict:
    stages = {STAGE_OF[s.split()[0]] for s in signals}
    return {"stage": min(stages, key=STAGES.index), "signals": list(signals)}


def how(cell: str | None) -> str:
    """How a placed sheet got its cell: the 1st edition's `cell` field decides; no field means automatic."""
    return HOW[cell]

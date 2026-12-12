"""Corner-km reader v4 = v3 + one rule: a corner whose two axes resolve to the same number declines
(one token cannot serve both axes; the Ban Sot (E) plant in the GPU test). Frozen 12 Dec."""
import km_reader3_325 as V3
from km_reader3_325 import sheet, odd_frame, numbers, bare  # noqa: F401  (sheet rule unchanged)

def decide(texts, expect):
    v, res = V3.decide(texts, expect)
    if res[0] is not None and res[0] == res[1]:
        return "decline", [None, None]
    return v, res

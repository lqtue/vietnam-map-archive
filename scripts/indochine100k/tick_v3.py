"""v3: flatten the paper and deepen faint ink before anything else, so faint type is located whole.

tick_locate takes ink as gray < 140. Some plates print a light thin face at about 150-190, so its glyphs break
into fragments (`115G10'` found as `10`) or vanish. enhance() divides out the local paper tone (median over a
wide window) and scales the ink depth by GAIN, so a faint stroke 50 levels below its paper lands under 140 and
noise 15 levels below stays well above it. Weights, chains and scoring are v2's; only the pixels change.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

GAIN, WIN = 2.0, 121


def enhance(g):
    g = g.astype(np.float32)
    small = ndi.median_filter(g[::4, ::4], size=max(3, WIN // 4))  # paper tone, at 1/4 scale for speed
    bg = np.kron(small, np.ones((4, 4), np.float32))[:g.shape[0], :g.shape[1]]
    depth = np.clip(bg - g, 0, None)
    return np.clip(255 - GAIN * depth, 0, 255).astype(np.uint8)


def enhance_im(im):
    return Image.fromarray(enhance(np.array(im.convert("L"))))


def read_lex_v3(im, axis, net):
    from tick_score_v2 import read_lex_v2
    return read_lex_v2(enhance_im(im), axis, net)

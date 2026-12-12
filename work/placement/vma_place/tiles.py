"""One tile fetcher, seen from the package (PACKAGE.md step 2).

Every script fetches through vma_core.iiif, which writes one line per request when VMA_TILE_LOG is set (stage.py sets it
per stage) and reads one shared cache when VMA_TILE_CACHE is set. This module reads those logs:

  summary(log)        crops asked, tiles from cache, tiles fetched, failures, info.json fetched
  plan(log or crops)  the dry run: the tiles each crop needs and how many are not in the cache, computed from info.json
                      on disk only; it fetches nothing (an unknown info.json is counted, not fetched)"""
from __future__ import annotations
import hashlib, json, math, os, sys
from collections import Counter
from pathlib import Path

DEFAULT_CACHE = Path(__file__).resolve().parents[3] / ".tile_cache" / "ocr"   # vma-indochine's cache, the shared one


def cache_dir() -> Path:
    return Path(os.environ.get("VMA_TILE_CACHE") or DEFAULT_CACHE)


def _lines(log: Path):
    if not Path(log).exists(): return
    for ln in Path(log).read_text().splitlines():
        if ln.strip(): yield ln.split("\t")


def summary(log: Path) -> dict:
    c = Counter((f[0], f[1]) for f in _lines(log))
    tiles = {f[2] for f in _lines(log) if f[0] == "tile"}
    return {"crops": c[("crop", "hit")] + c[("crop", "miss")], "crops_from_cache": c[("crop", "hit")],
            "tiles_from_cache": c[("tile", "hit")], "requests": c[("tile", "net")] + c[("region", "net")] + c[("info", "net")],
            "failed": c[("tile", "fail")] + c[("region", "fail")], "distinct_tiles": len(tiles)}


def _info(base: str, cache: Path):
    p = cache / f"info_{hashlib.md5(base.encode()).hexdigest()}.json"
    return json.loads(p.read_text()) if p.exists() else None


def _tiles_for(info: dict, base: str, x: int, y: int, w: int, h: int, size: int, quality: str) -> list[str]:
    """Same tiles as vma_core.iiif.fetch_crop_level0 asks for first (its first scale factor)."""
    factors = sorted(info.get("scale_factors") or [1]); sf = factors[0]
    for f in factors:
        if w / f >= size: sf = f
        else: break
    ts, W, H = info.get("tile_size", 256), info["width"], info["height"]
    step = ts * sf; x0, y0 = (x // step) * step, (y // step) * step
    out = []
    for ty in range(y0, min(y + h, H), step):
        for tx in range(x0, min(x + w, W), step):
            tw, th = min(step, W - tx), min(step, H - ty)
            out.append(f"{base}/{tx},{ty},{tw},{th}/{math.ceil(tw / sf):d},{math.ceil(th / sf):d}/0/{quality}.jpg")
    return out


def plan(crops: list[tuple], cache: Path | None = None, crop_cache: bool = True) -> dict:
    """crops: (base, x, y, w, h, size, quality). Counts what a run would fetch; fetches nothing.
    crop_cache=False for direct tile assemblies (fetch_crop_level0), which never read the crop cache."""
    cache = cache or cache_dir()
    need, unknown, from_crop_cache = set(), set(), 0
    for base, x, y, w, h, size, quality in crops:
        x, y, w, h = int(x), int(y), int(w), int(h)
        sp = str(size); n = int(sp.strip("!").split(",")[0])
        sp = sp if ("," in sp) else f"{n},"
        region = f"{base}/{x},{y},{w},{h}/{sp}/0/{quality}.jpg"
        if crop_cache and (cache / f"{hashlib.md5(region.encode()).hexdigest()}.jpg").exists():
            from_crop_cache += 1; continue
        info = _info(base, cache)
        if info is None: unknown.add(base); continue
        need.update(_tiles_for(info, base, x, y, w, h, n, quality))
    cached = {u for u in need if (cache / f"l0_{hashlib.md5(u.encode()).hexdigest()}.jpg").exists()}
    return {"crops": len(crops), "crops_from_cache": from_crop_cache, "tiles_needed": len(need),
            "tiles_in_cache": len(cached), "requests": len(need - cached) + len(unknown), "info_unknown": len(unknown),
            "tile_urls": sorted(need)}


def crops_from_log(log: Path) -> list[tuple]:
    """Tile assemblies a run asked for ('asm' lines): what a dry run of the same crops would need."""
    return [tuple(f[2:9]) for f in _lines(log) if f[0] == "asm"]


def union(logs: dict[str, Path]) -> dict:
    """Per stage and across stages: distinct tiles each stage touched, and how many two stages share."""
    per = {s: {f[2] for f in _lines(p) if f[0] == "tile"} for s, p in logs.items()}
    allt = set().union(*per.values()) if per else set()
    return {"per_stage": {s: len(t) for s, t in per.items()}, "union": len(allt),
            "shared": sum(len(t) for t in per.values()) - len(allt)}


if __name__ == "__main__":
    print(json.dumps({k: v for k, v in plan(crops_from_log(Path(sys.argv[1])), crop_cache=False).items() if k != "tile_urls"}))

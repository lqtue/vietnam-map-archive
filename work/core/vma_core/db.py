"""Database access: config, transport and the tables the pipelines read and write.

Two transports, picked per call:

* **Worker mode** — when VMA_API_URL and VMA_WORKER_KEY are set (the worker
  exports both into every job it runs), writes go to /api/pipeline/results with
  the worker token. The machine holds no database credentials.
* **Direct mode** — otherwise, PostgREST with SUPABASE_SERVICE_KEY, as before.
  This is what the analysis-only subcommands (clean, join_labels, eval) still
  use when run by hand on a trusted machine.

Moved verbatim from `work/ocr/scripts/supabase_client.py`, which is now a
re-export shim. The OCR-table functions (upsert_ocr_extractions, label pins,
triage) still live here until they move to `work/ocr`; the transport helpers
(`_load_config`, `_api_config`, `_post_results`, `_headers`) are the part
segmentation and analysis scripts reuse.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

import requests

from .paths import ENV_FILE


def _load_config() -> tuple[str, str]:
    """Return (supabase_url, service_key) from .env at repo root."""
    try:
        from dotenv import load_dotenv
        load_dotenv(ENV_FILE)
    except ImportError:
        pass
    url = os.environ.get("PUBLIC_SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    if not url or not key:
        raise EnvironmentError(
            "Set PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_KEY in .env"
        )
    return url, key


_CHUNK_SIZE = 50  # rows per request — avoids PostgREST payload limits

# Conflict columns match the unique index ocr_extractions_upsert_key (mig 077).
# global_xi/global_yi are generated `round(global_x/y)` columns that exist only
# so this list can name them: PostgREST cannot use an expression index here.
# Keep in step with the index and with `onConflict` in
# src/routes/api/pipeline/results/+server.ts — three declarations of one key,
# in three languages, is the price of the write path being reachable from all
# three.
_CONFLICT_COLS = "map_id,run_id,tile_x,tile_y,text,global_xi,global_yi"


def _api_config() -> tuple[str, str] | None:
    """(api_url, worker_key) when this process should write through the API."""
    try:
        from dotenv import load_dotenv
        load_dotenv(ENV_FILE)
    except ImportError:
        pass
    url = os.environ.get("VMA_API_URL", "").rstrip("/")
    key = os.environ.get("VMA_WORKER_KEY", "")
    return (url, key) if url and key else None


def _post_results(payload: dict[str, Any]) -> dict[str, Any]:
    """POST one bundle to /api/pipeline/results. Caller has checked _api_config()."""
    url, key = _api_config()  # type: ignore[misc]
    job_id = os.environ.get("VMA_JOB_ID")
    if not job_id:
        raise RuntimeError("VMA_JOB_ID is required when reporting worker results")
    payload = {**payload, "job_id": job_id}
    resp = requests.post(
        f"{url}/api/pipeline/results",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        data=json.dumps(payload),
        timeout=60,
    )
    if not resp.ok:
        raise requests.HTTPError(f"{resp.status_code} results: {resp.text[:400]}", response=resp)
    return resp.json()


def _headers(key: str) -> dict[str, str]:
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates,return=minimal",
    }


def check_write_complete(intended: int, present: int, map_id: str, run_id: str) -> None:
    """Raise unless the database now holds at least as many rows as were sent.

    The chunk loop below posts 50 rows per request and is **not** transactional,
    so chunk 4 of 7 failing leaves the first 150 rows in place and raises. A
    retry re-upserts everything and heals it, because the upsert is idempotent —
    but once `max_attempts` is spent, a partial run sits in `ocr_labels`
    with nothing marking it partial. The stage no longer claims otherwise (a
    failed job reads as `idle`, not `ocr_done`), yet the rows themselves look
    exactly like a complete run.

    Preventing that needs a transaction the REST API will not give us. Knowing
    about it needs one number, which is this. `present > intended` is not a
    fault: a previous attempt of the same run_id may have written rows this one
    deduped away.
    """
    if present < intended:
        raise RuntimeError(
            f"partial write: sent {intended} rows for run {run_id!r} on map {map_id}, "
            f"but only {present} are in ocr_labels. The upsert is idempotent — "
            f"re-run the same run_id to finish it."
        )


# ── Copies from earlier runs ───────────────────────────────────────────────
# Mirrors src/lib/core/ocr/sameSpot.ts; keep the two in step (test_core.py and
# tests/ocr-same-spot.spec.ts pin the same cases). The unique key carries
# run_id, so before this every re-run stored every word again: 811 copies of
# the same word at the same spot by Dec 2026, rejected one by one in review.
SAME_SPOT_IOU = 0.2


def compact_text(s: str | None) -> str:
    """Lower case, no accents, letters and digits only: 'Hồ Hoàn Kiếm' -> 'hohoankiem'."""
    import unicodedata
    t = unicodedata.normalize("NFD", (s or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d")
    return "".join(c for c in t if c.isascii() and c.isalnum())


def _box(r: dict[str, Any]) -> tuple[float, float, float, float]:
    x, y = float(r["global_x"]), float(r["global_y"])
    return (x, y, x + float(r.get("global_w") or 0), y + float(r.get("global_h") or 0))


def same_spot(a: tuple, b: tuple) -> bool:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    if union > 0 and inter / union > SAME_SPOT_IOU:
        return True
    dx = (a[0] + a[2]) / 2 - (b[0] + b[2]) / 2
    dy = (a[1] + a[3]) / 2 - (b[1] + b[3]) / 2
    side = max(a[2] - a[0], a[3] - a[1], b[2] - b[0], b[3] - b[1], 20)
    return (dx * dx + dy * dy) ** 0.5 < 0.5 * side


def is_copy(row: dict[str, Any], stored: list[dict[str, Any]]) -> bool:
    """True when another run already holds this text (folded) at this spot."""
    t = compact_text(row.get("text"))
    if not t:
        return False
    box = _box(row)
    return any(
        s.get("run_id") != row.get("run_id")
        and (compact_text(s.get("text")) == t or compact_text(s.get("text_corrected")) == t)
        and same_spot(box, _box(s))
        for s in stored
    )


def upsert_ocr_extractions(map_id: str, run_id: str, rows: list[dict[str, Any]]) -> int:
    """Upsert a batch of extraction rows into ocr_labels.

    Each row should have: tile_x, tile_y, tile_w, tile_h, category, text,
    confidence, global_x, global_y, global_w, global_h, rotation_deg, notes,
    model, prompt.

    Returns number of rows upserted.
    """
    if not rows:
        return 0

    payload = [
        {**row, "map_id": map_id, "run_id": run_id}
        for row in rows
    ]

    # Strip null bytes from all string fields — PostgreSQL rejects \u0000 in text columns
    for row in payload:
        for field in ("text", "notes", "category", "model", "prompt"):
            if isinstance(row.get(field), str):
                row[field] = row[field].replace("\x00", "")

    # Deduplicate on the unique key, so a single request cannot conflict with
    # itself ("ON CONFLICT DO UPDATE command cannot affect row a second time").
    #
    # Until migration 077 the key was (map_id, run_id, tile_x, tile_y, text) and
    # this loop silently threw away every label that shared text with another in
    # the same tile — 18 of the 337 rows (5.3%) of a two-pass merge on the 1882
    # sheet, because `merge` keys each row to the *winning pass's* tile origin
    # and so concentrates labels from all over the sheet onto one origin. Eight
    # distinct "Rue" labels became one. It returned the post-dedup count, so
    # nothing downstream could see the loss.
    #
    # With the box's rounded corner in the key, what survives here is a true
    # duplicate: same text, same tile, same position. Those are worth dropping —
    # but never silently.
    def _key(row: dict[str, Any]) -> tuple:
        return (row["map_id"], row["run_id"], row["tile_x"], row["tile_y"], row["text"],
                round(float(row["global_x"])), round(float(row["global_y"])))

    seen: set[tuple] = set()
    deduped_payload: list[dict[str, Any]] = []
    for row in payload:
        key_tuple = _key(row)
        if key_tuple not in seen:
            seen.add(key_tuple)
            deduped_payload.append(row)
    dropped = len(payload) - len(deduped_payload)
    if dropped:
        print(f"  note: {dropped} of {len(payload)} rows are exact duplicates "
              f"(same text, tile and position) and were collapsed")
    payload = deduped_payload

    api = _api_config()
    if api:
        # Count what the *database* accepted, not what we posted. The route
        # returns the upsert's own count, so a chunk that lands short says so
        # here rather than at the next person to look at the sheet.
        # The route skips copies of other runs' readings (sameSpot.ts) and
        # counts them as handled, so they do not trip the completeness check.
        accepted = 0
        copies = 0
        for i in range(0, len(payload), _CHUNK_SIZE):
            chunk = payload[i : i + _CHUNK_SIZE]
            out = _post_results({"extractions": chunk})
            got = out.get("extractions")
            accepted += int(got) if isinstance(got, int) else len(chunk)
            copies += int(out.get("extractions_copies_skipped") or 0)
        if copies:
            print(f"  note: {copies} rows repeat another run's reading at the same spot; not stored")
        check_write_complete(len(payload), accepted, map_id, run_id)
        return accepted

    url, key = _load_config()
    stored = [r for r in fetch_ocr_extractions(map_id) if r.get("run_id") != run_id]
    kept = [r for r in payload if not is_copy(r, stored)]
    if len(kept) < len(payload):
        print(f"  note: {len(payload) - len(kept)} rows repeat another run's reading "
              f"at the same spot; not stored")
    payload = kept
    if not payload:
        return 0
    # PostgREST requires on_conflict param to resolve conflicts on non-PK unique indexes
    endpoint = f"{url}/rest/v1/ocr_labels?on_conflict={_CONFLICT_COLS}"
    total = 0
    for i in range(0, len(payload), _CHUNK_SIZE):
        chunk = payload[i : i + _CHUNK_SIZE]
        resp = requests.post(
            endpoint,
            headers=_headers(key),
            data=json.dumps(chunk),
            timeout=30,
        )
        if not resp.ok:
            raise requests.HTTPError(
                f"{resp.status_code} chunk {i//50}: {resp.text[:400]}",
                response=resp,
            )
        total += len(chunk)

    # This path has the service key, so ask the table how many rows it really
    # holds for the run rather than trusting the loop's own arithmetic.
    count = requests.get(
        f"{url}/rest/v1/ocr_labels",
        headers={**_headers(key), "Prefer": "count=exact", "Range": "0-0"},
        params={"map_id": f"eq.{map_id}", "run_id": f"eq.{run_id}", "select": "id"},
        timeout=30,
    )
    if count.ok and "/" in (count.headers.get("content-range") or ""):
        present = int(count.headers["content-range"].rsplit("/", 1)[1])
        check_write_complete(len(payload), present, map_id, run_id)

    return total

PAGE = 1000    # PostgREST's default ceiling, and its maximum without server config


def fetch_ocr_extractions(map_id: str, run_id: str | None = None) -> list[dict[str, Any]]:
    """Fetch extractions for a map (and optionally a specific run).

    **Paged, because one response is not the sheet.** PostgREST caps a request
    at 1,000 rows and says so only in the `content-range` header, so an
    unpaged read of a dense sheet returns a truncated list that looks exactly
    like a complete one. Measured 2026-09-19 against production: 4 of the 22
    sheets with extractions are over the cap, the 1942 Plan de Saigon-Cho Lon
    at 4,287 rows, so this silently dropped 77% of that sheet to every caller —
    the label join, the furniture mask and the water seeds alike.
    """
    url, key = _load_config()
    endpoint = f"{url}/rest/v1/ocr_labels?map_id=eq.{map_id}"
    if run_id:
        endpoint += f"&run_id=eq.{run_id}"

    # Use a simpler set of headers for GET, no Prefer requested
    headers = {
        "apikey": key,
        "Authorization": f"Bearer {key}",
    }

    data: list[dict[str, Any]] = []
    while True:
        resp = requests.get(f"{endpoint}&limit={PAGE}&offset={len(data)}",
                            headers=headers, timeout=30)
        if not resp.ok:
            raise requests.HTTPError(f"{resp.status_code} fetch failed: {resp.text}", response=resp)
        page = resp.json()
        data += page
        if len(page) < PAGE:
            break
    # Normalize DB fields to match what ocr.py expects internally
    # DB has (global_x, global_y, global_w, global_h)
    for row in data:
        row["global_bbox"] = (row["global_x"], row["global_y"], row["global_w"], row["global_h"])
    
    return data


def fetch_footprints(map_id: str) -> list[dict[str, Any]]:
    """Fetch footprints polygons for a map (for the label join)."""
    url, key = _load_config()
    endpoint = (
        f"{url}/rest/v1/footprints?map_id=eq.{map_id}"
        "&select=id,pixel_polygon,feature_type,category,name,run_id,created_at,review_status"
    )
    resp = requests.get(
        endpoint,
        headers={"apikey": key, "Authorization": f"Bearer {key}"},
        timeout=30,
    )
    if not resp.ok:
        raise requests.HTTPError(f"{resp.status_code} footprints fetch failed: {resp.text}", response=resp)
    return resp.json()


def link_extractions_to_footprints(assignments: dict[str, str]) -> int:
    """Write footprint_id back to ocr_labels (migration 050).

    assignments = {extraction_id: footprint_id}. Grouped by footprint so a whole
    building's labels update in one PATCH — one request per distinct footprint.
    """
    if not assignments:
        return 0

    url, key = _load_config()
    by_footprint: dict[str, list[str]] = {}
    for ext_id, fp_id in assignments.items():
        by_footprint.setdefault(fp_id, []).append(ext_id)

    total = 0
    for fp_id, ext_ids in by_footprint.items():
        for i in range(0, len(ext_ids), _CHUNK_SIZE):
            chunk = ext_ids[i : i + _CHUNK_SIZE]
            id_list = ",".join(chunk)
            resp = requests.patch(
                f"{url}/rest/v1/ocr_labels?id=in.({id_list})",
                headers=_headers(key),
                data=json.dumps({"footprint_id": fp_id}),
                timeout=30,
            )
            if not resp.ok:
                raise requests.HTTPError(f"{resp.status_code} link failed: {resp.text[:400]}", response=resp)
            total += len(chunk)

    return total


def save_triage_regions(map_id: str, regions: list[dict[str, Any]],
                        neatline: list[int] | None = None) -> int:
    """Write the layout pass into maps.triage.regions.

    Same two transports as every other write here: through /api/pipeline/results
    when the process holds worker credentials (which is the normal case — the
    worker deliberately has no database key), and straight at PostgREST with the
    service key when someone runs the script by hand.

    Merges rather than replaces the triage object, because the neatline and the
    tile grid beside it belong to whoever drew them.
    """
    body: dict[str, Any] = {"map_id": map_id, "triage_regions": regions}
    if neatline:
        body["triage_neatline"] = neatline

    api = _api_config()
    if api:
        out = _post_results(body)
        return int(out.get("regions", len(regions)))

    url, key = _load_config()
    cur = requests.get(
        f"{url}/rest/v1/maps",
        headers=_headers(key),
        params={"id": f"eq.{map_id}", "select": "triage"},
        timeout=30,
    )
    cur.raise_for_status()
    rows = cur.json()
    if not rows:
        raise SystemExit(f"No map {map_id}")
    triage = rows[0].get("triage") or {}
    # Same rule as /api/pipeline/results: a region a person put there survives a
    # re-run. Only the model's own proposals are replaced.
    kept = [r for r in (triage.get("regions") or []) if r.get("source") == "human"]
    triage["regions"] = kept + regions
    triage["regions_at"] = datetime.now(timezone.utc).isoformat()
    # A human-drawn crop is never overwritten by the model's.
    if neatline and triage.get("neatline_src") != "human":
        triage["neatline"] = neatline
        triage["neatline_src"] = "main_map"
    resp = requests.patch(
        f"{url}/rest/v1/maps",
        headers=_headers(key),
        params={"id": f"eq.{map_id}"},
        data=json.dumps({"triage": triage}),
        timeout=30,
    )
    resp.raise_for_status()
    return len(regions)


def save_triage_grid(map_id: str, grid: dict[str, Any]) -> None:
    """Write the sheet's printed reference grid into maps.triage.grid.

    Merged into the triage object rather than replacing it, for the same reason
    the regions are: the neatline and tile grid beside it belong to whoever drew
    them.
    """
    api = _api_config()
    if api:
        _post_results({"map_id": map_id, "triage_grid": grid})
        return

    url, key = _load_config()
    cur = requests.get(
        f"{url}/rest/v1/maps",
        headers=_headers(key),
        params={"id": f"eq.{map_id}", "select": "triage"},
        timeout=30,
    )
    cur.raise_for_status()
    rows = cur.json()
    if not rows:
        raise SystemExit(f"No map {map_id}")
    triage = rows[0].get("triage") or {}
    triage["grid"] = grid
    triage["grid_at"] = datetime.now(timezone.utc).isoformat()
    resp = requests.patch(
        f"{url}/rest/v1/maps",
        headers=_headers(key),
        params={"id": f"eq.{map_id}"},
        data=json.dumps({"triage": triage}),
        timeout=30,
    )
    resp.raise_for_status()


def fetch_triage_grid(map_id: str) -> dict[str, Any] | None:
    """The sheet's printed reference grid out of maps.triage.grid, or None.

    Read side of `save_triage_grid`. Service key only — the analysis commands
    that need a grid are hand-run, not worker jobs, so there is no route for it.
    """
    url, key = _load_config()
    resp = requests.get(
        f"{url}/rest/v1/maps",
        headers=_headers(key),
        params={"id": f"eq.{map_id}", "select": "triage"},
        timeout=30,
    )
    resp.raise_for_status()
    rows = resp.json()
    grid = ((rows[0].get("triage") or {}) if rows else {}).get("grid")
    if not grid or not grid.get("bbox") or not grid.get("rows") or not grid.get("columns"):
        return None
    return grid


def fetch_triage_regions(map_id: str, categories: list[str]) -> list[tuple[int, int, int, int]]:
    """The layout regions of the given categories, as source-pixel rectangles.

    Read side of `save_triage_regions`. A sheet prints more than one of most
    things — the 1942 Saigon-Cho Lon sheet has two `legend` blocks — so this
    returns every match, in reading order (top to bottom, then left to right),
    which is what makes a block index stable between runs.

    Service key only, like `fetch_triage_grid`: the passes that need these are
    hand-run, not worker jobs.
    """
    url, key = _load_config()
    resp = requests.get(
        f"{url}/rest/v1/maps",
        headers=_headers(key),
        params={"id": f"eq.{map_id}", "select": "triage"},
        timeout=30,
    )
    resp.raise_for_status()
    rows = resp.json()
    regions = ((rows[0].get("triage") or {}) if rows else {}).get("regions") or []
    out = []
    for r in regions:
        if r.get("category") not in categories:
            continue
        bb = r.get("bbox") or []
        if len(bb) == 4:
            out.append(tuple(int(v) for v in bb))
    return sorted(out, key=lambda b: (b[1], b[0]))


def update_pipeline_status(map_id: str, stage: str, **kwargs: Any) -> None:
    """No-op since migration 056.

    map_pipeline_status is a view now: the ocr/seg stages are derived from the
    pipeline_jobs row the worker already opens and closes, so a second write
    from inside the script would have nowhere to land. Kept as a stub so a
    hand-run pipeline does not crash on the call.
    """
    return None


def upsert_label_pins(map_id: str, rows: list[dict[str, Any]]) -> int:
    """Insert label_pins in Supabase.
    Each row: map_id, user_id, label, pixel_x, pixel_y, data.
    """
    if not rows:
        return 0

    url, key = _load_config()
    endpoint = f"{url}/rest/v1/label_pins"

    total = 0

    def _strip_nulls(obj):
        if isinstance(obj, str):
            return obj.replace("\x00", "")
        if isinstance(obj, dict):
            return {k: _strip_nulls(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_strip_nulls(v) for v in obj]
        return obj

    rows = [_strip_nulls(r) for r in rows]

    for i in range(0, len(rows), _CHUNK_SIZE):
        chunk = rows[i : i + _CHUNK_SIZE]
        resp = requests.post(
            endpoint,
            headers={
                "apikey": key,
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            data=json.dumps(chunk),
            timeout=30,
        )
        if not resp.ok:
            raise requests.HTTPError(f"{resp.status_code} pins failed: {resp.text}", response=resp)
        total += len(chunk)

    return total

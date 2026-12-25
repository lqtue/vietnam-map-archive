"""What visitors to /contribute/read typed: the words two of them agree on, for staff to approve.

    python3 word_readings.py <task> items.json out.tsv    pull the events and write the list
    python3 word_readings.py --self-check                 no network

A reading is listed when two visitors, each in a round that counts (its known word right, decided
by the server), typed the same thing once accents, case, spaces and punctuation are dropped. Nothing
is written to the archive: the list is for a person to check against the crop. Readers may leave accents
out, so two who agree may still differ on them: `accents_agree` is yes when two typed the same accents.
Prints readers, rounds, and seconds per word. Known words are left out of the list.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_sync import _call, epoch, fetch_events  # noqa: E402


def _with_accents(s: str) -> str:
    """Case, spaces and punctuation dropped, accents kept, however the keyboard composed them."""
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFC", s).casefold())


def summarise(events: list[dict], items: list[dict]) -> tuple[dict, list[tuple[str, str, int, str, str]]]:
    item = {i["item_id"]: i for i in items}
    ev = [e for e in events if e.get("visitor") and e["item_id"] in item]
    counted = [e for e in ev if e["verdicts"].get("counts") is True]
    by_item: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for e in counted:
        if not item[e["item_id"]].get("gold"):
            by_item[e["item_id"]][e["verdicts"]["key"]].append(e["verdicts"]["text"] or "")
    rows, unreadable = [], 0
    for iid, keys in sorted(by_item.items()):
        key, texts = max(keys.items(), key=lambda kv: len(kv[1]))
        if len(texts) < 2:
            continue
        if not key:
            unreadable += 1
            continue
        # The spelling most people typed; between equals, the one with the most accents.
        n = Counter(texts)
        best = max(n, key=lambda t: (n[t], sum(ord(c) > 127 for c in t)))
        rows.append((iid, best, len(texts), (item[iid].get("proposal") or {}).get("machine", ""),
                     "yes" if Counter(map(_with_accents, texts)).most_common(1)[0][1] > 1 else "no"))
    rounds = {e["round"]: e["verdicts"].get("counts") is True for e in ev}
    secs = [epoch(e["decided_at"]) - epoch(e["shown_at"]) - (e["readings"] or {}).get("hidden_ms", 0) / 1000 for e in counted]
    return {"readers": len({e["visitor"] for e in ev}), "rounds": len(rounds), "rounds_that_count": sum(rounds.values()),
            "agreed": len(rows), "agreed_with_accents": sum(r[4] == "yes" for r in rows), "agreed_unreadable": unreadable, "one_reading_or_split": len(by_item) - len(rows) - unreadable,
            "median_seconds": round(median(secs), 1) if secs else None}, rows


def self_check() -> int:
    items = [{"item_id": "k", "gold": {"accept": ["Mairie"]}}] + [
        {"item_id": i, "gold": None, "proposal": {"machine": "Tan An"}} for i in "abcde"]

    def e(who, item, text, key, counts=True):
        return {"visitor": who, "round": who, "item_id": item, "verdicts": {"text": text, "key": key, "counts": counts},
                "shown_at": "2026-12-25T08:00:00Z", "decided_at": "2026-12-25T08:00:05Z", "readings": {"hidden_ms": 1000}}

    s, rows = summarise([
        e("v1", "k", "Mairie", "mairie"), e("v2", "k", "Mairie", "mairie"),
        e("v1", "a", "Tan An", "tanan"), e("v2", "a", "Tân An", "tanan"),
        e("v1", "b", "Tan An", "tanan"), e("v3", "b", "Tan An", "tanan", counts=False),
        e("v1", "c", None, ""), e("v2", "c", None, ""),
        e("v1", "d", "Phu My", "phumy"), e("v2", "d", "Phu Mi", "phumi"),
        e("v1", "e", "Tân An", "tanan"), e("v2", "e", "tân  an", "tanan"),
        {**e("v9", "a", "x", "x"), "visitor": None}], items)
    assert rows == [("a", "Tân An", 2, "Tan An", "no"), ("e", "Tân An", 2, "Tan An", "yes")], rows
    assert s == {"readers": 3, "rounds": 3, "rounds_that_count": 2, "agreed": 2, "agreed_with_accents": 1, "agreed_unreadable": 1,
                 "one_reading_or_split": 2, "median_seconds": 4.0}, s
    print("word_readings self-check OK")
    return 0


def main() -> int:
    if sys.argv[1:] == ["--self-check"]:
        return self_check()
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    task, items_path, out = sys.argv[1:]
    events, _ = fetch_events(task, lambda p: _call("GET", "/api/pipeline/review-events", params=p))
    stats, rows = summarise(events, json.loads(Path(items_path).read_text(encoding="utf-8")))
    Path(out).write_text("item\treading\treaders\tmachine\taccents_agree\n" + "".join("\t".join(
        str(c).replace("\t", " ").replace("\n", " ") for c in r) + "\n" for r in rows), encoding="utf-8")
    print(json.dumps(stats, indent=1), f"\n{len(rows)} readings to check -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

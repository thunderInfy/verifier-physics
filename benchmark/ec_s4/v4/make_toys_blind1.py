"""Reader v4, blind toys codex1: materialize benchmark/ec_s4/v4/blind/codex1/toys.json VERBATIM into toys/blind1/.

Each toy's files are written byte for byte (the JSON string, UTF-8, nothing added or stripped) to
toys/blind1/<id>/<path>; toys/blind1/MANIFEST.json lists per toy its key, Codex's predictions, target rule and why
text as given, and the sha256 of every file written. The item with id "NOTES" (only a "notes" field) is not a toy and
is not materialized. Nothing is repaired: a toy that is malformed is still written as given (julia_blind1.py decides
malformed by its stated rule). Stops if toys.json is not the pinned file.

    uv run python benchmark/ec_s4/v4/make_toys_blind1.py [--check]
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "blind" / "codex1" / "toys.json"
SOURCE_SHA256 = "f7b928716701312519ce82081806c59f11b352210de2057b0582a7f063dc8f7c"
OUT = HERE / "toys" / "blind1"
FIELDS = ("id", "key", "target_rule", "predicted_reader", "predicted_julia", "why")


def source_items() -> list[dict]:
    raw = SOURCE.read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != SOURCE_SHA256:
        raise SystemExit(f"toys.json sha256 {got} is not the pinned {SOURCE_SHA256}: stop")
    return json.loads(raw.decode("utf-8"))


def is_notes(item: dict) -> bool:
    return item.get("id") == "NOTES" and set(item) == {"id", "notes"}


def toys() -> list[dict]:
    return [x for x in source_items() if not is_notes(x)]


def notes() -> list[str]:
    return [n for x in source_items() if is_notes(x) for n in x["notes"]]


def manifest() -> dict:
    rows = []
    for t in toys():
        files = t.get("files") if isinstance(t.get("files"), dict) else {}
        rows.append({**{f: t.get(f) for f in FIELDS},
                     "files": {p: hashlib.sha256(s.encode("utf-8")).hexdigest() for p, s in files.items()
                               if isinstance(s, str)}})
    return {"source": "benchmark/ec_s4/v4/blind/codex1/toys.json", "source_sha256": SOURCE_SHA256, "toys": rows}


def write() -> None:
    for t in toys():
        for p, s in (t.get("files") or {}).items():
            if not isinstance(s, str) or p.startswith("/") or ".." in p.split("/"):
                continue            # not writable as given; julia_blind1's format rule reports the toy malformed
            dst = OUT / t["id"] / p
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(s.encode("utf-8"))
    (OUT / "MANIFEST.json").write_text(json.dumps(manifest(), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def check() -> list[str]:
    """Differences between toys/blind1 and toys.json (empty = verbatim)."""
    bad = []
    if json.loads((OUT / "MANIFEST.json").read_text(encoding="utf-8")) != manifest():
        bad.append("MANIFEST.json differs")
    for t in toys():
        want = {p for p, s in (t.get("files") or {}).items() if isinstance(s, str)}
        have = {str(q.relative_to(OUT / t["id"])) for q in (OUT / t["id"]).rglob("*") if q.is_file()}
        if want != have:
            bad.append(f"{t['id']}: files {sorted(have ^ want)}")
        for p in want & have:
            if (OUT / t["id"] / p).read_bytes() != t["files"][p].encode("utf-8"):
                bad.append(f"{t['id']}/{p}: bytes differ")
    return bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if not a.check:
        write()
    bad = check()
    print("\n".join(bad) if bad else f"verbatim: {len(toys())} toys")
    raise SystemExit(1 if bad else 0)

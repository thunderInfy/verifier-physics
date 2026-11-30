"""Acceptance check of one delivered readings file of the later readings
(benchmark/READING_POLICY_PREREG.md, section 11, point f). It reads; it writes nothing and scores nothing.

Usage: python3 -I benchmark/later_readings/accept.py READINGS.json VIEW.jsonl

A file is ACCEPTED when
  1. `benchmark/reading_schema.py` reports no error for it against the ids of the view (every item, once, in
     the order of the view), and
  2. its `policy_sha256` is POLICY_SHA256 below, the hash of the frozen policy.
Otherwise it is VOID (exit code 1). Nobody repairs a void file; section 11 says what happens to it.

Reported beside the result, and not part of it (the rule of section 9.3 for round 2):
  - the field lengths the reader reports in `about.lengths`, compared with the view. The length of a field is
    its number of characters if it is a string, otherwise the number of characters of
    json.dumps(value, ensure_ascii=False);
  - whether `about.gaps` is a list of strings, and how many it has.

Only counts and item ids are printed, never the text of an item or of a reading.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent
POLICY_SHA256 = "6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0"
FIELDS = ("id", "sentence", "scheme", "hypotheses", "location")


def _schema():
    spec = importlib.util.spec_from_file_location("reading_schema", BENCH / "reading_schema.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def field_length(value) -> int:
    return len(value) if isinstance(value, str) else len(json.dumps(value, ensure_ascii=False))


def view_rows(view_path) -> list:
    return [json.loads(line) for line in Path(view_path).read_text().splitlines() if line.strip()]


def length_mismatches(obj, rows) -> list:
    """(id, field) pairs whose reported length is missing or differs from the view; ("*", "*") when the file
    carries no `about.lengths` object at all. Entries for ids or fields the view does not have are listed too."""
    about = obj.get("about") if isinstance(obj, dict) else None
    got = about.get("lengths") if isinstance(about, dict) else None
    if not isinstance(got, dict):
        return [("*", "*")]
    out = []
    want = {r["id"]: {f: field_length(r[f]) for f in FIELDS} for r in rows}
    for i, fields in want.items():
        row = got.get(i)
        if not isinstance(row, dict):
            out.append((i, "*"))
            continue
        for f, n in fields.items():
            v = row.get(f)
            if isinstance(v, bool) or not isinstance(v, int) or v != n:
                out.append((i, f))
        out.extend((i, f) for f in row if f not in fields)
    out.extend((i, "*") for i in got if i not in want)
    return out


def check(readings_path, view_path) -> dict:
    rows = view_rows(view_path)
    try:
        obj = json.loads(Path(readings_path).read_text())
    except (OSError, ValueError) as err:
        return {"accepted": False, "n_items": len(rows), "validator_errors": [f"the file cannot be read: {err}"],
                "policy_hash_ok": False, "length_mismatches": [("*", "*")], "gaps": None}
    errors = _schema().validate_file(obj, [r["id"] for r in rows])
    policy_ok = isinstance(obj, dict) and obj.get("policy_sha256") == POLICY_SHA256
    about = obj.get("about") if isinstance(obj, dict) else None
    gaps = about.get("gaps") if isinstance(about, dict) else None
    n_gaps = len(gaps) if isinstance(gaps, list) and all(isinstance(g, str) for g in gaps) else None
    return {"accepted": not errors and policy_ok, "n_items": len(rows), "validator_errors": errors,
            "policy_hash_ok": policy_ok, "length_mismatches": length_mismatches(obj, rows), "gaps": n_gaps}


def main(argv: list) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    out = check(argv[0], argv[1])
    print(f"RESULT: {'ACCEPTED' if out['accepted'] else 'VOID'} ({out['n_items']} items in the view)")
    print(f"validator: {len(out['validator_errors'])} error(s)")
    for msg in out["validator_errors"][:50]:
        print(f"  {msg}")
    print(f"policy_sha256 is the frozen policy's: {'yes' if out['policy_hash_ok'] else 'no'}")
    mism = out["length_mismatches"]
    print(f"field lengths (reported, not part of the result): {len(mism)} mismatch(es)")
    for i, f in mism[:50]:
        print(f"  {i} {f}")
    print("gaps (reported, not part of the result): "
          + ("`about.gaps` is not a list of strings" if out["gaps"] is None else f"{out['gaps']} entr(ies)"))
    return 0 if out["accepted"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

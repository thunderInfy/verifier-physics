"""Merge the two author files into one list without author labels, in an order fixed by a hash. Prints no formula.

Usage: make_entries.py <author file> <author file> <entries.json> <key.json>
"""
import hashlib
import json
import sys

KEYS = ("name", "source", "flux", "note")
a, b, out, key = sys.argv[1:]
rows = []
for path in (a, b):
    for n, e in enumerate(json.load(open(path))):
        h = hashlib.sha256(json.dumps([e[k] for k in KEYS]).encode()).hexdigest()
        rows.append((h, path.rsplit("/", 1)[-1], n, e))
rows.sort(key=lambda r: r[:3])
entries = [dict([("id", i)] + [(k, r[3][k]) for k in KEYS]) for i, r in enumerate(rows, 1)]
where = [dict(id=i, file=r[1], index=r[2]) for i, r in enumerate(rows, 1)]
json.dump(entries, open(out, "w"), indent=2, ensure_ascii=False)
json.dump(where, open(key, "w"), indent=1)
print(len(rows), "entries")

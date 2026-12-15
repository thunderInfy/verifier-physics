"""Polarity audit (REPORT.md), step 2: every tracked JSON file, every record labelled with direction `polarity`, or
a MISMATCH whose detail mentions a negation or polarity. Prints one line per hit.

Usage, from the repository root: python3 -I research/next-paper/audits/polarity/scan.py
"""
import json
import subprocess

files = subprocess.run(["git", "ls-files", "*.json"], capture_output=True, text=True, check=True).stdout.split()
hits = []


def walk(x, path, fn):
    if isinstance(x, dict):
        d = x.get("direction")
        det = str(x.get("detail", ""))
        if d == "polarity" or (x.get("outcome") == "MISMATCH" and ("¬" in det or "polarity" in det.lower()
                                                                     or "negat" in det.lower())):
            hits.append((fn, path, x))
        for k, v in x.items():
            walk(v, path + [k], fn)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            walk(v, path + [i], fn)


bad = 0
for fn in files:
    try:
        data = json.loads(open(fn, encoding="utf-8").read())
    except Exception:
        bad += 1
        continue
    walk(data, [], fn)
print(f"{len(files)} json files, {bad} unparsable, {len(hits)} hits")
for fn, path, x in hits:
    print(fn, "::", " / ".join(map(str, path)), "::", x.get("outcome"), x.get("direction"), x.get("label"),
          "| ref:", x.get("ref") or x.get("key"))

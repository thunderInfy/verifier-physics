"""Polarity audit (REPORT.md), step 2: every tracked equiv-shaped output (a JSON with a "units" dict whose records
have an "outcome"), with its MISMATCH count by direction, and the totals.

Usage, from the repository root: python3 -I research/next-paper/audits/polarity/equiv_counts.py
"""
import json
import subprocess
from collections import Counter

files = subprocess.run(["git", "ls-files", "*.json"], capture_output=True, text=True, check=True).stdout.split()
tot = Counter()
n = 0
for fn in files:
    try:
        d = json.loads(open(fn, encoding="utf-8").read())
    except Exception:
        continue
    if not (isinstance(d, dict) and isinstance(d.get("units"), dict)):
        continue
    recs = [u for u in d["units"].values() if isinstance(u, dict) and "outcome" in u]
    if not recs:
        continue
    n += 1
    c = Counter((u["outcome"], u.get("direction")) for u in recs if u["outcome"] == "MISMATCH")
    tot.update(c)
    print(fn, len(recs), "units;", dict(c) if c else "no MISMATCH", "| scoring:", d.get("scoring"))
print(n, "equiv-shaped files; MISMATCH totals:", dict(tot))

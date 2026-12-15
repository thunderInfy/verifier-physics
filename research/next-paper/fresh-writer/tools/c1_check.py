"""PREREG-S section 8: C1 v3 outcomes unit by unit, with population.txt's 10.ii tags and cluster, grouped by label, for
the comparison with section 8's list. Read-only. Usage: uv run python .../tools/c1_check.py ."""
import collections
import json
import sys
from pathlib import Path

R = Path(sys.argv[1]).resolve() / "research/next-paper/fresh-writer"
rows = {}
for line in (R / "population.txt").read_text().splitlines():
    if line.startswith("#"):
        continue
    c = [x.strip() for x in line.split(" | ")]
    rows[c[0]] = {"tag": c[4], "pole": c[5], "nu0": c[6], "cluster": c[-1]}
d = json.loads((R / "harness/controls-v3/c1_equiv.json").read_text())["units"]
exp = json.loads((R / "harness/controls-v3/c1_expected.json").read_text())
assert set(d) == set(rows), (len(d), len(rows))
by = collections.defaultdict(list)
for uid, u in d.items():
    r = rows[uid]
    tag = r["tag"] if r["tag"] != "no" else (r["nu0"] if r["nu0"] != "no" else "")
    wit = sorted({w["point"].get("lam") for w in u.get("witnesses", []) if w.get("lean") and "point" in w})
    by[(u["outcome"], u.get("direction"))].append((r["cluster"], tag, uid, wit))
for k, v in sorted(by.items(), key=str):
    cl = sorted({x[0] for x in v})
    print(k, len(v), "units in", len(cl), "clusters")
    if k[0] != "MATCH":
        for x in sorted(v):
            print("   ", x)
print("total clusters:", len({r['cluster'] for r in rows.values()}))

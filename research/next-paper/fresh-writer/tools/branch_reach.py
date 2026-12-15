"""PREREG-S section 7: per control run of harness v3, units through the mixed branch (F universal, R existential:
'mix_point' in the output), the quantifier branch, and every 'incomparable' outcome. Read-only. Argument: repo root."""
import json
import sys
from pathlib import Path

H = Path(sys.argv[1]).resolve() / "research/next-paper/fresh-writer/harness/controls-v3"
for c in ("c1", "c2", "c3", "c4", "c5", "d1"):
    for suf in ("", "_2N"):
        d = json.loads((H / f"{c}_equiv{suf}.json").read_text())["units"]
        mixed = [k for k, u in d.items() if "mix_point" in u]
        quant = [k for k, u in d.items() if u.get("direction") == "quantifier" or "quantifier:" in str(u.get("detail", ""))]
        inc = [k for k, u in d.items() if u.get("direction") == "incomparable"]
        q = {}
        for u in d.values():
            q[u.get("quantifier")] = q.get(u.get("quantifier"), 0) + 1
        print(f"{c}{suf}: units {len(d)}; ref-quantifier field {q}; mixed {mixed}; quantifier-branch {quant}; "
              f"incomparable {inc}")
        for k in mixed:
            u = d[k]
            print("   mixed:", k, u["outcome"], u.get("mix_point"))

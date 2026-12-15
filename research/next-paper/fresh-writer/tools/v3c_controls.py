"""PREREG-S sections 7-8 (revision 7): the harness v3c control outputs read back. SHA256SUMS checked; per control and
heartbeat setting the scoring string, outcome counts, units without fnf/fbt/rnf all proved, σ planned and perm_σ
proved; files naming HARNESS_ERROR or binder_order_blocked; C3's B2 record.
Usage: uv run python research/next-paper/fresh-writer/tools/v3c_controls.py ."""
import hashlib
import json
import sys
from pathlib import Path

d = Path(sys.argv[1]).resolve() / "research/next-paper/fresh-writer/harness/controls-v3c"
lines = (d / "SHA256SUMS").read_text().splitlines()
bad = [ln for ln in lines
       if hashlib.sha256((d / ln.split(None, 1)[1].lstrip("*")).read_bytes()).hexdigest() != ln.split()[0]]
print("SHA256SUMS:", len(lines), "lines,", len(bad), "mismatched; files in the folder:", len(list(d.iterdir())))
print("COMPARE.md sha256:", hashlib.sha256((d / "COMPARE.md").read_bytes()).hexdigest())
print("EXPECTED.md sha256:", hashlib.sha256((d / "EXPECTED.md").read_bytes()).hexdigest())
for word in ("HARNESS_ERROR", "binder_order_blocked"):
    print(f"files naming {word}:", sorted(p.name for p in d.iterdir() if word in p.read_text(errors="replace")))
for tag in ("", "_2N"):
    planned = proved = 0
    for c in ("c1", "c2", "c3", "c4", "c5", "d1"):
        data = json.loads((d / f"{c}_equiv{tag}.json").read_text())
        units = data["units"]
        outs: dict = {}
        nf_bad = 0
        s_planned = s_proved = 0
        for u in units.values():
            outs[u.get("outcome")] = outs.get(u.get("outcome"), 0) + 1
            nf = u.get("normal_form") or {}
            nf_bad += not all(nf.get(x) is True for x in ("fnf", "fbt", "rnf"))
            for ans in (u.get("perm") or {}).values():
                s_planned += 1
                s_proved += ans.get("perm") is True
        planned += s_planned
        proved += s_proved
        print(f"{c} {tag or 'N'}: {data.get('scoring')!r}, heartbeats {data.get('heartbeats')}, {len(units)} units, "
              f"{dict(sorted(outs.items()))}, fnf/fbt/rnf not all proved: {nf_bad}, "
              f"sigma planned {s_planned}, perm proved {s_proved}")
    print(f"all controls {tag or 'N'}: sigma planned {planned}, perm proved {proved}")
for tag in ("", "_2N"):
    u = json.loads((d / f"c3_equiv{tag}.json").read_text())["units"]
    (k,) = [k for k in u if k.startswith("B2 ")]
    print(f"C3 {k} {tag or 'N'}: {u[k]['outcome']}, binder_order {json.dumps(u[k].get('binder_order'))}, "
          f"perm {json.dumps(u[k].get('perm'))}")

"""One-off step 1 of attributing the changed verdicts of this rerun (run from the repository root after the checker
phase): the verdict of every changed case with physverify/ at each commit in `refs`. Writes /tmp/w1303-attr.json,
which causes.py (step 2) turns into CAUSES.json and ATTRIBUTION.json."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, "benchmark/differential")
import p1
D = Path("benchmark/differential/rerun_20261212T170849Z")
refs = ["1d0690a2^:physverify", "1d0690a2:physverify", "8cb0129a:physverify", "5b56ae03^:physverify", "5b56ae03:physverify"]
out = {}
with tempfile.TemporaryDirectory() as tmp:
    roots = {r: p1._tree(r, Path(tmp)) for r in refs}
    for name in ("feasibility", "full", "fix1"):
        rows = {json.loads(l)["id"]: json.loads(l) for l in (D / f"checker_{name}.jsonl").read_text().splitlines()}
        for c in p1.cases(name):
            r = rows[c["id"]]
            if r["head"]["verdict"] == r["original"]:
                continue
            vs = [p1.checker(roots[x], c)["verdict"][:24] for x in refs]
            out[f"{name}/{c['id']}"] = vs
            print(f"{name}/{c['id']:42s} {r['original'][:12]:12s} head {r['head']['verdict']:10s} | " + " | ".join(vs), flush=True)
Path("/tmp/w1303-attr.json").write_text(json.dumps(out, indent=1))

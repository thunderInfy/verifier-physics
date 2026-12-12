"""One-off step 2: CAUSES.json (read by p1.py render) and ATTRIBUTION.json from attribute.py's output: the first
commit of `refs` where each case reaches its head verdict, and the kind of change read from the head reason. A
reason that matches no rule is written as 'unexplained'."""
import json
from pathlib import Path
D = Path("benchmark/differential/rerun_20261212T170849Z")
attr = json.loads(Path("/tmp/w1303-attr.json").read_text())
refs = ["1d0690a2^", "1d0690a2", "8cb0129a", "5b56ae03^", "5b56ae03"]
rows = {}
for name in ("feasibility", "full", "fix1"):
    for l in (D / f"checker_{name}.jsonl").read_text().splitlines():
        r = json.loads(l)
        rows[f"{name}/{r['id']}"] = r
COMMITS = {
    "1d0690a2": "1d0690a2 (fix 1, the key-path batch preregistered in fix1/PREREG_FIX1.md)",
    "8cb0129a": "8cb0129a (ill-posed input answered MALFORMED, the verdict of physverify/core.py, instead of UNKNOWN)",
    "5b56ae03": "5b56ae03 (partial domain: a for-all claim on a spec whose denominator is 0 at a rational state is MALFORMED, with that state)",
}
causes, evidence = {}, {}
for key, vs in attr.items():
    r = rows[key]
    head, h = r["head"]["verdict"], r["head"]["detail"]
    first = next(i for i, v in enumerate(vs) if v == head[:24])
    assert all(v == head[:24] for v in vs[first:]), (key, vs)
    commit = refs[first].rstrip("^")
    assert not refs[first].endswith("^"), (key, vs)
    if "empty CFL range" in h or "empty set of states" in h:
        what = "the claim's domain is empty (a reversed CFL range or a negative bound; fault 6 of the paper): ill-posed"
    elif "entropy pair" in h:
        what = "the declared entropy pair is invalid (q' != eta' f', or eta not convex): ill-posed, with an exact witness"
    elif "division by 0" in h:
        what = "the flux divides by an identically zero expression: ill-posed"
    elif "undefined at some of them" in h:
        what = "the spec is undefined at a state of the claim's domain (a denominator vanishes there): ill-posed"
    elif "entropy_stability" in h:
        what = "Tadmor's check now works on Q = [psi] - [v] F instead of dividing by [v] (fix 1, item 1): a missing procedure closed"
    elif "positivity REFUTED" in h:
        what = "the witness search skips points where a denominator vanishes (fix 1, item 3): the counterexample is now found"
    else:
        what = "unexplained"
    steps = [f"{x}: {v}" for x, v in zip(refs, vs)]
    via = ("; the verdict went " + " -> ".join(dict.fromkeys(vs))) if len(set(vs)) > 2 else ""
    kind = "a coverage gain (no fault)" if "missing procedure" in what else "a fault fix"
    causes[key] = f"{kind}: {what}. First at {COMMITS[commit]}{via}"
    evidence[key] = {"original": r["original"], "head": head, "checker_at": dict(zip(refs, vs))}
(D / "CAUSES.json").write_text(json.dumps(causes, indent=1) + "\n")
(D / "ATTRIBUTION.json").write_text(json.dumps({
    "about": "The verdict of each changed case with physverify/ at the commits named (p1.checker on a git archive of "
             "each tree), to find the commit where the change first appears. Written by a one-off script of the P1 "
             "rerun; CAUSES.json is read from it.", "cases": evidence}, indent=1) + "\n")
print(len(causes))
from collections import Counter
print(Counter(c.split(". First")[0] + " @" + c.split("First at ")[1][:8] for c in causes.values()))

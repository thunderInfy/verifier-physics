"""What the quantifier rule changed, measured with the checker of the commit before it and of the commit itself.

usage: measure_quantifier_rule.py measure      write quantifier_rule_measured.json (about 35 minutes of CPU)
       measure_quantifier_rule.py summary      print the numbers the paper reads from the file

The rule (physverify/schemes/__init__.py, `_on_the_domain`): a check that is a statement about every state or all
data does not answer VERIFIED when the spec writes a denominator in a state variable. The commit that introduced
it is found by its subject (RULE_SUBJECT) among the ancestors of HEAD; "before" is its parent, "after" is the
commit itself. Both trees are unpacked with `git archive` and each measurement runs in a child process that
imports `physverify` from that tree. Two measurements:

count   every scheme spec of `measure_lean.units()` (schemes/, benchmark/scheme-claims, the dev readings of
        benchmark/outside, the class specs: the specs whose Lean statements the paper counts) through
        `schemes.check`: per row and per named claim the status and whether it carries the assumption line
        "every denominator the spec writes is non-zero: ...". The blind readings (the held-out half of outside
        set 1, sets 2 and 3) are not in it: they are scored from verdict files stored at their pins and are not
        re-run by anything here.
probe   the table of tests/test_partial_domain.py (5 denominators x 2 ways of writing x its cases), asked with
        THIS commit's test file of both checkers: the cells in which some result is VERIFIED although the probe's
        denominator is 0 at a state the claims reach (the test's own `reaches`; the results of PROVEN_NONZERO
        and OWN_QUANTIFIER set apart, as in the test), and the cells with a VERIFIED result under a denominator
        in dt/dx or a variable of a declared domain, where the assumption line is all that is needed.

The specs and the test's cases are read from the tree at HEAD in both runs (the script refuses if a spec file
differs between the two commits), so the two columns differ by the checker only.

The store names no commit. The branch that carries the rule is rebased before it is merged, and a commit id of
the branch does not survive that; a git tree id does. So the store records the tree id of `physverify/` at the
two commits (`checker_tree`), and tests/test_paper_numbers.py compares them with the trees of the commit found by
subject and of its parent."""

from __future__ import annotations

import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STORE = HERE / "quantifier_rule_measured.json"
RULE_SUBJECT = "A verdict does not shrink the claim's own quantifier"
SET = ("the scheme specs of the Lean measurement (measure_lean.units(): schemes/, benchmark/scheme-claims, the dev "
       "readings of benchmark/outside, the class specs)")
SPEC_DIRS = ("schemes", "benchmark", "data")


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def rule_commit() -> str:
    """The one ancestor of HEAD whose subject begins with RULE_SUBJECT (full id)."""
    found = [line.split(" ", 1)[0] for line in _git("log", "--format=%H %s", "HEAD").splitlines()
             if line.split(" ", 1)[1].startswith(RULE_SUBJECT)]
    if len(found) != 1:
        raise SystemExit(f"{len(found)} ancestors of HEAD have a subject that begins {RULE_SUBJECT!r}")
    return found[0]


def checker_tree(commit: str) -> str:
    """The git tree id of physverify/ at a commit: the checker a column was measured with. Unlike the commit id,
    it is the same after a rebase that leaves physverify/ alone."""
    return _git("rev-parse", f"{commit}:physverify")


# ---------------------------------------------------------------- the two measurements (run in a child process)

def scheme_units() -> list[tuple[str, dict]]:
    """(id, spec) for the units of measure_lean.units() that go through schemes.check, in its order."""
    sys.path.insert(0, str(HERE))
    import measure_lean as M
    from physverify import schemes
    from physverify.schemes import bench
    out = [(str(p.relative_to(ROOT)), schemes.load(p)) for p in M.scheme_paths()]
    B = ROOT / "benchmark" / "scheme-claims"
    out += [(f"benchmark/scheme-claims {k}", s)
            for k, s in M.bench_specs(B, json.loads((B / "claims.json").read_text()), bench.components)]
    rd = M.run_dev()
    out += [(f"benchmark/outside {k}", s) for k, s in M.bench_specs(rd.SPECS, rd.load(), rd.components)]
    return out + [(str(p.relative_to(ROOT)), schemes.load(p)) for p in M.class_paths()]


def count_unit(spec: dict) -> dict:
    """The rows and named claims of one spec: [name, status, carries the assumption line]."""
    from physverify import schemes
    line = schemes.DENOMINATORS
    rep = schemes.check(spec)
    return {"rows": [[r["check"], r["status"], any(line in a for a in r["assumptions"])] for r in rep["checks"]],
            "claims": [[v["claim"], v["verdict"], any(line in a for a in v["assumes"])] for v in rep["claims"]]}


def count() -> list[dict]:
    return [{"unit": uid, **count_unit(spec)} for uid, spec in scheme_units()]


def probe() -> dict:
    """The probe table's cells, by what the checker in use answers (see the module docstring)."""
    sys.path.insert(0, str(ROOT / "tests"))
    import test_partial_domain as T
    cells = state = other = crash = 0
    listed = []
    for name, case in T.CASES.items():
        for probe_name, ctx, expr in T.variants(case):
            cells += 1
            try:
                out = T.answer(case, expr)
            except Exception as ex:                                  # noqa: BLE001 (counted, as the table shows it)
                crash += 1
                listed.append(f"{name} | {ctx} {probe_name} | CRASH {type(ex).__name__}")
                continue
            verified = [k for k, (verdict, _, _) in out.items()
                        if verdict == "VERIFIED" and k not in T.PROVEN_NONZERO + T.OWN_QUANTIFIER]
            if verified and T.reaches(case, probe_name):
                state += 1
                listed.append(f"{name} | {ctx} {probe_name} | {', '.join(verified)}")
            elif verified:
                other += 1
    return {"cells": cells, "denominators": len(T.PROBES), "cases": len(T.CASES),
            "cells VERIFIED under a denominator that is 0 at a state the claims reach": state,
            "cells VERIFIED under a parameter or declared-domain denominator": other, "crashes": crash,
            "listed": listed}


# ---------------------------------------------------------------- the parent: two trees, four children

def _unpack(commit: str, to: Path) -> Path:
    tar = to / f"{commit[:7]}.tar"
    subprocess.run(["git", "archive", "-o", str(tar), commit], cwd=ROOT, check=True)   # the whole tree: the
    # package reads files next to it (data/, benchmark/reconstruction)
    tree = to / commit[:7]
    with tarfile.open(tar) as t:
        t.extractall(tree, filter="data")
    return tree


def _child(what: str, tree: Path, out: Path) -> subprocess.Popen:
    code = (f"import sys, json; sys.path.insert(0, {str(tree)!r}); sys.path.insert(1, {str(HERE)!r}); "
            f"import physverify; assert physverify.__file__.startswith({str(tree)!r}), physverify.__file__; "
            f"import measure_quantifier_rule as Q; json.dump(getattr(Q, {what!r})(), open({str(out)!r}, 'w'))")
    return subprocess.Popen([sys.executable, "-c", code], cwd=ROOT)


def measure() -> dict:
    rule = rule_commit()
    before = _git("rev-parse", rule + "^")
    changed = _git("diff", "--name-only", before, "HEAD", "--", *SPEC_DIRS)
    if changed or _git("status", "--porcelain", "--", *SPEC_DIRS, "tests/test_partial_domain.py",
                       "tests/test_division_by_zero.py", str(HERE / "measure_lean.py")):
        raise SystemExit(f"the specs or the test files differ from what is committed, or between {before[:7]} and "
                         f"HEAD: {changed}")
    got: dict = {}
    with tempfile.TemporaryDirectory(prefix="quantifier-rule-") as tmp:
        trees = {"before": _unpack(before, Path(tmp)), "after": _unpack(rule, Path(tmp))}
        for what in ("count", "probe"):                       # two children at a time
            procs = {side: _child(what, tree, Path(tmp) / f"{what}-{side}.json") for side, tree in trees.items()}
            for side, p in procs.items():
                if p.wait() != 0:
                    raise SystemExit(f"{what} ({side}) failed")
                got[what, side] = json.loads((Path(tmp) / f"{what}-{side}.json").read_text())
    return {"what": __doc__.split("\n\n")[0], "rule subject": RULE_SUBJECT,
            "before": {"physverify tree": checker_tree(before),
                       "is": "the parent of the commit that introduced the rule"},
            "after": {"physverify tree": checker_tree(rule), "is": "the commit that introduced the rule"},
            "set": SET,
            "count": {side: got["count", side] for side in ("before", "after")},
            "probe": {side: got["probe", side] for side in ("before", "after")}}


def summary(store: dict | None = None) -> dict:
    """The numbers of the stored measurement. A row or a claim "changed" if its status, or whether it carries
    the line, differs between the two commits, or if it is in one report only."""
    m = store or json.loads(STORE.read_text())
    b, a = m["count"]["before"], m["count"]["after"]
    assert [u["unit"] for u in b] == [u["unit"] for u in a]
    with_line = [u for u in b if any(x[2] for x in u["rows"] + u["claims"])]
    out = {"specs": len(b),
           "rows": sum(len(u["rows"]) for u in b), "claims": sum(len(u["claims"]) for u in b),
           "specs with the line": len(with_line),
           "rows with the line": sum(x[2] for u in b for x in u["rows"]),
           "claims with the line": sum(x[2] for u in b for x in u["claims"])}
    for k in ("rows", "claims"):
        out[f"{k} changed"] = sum((len(u[k]) != len(v[k])) + sum(x != y for x, y in zip(u[k], v[k]))
                                  for u, v in zip(b, a))
        out[f"{k} with the line changed"] = sum(x != y for u, v in zip(b, a) for x, y in zip(u[k], v[k]) if x[2])
    p = m["probe"]
    assert all(p["before"][k] == p["after"][k] for k in ("cells", "denominators", "cases"))
    out.update({"probe cells": p["before"]["cells"], "probe denominators": p["before"]["denominators"],
                "probe cases": p["before"]["cases"]})
    for side in ("before", "after"):
        for k, v in p[side].items():
            if k not in ("cells", "denominators", "cases", "listed"):
                out[f"probe {side}: {k}"] = v
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["measure"]:
        STORE.write_text(json.dumps(measure(), indent=1) + "\n")
    elif sys.argv[1:] != ["summary"]:
        raise SystemExit(__doc__.split("\n\n")[1])
    for k, v in summary().items():
        print(f"{k}: {v}")

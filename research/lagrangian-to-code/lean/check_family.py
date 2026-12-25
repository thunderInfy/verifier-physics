"""Two potentials through links 1 to 6 in Lean, and changed chains that Lean must reject. Records the run.

    uv run python research/lagrangian-to-code/lean/check_family.py [--write]

The Lean files are those that `physverify.pipeline` writes for sextic.json and sextic-other.json. Each entry of WRONG
changes one thing in the first of them, and names the links that must not be VERIFIED then. Lean rejects the proofs; it
does not prove that the changed statements are false, so those links are UNKNOWN and not REFUTED.

Exit 0 only if every link is as expected and no theorem uses other axioms than the three of Mathlib. `--write` records
the run in check_family.json, which tests/test_pipeline_family.py compares with the files, without Lean.
"""
import argparse
import hashlib
import importlib.util
import json
import resource
import sys
import time
from contextlib import nullcontext
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from unittest import mock

from physverify import lean_backend, pipeline, pipeline_family as pf

HERE = Path(__file__).resolve().parent
RECORD = HERE / "check_family.json"
POTENTIALS = ("sextic", "sextic-other")
LIMIT_S, LIMIT_KB = 300, 6 * 1024 ** 2      # for one potential; fixed before the work


def _base():
    spec = importlib.util.spec_from_file_location("step_bound_check", HERE / "check_step_bound.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.IMPORTED = tuple(pipeline.MODULES.split("\nimport "))
    return module


base = _base()


def derived(name: str) -> pf.Derived:
    return pf.derive(pf.load(HERE.parent / f"{name}.json"))


def text(d: pf.Derived) -> str:
    """The Lean file of the command."""
    return pipeline.lean_source(pf.lean_items(d), pf.preamble(d))


# ---------------------------------------------------------------- what Lean must reject

def _program(d: pf.Derived, D: str, iterations: int = pf.ITERATIONS) -> pf.Derived:
    return replace(d, program=pf.pipeline_quartic.program(D, iterations))


def _numeric(D: str, coefficients: tuple):
    """The certificate is then about this D and these coefficients too, and not only the program."""
    return mock.patch.object(pf, "numeric", lambda _: (D, coefficients))


def wrong(d: pf.Derived) -> dict:
    """name -> (changed chain, a change of the module or None, the links that must not be VERIFIED)."""
    D, coefficients = pf.numeric(d.values)
    flipped = D.replace("(q*q + y*y)", "(q*q - y*y)")
    other_D, other = pf.numeric(d.values | {"a3": Fraction(1, 16)})
    one = mock.patch.object(pf, "ITERATIONS", 1)
    return {
        "defect 0": (replace(d, defect="0"), None, {4}),
        "the defect of the quartic": (replace(d, defect=d.defect.split(" + 5/2")[0]), None, {4}),
        "a wrong sign in D, in the program": (_program(d, flipped), None, {4, 5, 6}),
        "a wrong sign in D, in the program and the certificate":
            (_program(d, flipped), _numeric(flipped, coefficients), {4, 5, 6}),
        "N + 1 steps": (replace(d, cert=d.cert | {"N": d.cert["N"] + 1}), None, {5, 6}),
        "a3 = 1/16 in the program": (_program(d, other_D), None, {4, 5, 6}),
        "a3 = 1/16 in the program and the certificate": (_program(d, other_D), _numeric(other_D, other), {4, 5, 6}),
        "1 iteration in the program": (_program(d, D, 1), None, {4, 5, 6}),
        "1 iteration in the program and the certificate": (_program(d, D, 1), one, {4, 5, 6}),
    }


# ---------------------------------------------------------------- the runs

def run(d: pf.Derived) -> dict:
    """Links 1 to 6 as Lean answers them now. No C here."""
    items, start = pf.lean_items(d), time.time()
    results = lean_backend.check_batch([(i.name, i.statement, i.proof) for i in items], preamble=pf.preamble(d),
                                       module=pipeline.MODULES, opens=pipeline.OPENS)
    links = [r.verdict for r in pf.rows(d, items, results, (pipeline.NOT_TESTED, ""))[:6]]
    return {"links": links, "wall_s": round(time.time() - start, 1),
            "rejected": [n for n, r in results.items() if not r.ok],
            "axioms": {n: sorted(r.axioms) for n, r in results.items() if r.ok}}


def children_peak_kb() -> int:
    return resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss


def right_chain(name: str) -> dict:
    d = derived(name)
    source = text(d)
    if base.FORBIDDEN.search(source):
        raise SystemExit(f"{name}: a forbidden word in the Lean file")
    out = run(d)
    peak = children_peak_kb()
    print(f"{name}: {out['links']}, {out['wall_s']} s, {peak / 1024 ** 2:.2f} GB peak so far", flush=True)
    good = out["links"] == [pipeline.VERIFIED] * 6 and set().union(*out["axioms"].values()) <= base.AXIOMS
    if not good or out["wall_s"] > LIMIT_S or peak > LIMIT_KB:
        raise SystemExit(f"{name}: not as expected; rejected: {out['rejected']}")
    return {"chain_sha256": hashlib.sha256(source.encode()).hexdigest(), "peak_kb": peak} | out


def wrong_chain(name: str, d: pf.Derived, patch, bad: set[int]) -> dict:
    with patch or nullcontext():
        out = run(d)
    unverified = {n for n, v in enumerate(out["links"], 1) if v != pipeline.VERIFIED}
    print(f"{name}: not VERIFIED {sorted(unverified)}; rejected: {', '.join(out['rejected'])}", flush=True)
    if not bad <= unverified:
        raise SystemExit(f"{name}: Lean accepted link {sorted(bad - unverified)}")
    return {"must_not_be_verified": sorted(bad), "links": out["links"], "rejected": out["rejected"], "wall_s": out["wall_s"]}


def sources() -> dict:
    ours = [HERE / f"{m}.lean" for m in pf.FILES]
    return {str(p.relative_to(base.ROOT)): base.sha256(p) for p in (*base.closure(), *ours)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_family.json")
    a = ap.parse_args()
    before = sources()
    right = {name: right_chain(name) for name in POTENTIALS}
    traps = {name: wrong_chain(name, *case) for name, case in wrong(derived(POTENTIALS[0])).items()}
    if before != sources():
        raise SystemExit("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": base.sha256(Path(__file__)),
            "toolchain": (base.LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": base.sha256(base.LEAN / "lake-manifest.json"),
            "potentials": right, "wrong": traps}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

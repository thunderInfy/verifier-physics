"""Four potentials through links 1 to 7a in Lean, and changed chains that Lean must reject. Records the run.

    uv run python research/lagrangian-to-code/lean/check_family.py [--write]

The Lean files are those that `physverify.pipeline` writes for the files of POTENTIALS. Each entry of `wrong` changes one
thing in the chain of one potential, and names the links that must not be VERIFIED then. Lean rejects the proofs; it
does not prove that the changed statements are false, so those links are UNKNOWN and not REFUTED. A run that ends without
an error message of Lean in a theorem, or with a time limit, is not a rejection. The changed texts of step.c, for link 7a,
are in check_c_reader.py.

`too_few` is about the number of iterations: Lean proves `checkStep ... = false` for the certificate of the stiffest
potential with one iteration fewer, and with 18.

Exit 0 only if every link is as expected and no theorem uses other axioms than the three of Mathlib. `--write` records
the run in check_family.json, which tests/test_pipeline_family.py compares with the files, without Lean.
"""
import argparse
import hashlib
import importlib.util
import json
import re
import resource
import sys
import time
from contextlib import nullcontext
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from unittest import mock

from physverify import kernel_c, lean_backend, pipeline, pipeline_family as pf

HERE = Path(__file__).resolve().parent
RECORD = HERE / "check_family.json"
LINKS = [1, 2, 3, 4, 5, 6, "7a"]
POTENTIALS = ("sextic", "sextic-other", "sextic-stiff", "sextic-stiffer")
STIFFEST = "sextic-stiffer"
LIMIT_S, LIMIT_KB = 300, 6 * 1024 ** 2      # for one potential; fixed before the work
NO_ANSWER = re.compile(r"timeout|maxHeartbeats|maximum recursion depth|out of memory|deep recursion")


def _base():
    spec = importlib.util.spec_from_file_location("step_bound_check", HERE / "check_step_bound.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.IMPORTED = tuple(pipeline.MODULES.split("\nimport "))
    return module


base = _base()


def derived(name: str) -> pf.Derived:
    return pf.derive(pf.load(HERE.parent / f"{name}.json"))


def definitions(d: pf.Derived) -> str:
    """What stands in front of the theorems, with the text of step.c."""
    return pipeline.with_text(pf.preamble(d), kernel_c.emit(d.kernel()))


def text(d: pf.Derived) -> str:
    """The Lean file of the command."""
    return pipeline.lean_source(pf.lean_items(d), definitions(d))


# ---------------------------------------------------------------- what Lean must reject

def _program(d: pf.Derived, D: str, iterations: int | None = None) -> pf.Derived:
    return replace(d, program=pf.pipeline_quartic.program(D, iterations or d.cert["J"]))


def _numeric(D: str, coefficients: tuple):
    """The certificate is then about this D and these coefficients too, and not only the program."""
    return mock.patch.object(pf, "numeric", lambda _: (D, coefficients))


def wrong(d: pf.Derived, stiff: pf.Derived) -> dict:
    """name -> (changed chain, a change of the module or None, the links that must not be VERIFIED). Where link 6 is one of them, 7a is too."""
    D, coefficients = pf.numeric(d.values)
    flipped = D.replace("(q*q + y*y)", "(q*q - y*y)")
    other_D, other = pf.numeric(d.values | {"a3": Fraction(1, 16)})
    fewer = stiff.cert["J"] - 1
    short = _program(stiff, pf.numeric(stiff.values)[0], fewer)
    chains = {
        "defect 0": (replace(d, defect="0"), None, {4}),
        "the defect of the quartic": (replace(d, defect=d.defect.split(" + 5/2")[0]), None, {4}),
        "a wrong sign in D, in the program": (_program(d, flipped), None, {4, 5, 6}),
        "a wrong sign in D, in the program and the certificate":
            (_program(d, flipped), _numeric(flipped, coefficients), {4, 5, 6}),
        "N + 1 steps": (replace(d, cert=d.cert | {"N": d.cert["N"] + 1}), None, {5, 6}),
        "a3 = 1/16 in the program": (_program(d, other_D), None, {4, 5, 6}),
        "a3 = 1/16 in the program and the certificate": (_program(d, other_D), _numeric(other_D, other), {4, 5, 6}),
        "1 iteration in the program": (_program(d, D, 1), None, {4, 5, 6}),
        "1 iteration in the program and the certificate": (replace(_program(d, D, 1), cert=d.cert | {"J": 1}), None, {4, 5, 6}),
        "one iteration fewer in the program": (short, None, {4, 5, 6}),
        "one iteration fewer in the program and the certificate":
            (replace(short, cert=stiff.cert | {"J": fewer}), None, {4, 5, 6}),
    }
    return {name: (c, patch, bad | ({"7a"} if 6 in bad else set())) for name, (c, patch, bad) in chains.items()}


def too_few(d: pf.Derived) -> list[tuple[str, str, str]]:
    """Theorems: the certificate, with all its numbers, fails with one iteration fewer and with 18."""
    return [(f"check_step_{n}", f"cert.checkStep pot {n} = false", "decide +kernel") for n in (d.cert["J"] - 1, 18)]


# ---------------------------------------------------------------- the runs

def run(d: pf.Derived) -> dict:
    """Links 1 to 7a as Lean answers them now. No C compiler here."""
    items, before, start = pf.lean_items(d), definitions(d), time.time()
    results = lean_backend.check_batch([(i.name, i.statement, i.proof) for i in items], preamble=before,
                                       module=pipeline.MODULES, opens=pipeline.OPENS)
    no_answer = [n for n, r in results.items() if not r.ok and (NO_ANSWER.search(r.log) or ": error" not in r.log)]
    if no_answer:
        raise SystemExit(f"no answer from Lean, which is not a rejection: {no_answer}")
    rows = pf.rows(d, items, results, (pipeline.NOT_TESTED, ""), before)
    return {"links": {str(r.link): r.verdict for r in rows if r.link in LINKS}, "wall_s": round(time.time() - start, 1),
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
    good = out["links"] == {str(n): pipeline.VERIFIED for n in LINKS} and set().union(*out["axioms"].values()) <= base.AXIOMS
    if not good or out["wall_s"] > LIMIT_S or peak > LIMIT_KB:
        raise SystemExit(f"{name}: not as expected; rejected: {out['rejected']}")
    return {"chain_sha256": hashlib.sha256(source.encode()).hexdigest(), "peak_kb": peak} | out


def wrong_chain(name: str, d: pf.Derived, patch, bad: set) -> dict:
    with patch or nullcontext():
        out = run(d)
    unverified = {n for n in LINKS if out["links"][str(n)] != pipeline.VERIFIED}
    print(f"{name}: not VERIFIED {sorted(unverified, key=str)}; rejected: {', '.join(out['rejected'])}", flush=True)
    if not bad <= unverified:
        raise SystemExit(f"{name}: Lean accepted link {sorted(bad - unverified, key=str)}")
    return {"must_not_be_verified": sorted(bad, key=str), "links": out["links"], "rejected": out["rejected"], "wall_s": out["wall_s"]}


def proved_too_few(name: str) -> dict:
    d = derived(name)
    results = lean_backend.check_batch(too_few(d), preamble=pf.preamble(d), module=pipeline.MODULES, opens=pipeline.OPENS)
    print(f"{name}: proved {[n for n, r in results.items() if r.ok]}", flush=True)
    if not all(r.ok and r.axioms <= base.AXIOMS for r in results.values()):
        raise SystemExit(f"{name}: not proved: {[r.log for r in results.values() if not r.ok]}")
    return {s: sorted(results[n].axioms) for n, s, _ in too_few(d)}


def sources() -> dict:
    ours = [*pipeline.READER, *(HERE / f"{m}.lean" for m in pf.FILES)]
    return {str(p.relative_to(base.ROOT)): base.sha256(p) for p in (*base.closure(), *ours)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_family.json")
    a = ap.parse_args()
    before = sources()
    right = {name: right_chain(name) for name in POTENTIALS}
    traps = {name: wrong_chain(name, *case) for name, case in wrong(derived(POTENTIALS[0]), derived(STIFFEST)).items()}
    few = {STIFFEST: proved_too_few(STIFFEST)}
    if before != sources():
        raise SystemExit("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": base.sha256(Path(__file__)),
            "toolchain": (base.LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": base.sha256(base.LEAN / "lake-manifest.json"),
            "potentials": right, "wrong": traps, "too_few": few}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

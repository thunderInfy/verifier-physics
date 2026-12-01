"""Usage:
    uv run python benchmark/differential/power.py      # -> power.json (rendered in RESULTS_FULL.md by full.py)

Would the differential test have caught the wrong answers we already know? For each row of docs/FAULTS.md that
is a wrong VERIFIED or REFUTED of the scheme checker in one of the 8 encoded kinds, or of the cell-average
checker, and that has a fixing commit: the input that exposed it, the checker's verdict at the commit just before
the fix (`<fix>^`) and at the fix, and the input through `encode.py` and both solvers (run.run_case).

The checker at an old commit is run from a throwaway `git worktree` under /tmp (detached at that commit), removed
at the end; nothing is checked out in this tree.

Which (input, kind) pairs are a fault instance: every kind of the 8 (and `cell_average_max_principle` for a
reconstruction spec) whose verdict at `<fix>^` is VERIFIED or REFUTED and differs at `<fix>` or on main (the first
fix of the 2026-11-29 row added an assumption line and kept the word; the word moved later). The other pairs of
the same input are listed (the verdict did not move at the fix), and not judged."""

from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import encode as E  # noqa: E402
import run as R  # noqa: E402

OUT = HERE / "power.json"
SCHEME_KINDS = [("consistent", {}), ("positive_under_cfl", {}), ("local_max_principle_under_cfl", {}),
                ("tvd_under_cfl", {"sentence": "harten_upwind"}), ("tvd_under_cfl", {"sentence": "grid"}),
                ("von_neumann_stable_under_cfl", {}), ("consistent_order_p", {}), ("monotone_under_cfl", {}),
                ("entropy_stable_tadmor", {})]


def _file(commit: str, rel: str) -> dict:
    return json.loads(subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=R.ROOT, capture_output=True, text=True,
                                     check=True).stdout)


def _times(spec: dict, factor: str) -> dict:
    s = copy.deepcopy(spec)
    s["scheme"]["numerical_flux"] = f"({s['scheme']['numerical_flux']})*({factor})"
    return s


def _plus(spec: dict, term: str) -> dict:
    s = copy.deepcopy(spec)
    s["scheme"]["numerical_flux"] = f"{s['scheme']['numerical_flux']} + {term}"
    return s


def faults() -> list:
    """The rows, with the fixing commit and the inputs that exposed them. The input of each is the one the
    fixing commit's test or the row names; a spec file is read at `<fix>^`."""
    cases = {c["id"]: c for c in R.load_cases()}
    lf, lw = "schemes/advection-lax-friedrichs.json", "schemes/advection-lax-wendroff.json"
    rec = {"degree": 0, "values": {"u0": [0, "avg"], "um1": [-1, "avg"]}, "update": "u0 - lam*(u0 - um1)",
           "hypotheses": []}
    return [
        {"row": "2026-11-29: a spec that divides by an identically zero expression was judged (the first case: "
                "harten._rational read a negative power of zero as a product)", "fix": "540f739",
         "inputs": [("advection, minmod flux over (uL - uL)^(-1) (tests/test_harten_form.py)",
                     cases["fault-division-by-zero-flux"]["spec"])]},
        {"row": "2026-11-29: the same row, the other schemes (a spec with an expression defined at no state is not "
                "judged)", "fix": "cbe79e6",
         "inputs": [("Lax-Friedrichs (advection) + (uR - uR)/(uL - uL)", lambda c: _plus(_file(c, lf), "(uR - uR)/(uL - uL)")),
                    ("Lax-Friedrichs (advection) times (uL - uL)/(uL - uL)", lambda c: _times(_file(c, lf), "(uL - uL)/(uL - uL)"))]},
        {"row": "2026-11-29: a spec that divides by something that vanishes at some states was judged with no word "
                "about it", "fix": "2a0aab8",
         "inputs": [("Rusanov (Burgers) times uR/uR (tests/test_partial_domain.py at 3ceac5d)",
                     lambda c: _times(_file(c, "schemes/burgers-rusanov.json"), "uR/uR"))]},
        {"row": "2026-11-29, second part (2026-11-30): a claim about all states VERIFIED with an assumption line "
                "on a spec that divides by a state variable", "fix": "a7896d1",
         "inputs": [("Lax-Friedrichs (advection) times uL/uL (tests/test_partial_domain.py at e1b8fb6)",
                     lambda c: _times(_file(c, lf), "uL/uL")),
                    ("Lax-Wendroff (advection) times uL/uL (the same test)", lambda c: _times(_file(c, lw), "uL/uL"))]},
        {"row": "2026-11-30: the cell-average checker took an empty list of hypotheses", "fix": "a23ac6f",
         "inputs": [(f"first-order upwind, hypotheses [], lam [{lo}, {hi}] (tests/test_cellaverage.py)",
                     {"reconstruction": rec, "claims": [{"claim": "cell_average_max_principle", "lam": [lo, hi]}]})
                    for lo, hi in (("0", "100"), ("0", "1"))]},
    ]


# rows of docs/FAULTS.md that are a wrong VERIFIED or REFUTED but outside what encode.py reads, with the reason
OUTSIDE = [
    ("2026-11-26, the Lean statement of `el_equations` over a domain that could be empty",
     "the variational layer (Euler-Lagrange equations), not a scheme kind; ENCODING.md section 5 has no sentence for it"),
    ("2026-11-26, Lean's total functions (x/0 = 0, sqrt of a negative = 0): an oscillator and a pendulum claim",
     "the Lean layer and the theory claims, not a scheme kind; `sqrt` of a non-square is outside the polynomial fragment"),
    ("2026-11-26, the shock-speed study measured over [0, T] (an O(dx) start-up offset)",
     "`correct_shock_speed`: a statement about the limit dx -> 0, decided by a float study (section 5)"),
    ("2026-11-28, a MALFORMED finding did not make the report MALFORMED (headline NOT_REFUTED)",
     "the theory layer's report, not a scheme claim"),
    ("2026-11-29, a PDE flux equal to the shallow-water flux only after cancelling m/m (Riemann studies)",
     "a system (section 5: systems are not read), and a Riemann study is a float convergence study"),
    ("2026-11-30, the amplification form of `stated_identity` refuted g = abs(1 - nu) + nu/z at nu = 1",
     "`stated_identity` is not encoded (section 5: a rational identity with z = e^{i theta})"),
]
# rows with a wrong verdict in an encoded kind and NO fixing commit: the feasibility run asked their inputs
NOT_FIXED = [
    ("2026-11-30, `positive_cfl` with lo > hi", "not fixed (pin and main); feasibility case `fault-positive-cfl-reversed`"),
    ("2026-11-30, the empty-set family (`tvd_cfl` reversed on an update, negative `monotone_cfl`, negative "
     "`entropy_stability.cfl`)", "not fixed (pin and main); feasibility cases `fault-tvd-cfl-reversed-*`, "
     "`fault-monotone-cfl-negative`, `fault-entropy-cfl-negative`"),
]


def worktree(commit: str, made: dict) -> Path:
    if commit not in made:
        path = Path("/tmp") / f"w0379-power-{commit.replace('^', '-parent')}"
        if path.exists():
            subprocess.run(["git", "worktree", "remove", "--force", str(path)], cwd=R.ROOT, capture_output=True)
            shutil.rmtree(path, ignore_errors=True)
        subprocess.run(["git", "worktree", "add", "--detach", str(path), commit], cwd=R.ROOT, check=True,
                       capture_output=True)
        made[commit] = path
    return made[commit]


def word(row: dict, then: str) -> str:
    """The one-word outcome of the brief."""
    if row["outcome"] == "not_encoded":
        return "not encodable"
    comp = R.compare(row["relation"], then, row["outcome"]) if row["outcome"] in ("holds", "fails") else None
    wf = (row["well_formed"] or {}).get("well_formed")
    if comp == "DISAGREEMENT":
        return "caught by holds" + (" (and by well-formedness)" if wf == "no" else "")
    if wf == "no":
        return "caught by well-formedness only"
    return "not caught"


def main() -> None:
    made, out = {}, []
    try:
        for f in faults():
            before, after = worktree(f["fix"] + "^", made), worktree(f["fix"], made)
            for label, spec in f["inputs"]:
                spec = spec(f["fix"] + "^") if callable(spec) else spec
                rec = "reconstruction" in spec
                kinds = [("cell_average_max_principle", {})] if rec else SCHEME_KINDS
                for kind, variant in kinds:
                    case = {"id": f"{f['fix']}: {label}: {kind}" + "".join(f", {k} {v}" for k, v in variant.items()),
                            "layer": "reconstruction" if rec else "schemes", "kind": kind, "variant": variant,
                            "spec": spec, "known_fault": f["row"]}
                    then, at_fix, main_ = (R.checker(p, case) for p in (before, after, R.ROOT))
                    entry = {"row": f["row"], "fix": f["fix"], "input": label, "kind": kind, "variant": variant,
                             "checker": {"before_fix": then, "at_fix": at_fix, "main": main_}}
                    if then not in ("VERIFIED", "REFUTED") or then == at_fix == main_:
                        entry.update(instance=False, outcome_word="not a fault instance (the verdict did not move "
                                     "from a decided one at the fix)")
                        print(f"{case['id'][:90]:90s} {then:10s} {at_fix:10s} skip", flush=True)
                    else:
                        r = R.run_case({**case, "checker": {"pin": then, "main": main_}}, R.SECONDS, print)
                        entry.update(instance=True, relation=r["relation"], well_formed=r["well_formed"],
                                     denominators=r["denominators"], sentence=r["sentence"], solvers=r["solvers"],
                                     outcome=r["outcome"], comparison_before_fix=r["comparison"]["pin"],
                                     outcome_word=word(r, then))
                        print(f"{case['id'][:90]:90s} {then:10s} {at_fix:10s} {entry['outcome_word']}", flush=True)
                    out.append(entry)
    finally:
        for p in made.values():
            subprocess.run(["git", "worktree", "remove", "--force", str(p)], cwd=R.ROOT, capture_output=True)
        subprocess.run(["git", "worktree", "prune"], cwd=R.ROOT, capture_output=True)
    OUT.write_text(json.dumps({"about": "benchmark/differential/power.py: the known wrong answers of docs/FAULTS.md with "
                                        "a fixing commit, run through the encoder and both solvers, with the checker "
                                        "before the fix, at the fix and on main (never edited by hand).",
                               "limits": {"seconds": R.SECONDS}, "entries": out,
                               "outside": [{"row": a, "why": b} for a, b in OUTSIDE],
                               "not_fixed": [{"row": a, "why": b} for a, b in NOT_FIXED]}, indent=1) + "\n")


if __name__ == "__main__":
    main()

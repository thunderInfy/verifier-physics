"""The exact step limit 1 - P/8 of PyClaw's order-2 Burgers step: compile the Lean proof, compare with the code.

    uv run python research/milestone-order2/exact-limit-lean/check.py [--packages DIR] [--write]

1. Compiles Harten.lean and BurgersOrder2.lean of lean/PhysVerify, unchanged, then the modules here, one after the
   other in a temporary directory. A last module prints the statements and their axioms.
2. Evaluates `pyclawStep` over the rationals with Lean's `#eval`, for limiters 1 to 4 and the entropy fix off and on, on
   the periodic data of `data_sets`, and compares every cell with the vendored PyClaw code run on fractions
   (`exact_step` of physverify/solvers/order2.py).
3. Runs the changed statements (MUTANTS) with the same proof. Lean must reject each in the lemma named. Changed.lean,
   compiled in step 1, proves that all twelve are false.

Exit 0 only if all of that holds. `--write` records the run in check.json, which
tests/test_order2_exact_limit_lean.py compares with the files, without Lean.
`--packages DIR` is a `.lake/packages` with a built Mathlib (default: lean/.lake/packages). It is only read.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import random
import re
import subprocess
import sys
import tempfile
from fractions import Fraction as Fr
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEAN = ROOT / "lean"
RECORD = HERE / "check.json"


def load(name: str, path: Path):
    """A module from a file, under a name of its own: the other directory has a `check` too."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


roe = load("roe_run_check", ROOT / "research/next-paper/roe-run-lean/check.py")
sha256, AXIOMS, FORBIDDEN, PINS = roe.sha256, roe.AXIOMS, roe.FORBIDDEN, roe.PINS

IMPORTED = ("PhysVerify/Harten", "PhysVerify/BurgersOrder2")
OWN = ("PyClawStep", "Enough", "NotAbove", "ClassLimit", "ClassLimitFull", "LimitFormula",
       "ClassLimitTV", "Excess", "Uncut", "AnyFlux", "Changed")
SOURCES = {**{m: LEAN / f"{m}.lean" for m in IMPORTED}, **{m: HERE / f"{m}.lean" for m in OWN}}
VENDORED = tuple(ROOT / "physverify/solvers/vendor/clawpack" / p for p in (
    "riemann/burgers_1D_py.py", "pyclaw/limiters/tvd.py", "pyclaw/classic/solver.py"))
THEOREMS = ("pyclawStep_false", "pyclawStep_true", "enough", "enough_fix", "NamedLimiter.inClass", "not_above",
            "pyclaw_range_iff", "pyclaw_tv_iff", "superbee_range_iff", "superbee_tv_iff", "superbee_fix_range_iff",
            "superbee_fix_tv_iff", "class_not_above", "class_range_iff", "class_tv_iff", "NamedLimiter.slopeNearZero",
            "koren_inClass", "koren_slopeNearZero", "StepCondition.mono", "full_fails", "full_range_iff", "full_tv_iff",
            "full_tv_iff_of_slope", "stepCondition_iff", "vanAlbada_inClass", "vanAlbada_slopeNearZero",
            "vanAlbada_range_iff", "vanAlbada_tv_iff", "vanAlbada_876", "steep_inClass", "steep_slopeNearZero",
            "steep_range_iff", "steep_tv_iff", "minmod_full_range_iff", "minmod_full_tv_iff", "vanLeer_full_range_iff",
            "vanLeer_full_tv_iff", "stepCondition_iff_formula", "StepCondition.le_of_one", "one_fails", "quad_inClass",
            "quad_condition_iff", "quad_range_iff", "quad_tv", "StepCondition.le_of_ge_near_zero", "StepCondition.anti",
            "minmod_formula", "vanLeer_formula", "vanAlbada_formula", "steep_formula", "full_tv_iff_all",
            "full_range_iff_tv", "quad_tv_iff", "excess", "excess_fix", "excess_attained", "uncut_cells", "uncut_fails", "uncut_no_range_limit", "uncut_no_tv_limit", "uncut_three",
            "uncut_three_fails", "entry7_three", "entry8_three", "entry7_no_limit", "entry8_no_limit",
            "fluxStep_burgers", "anyflux_range_iff", "anyflux_tv_iff", "anyflux_minmod_tv_iff", "anyflux_minmod_gap",
            "anyflux_mc_tv_iff", "anyflux_vanLeer_tv_iff", "anyflux_superbee_tv_iff", "anyflux_koren_tv_iff",
            "anyflux_superbeePy_tv_iff", "convex_range_iff", "convex_tv_iff", "RangeCond.convexTVCond",
            "convex_symmetric_tv_iff", "symmetric_limiters", "convex_minmod_tv_iff", "convex_limits_differ",
            "FluxBound.dataBound", "data_range_iff", "data_tv_iff", "data_convex_range_iff", "data_convex_tv_iff",
            "burgers_dataBound", "burgers_convex", "burgers_range", "burgers_tv", "burgers_minmod", "changed_ninth",
            "changed_slope", "changed_speed", "changed_step", "changed_bound", "changed_formula", "changed_fix",
            "changed_room", "changed_quad_tv", "changed_minmod_flux", "changed_flux_range", "changed_flux_tv")

# name: (module, old text, new text, how often the old text occurs, a lemma that must fail)
MUTANTS = {
    "1 - P/9 for 1 - P/8": ("Enough", "1 - P / 8", "1 - P / 9", 11, "extraStep_inRange"),
    "phi r <= P r dropped": ("Enough", "  le_mul : ∀ r, 0 < r → φ r ≤ P * r\n", "", 1, "slope_bounds"),
    "nu |s_j| for nu |u j| in (R)": (
        "Enough", "(hu : ∀ j, ν * |u j| ≤ 1 - P / 8) (hE : SmallExtra ν u E) :\n    InRange",
        "(hu : ∀ j, ν * |bSpeed u j| ≤ 1 - P / 8) (hE : SmallExtra ν u E) :\n    InRange", 1, "extraStep_inRange"),
    "first-order term of StepCondition doubled": (
        "ClassLimitFull", "1 - lam + r / (1 + 2 * r) * (lam - c)\n",
        "1 - lam + 2 * (r / (1 + 2 * r) * (lam - c))\n", 1, "two_speeds"),
    "23/24 for 47/48": ("LimitFormula", "(hs : StepCondition φ lam) : lam ≤ 47 / 48 := by",
                        "(hs : StepCondition φ lam) : lam ≤ 23 / 24 := by", 1, "StepCondition.le_of_one"),
    "16 for 8 in the formula": ("LimitFormula", "(8 * (φ r / r) * (1 - r / (1 + 2 * r)))",
                                "(16 * (φ r / r) * (1 - r / (1 + 2 * r)))", 1, "stepCondition_iff_formula"),
    "lam - y0 for (lam - y0)/2": ("ClassLimitTV", "≤ 1 - (lam - y0) / 2 := by", "≤ 1 - (lam - y0) := by", 1,
                                  "two_speeds_room"),
    "48/49 for 47/48 in (T), quad": ("ClassLimitTV", "lam ≤ 47 / 48 :=", "lam ≤ 48 / 49 :=", 1, "quad_tv_iff"),
    "entropy fix on, uncut limiter": ("Uncut", "classStep φ false nu (uncutData (lam / nu) r0)",
                                      "classStep φ true nu (uncutData (lam / nu) r0)", 2, "uncut_fails"),
    "19/25 for 3/4, minmod, any flux": ("AnyFlux", "C ^ 2 ≤ 3 / 4", "C ^ 2 ≤ 19 / 25", 2, "minmod_tvCond"),
    "1/9 for 1/8 in RangeCond": ("AnyFlux", "C + φ ρ / ρ / 8 ≤ 1", "C + φ ρ / ρ / 9 ≤ 1", 2, "anyflux_range"),
    "second part of TVCond repeats the first": (
        "AnyFlux", "C + φ (1 / r) / (1 / r) / 8 + φ ρ / ρ / 8 - 2 * bk C * φ r ≤ 1", "C + φ ρ / ρ / 8 ≤ 1", 1,
        "anyflux_tv"),
}

LIMITERS = ("minmod", "superbeePy", "vanLeer", "mc")  # numbers 1 to 4
NUS = (Fr(3, 4), Fr(9, 10), Fr(7, 4))


def hashes() -> dict:
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*SOURCES.values(), *VENDORED)}


def mutate(name: str) -> tuple[str, str]:
    """The module of a mutant and its changed text."""
    module, old, new, count, _ = MUTANTS[name]
    text = SOURCES[module].read_text()
    if text.count(old) != count:
        raise SystemExit(f"mutant {name!r}: the text to change occurs {text.count(old)} times, not {count}")
    return module, text.replace(old, new)


def failed_in(text: str, output: str) -> list[str]:
    """The lemmas, theorems and definitions in which Lean reports an error, in order."""
    lines, found = text.split("\n"), []
    for number in re.findall(r"\.lean:(\d+):\d+: error", output):
        heads = (re.match(r"(?:theorem|lemma|def|structure) ([\w.]+)", s) for s in reversed(lines[:int(number)]))
        name = next((h[1] for h in heads if h), "?")
        if name not in found:
            found.append(name)
    return found


# ---------------------------------------------------------------------------------------------- the step and the code

def data_sets() -> list[list[Fr]]:
    """Periodic data: ten chosen sets, then 40 seeded ones of 1 to 9 cells."""
    chosen = [[1, 1, Fr(71, 72), Fr(1, 8), Fr(1, 8), Fr(1, 8)], [1, 1, Fr(35, 36), Fr(5, 36), Fr(5, 36), Fr(5, 36)],
              [-1, 2, -1, 0], [1, -1], [-1, 1], [2, 2, 2], [0, 0, 2, 3, 3, 0, 0], [-1, -1, 1, 1], [-2, 1, 1, -2, 3],
              [5]]
    rng, sets = random.Random(8), [[Fr(x) for x in u] for u in chosen]
    for k in range(40):
        n = rng.randint(1, 9)
        if k % 2:  # few values: equal neighbours, speeds 0, sign changes
            sets.append([Fr(rng.choice((-4, -2, -1, 0, 1, 2, 4)), 4) for _ in range(n)])
        else:
            sets.append([Fr(rng.randint(-60, 60), rng.randint(20, 60)) for _ in range(n)])
    return sets


def features(sets) -> dict:
    """What the data sets contain. The neighbour of the last cell is the first."""
    pairs = [[(u[i], u[(i + 1) % len(u)]) for i in range(len(u))] for u in sets]
    return {"sets": len(sets), "cells": sum(map(len, sets)),
            "sets_with_u_j_negative_and_next_positive": sum(any(a < 0 < b for a, b in p) for p in pairs),
            "sets_with_equal_neighbours": sum(any(a == b for a, b in p) for p in pairs),
            "sets_with_a_speed_0_and_a_jump": sum(any(a == -b != 0 for a, b in p) for p in pairs)}


def cases():
    return [(number, efix, nu) for number in (1, 2, 3, 4) for efix in (False, True) for nu in NUS]


def code_steps(sets) -> list[list[list[Fr]]]:
    """One step of the vendored PyClaw code per case and data set: three wrapped cells on each side of each set."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from physverify.solvers.order2 import exact_step
    row = [u[k % len(u)] for u in sets for k in range(-3, len(u) + 3)]
    out = []
    for number, efix, nu in cases():
        new, at, steps = exact_step(row, nu, number, efix), 0, []
        for u in sets:
            steps.append([Fr(x) for x in new[at + 3:at + 3 + len(u)]])
            at += len(u) + 6
        out.append(steps)
    return out


def eval_module(sets) -> str:
    """The Lean text that prints one step of `pyclawStep` per case and data set."""
    rows = ",\n  ".join("[" + ", ".join(f"({x.numerator} / {x.denominator} : ℚ)" for x in u) + "]" for u in sets)
    asks = "\n".join(f"  IO.println (toString (data.map (one .{LIMITERS[number - 1]} {str(efix).lower()} "
                     f"({nu.numerator} / {nu.denominator}))))" for number, efix, nu in cases())
    return f"""import PyClawStep
import Mathlib.Data.ZMod.Basic
open OrderTwoLimit

def data : List (List ℚ) := [
  {rows}]

def one (lim : PyClawLimiter) (efix : Bool) (nu : ℚ) (l : List ℚ) : List ℚ :=
  match l.length with
  | 0 => []
  | n + 1 => (List.finRange (n + 1)).map (pyclawStep (N := n + 1) lim efix nu fun j => l.getD (ZMod.val j) 0)

#eval do
  IO.println (toString ([PyClawLimiter.minmod, .superbeePy, .vanLeer, .mc].map PyClawLimiter.number))
{asks}
"""


def read_steps(output: str) -> list[list[list[Fr]]]:
    """The steps in Lean's output, one line per case, after a line with the four limiter numbers."""
    first, *lines = output.strip().split("\n")
    if first != "[1, 2, 3, 4]":
        raise SystemExit(f"limiter numbers in Lean: {first}")
    return [[[Fr(x) for x in cells.split(", ")] for cells in re.findall(r"\[([^\[\]]+)\]", line)] for line in lines]


def digest(steps) -> str:
    return hashlib.sha256(json.dumps([[[str(x) for x in u] for u in case] for case in steps]).encode()).hexdigest()


def differing(steps) -> dict:
    """In how many cells the choices matter on these data: the comparison would notice a mix-up."""
    at = {case: steps[k] for k, case in enumerate(cases())}

    def count(a, b):
        return sum(x != y for u, v in zip(a, b) for x, y in zip(u, v))

    out = {"efix off or on": sum(count(at[n, False, nu], at[n, True, nu]) for n in (1, 2, 3, 4) for nu in NUS)}
    for a in (1, 2, 3, 4):
        for b in range(a + 1, 5):
            out[f"limiter {a} or {b}"] = sum(count(at[a, fix, nu], at[b, fix, nu]) for fix in (False, True)
                                             for nu in NUS)
    return out


# -------------------------------------------------------------------------------------------------------------- Lean

def lean(folder: Path, module: str, text: str, env: dict, keep: bool = True) -> dict:
    """Compile one module in `folder`. `keep` is for a module that others import. Warnings are errors, except in the
    imported files: Harten.lean has a linter warning."""
    path = folder / f"{module}.lean"
    path.write_text(text)
    stats = folder / "stats"
    strict = [] if module in IMPORTED else ["-DwarningAsError=true"]
    cmd = ["/usr/bin/time", "-f", "%e %M", "-o", str(stats), "lean", "-j2", *strict, f"--root={folder}", str(path),
           *(["-o", str(folder / f"{module}.olean")] if keep else [])]
    done = subprocess.run(cmd, cwd=LEAN, env=env, capture_output=True, text=True, timeout=roe.LIMIT_S)
    seconds, peak = stats.read_text().split("\n")[-2].split()
    print(f"{module}: exit {done.returncode}, {seconds} s, {int(peak) / 1024 ** 2:.2f} GB peak", flush=True)
    if int(peak) > roe.LIMIT_KB:
        raise SystemExit("over the memory limit")
    return {"exit": done.returncode, "wall_s": float(seconds), "peak_kb": int(peak),
            "output": (done.stdout + done.stderr).replace(f"{folder}/", "")}


def refuse(why: str, output: str = "") -> int:
    print(f"NOT CHECKED: {why}\n{output}", file=sys.stderr)
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--write", action="store_true", help="record the run in check.json")
    a = ap.parse_args()
    for pin in PINS:
        if (a.packages.resolve().parents[1] / pin).read_bytes() != (LEAN / pin).read_bytes():
            ap.error(f"{pin} beside --packages is not ours")
    before = hashes()
    for module, path in SOURCES.items():
        if FORBIDDEN.search(path.read_text()):
            ap.error(f"{module} has a forbidden word")
    runs, mutants = {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "PhysVerify").mkdir()
        libs = [tmp, *map(str, sorted(a.packages.resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for module, path in SOURCES.items():
            run = lean(folder, module, path.read_text(), env)
            if run["exit"]:
                return refuse(module, run["output"])
            runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}

        asks = "".join(f"#check @{t}\n#print axioms {t}\n" for t in THEOREMS)
        imports = "".join(f"import {m}\n" for m in OWN[3:])
        shown = lean(folder, "Shown", f"{imports}open OrderTwoLimit\n{asks}", env, False)
        print(shown["output"])
        found = dict(re.findall(r"'OrderTwoLimit\.([\w.]+)' depends on axioms: \[(.*?)\]", shown["output"], re.S))
        axioms = {t: sorted(re.split(r",\s*", ax)) for t, ax in found.items()}
        if shown["exit"] or list(axioms) != list(THEOREMS) or not all(set(ax) <= AXIOMS for ax in axioms.values()):
            return refuse("the statements or the axioms are not the expected ones")

        sets = data_sets()
        code = code_steps(sets)
        run = lean(folder, "Compare", eval_module(sets), env, False)
        if run["exit"]:
            return refuse("the evaluation", run["output"])
        ours = read_steps(run["output"])
        if ours != code:
            return refuse("pyclawStep is not the vendored code on these data")
        compared = features(sets) | {
            "nu": [str(nu) for nu in NUS], "limiters": list(LIMITERS), "efix": [False, True],
            "cells_compared": sum(len(u) for case in ours for u in case), "cells_different": 0,
            "cells_where_the_choice_matters": differing(ours), "steps_sha256": digest(ours)}
        print(json.dumps(compared, indent=1))

        for name, (*_, must_fail) in MUTANTS.items():
            module, text = mutate(name)
            run = lean(folder, f"{module}Mutant", text, env, False)
            failed = failed_in(text, run["output"])
            print(f"  changed statement {name}: errors in {failed}")
            if not run["exit"] or must_fail not in failed:
                return refuse(f"changed statement {name}", run["output"])
            mutants[name] = {"module": module, "exit": run["exit"], "errors_in": failed}
    if before != hashes():
        ap.error("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": sha256(Path(__file__)),
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lean -j2 [-DwarningAsError=true, own modules] --root=DIR SOURCE -o OLEAN", "runs": runs,
            "wall_s": round(sum(r["wall_s"] for r in runs.values()), 1),
            "peak_kb": max(r["peak_kb"] for r in runs.values()),
            "axioms": axioms, "comparison": compared, "changed_statements": mutants},
            indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""The whole-run theorem for HLL in Lean (research/next-paper/hll-run-lean), checked here without Lean.

The link to the real solver is a test: the flux strings of the problem file are evaluated in binary64 and both
components are compared with f(q_l) + amdq of the vendored `shallow_hll_1D` on seeded random faces.
"""
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from physverify.solvers import pyclaw_step

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "next-paper" / "hll-run-lean"
MODEL = ROOT / "research" / "next-paper" / "derived-cfl" / "fixtures" / "problem.json"

RECORD = json.loads((HERE / "check.json").read_text())
RESULTS = (HERE / "RESULTS.md").read_text()
FINAL = "hll_run_positive"
STANDARD = {"Classical.choice", "Quot.sound", "propext"}

TOLERANCE = 1e-11       # times the size of the terms of the flux, see `size`
FACES = 6000


@pytest.fixture(scope="module")
def problem():
    return json.loads((HERE / "problem.json").read_text())


def compiled(text):
    """One formula as a function of its names, in binary64."""
    code = compile(text.replace("^", "**"), "formula", "eval")
    names = {"sqrt": math.sqrt, "abs": abs, "min": min, "__builtins__": {}}
    return lambda env: eval(code, names, env)


def random_faces():
    """Seeded faces (hL, mL, hR, mR, g): depths over six decades, cell speeds up to five times sqrt(g h)."""
    rng = random.Random(20261223)
    for _ in range(FACES):
        g = 10 ** rng.uniform(-1, 1)
        hL, hR = 10 ** rng.uniform(-3, 3), 10 ** rng.uniform(-3, 3)
        if rng.random() < 0.5:
            hR = hL * rng.uniform(0.5, 2)
        cL, cR, drift = math.sqrt(g * hL), math.sqrt(g * hR), rng.uniform(-4, 4)
        yield hL, hL * cL * (drift + rng.uniform(-1, 1)), hR, hR * cR * (drift + rng.uniform(-1, 1)), g


@pytest.fixture(scope="module")
def solved():
    """(face, f(q_l) + amdq, s1, s2) of the vendored solver, one call for all faces."""
    module = pyclaw_step._exec("riemann/shallow_1D_py.py", {"numpy": np}, "clawpack.riemann.shallow_1D_py")
    faces = list(random_faces())
    hL, mL, hR, mR, _ = np.array(faces).T
    out = []
    for i, face in enumerate(faces):
        q_l, q_r = np.array([[hL[i]], [mL[i]]]), np.array([[hR[i]], [mR[i]]])
        _, s, amdq, _ = module.shallow_hll_1D(q_l, q_r, None, None, {"grav": face[4]})
        f = (face[1], face[1] ** 2 / face[0] + face[4] * face[0] ** 2 / 2)
        out.append((face, [f[c] + float(amdq[c, 0]) for c in (0, 1)], float(s[0, 0]), float(s[1, 0])))
    return out


def size(hL, mL, hR, mR, g):
    """For each component, the size of the terms the flux is made of: rounding errors are relative to these."""
    S = max(abs(mL / hL) + math.sqrt(g * hL), abs(mR / hR) + math.sqrt(g * hR))
    return S * (hL + hR), S * S * (hL + hR)


def worst_errors(flux, solved):
    """The largest error of each component over all faces, relative to `size`."""
    functions, worst = [compiled(f) for f in flux], [0.0, 0.0]
    for face, want, _, _ in solved:
        env = dict(zip(("hL", "mL", "hR", "mR", "g"), face))
        for c, scale in enumerate(size(*face)):
            worst[c] = max(worst[c], abs(functions[c](env) - want[c]) / scale)
    return worst


def test_the_file_differs_from_the_roe_file_only_in_the_flux_and_the_pair_condition(problem):
    roe = json.loads(MODEL.read_text())
    assert list(problem) == list(roe)
    assert {k for k in roe if roe[k] != problem[k]} == {"numerical_flux", "pair_hypotheses"}
    assert problem["pair_hypotheses"] == []


def test_the_flux_of_the_file_is_the_flux_of_the_solver(problem, solved):
    assert max(worst_errors(problem["numerical_flux"], solved)) < TOLERANCE


def test_the_faces_reach_every_branch(solved):
    right = sum(s1 > 0 for _, _, s1, _ in solved)
    left = sum(s2 < 0 for _, _, _, s2 in solved)
    middle = sum(s1 < 0 < s2 for _, _, s1, s2 in solved)
    assert min(right, left, middle) > FACES // 20
    assert right + left + middle == FACES


def test_the_comparison_rejects_a_wrong_flux(problem, solved):
    """The speed uR + cR dropped from s2, in each component in turn."""
    roe = "-((mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR)) + sqrt(g*(hL + hR)/2))"
    old = f"min({roe}, -(mR/hR + sqrt(g*hR)))"
    for c in (0, 1):
        flux = list(problem["numerical_flux"])
        assert flux[c].count(old) == 3
        flux[c] = flux[c].replace(old, roe)
        worst = worst_errors(flux, solved)
        assert worst[c] > 1e-3 and worst[1 - c] < TOLERANCE


def test_the_two_speeds_that_the_file_leaves_out_never_matter(solved):
    """The solver takes both the min and the max over four numbers. The file drops ubar + cbar and uL + cL from the
    min, ubar - cbar and uR - cR from the max: each lies on the wrong side of one that stays, as the c are positive."""
    for (hL, mL, hR, mR, g), _, s1, s2 in solved:
        a, b = math.sqrt(hL), math.sqrt(hR)
        u, c = (mL / a + mR / b) / (a + b), math.sqrt(g * (hL + hR) / 2)
        lo, hi = min(u - c, mL / hL - math.sqrt(g * hL)), max(u + c, mR / hR + math.sqrt(g * hR))
        scale = abs(u) + c + abs(mL / hL) + abs(mR / hR) + math.sqrt(g * hL) + math.sqrt(g * hR)
        assert abs(s1 - lo) <= 1e-14 * scale and abs(s2 - hi) <= 1e-14 * scale


def step(flux, cells, lam):
    """The two depths after one step of two cells with ghost copies, g = 1."""
    depth_flux = compiled(flux)
    left, right = cells
    F = [depth_flux(dict(zip(("hL", "mL", "hR", "mR", "g"), (*a, *b, 1.0))))
         for a, b in ((left, left), (left, right), (right, right))]
    return left[0] - lam * (F[1] - F[0]), right[0] - lam * (F[2] - F[1])


def test_the_examples_against_the_changed_statements(problem):
    """The table in RESULTS.md, in binary64: each start meets the changed hypothesis and breaks the changed claim."""
    flux = problem["numerical_flux"][0]
    dropped = flux.replace(*ask("check.MUTANTS['uR + cR dropped from s2'][1][0][:2]"))
    assert dropped != flux

    def cfl(cells, lam):
        return lam * max(abs(m / h) + math.sqrt(h) for h, m in cells)

    fast, apart, thin = ((1, -6), (25, 150)), ((4, -24), (4, 24)), ((1 / 25, -19 / 125), (1 / 25, 19 / 125))
    assert cfl(fast, 2 / 11) == pytest.approx(2) and step(flux, fast, 2 / 11)[1] == pytest.approx(-11)
    assert cfl(apart, 1 / 8) == 1 and step(dropped, apart, 1 / 8)[0] == pytest.approx(-4 / 5)
    assert min(step(flux, apart, 1 / 8)) > 0        # the right flux keeps this start positive
    assert cfl(thin, 1 / 4) == pytest.approx(1) and step(flux, thin, 1 / 4) == pytest.approx((1 / 500, 1 / 500))
    for row in ("| CFL number at most 2 | (1, −6), (25, 150) | 2/11 | depth −11 in cell 2 |",
                "| uR + cR dropped from s2 | (4, −24), (4, 24) | 1/8 | depth −4/5 in cell 1 |",
                "| depths > 1/100 | (1/25, −19/125), (1/25, 19/125) | 1/4 | depth 1/500 in both cells |"):
        assert row in RESULTS


def ask(expression: str):
    """The value of an expression about check.py, in a process of its own: another directory has a `check` too."""
    code = ("import json, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); import check\n"
            f"print(json.dumps({expression}))")
    done = subprocess.run([sys.executable, "-c", code, str(HERE)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_record_belongs_to_these_files():
    assert RECORD["sources"] == ask("check.hashes()")
    assert RECORD["check_py_sha256"] == ask("check.sha256(check.HERE / 'check.py')")
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == ask("check.sha256(check.LEAN / 'lake-manifest.json')")


def test_the_bytes_in_lean_are_the_problem_file():
    ours, raw = "check.text_of('HllProblem') == check.problem_module", "check.PROBLEM.read_bytes()"
    assert ask(f"[{ours}({raw}), {ours}({raw}.replace(b'positive', b'positivf', 1))]") == [True, False]


def test_every_module_compiled_and_only_the_standard_axioms_are_used():
    assert list(RECORD["runs"]) == ask("list(check.SOURCES)")
    assert all(run["exit"] == 0 for run in RECORD["runs"].values())
    assert {f"{m}.lean" for m in ask("check.OWN")} == {p.name for p in HERE.glob("*.lean")}
    assert list(RECORD["axioms"]) == ask("list(check.THEOREMS)") and FINAL in RECORD["axioms"]
    assert all(set(axioms) == STANDARD for axioms in RECORD["axioms"].values())


def test_no_module_skips_a_proof():
    assert ask("[m for m in check.SOURCES if check.FORBIDDEN.search(check.text_of(m))]") == []
    assert ask("[bool(check.FORBIDDEN.search(s)) for s in ('by sorry', 'by native_decide', 'axiom a : 1 = 2')]") == [
        True, True, True]


def test_lean_rejected_every_changed_statement():
    """The changes still apply to the sources: check.mutate counts the text it replaces."""
    changed = ask("{n: [list(check.mutate(n)), any(t != check.text_of(m) for m, t in check.mutate(n).items()),"
                  " c[2], c[3]] for n, c in check.MUTANTS.items()}")
    assert len(changed) == 3 and list(changed) == list(RECORD["mutants"])
    for name, (modules, differs, last, must_fail) in changed.items():
        run = RECORD["mutants"][name]
        assert differs and modules[-1] == run["module"] == last and run["exit"] != 0 and must_fail in run["errors_in"]
        assert f"| {name} | {', '.join(f'`{t}`' for t in run['errors_in'])} |" in RESULTS


def test_the_results_file_quotes_the_sources():
    source = "\n".join((HERE / f"{m}.lean").read_text() for m in ask("check.OWN"))
    quoted = [q.strip() for q in re.findall(r"```lean\n(.*?)```", RESULTS, re.S)]
    for text in quoted:
        assert f"\n{text} := by\n" in source, text
    assert [re.match(r"theorem (\w+)", q)[1] for q in quoted] == [
        FINAL, "hll_run_from_the_roe_start", "hll_run_from_rowStart"]
    assert f"{RECORD['wall_s']} s in all, peak {RECORD['peak_kb'] / 1024 ** 2:.2f} GiB" in RESULTS


def test_the_final_theorem_has_no_hidden_hypothesis_and_no_pair_condition():
    text = (HERE / "HllRun.lean").read_text()
    assert not re.search(r"^(variable|include|axiom|section)\b", text, re.M)
    assert "Pair" not in text
    statement = re.search(rf"^theorem {FINAL} : (.*?) := by\n", text, re.M | re.S)[1]
    assert " ".join(statement.split()) == (
        "∃ p : Problem, readProblem hllBytes = some p ∧ "
        "∀ (g : ℝ) (n : ℕ) (W : Row), 0 < g → (∀ i < n, 0 < (W i).1) → "
        "∀ (N : ℕ) (lam : ℕ → ℝ), "
        "(∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt g (p.rowRun g n lam W k i) ≤ 1) → "
        "∀ k ≤ N, (∀ i < n, 0 < (p.rowRun g n lam W k i).1) ∧ "
        "p.PositiveRow g n (p.rowRun g n lam W k) ∧ p.DefinedRow g n (p.rowRun g n lam W k)")

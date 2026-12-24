"""The whole-run theorem for Roe's scheme with the second Harten-Hyman fix in Lean (research/next-paper/hh2-run-lean),
checked here without Lean.

The link to the code of ROE_EFIX.md is a test: the flux strings of the problem file are evaluated in binary64 and both
components are compared with `middle_flux` of research/milestone-sw/roe_efix.py on seeded random faces. At a face where
a wave has l = d = 0 the formula divides 0 by 0 and Python refuses it, while the flux of the script is finite.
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

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "next-paper" / "hh2-run-lean"
HH1 = ROOT / "research" / "next-paper" / "hh1-run-lean" / "problem.json"
EFIX = ROOT / "research" / "milestone-sw" / "roe_efix.py"

RECORD = json.loads((HERE / "check.json").read_text())
RESULTS = (HERE / "RESULTS.md").read_text()
FINAL = "hh2_scheme_run_positive"
STANDARD = {"Classical.choice", "Quot.sound", "propext"}

TOLERANCE = 1e-11       # times the size of the terms of the flux, see `size`
FACES = 6000
NAMES = ("hL", "mL", "hR", "mR", "g")


@pytest.fixture(scope="module")
def problem():
    return json.loads((HERE / "problem.json").read_text())


@pytest.fixture(scope="module")
def middle_flux():
    """The function of the script behind ROE_EFIX.md, read without leaving a name in sys.modules."""
    names = {"__name__": "roe_efix_for_hh2", "__file__": str(EFIX)}
    exec(compile(EFIX.read_text(), str(EFIX), "exec"), names)
    return names["middle_flux"]


def compiled(text):
    """One formula as a function of its names, in binary64."""
    code = compile(text.replace("^", "**"), "formula", "eval")
    names = {"sqrt": math.sqrt, "abs": abs, "min": min, "__builtins__": {}}
    return lambda env: eval(code, names, env)


@pytest.fixture(scope="module")
def faces():
    """Seeded faces (hL, mL, hR, mR, g): depths over six decades, cell speeds up to five times sqrt(g h)."""
    rng, out = random.Random(20261223), []
    for _ in range(FACES):
        g = 10 ** rng.uniform(-1, 1)
        hL, hR = 10 ** rng.uniform(-3, 3), 10 ** rng.uniform(-3, 3)
        if rng.random() < 0.5:
            hR = hL * rng.uniform(0.5, 2)
        cL, cR, drift = math.sqrt(g * hL), math.sqrt(g * hR), rng.uniform(-4, 4)
        other = drift if rng.random() < 0.5 else -drift     # half of the faces: the cells move apart or collide
        out.append((hL, hL * cL * (drift + rng.uniform(-1, 1)), hR, hR * cR * (other + rng.uniform(-1, 1)), g))
    return out


def reference(faces, middle_flux, fix="hh2"):
    """`middle_flux` has g = 1: for other g, scale depth and momentum by g, and divide both components by g."""
    hL, mL, hR, mR, g = np.array(faces).T
    return [f / g for f in middle_flux(g * hL, g * mL, g * hR, g * mR, fix)]


def size(hL, mL, hR, mR, g):
    """For each component, the size of the terms the flux is made of: rounding errors are relative to these."""
    S = max(abs(mL / hL) + math.sqrt(g * hL), abs(mR / hR) + math.sqrt(g * hR))
    return S * (hL + hR), S * S * (hL + hR)


def worst_errors(flux, faces, middle_flux, fix="hh2"):
    """The largest error of each component over all faces, relative to `size`."""
    want = reference(faces, middle_flux, fix)
    functions, worst = [compiled(f) for f in flux], [0.0, 0.0]
    for i, face in enumerate(faces):
        env = dict(zip(NAMES, face))
        for c, scale in enumerate(size(*face)):
            worst[c] = max(worst[c], abs(functions[c](env) - want[c][i]) / scale)
    return worst


def waves(hL, mL, hR, mR, g):
    """(l, d) of the two waves, by the definition."""
    a, b, uL, uR = math.sqrt(hL), math.sqrt(hR), mL / hL, mR / hR
    u, c = (a * uL + b * uR) / (a + b), math.sqrt(g * (hL + hR) / 2)
    out = []
    for sign in (-1, 1):
        lam, left, right = u + sign * c, uL + sign * math.sqrt(g * hL), uR + sign * math.sqrt(g * hR)
        out.append((lam, max(0, lam - left, right - lam)))
    return out


def branches(face):
    """Where the two waves go: "left" if l <= -d, "right" if l >= d, "fixed" if |l| < d."""
    return tuple("fixed" if abs(lam) < d else "left" if lam < 0 else "right" for lam, d in waves(*face))


def test_the_file_differs_from_the_hh1_file_only_in_the_flux(problem):
    hh1 = json.loads(HH1.read_text())
    assert list(problem) == list(hh1)
    assert {k for k in hh1 if hh1[k] != problem[k]} == {"numerical_flux"}
    assert problem["pair_hypotheses"] == [] and problem["speed"] == "abs(m/h) + sqrt(g*h)"


def test_the_flux_of_the_file_is_the_flux_of_the_script(problem, faces, middle_flux):
    assert max(worst_errors(problem["numerical_flux"], faces, middle_flux)) < TOLERANCE


def test_the_faces_reach_every_branch(faces):
    """Each wave goes left, goes right and is fixed; and so does each pair of these that is possible. On many faces a
    wave has d = 0 and l != 0."""
    seen = [branches(face) for face in faces]
    for wave in (0, 1):
        for way in ("left", "right", "fixed"):
            assert sum(s[wave] == way for s in seen) > FACES // 50, (wave, way)
        assert sum(waves(*face)[wave][1] == 0 != waves(*face)[wave][0] for face in faces) > FACES // 50
    for pair in (("left", "left"), ("left", "right"), ("right", "right"), ("fixed", "right"), ("left", "fixed"),
                 ("fixed", "fixed")):
        assert seen.count(pair) >= 20, pair


def test_no_gap_in_both_waves(problem, middle_flux):
    """Equal cells: d = 0 for both waves, and here l != 0 for both. The formula is defined and is the flux."""
    still = [(h, h * u, h, h * u, 1.0) for h in (0.25, 1.0, 4.0) for u in (-3.0, -0.75, 0.0, 0.25, 5.0)]
    assert all(d == 0 != lam for face in still for lam, d in waves(*face))
    assert max(worst_errors(problem["numerical_flux"], still, middle_flux)) < TOLERANCE


@pytest.mark.parametrize("wave, u", [(0, 1.0), (1, -1.0)])
def test_the_formula_divides_zero_by_zero_where_l_and_d_are_zero(problem, middle_flux, wave, u):
    """The face of `undefined_face` in Hh2Flux.lean and its mirror image. The flux of the script is (m, m^2/h + h^2/2)
    there, as the flux by cases is."""
    face = (1.0, u, 1.0, u, 1.0)
    assert waves(*face)[wave] == (0, 0)
    for formula in problem["numerical_flux"]:
        with pytest.raises(ZeroDivisionError):
            compiled(formula)(dict(zip(NAMES, face)))
    assert [float(f[0]) for f in reference([face], middle_flux)] == [u, 1.5]


def test_the_comparison_rejects_a_wrong_flux(problem, faces, middle_flux):
    """No fix on wave 1, in each component in turn; the file of the first fix; and the other fixes in the script."""
    l1 = "(mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR)) - sqrt(g*(hL + hR)/2)"
    old = f"(-min(min(-abs({l1}), mL/hL - sqrt(g*hL) - ({l1})), {l1} - (mR/hR - sqrt(g*hR))))"
    for c in (0, 1):
        flux = list(problem["numerical_flux"])
        assert flux[c].count(old) == 2
        flux[c] = flux[c].replace(old, f"abs({l1})")
        worst = worst_errors(flux, faces, middle_flux)
        assert worst[c] > 1e-3 and worst[1 - c] < TOLERANCE
    assert min(worst_errors(json.loads(HH1.read_text())["numerical_flux"], faces, middle_flux)) > 1e-3
    for fix in ("hh1", "none"):
        assert min(worst_errors(problem["numerical_flux"], faces, middle_flux, fix)) > 1e-3


def step(flux, cells, lam):
    """The depths after one step of a row of cells with a ghost copy at each end, g = 1."""
    depth_flux = compiled(flux)
    row = [cells[0], *cells, cells[-1]]
    F = [depth_flux(dict(zip(("hL", "mL", "hR", "mR", "g"), (*a, *b, 1.0)))) for a, b in zip(row, row[1:])]
    return [h - lam * (right - left) for (h, _), left, right in zip(cells, F, F[1:])]


def test_the_examples_against_the_changed_statements(problem):
    """The table in RESULTS.md, in binary64: each start meets the changed hypothesis and breaks the changed claim."""
    flux = problem["numerical_flux"][0]
    unfixed = flux.replace(*ask("check.MUTANTS['q1 = |l1|'][1][0][:2]"))
    assert unfixed != flux

    def cfl(cells, lam):
        return lam * max(abs(m / h) + math.sqrt(h) for h, m in cells)

    apart = ((1, -10000), (1 / 49, 70006 / 343))
    spread = ((1 / 16, -19 / 80), (1 / 100, 1 / 25), (1 / 16, 21 / 160))
    thin = ((1 / 64, 0), (1 / 64, -1 / 32), (1 / 64, 1 / 32))
    assert cfl(apart, 8 / 90009) == pytest.approx(8 / 9)
    assert step(flux, apart, 8 / 90009)[0] == pytest.approx(-0.000238, abs=5e-7)
    assert min(step(flux, apart, 0.8885 / 10001)) > 0   # the same start below the limit
    assert cfl(spread, 35 / 164) == pytest.approx(7 / 8)
    assert step(unfixed, spread, 35 / 164)[1] == pytest.approx(-0.0695, abs=5e-5)
    assert min(step(flux, spread, 35 / 164)) > 0        # the right flux keeps this start positive
    assert cfl(thin, 7 / 17) == pytest.approx(7 / 8)
    assert 0 < step(flux, thin, 7 / 17)[1] == pytest.approx(0.0028, abs=5e-5)
    for row in ("| CFL number at most 8/9 | (1, −10000), (1/49, 70006/343) | 8/90009 | depth −0.000238 in cell 1 |",
                "| q1 = \\|l1\\| | (1/16, −19/80), (1/100, 1/25), (1/16, 21/160) | 35/164 | depth −0.0695 in cell 2 |",
                "| depths > 1/100 | (1/64, 0), (1/64, −1/32), (1/64, 1/32) | 7/17 | depth 0.0028 in cell 2 |"):
        assert row in RESULTS


def kappa(t):
    return (9 + 5 * t ** 2 - 2 * t ** 3 - t ** 2 * (1 + t) * (3 - t) / math.sqrt((1 + t ** 2) / 2)) / 8


@pytest.mark.parametrize("cfl", [0.889, 0.9, 1, 2])
def test_the_start_above_the_limit(problem, cfl):
    """The start of `hh2_limit` with the numbers of its proof, in binary64; and the same start at CFL number 0.8885."""
    t = max((i / 10 ** 4 for i in range(10 ** 4 + 1)), key=kappa)
    assert t == pytest.approx(0.119, abs=1e-3) and 0.88856 < 1 / kappa(t) < 0.88857
    V = (2 + 13 * cfl) / (cfl * kappa(t) - 1) + 10
    cells = ((1, -V), (t ** 2, t ** 2 * (V + 1 - t)))
    assert [abs(m / h) + math.sqrt(h) for h, m in cells] == pytest.approx([V + 1, V + 1])
    flux = problem["numerical_flux"][0]
    assert step(flux, cells, cfl / (V + 1))[0] < -1e-4 < 0 < min(step(flux, cells, 0.8885 / (V + 1)))
    assert "V = (2 + 13C)/(C·κ₂ − 1) + 10 and lam = C/(V + 1)" in RESULTS


def mirror_step(functions, g, h, V, lam):
    """One step of the two cells (h, -hV), (h, hV) with the formulas of the file: both cells, both components."""
    row = [(h, -h * V)] * 2 + [(h, h * V)] * 2
    F = [[f(dict(zip(NAMES, (*a, *b, g)))) for f in functions] for a, b in zip(row, row[1:])]
    return [[u - lam * (right - left) for u, left, right in zip(*cell)] for cell in zip(row[1:3], F, F[1:])]


def closed_form(g, h, V, lam):
    """`nextDepth` and `nextVel` of Hh2Stall.lean."""
    return h * (1 - lam * V), V + lam * (V * V - g * h) / (2 * (1 - lam * V))


# (g, h, V) with sqrt(g h) < V: just above, wet pairs, far apart, thin cells
MIRRORS = [(1, 1, 1.001), (1, 1, 1.5), (9.81, 0.1, 3), (0.5, 4, 1.6), (1, 1e-4, 1), (1, 0.01, 1), (2, 3, 50)]


@pytest.mark.parametrize("g, h, V", MIRRORS)
def test_one_step_of_equal_depths_has_the_closed_form(problem, g, h, V):
    functions = [compiled(f) for f in problem["numerical_flux"]]
    c = math.sqrt(g * h)
    assert c < V
    for cfl in (1 / 50, 1 / 2, 0.8885, 1):
        lam = cfl / (V + c)
        H, W = closed_form(g, h, V, lam)
        left, right = mirror_step(functions, g, h, V, lam)
        assert H > 0 and left == pytest.approx([H, -H * W], rel=1e-9) and right == pytest.approx([H, H * W], rel=1e-9)
        assert lam + 2 / (W - math.sqrt(g * H)) <= 2 / (V - c) * (1 + 1e-12)


def stalled_run(functions, g, h, V, cfl, steps):
    """The sums of lam after each step, for a run by the formulas of the file. It stops early once V > 1e6."""
    out, total = [], 0.0
    for _ in range(steps):
        lam = cfl / (V + math.sqrt(g * h))
        _, (h, m) = mirror_step(functions, g, h, V, lam)
        V, total = m / h, total + lam
        assert h > 0
        out.append(total)
        if V > 1e6:
            break
    return out, V


@pytest.mark.parametrize("cfl", [1 / 2, 1 / 50])
@pytest.mark.parametrize("g, h, V", MIRRORS[1:])
def test_the_total_time_stays_below_the_bound(problem, g, h, V, cfl):
    functions = [compiled(f) for f in problem["numerical_flux"]]
    sums, last = stalled_run(functions, g, h, V, cfl, 5000)
    assert last > 1e6 and sums[-1] < 2 / (V - math.sqrt(g * h))


def test_the_changed_stall_statements_are_false(problem):
    """1 in place of 2: four steps at CFL number 1/2. `<=` in place of `<`: V = c, where the scheme does not move V, so
    the time has no bound; in Lean the changed right side is 2/0 = 0."""
    functions = [compiled(f) for f in problem["numerical_flux"]]
    sums, _ = stalled_run(functions, 1, 0.01, 1, 0.5, 4)
    assert sums[-1] == pytest.approx(1.1919, abs=5e-5) and 1 / (1 - 0.1) == pytest.approx(1.1111, abs=5e-5)
    assert sums[-2] < 1 / (1 - 0.1) < sums[-1] < 2 / (1 - 0.1)
    assert "add up to 1.1919, and\n1/(V − √h) = 1.1111" in RESULTS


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
    ours, raw = "check.text_of('Hh2Problem') == check.problem_module", "check.PROBLEM.read_bytes()"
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
    assert len(changed) == 5 and list(changed) == list(RECORD["mutants"])
    for name, (modules, differs, last, must_fail) in changed.items():
        run, cell = RECORD["mutants"][name], name.replace("|", "\\|")
        assert differs and modules[-1] == run["module"] == last and run["exit"] != 0 and must_fail in run["errors_in"]
        assert f"| {cell} | {', '.join(f'`{t}`' for t in run['errors_in'])} |" in RESULTS


def test_the_results_file_quotes_the_sources():
    source = "\n".join((HERE / f"{m}.lean").read_text() for m in ask("check.OWN"))
    quoted = [q.strip() for q in re.findall(r"```lean\n(.*?)```", RESULTS, re.S)]
    for text in quoted:
        whole = f"\n{text}\n\n" if " def " in text or text.startswith("def ") else f"\n{text} :="
        assert whole in source, text
    assert [re.search(r"(?:theorem|def) (\w+)", q)[1] for q in quoted] == [
        "gap", "fix2", "schemeFlux", "waveSpeed", "K", "kappa2", "one_div_kappa2", FINAL, "OneFace", "hh2_run_positive",
        "hh2_run_defined_iff", "apart", "hh2_limit", "mirror", "hh2_run_stalls", "hh2_stalls_at_every_cfl"]
    assert f"{RECORD['wall_s']} s in all, peak {RECORD['peak_kb'] / 1024 ** 2:.2f} GiB" in RESULTS


def test_the_final_theorems_have_no_hidden_hypothesis_and_no_pair_condition():
    text = (HERE / "Hh2Run.lean").read_text()
    assert not re.search(r"^(variable|include|axiom|section)\b", text, re.M)
    assert "Pair" not in text

    def statement(name, end):
        return " ".join(re.search(rf"^theorem {name} (.*?) {end}\n", text, re.M | re.S)[1].split())

    assert statement(FINAL, ":=") == (
        "(g : ℝ) (n : ℕ) (W : Row) (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1) (N : ℕ) (lam : ℕ → ℝ) "
        "(cfl : ∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * waveSpeed g (schemeRun g n lam W k i) ≤ 1 / kappa2) : "
        "∀ k ≤ N, ∀ i < n, 0 < (schemeRun g n lam W k i).1")
    assert statement("hh2_run_positive", ":= by") == (
        ": ∃ p : Problem, readProblem hh2Bytes = some p ∧ "
        "∀ (g : ℝ) (n : ℕ) (W : Row), 0 < g → (∀ i < n, 0 < (W i).1) → "
        "∀ (N : ℕ) (lam : ℕ → ℝ), "
        "(∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt g (p.rowRun g n lam W k i) ≤ 1 / kappa2) → "
        "∀ k ≤ N, (∀ i < n, 0 < (p.rowRun g n lam W k i).1) ∧ "
        "p.PositiveRow g n (p.rowRun g n lam W k) ∧ p.rowRun g n lam W k = schemeRun g n lam W k")


def test_the_qualification_stands_beside_the_theorem_about_the_file():
    """`DefinedRow` is not concluded; the docstring and RESULTS.md say so next to the statement."""
    text = (HERE / "Hh2Run.lean").read_text()
    doc = " ".join(text[:text.index("theorem hh2_run_positive")].rsplit("/--", 1)[1].split())
    assert "not a theorem about the bytes alone" in doc and "0/0 = 0" in doc and "`DefinedRow` is not concluded" in doc
    after = RESULTS[RESULTS.index("theorem hh2_run_positive"):].split("```", 1)[1]
    assert after.strip().startswith("**This is not a theorem about the bytes alone.**")

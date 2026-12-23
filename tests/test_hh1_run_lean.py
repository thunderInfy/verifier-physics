"""The whole-run theorem for Roe's scheme with the first Harten-Hyman fix in Lean (research/next-paper/hh1-run-lean),
checked here without Lean.

The link to the code of ROE_EFIX.md is a test: the flux strings of the problem file are evaluated in binary64 and both
components are compared with `middle_flux` of research/milestone-sw/roe_efix.py on seeded random faces.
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
HERE = ROOT / "research" / "next-paper" / "hh1-run-lean"
HLL = ROOT / "research" / "next-paper" / "hll-run-lean" / "problem.json"
EFIX = ROOT / "research" / "milestone-sw" / "roe_efix.py"

RECORD = json.loads((HERE / "check.json").read_text())
RESULTS = (HERE / "RESULTS.md").read_text()
FINAL = "hh1_run_positive"
STANDARD = {"Classical.choice", "Quot.sound", "propext"}

TOLERANCE = 1e-11       # times the size of the terms of the flux, see `size`
FACES = 6000


@pytest.fixture(scope="module")
def problem():
    return json.loads((HERE / "problem.json").read_text())


@pytest.fixture(scope="module")
def middle_flux():
    """The function of the script behind ROE_EFIX.md, read without leaving a name in sys.modules."""
    names = {"__name__": "roe_efix_for_hh1", "__file__": str(EFIX)}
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


def size(hL, mL, hR, mR, g):
    """For each component, the size of the terms the flux is made of: rounding errors are relative to these."""
    S = max(abs(mL / hL) + math.sqrt(g * hL), abs(mR / hR) + math.sqrt(g * hR))
    return S * (hL + hR), S * S * (hL + hR)


def worst_errors(flux, faces, middle_flux, fix="hh1"):
    """The largest error of each component over all faces, relative to `size`. The script has g = 1: for other g, scale
    depth and momentum by g, and divide both components of the flux by g."""
    hL, mL, hR, mR, g = np.array(faces).T
    want = [f / g for f in middle_flux(g * hL, g * mL, g * hR, g * mR, fix)]
    functions, worst = [compiled(f) for f in flux], [0.0, 0.0]
    for i, face in enumerate(faces):
        env = dict(zip(("hL", "mL", "hR", "mR", "g"), face))
        for c, scale in enumerate(size(*face)):
            worst[c] = max(worst[c], abs(functions[c](env) - want[c][i]) / scale)
    return worst


def branches(hL, mL, hR, mR, g):
    """Where the two waves go, by the definition: "left" if l <= -d, "right" if l >= d, "fixed" if |l| < d."""
    a, b, uL, uR = math.sqrt(hL), math.sqrt(hR), mL / hL, mR / hR
    u, c = (a * uL + b * uR) / (a + b), math.sqrt(g * (hL + hR) / 2)
    out = []
    for sign in (-1, 1):
        lam, left, right = u + sign * c, uL + sign * math.sqrt(g * hL), uR + sign * math.sqrt(g * hR)
        d = max(0, lam - left, right - lam)
        out.append("fixed" if abs(lam) < d else "left" if lam < 0 else "right")
    return tuple(out)


def test_the_file_differs_from_the_hll_file_only_in_the_flux(problem):
    hll = json.loads(HLL.read_text())
    assert list(problem) == list(hll)
    assert {k for k in hll if hll[k] != problem[k]} == {"numerical_flux"}
    assert problem["pair_hypotheses"] == [] and problem["speed"] == "abs(m/h) + sqrt(g*h)"


def test_the_flux_of_the_file_is_the_flux_of_the_script(problem, faces, middle_flux):
    assert max(worst_errors(problem["numerical_flux"], faces, middle_flux)) < TOLERANCE


def test_the_faces_reach_every_branch(faces):
    """Each wave goes left, goes right and is fixed; and so does each pair of these that is possible."""
    seen = [branches(*face) for face in faces]
    for wave in (0, 1):
        for way in ("left", "right", "fixed"):
            assert sum(s[wave] == way for s in seen) > FACES // 50, (wave, way)
    for pair in (("left", "left"), ("left", "right"), ("right", "right"), ("fixed", "right"), ("left", "fixed"),
                 ("fixed", "fixed")):
        assert seen.count(pair) >= 20, pair


def test_the_comparison_rejects_a_wrong_flux(problem, faces, middle_flux):
    """No fix on wave 1, in each component in turn; and the other fix and no fix in the script."""
    l1 = "(mL/sqrt(hL) + mR/sqrt(hR))/(sqrt(hL) + sqrt(hR)) - sqrt(g*(hL + hR)/2)"
    old = f"(-min(min(-abs({l1}), mL/hL - sqrt(g*hL) - ({l1})), {l1} - (mR/hR - sqrt(g*hR))))"
    for c in (0, 1):
        flux = list(problem["numerical_flux"])
        assert flux[c].count(old) == 1
        flux[c] = flux[c].replace(old, f"abs({l1})")
        worst = worst_errors(flux, faces, middle_flux)
        assert worst[c] > 1e-3 and worst[1 - c] < TOLERANCE
    for fix in ("hh2", "none"):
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

    apart = ((1, -4), (1 / 4, 9 / 8))
    spread = ((1 / 16, -19 / 80), (1 / 100, 1 / 25), (1 / 16, 21 / 160))
    thin = ((1 / 64, 0), (1 / 64, -1 / 32), (1 / 64, 1 / 32))
    assert cfl(apart, 1 / 5) == pytest.approx(1) and step(flux, apart, 1 / 5)[0] == pytest.approx(-0.0937, abs=5e-5)
    assert min(step(flux, apart, 2 / 15)) > 0           # the same start at CFL number 2/3
    assert cfl(spread, 20 / 123) == pytest.approx(2 / 3)
    assert step(unfixed, spread, 20 / 123)[1] == pytest.approx(-0.1519, abs=5e-5)
    assert min(step(flux, spread, 20 / 123)) > 0        # the right flux keeps this start positive
    assert cfl(thin, 16 / 51) == pytest.approx(2 / 3)
    assert 0 < step(flux, thin, 16 / 51)[1] == pytest.approx(0.0058, abs=5e-5)
    for row in ("| CFL number at most 1 | (1, −4), (1/4, 9/8) | 1/5 | depth −0.0937 in cell 1 |",
                "| q1 = \\|l1\\| | (1/16, −19/80), (1/100, 1/25), (1/16, 21/160) | 20/123 | depth −0.1519 in cell 2 |",
                "| depths > 1/100 | (1/64, 0), (1/64, −1/32), (1/64, 1/32) | 16/51 | depth 0.0058 in cell 2 |"):
        assert row in RESULTS


@pytest.mark.parametrize("cfl", [0.67, 0.7, 0.8, 1, 2])
def test_the_start_above_the_limit(problem, cfl):
    """The start of `hh1_limit` with the numbers of its proof, in binary64; and the same start at CFL number 2/3."""
    t, V = (1.5 * cfl - 1) / (2 * cfl), 3 / (1.5 * cfl - 1) + 2
    cells = ((1, -V), (t ** 2, t ** 2 * (V + 1 - t)))
    assert [abs(m / h) + math.sqrt(h) for h, m in cells] == pytest.approx([V + 1, V + 1])
    flux = problem["numerical_flux"][0]
    assert step(flux, cells, cfl / (V + 1))[0] < -1e-4 < 0 < min(step(flux, cells, 2 / 3 / (V + 1)))
    assert "t = (3C/2 − 1)/(2C), V = 3/(3C/2 − 1) + 2 and lam = C/(V + 1)" in RESULTS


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
    ours, raw = "check.text_of('Hh1Problem') == check.problem_module", "check.PROBLEM.read_bytes()"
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
        FINAL, "one_face", "fixedSpeed", "fixedSpeed_eq", "apart", "hh1_limit"]
    assert f"{RECORD['wall_s']} s in all, peak {RECORD['peak_kb'] / 1024 ** 2:.2f} GiB" in RESULTS


def test_the_final_theorem_has_no_hidden_hypothesis_and_no_pair_condition():
    text = (HERE / "Hh1Run.lean").read_text()
    assert not re.search(r"^(variable|include|axiom|section)\b", text, re.M)
    assert "Pair" not in text
    statement = re.search(rf"^theorem {FINAL} : (.*?) := by\n", text, re.M | re.S)[1]
    assert " ".join(statement.split()) == (
        "∃ p : Problem, readProblem hh1Bytes = some p ∧ "
        "∀ (g : ℝ) (n : ℕ) (W : Row), 0 < g → (∀ i < n, 0 < (W i).1) → "
        "∀ (N : ℕ) (lam : ℕ → ℝ), "
        "(∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * p.speedAt g (p.rowRun g n lam W k i) ≤ 2 / 3) → "
        "∀ k ≤ N, (∀ i < n, 0 < (p.rowRun g n lam W k i).1) ∧ "
        "p.PositiveRow g n (p.rowRun g n lam W k) ∧ p.DefinedRow g n (p.rowRun g n lam W k)")

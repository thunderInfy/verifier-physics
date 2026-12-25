"""The binary64 quartic oscillator behind `research/lagrangian-to-code/lean/QuarticRounding.lean`, against running code.

The Lean theorem is about `quarticProg 18` executed with every operation rounded to a nearest double. These tests check,
on examples, that the literal is the program written here, that Python and the compiled C agree on it bit for bit, that
an observed drift is below the proved bound, and that one iteration instead of 18 breaks it. They are tests, not
proof: the bound itself is proved in Lean. That Python rounds each operation to nearest is tested in
test_midpoint_rounding.py."""
from __future__ import annotations

import dataclasses
import json
import random
import re
import shutil
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

import pytest

from physverify.expr import to_lean
from physverify.kernel import load_kernel, run_float
from physverify.kernel_c import emit
from physverify.pipeline import CFLAGS, c_compile, c_states, drifts, energy, eps

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/lagrangian-to-code/lean"
STEP = (DIR / "QuarticStep.lean").read_text()
CC = shutil.which("cc")
START = {"q": 1.0, "p": 0.0, "h": 0.125, "lam": 1.0, "w": 1.0}      # H = 3/4


ONCE = load_kernel({
    "kind": "kernel", "name": "quartic oscillator", "state": ["q", "p"],
    "symbols": {"q": {"dim": "L"}, "p": {"dim": "L T^-1"}, "h": {"dim": "T"}, "w": {"dim": "T^-1"},
                "lam": {"dim": "L^-2 T^-2"}},
    "program": [{"set": "m", "to": "p"},
                {"set": "y", "to": "q + h*m"},
                {"set": "m", "to": "p - (0.5*h)*((q + y)*(0.5*(w*w) + (0.25*lam)*(q*q + y*y)))"},
                {"set": "q", "to": "q + h*m"}, {"set": "p", "to": "2*m - p"}],
    "domain": ["w > 0"],
    "claims": [{"claim": "update_conserves", "quantity": "p^2/2 + w^2*q^2/2 + lam*q^4/4"}]})


def kernel(iterations: int):
    """The iteration is repeated in the loaded program: `load_kernel` also composes the whole step symbolically, and
    that expression grows like 3^iterations. The C file and `run_float` use only the program."""
    first, y, m, *last = ONCE.program
    return dataclasses.replace(ONCE, program=[first, *[y, m] * iterations, *last])


K = kernel(18)


def random_start(rng) -> dict[str, float]:
    """A start in the range of the theorem, some of them with q or p tiny."""
    while True:
        env = {"q": rng.uniform(-3, 3) * rng.choice((1, 1, 1, 2.0 ** -540)),
               "p": rng.uniform(-2, 2) * rng.choice((1, 1, 1, 2.0 ** -1060)),
               "h": rng.choice((2.0 ** -10, 0.125, rng.uniform(2 ** -10, 0.125))),
               "lam": rng.choice((0.25, 4.0, rng.uniform(0.25, 4))), "w": rng.choice((0.25, 2.0, rng.uniform(0.25, 2)))}
        if Fr(1, 2 ** 10) <= energy(K, env) <= 2:
            return env


def one_step(kernel_, env) -> Fr:
    """|H after - H before| / H before, exactly, for one binary64 step."""
    h0 = energy(kernel_, env)
    return abs(energy(kernel_, run_float(kernel_.program, env)) - h0) / h0


def _lean(name: str) -> str:
    """The list in the definition `name` of QuarticStep.lean, without white space and outer brackets."""
    body = re.search(rf"def {name} : Prog :=\s*\[(.*?)\]\n\n", STEP, re.S)[1]
    return "".join(body.split())


def test_the_lean_program_is_the_one_run_here():
    assert "initStep ++ (List.replicate J iterStep).flatten ++ finalStep" in STEP
    literal = ",".join([_lean("initStep"), *[_lean("iterStep")] * 18, _lean("finalStep")])
    idx = K.index()
    assert idx == {"q": 0, "p": 1, "h": 2, "lam": 3, "w": 4, "m": 5, "y": 6}
    ours = ",".join(f"({idx[x]},{to_lean(e, idx)[1:-1]})" for x, e in K.program)      # without the outer brackets
    assert "".join(ours.split()) == literal


def test_the_energy_identity_on_random_fractions():
    """H(y, 2m - p) - H(q, p) = 2 m (m - g(m)) with y = q + h m, for any m. A test; `quarticH_step` is the proof."""
    rng = random.Random(2733)
    for _ in range(200):
        q, p, h, lam, w, m = (Fr(rng.randint(-99, 99), rng.randint(1, 99)) for _ in range(6))
        y = q + h * m
        g = p - h / 2 * (q + y) * (w ** 2 / 2 + lam * (q ** 2 + y ** 2) / 4)

        def H(q, p):
            return p ** 2 / 2 + w ** 2 * q ** 2 / 2 + lam * q ** 4 / 4
        assert H(y, 2 * m - p) - H(q, p) == 2 * m * (m - g)


def test_one_step_from_random_starts_is_below_the_bound():
    rng = random.Random(2733)
    worst = max(one_step(K, random_start(rng)) for _ in range(3000))
    assert Fr(1, 2 ** 53) < worst < eps(1) == Fr(64, 2 ** 53)


def test_one_iteration_breaks_the_bound():
    """The trap: the same program with one iteration instead of 18 leaves the bound in its first step."""
    assert one_step(K, START) < eps(1)
    assert one_step(kernel(1), START) > 10 ** 9 * eps(1)


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_compiled_c_is_run_float_bit_for_bit(tmp_path):
    assert {"-O2", "-std=c99", "-ffp-contract=off"} <= set(CFLAGS)
    exe, rng = c_compile(K, emit(K), tmp_path), random.Random(5)
    for start, steps in [(START, 2000), *((random_start(rng), 100) for _ in range(20))]:
        cur = dict(start)
        for z in c_states(K, exe, start, steps):
            cur = {**start, **{s: run_float(K.program, cur)[s] for s in K.state}}
            assert (z["q"].hex(), z["p"].hex()) == (cur["q"].hex(), cur["p"].hex())


@pytest.mark.skipif(CC is None, reason="no C compiler (cc) on PATH")
def test_observed_drift_is_below_the_proved_bound(tmp_path):
    """A million steps of one run, energies evaluated exactly at every thousandth state."""
    drift = drifts(K, c_compile(K, emit(K), tmp_path), START, 10 ** 6, 1000)
    assert [k for k, _ in drift] == list(range(1000, 10 ** 6 + 1, 1000))
    assert all(d <= eps(k) for k, d in drift)
    assert max(d for _, d in drift) > Fr(1, 2 ** 53)      # rounding is visible, the bound is not met by a zero


# ------------------------------------------------------------ the recorded Lean run belongs to these files (no Lean here)

RECORD = json.loads((DIR / "check_quartic.json").read_text())
NOTE = (DIR.parent / "ROUNDING.md").read_text()


def ask(expression: str):
    """The value of an expression about check_quartic.py, in a process of its own."""
    code = ("import json, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])\n"
            f"import check_quartic as check; print(json.dumps({expression}))")
    done = subprocess.run([sys.executable, "-c", code, str(DIR)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_record_belongs_to_these_files():
    assert RECORD["sources"] == ask("check.hashes()")
    assert RECORD["check_py_sha256"] == ask("check.sha256(check.HERE / 'check_quartic.py')")
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert RECORD["lake_manifest_sha256"] == ask("check.sha256(check.LEAN / 'lake-manifest.json')")
    assert RECORD["headers"] == ask("check.HEADERS")
    assert ask("[p for p in check.hashes() if check.FORBIDDEN.search((check.ROOT / p).read_text())]") == []


def test_lean_accepted_the_modules_with_the_standard_axioms():
    assert list(RECORD["runs"]) == ["QuarticStep", "QuarticRounding"]
    assert all(run["exit"] == 0 for run in RECORD["runs"].values())
    assert list(RECORD["axioms"]) == ask("list(check.THEOREMS)")
    assert all(set(ax) <= {"Classical.choice", "Quot.sound", "propext"} for ax in RECORD["axioms"].values())


def test_lean_rejected_every_changed_statement():
    """The changes still apply to the source: check.mutate counts the text it replaces."""
    changed = ask("{n: [check.mutate(n) != check.source('QuarticRounding'), m[3]] for n, m in check.MUTANTS.items()}")
    assert len(changed) == 4 and list(changed) == list(RECORD["changed_statements"])
    for name, (differs, must_fail) in changed.items():
        run = RECORD["changed_statements"][name]
        assert differs and run["exit"] != 0 and must_fail in run["errors_in"]


def test_the_note_quotes_the_theorem():
    source = (DIR / "QuarticRounding.lean").read_text()
    quoted = re.findall(r"```lean\n(.*?)\n```", NOTE, re.S)
    assert quoted and all(f"\n{q} := by\n" in source for q in quoted)
    assert ("The step is not variational and not symplectic, and keeping H says nothing about phase accuracy."
            in " ".join(NOTE.split()))

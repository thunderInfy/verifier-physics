"""The exact time-step limit for blends of Richtmyer and Lax-Friedrichs in Lean (research/next-paper/lam-blend-lean),
checked here without Lean. The scheme is also written in exact fractions and tried on Burgers and on linear fluxes.
"""
import json
import random
import re
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "next-paper" / "lam-blend-lean"
RECORD = json.loads((HERE / "check.json").read_text())
RESULTS = (HERE / "RESULTS.md").read_text()
STANDARD = {"Classical.choice", "Quot.sound", "propext"}
QUOTED = ["mid", "flux", "update", "MonotoneIn", "monotone_iff", "limit_of_pos", "limit_of_zero", "shift_right",
          "shift_left", "lax_friedrichs", "force", "richtmyer", "prescribed_courant", "burgers"]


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


def test_every_module_compiled_and_only_the_standard_axioms_are_used():
    assert list(RECORD["runs"]) == ask("list(check.SOURCES)")
    assert all(run["exit"] == 0 for run in RECORD["runs"].values())
    assert {f"{m}.lean" for m in ask("check.OWN")} == {p.name for p in HERE.glob("*.lean")}
    assert list(RECORD["axioms"]) == ask("list(check.THEOREMS)")
    assert all(set(axioms) <= STANDARD for axioms in RECORD["axioms"].values())


def test_no_module_skips_a_proof():
    assert ask("[m for m in check.SOURCES if check.FORBIDDEN.search(check.text_of(m))]") == []
    assert ask("[bool(check.FORBIDDEN.search(s)) for s in ('by sorry', 'by native_decide', 'axiom a : 1 = 2')]") == [
        True, True, True]


def test_lean_rejected_every_changed_statement():
    """The changes still apply to the source: check.mutate counts the text it replaces."""
    changed = ask("{n: check.mutate(n) != check.text_of('OnlyIf') for n in check.MUTANTS}")
    assert len(changed) == 3 and all(changed.values()) and list(changed) == list(RECORD["mutants"])
    for name, run in RECORD["mutants"].items():
        assert run["exit"] != 0 and run["errors_in"] == ["monotone_iff"]
        assert "| " + name.replace("|", r"\|") + " |" in RESULTS


def test_the_results_file_quotes_the_sources():
    source = "\n".join((HERE / f"{m}.lean").read_text() for m in ask("check.OWN"))
    quoted = [q for block in re.findall(r"```lean\n(.*?)```", RESULTS, re.S) for q in block.strip().split("\n\n")]
    for text in quoted:
        assert f"\n{text}\n" in source or f"\n{text} := by\n" in source, text
    assert [re.match(r"(?:theorem|def|noncomputable def) (\w+)", q)[1] for q in quoted] == QUOTED
    assert f"{RECORD['wall_s']} s in all, peak {RECORD['peak_kb'] / 1024 ** 2:.2f} GiB" in RESULTS


def test_the_main_statement_has_every_hypothesis_in_sight():
    text = (HERE / "OnlyIf.lean").read_text()
    statement = re.search(r"^theorem monotone_iff (.*?) := by\n", text, re.M | re.S)[1]
    assert " ".join(statement.split()) == (
        "(lam w lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hw : 0 ≤ w) (hw1 : w ≤ 1) (hf : ContDiff ℝ 1 f) "
        "(hI : lo < hi) : MonotoneIn (Icc lo hi) (update lam w f) ↔ "
        "(∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 ∧ w * (1 + lam * |deriv f u|) ≤ 1) ∨ "
        "(∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨ (∀ u ∈ Icc lo hi, lam * deriv f u = -1)")


def update(lam, w, f, a, b, c):
    """`update` of Blend.lean in exact fractions."""
    def flux(a, b):
        mid = (a + b) / 2 - lam / 2 * (f(b) - f(a))
        return w * f(mid) + (1 - w) * ((f(a) + f(b)) / 2 - (b - a) / (2 * lam))
    return b - lam * (flux(b, c) - flux(a, b))


def burgers(u):
    return u * u / 2


def lowered(lam, w, f, slot, low, high, others):
    """Whether raising one state from `low` to `high` lowers the new value."""
    def new(x):
        states = list(others)
        states.insert(slot, x)
        return update(lam, w, f, *states)
    assert low < high
    return new(high) < new(low)


# weight: (largest allowed lam on [-1, 1], the state whose increase from 99/100 to 1 lowers H just above it)
BURGERS = {Q(0): (Q(1), 2), Q(1, 4): (Q(1), 1), Q(1, 2): (Q(1), 1), Q(2, 3): (Q(1, 2), 2), Q(9, 10): (Q(1, 9), 2)}


@pytest.mark.parametrize("w", BURGERS, ids=str)
def test_burgers_at_the_largest_time_step_and_just_above(w):
    lam, slot = BURGERS[w]
    assert lam <= 1 and w * (1 + lam) <= 1 and (lam == 1 or w * (1 + lam) == 1)
    rng = random.Random(20261223)
    for _ in range(3000):
        low, high, *others = (Q(rng.randint(-1000, 1000), 1000) for _ in range(4))
        if low != high:
            low, high = min(low, high), max(low, high)
            assert not any(lowered(lam, w, burgers, s, low, high, others) for s in range(3))
    assert lowered(lam + Q(1, 50), w, burgers, slot, Q(99, 100), Q(1), (Q(1), Q(1)))


def test_richtmyer_fails_on_burgers_at_a_small_time_step():
    assert lowered(Q(1, 50), Q(1), burgers, 2, Q(99, 100), Q(1), (Q(1), Q(1)))


def test_the_reasons_why_the_changed_statements_are_false():
    """The linear fluxes of the table in RESULTS.md, all with lam = 1 and w = 1."""
    one = Q(1)
    s = Q(1, 10)        # w (1 + s) = 11/10, and an increase of c lowers H
    assert one * (1 + s) == Q(11, 10)
    assert update(one, one, lambda u: s * u, Q(0), Q(0), Q(0)) == 0
    assert update(one, one, lambda u: s * u, Q(0), Q(0), Q(1)) == Q(-9, 200)
    for a, b, c in ((Q(1, 3), Q(2), Q(-5)), (Q(-1), Q(0), Q(4))):       # speed 1: H = a, but w (1 + 1) = 2
        assert update(one, one, lambda u: u, a, b, c) == a
    # one single state: nothing can increase, whatever the speed, here 2
    for row in ("| f u = u/10 on [0, 1] | the right side holds, but H(0,0,1) = −9/200 < 0 = H(0,0,0) |",
                "| f u = u on [0, 1] | H = a is monotone, but w (1 + lam f') = 2 |",
                "| f u = 2u on [0, 0] | one state, so monotone, but lam f' = 2 |"):
        assert row in RESULTS

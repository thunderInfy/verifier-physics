"""The step size chosen from a tolerance (`physverify/pipeline_accuracy.py`), without Lean.

The search is not trusted: Lean checks its result. These tests check that the search finds what the documentation says, that
it refuses the rest with a reason, that a wrong choice cannot end in VERIFIED, and that the recorded Lean run belongs to
the files."""
from __future__ import annotations

import json
import math
import random
import re
import shutil
import subprocess
import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

from physverify import lean_backend
from physverify import pipeline as pl
from physverify import pipeline_accuracy as pa

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "research/lagrangian-to-code"
SPEC = json.loads((DIR / "oscillator-accuracy.json").read_text())
RECORD = json.loads((DIR / "lean/check_step_choice.json").read_text())


def spec(**change):
    return {**SPEC, "accuracy": {**SPEC["accuracy"], **change}}


def accept(items, **_):
    return {name: lean_backend.LeanResult(True, set(), "") for name, _, _ in items}


# ------------------------------------------------------------------------------------------------ the choice

TABLE = [("1", "12", "1/100", "51/512", 120), ("1", "1000", "1/100", "11/1024", 93090),
         ("1", "1000", "1/1000", "7/2048", 292571), ("4", "100", "1/100", "35/8192", 23405), ("1/4", "10", "1/2", "1", 10)]


@pytest.mark.parametrize("w, T, tol, h, N", TABLE)
def test_the_table(w, T, tol, h, N):
    d = pa.derive(spec(w=w, T=T, tol=tol))
    assert (d.h, d.N) == (F(h), N)


def test_a_tolerance_that_needs_a_smaller_step_is_refused_with_the_smallest_one():
    with pytest.raises(pl.Refused, match=r"below 1/1024.* about 0\.0000795"):
        pa.load(spec(T="1000", tol="1/100000"))
    said = pa.up(pa.bound(F(1, 1024), F(1), 1024000), 3)
    assert F(said) >= pa.bound(F(1, 1024), F(1), 1024000)
    pa.load(spec(T="1000", tol=said))       # the tolerance it names is accepted


def acceptable(h, w, T, tol):
    """The condition on h, written apart from the module: integers only, no Fraction."""
    a, b = h
    (wn, wd), (Tn, Td), (tn, td) = w, T, tol
    if not (b <= 1024 * a and a <= b and a * Td <= Tn * b):
        return False
    N = (Tn * b) // (Td * a)
    # N (x^3/12 + 20/2^53) <= tol with x = a wn / (b wd), multiplied out
    x3n, x3d = (a * wn) ** 3, (b * wd) ** 3
    return N <= 2 ** 45 and N * (x3n * 2 ** 53 + 240 * x3d) * td <= tn * 12 * x3d * 2 ** 53


def test_random_inputs_against_a_condition_written_apart():
    rng = random.Random(2786)
    pair = lambda x: (x.numerator, x.denominator)  # noqa: E731
    accepted = refused = 0
    for _ in range(300):
        w = F(rng.uniform(0.25, 4))
        T = F(rng.randint(1, 10 ** 6), rng.choice([1, 7, 100, 1000]))
        tol = F(rng.randint(1, 999), 10 ** rng.randint(3, 6))
        good = [F(m, 2 ** k) for k in range(16) for m in range(1, 64)
                if acceptable((m, 2 ** k), pair(w), pair(T), pair(tol))]
        try:
            h, N = pa.choose(w, T, tol)
        except pl.Refused:
            assert not good
            refused += 1
            continue
        accepted += 1
        assert h == max(good) and N * h <= T < (N + 1) * h
        assert F(float(h)) == h and float(h) * N == h * N
    assert accepted > 50 and refused > 50


# ------------------------------------------------------------------------------------------------ what is refused

@pytest.mark.parametrize("change, why", [
    ({"tol": "0"}, "tol must be above 0"), ({"tol": "-1/100"}, "tol must be above 0"), ({"tol": "1"}, "tol must be above 0"),
    ({"tol": "2"}, "tol must be above 0"), ({"T": "1/1025"}, "below 1/1024"), ({"T": "0"}, "below 1/1024"),
    ({"T": "-3"}, "below 1/1024"), ({"w": "5"}, "w is outside"), ({"w": "0.2499"}, "w is outside"),
    ({"w": "0"}, "w is outside"), ({"w": "-1"}, "w is outside"), ({"q0": "0"}, "energy"), ({"q0": "0.001"}, "energy"),
    ({"q0": "1500"}, "energy"), ({"T": "1e14"}, "2\\^45 steps"), ({"tol": "1e-9"}, "below 1/1024"),
    ({"w": "nan"}, "finite number"), ({"w": "inf"}, "finite number"), ({"T": "Infinity"}, "finite number"),
    ({"T": "twelve"}, "finite number"), ({"T": ""}, "finite number"), ({"T": " 12"}, "finite number"),
    ({"T": "12\n"}, "finite number"), ({"T": "1_2"}, "finite number"), ({"T": "١٢"}, "finite number"),
    ({"T": 12}, "finite number"), ({"T": None}, "finite number"), ({"q0": True}, "finite number"),
    ({"tol": "1/0"}, "divides by zero"), ({"q0": "1e400"}, "too large"), ({"q0": "1e9999"}, "finite number"),
    ({"dt": "1"}, "exactly the keys"),
])
def test_refused_with_a_reason_and_exit_3(change, why, tmp_path, capsys):
    f = tmp_path / "in.json"
    f.write_text(json.dumps(spec(**change)))
    assert pl.main([str(f), "--out", str(tmp_path / "out")]) == 3
    said = capsys.readouterr().out
    assert said.startswith("REFUSED: ") and said.count("\n") == 1 and re.search(why, said)
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("accuracy", [{}, None, [], "1/100", {k: v for k, v in SPEC["accuracy"].items() if k != "T"}])
def test_missing_keys_are_refused(accuracy):
    with pytest.raises(pl.Refused, match="exactly the keys"):
        pa.load({**SPEC, "accuracy": accuracy})


def test_the_other_rules_do_not_take_the_key(tmp_path):
    for change in ({"integrator": "energy-keeping"}, {"integrator": "euler"}):
        f = tmp_path / "in.json"
        f.write_text(json.dumps({**SPEC, **change}))
        assert pl.main([str(f), "--out", str(tmp_path / "out")]) == 3


# ------------------------------------------------------------------------------------------------ the statements

def test_the_statement_has_the_numbers_of_the_file():
    items = {i.name: i for i in pa.lean_items(pa.derive(SPEC)) if i.link == 8}
    assert list(items) == pa.NEED
    said = items["accuracy"].statement
    for part in ("z 0 0 = (1 : ℝ)", "z 0 1 = (0 : ℝ)", "z 0 2 = (51 / 512 : ℝ)", "z 0 3 = (1 : ℝ)",
                 "n * (51 / 512 : ℝ) ≤ (12 : ℝ)", "RExec midpointProg", "≤ (1 / 100 : ℝ) * oscNorm (1 : ℝ) (1 : ℝ) (0 : ℝ)"):
        assert part in said
    assert said.replace("midpointProg", "P") in items["text_to_accuracy"].statement
    assert items["h_is_double"].proof.startswith("exact ⟨51, -9,")


def test_numbers_that_are_not_doubles_are_named_and_the_double_is_used():
    d = pa.derive(spec(w="0.3", q0="1/3", p0="0.5"))
    assert d.task.w == F(0.3) != F(3, 10) and d.task.q0 == F(1 / 3)
    note = pa.not_exact(d)
    assert "w = 0.3 is not a double" in note and "q0 = 1/3 is not a double" in note and "p0" not in note
    assert "z 0 3 = (5404319552844595 / 18014398509481984 : ℝ)" in pa.accuracy_statement(d, "midpointProg")
    assert pa.not_exact(pa.derive(SPEC)) == ""


@pytest.mark.parametrize("x", [0.1, 1 / 3, 1.0, 2.0 ** -40 / 3, 1234567.875])
def test_exact_numbers_as_text(x):
    m, _, e = pa.exact(F(x)).partition(" * 2^")
    assert F(m) * F(2) ** int(e or 0) == F(x)
    assert pa.is_double(F(x))[0].endswith("∈ F64")


# ------------------------------------------------------------------------------------------------ the rows

def test_without_the_key_nothing_goes_through_this_module():
    assert pl.system(DIR / "oscillator.json") is pl and pl.system(DIR / "oscillator-accuracy.json") is pa


@pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler")
def test_the_chain_is_complete_when_every_theorem_is_accepted(tmp_path):
    d = pa.derive(SPEC)
    items = pa.lean_items(d)
    pa.write(d, items, tmp_path)
    rs, worked = pa.run_chain(d, check=accept, items=items, out=tmp_path)
    assert [str(r.link) for r in rs] == ["1", "2", "3", "4", "5", "6", "7a", "7b", "8"]
    assert rs[8].verdict == pl.VERIFIED and rs[7].verdict == pl.TESTED and pl.exit_code(rs) == 0
    assert "run.c, 120 steps: the result has the same bits" in rs[7].backed
    for said in ("tolerance:                         1 %", "0.98833 %", "0.98685 %", "over all steps"):
        assert said in worked
    assert "times n h only" in rs[8].what and "h = 51/512" in rs[8].what
    assert (51 / 512).hex() in (tmp_path / "run.c").read_text()


@pytest.mark.parametrize("name", pa.NEED)
def test_row_8_needs_every_theorem(name, monkeypatch):
    monkeypatch.setattr(pl, "c_test", lambda *_: (pl.NOT_TESTED, "stand-in"))

    def check(items, **_):
        return {n: lean_backend.LeanResult(n != name, set(), "" if n != name else "error: stand-in") for n, _, _ in items}
    d = pa.derive(SPEC)
    items = pa.lean_items(d)
    for rs in (pa.run_chain(d, check=check, items=items)[0],
               pa.run_chain(d, check=accept, items=[i for i in items if i.name != name])[0]):
        assert rs[8].verdict == pl.UNKNOWN and rs[6].verdict == pl.VERIFIED and pl.exit_code(rs) == 1


def test_row_8_rests_on_7a_and_on_the_text(tmp_path):
    d = pa.derive(SPEC)
    items = pa.lean_items(d)

    def check(its, **_):
        return {n: lean_backend.LeanResult(n != "reads_back", set(), "error: stand-in") for n, _, _ in its}
    assert pa.run_chain(d, check=check, items=items)[0][8].verdict == pl.UNKNOWN
    pa.write(d, items, tmp_path)
    (tmp_path / "step.c").write_bytes((tmp_path / "step.c").read_bytes().replace(b" - ", b" + ", 1))
    rs, _ = pa.run_chain(d, check=accept, items=items, out=tmp_path)
    assert [r.verdict for r in rs[6:]] == [pl.UNKNOWN, pl.NOT_TESTED, pl.UNKNOWN] and pl.exit_code(rs) == 1


def true_choice(statement: str) -> bool:
    """The truth of the text of `choice_ok`, evaluated with exact fractions."""
    text = statement
    for old, new in ((" : ℝ", ""), (" : ℕ", ""), ("^", "**"), ("≤", "<="), ("∧", "and"), ("\n", " ")):
        text = text.replace(old, new)
    return eval(re.sub(r"\d+", r"F(\g<0>)", text), {"F": F})


def lean_stand_in(items, **_):
    """Accepts everything but a `choice_ok` that is false; and, like Lean, not what rests on it."""
    good = true_choice(next(s for n, s, _ in items if n == "choice_ok"))
    return {n: lean_backend.LeanResult(good or n not in ("choice_ok", "accuracy", "text_to_accuracy"), set(),
                                       "" if good else "error: stand-in") for n, _, _ in items}


@pytest.mark.parametrize("bad", [(F(13, 128), 118), (F(1, 2), 24), (F(51, 512), 119), (F(63, 65536), 12483)])
def test_a_chooser_that_is_wrong_ends_in_unknown(bad, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(pa, "choose", lambda *_: bad)
    monkeypatch.setattr(lean_backend, "check_batch", lean_stand_in)
    assert pl.main([str(DIR / "oscillator-accuracy.json"), "--out", str(tmp_path / "out")]) == 1
    said = capsys.readouterr().out
    assert "[8] UNKNOWN" in said and "[8] VERIFIED" not in said and "The chain is NOT complete: " in said
    assert "NO BOUND IS PROVED" in said


def test_the_stand_in_accepts_the_right_choice():
    assert all(r.ok for r in lean_stand_in([(i.name, i.statement, i.proof) for i in pa.lean_items(pa.derive(SPEC))]).values())


def test_a_measured_error_above_the_bound_fails_7b():
    d, ok = pa.derive(SPEC), (pl.TESTED, "stand-in")
    assert pa.verdict_7b(d, ok, pa.Run(120, 1, float(d.bound) * 1.01, ""))[0] == pl.TEST_FAILED
    assert pa.verdict_7b(d, ok, pa.Run(120, 1, math.inf, "different bits"))[0] == pl.TEST_FAILED
    assert pa.verdict_7b(d, ok, pa.Run(120, 1, float(d.bound) * 0.99, ""))[0] == pl.TESTED


# ------------------------------------------------------------ the recorded Lean run belongs to these files (no Lean here)

def ask(expression: str):
    """The value of an expression about check_step_choice.py, in a process of its own."""
    code = ("import json, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])\n"
            f"import check_step_choice as check; print(json.dumps({expression}))")
    done = subprocess.run([sys.executable, "-c", code, str(DIR / "lean")], capture_output=True, text=True, cwd=ROOT)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_record_belongs_to_these_files():
    now = ask("{'sources': check.hashes(), 'scripts': check.scripts(), 'headers': check.HEADERS, "
              "'lake_manifest_sha256': check.sha256(check.LEAN / 'lake-manifest.json')}")
    assert {k: RECORD[k] for k in now} == now
    assert RECORD["toolchain"] == (ROOT / "lean/lean-toolchain").read_text().strip()
    assert ask("[p for p in check.hashes() if check.FORBIDDEN.search((check.ROOT / p).read_text())]") == []


def test_what_lean_said():
    assert all(r["exit"] == 0 for r in RECORD["runs"].values())
    assert set(RECORD["axioms"]) == {"accuracy_of_choice", "exists_run_and_solution", "tolerance_98_false"}
    assert all(set(ax) <= {"Classical.choice", "Quot.sound", "propext"} for ax in RECORD["axioms"].values())
    cases = ask("{n: [c[1], check.case_text(n)] for n, c in check.CASES.items()}")
    assert list(cases) == list(RECORD["cases"]) and len({text for _, text in cases.values()}) == len(cases) == 6
    for name, (must_fail, _) in cases.items():
        errors = RECORD["cases"][name]["errors_in"]
        assert list(errors) == ([must_fail] if must_fail else [])
    dropped = [text for name, (_, text) in cases.items() if "without the term" in name]
    assert len(dropped) == 1 and "((24 : ℕ) : ℝ) * (20 / 2 ^ 53) ≤ (1 / 100 : ℝ) := by" in dropped[0]
    for name, (differs, must_fail) in ask("{n: [check.mutate(n) != check.source('StepChoice'), m[3]] "
                                          "for n, m in check.MUTANTS.items()}").items():
        assert differs and must_fail in RECORD["changed_statements"][name]["errors_in"]
    byte = RECORD["changed_byte_in_step_c"]
    assert byte["exit"] == 1 and [byte["verdicts"][k] for k in ("7a", "7b", "8")] == [pl.UNKNOWN, pl.TEST_FAILED, pl.UNKNOWN]


def test_the_recorded_commands():
    assert [[c[k] for k in ("w", "T", "tol", "h", "N")] for c in RECORD["commands"]] == ask("check.COMMANDS")
    assert len(RECORD["commands"]) >= 3
    for c in RECORD["commands"]:
        assert (c["w"], c["T"], c["tol"], c["h"], c["N"]) in TABLE and c["exit"] == 0
        assert any(line.startswith("[8] VERIFIED") for line in c["output"])


def test_the_readme_shows_the_recorded_output():
    shown = (DIR / "README.md").read_text()
    said = "\n".join(RECORD["commands"][0]["output"])
    for start in ("[8] VERIFIED", "the choice: "):
        assert start + said.split(start)[1].split("\n\n")[0] in shown

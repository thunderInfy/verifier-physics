"""The quartic oscillator's chain (`physverify/pipeline_quartic.py`), the parts that need no Lean. The Lean links and the
traps are in `tests/test_lean.py`.

No assert here mentions a `Kernel`: pytest prints the values in a failed assert, and the composed step of 18 iterations,
written out as a tree, fills the memory."""

import json
import shutil
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import kernel_c, lean_backend, pipeline as pl, pipeline_quartic as pq
from physverify.expr import parse
from physverify.kernel import load_kernel, qvalue

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "research/lagrangian-to-code/quartic.json").read_text())
OSCILLATOR = json.loads((ROOT / "research/lagrangian-to-code/oscillator.json").read_text())


def _derived():
    return pq.derive(pq.load(SPEC))


def _answer(ok, but=()):
    """A stand-in for `lean_backend.check_batch`: `ok` for every theorem, the opposite for those named in `but`."""
    def check(items, **_):
        return {n: lean_backend.LeanResult(ok != (n in but), set(), "" if ok != (n in but) else "error: stand-in")
                for n, _, _ in items}
    return check


@pytest.fixture
def no_c(monkeypatch):
    monkeypatch.setattr(pl, "c_test", lambda *_: (pl.TESTED, ""))
    monkeypatch.setattr(pl, "drifts", lambda *_: [(5000, Fraction(1, 10 ** 12))])


def test_what_is_derived():
    d = _derived()
    assert set(SPEC) == pl.KEYS                             # no equation, energy or program in the input
    assert d.eom == "-w^2*q - lam*q^3"
    assert d.energy == "(2*q_dot^2 + 2*w^2*q^2 + lam*q^4)/4"
    assert d.hamiltonian == "(2*p^2 + 2*w^2*q^2 + lam*q^4)/4"
    turn = (("y", "q + h*m"), ("m", "p - (0.5*h)*((q + y)*(0.5*(w*w) + (0.25*lam)*(q*q + y*y)))"))
    assert d.program == (("m", "p"), *turn * 18, ("q", "q + h*m"), ("p", "2*m - p"))


def test_the_slope_is_the_divided_difference_of_the_potential():
    slope = parse(pq._slope(pq.to_poly(parse(SPEC["lagrangian"]), {})))
    V = parse("w^2*q^2/2 + lam*q^4/4")
    for q, y, w, lam in [(1, 2, 3, 5), (-2, 7, 1, 4), (3, -3, 2, 1)]:
        at = {"q": Fraction(q), "y": Fraction(y), "w": Fraction(w), "lam": Fraction(lam)}
        assert qvalue(slope, at) * (y - q) == qvalue(V, {**at, "q": Fraction(y)}) - qvalue(V, at)
    with pytest.raises(ValueError, match="not divisible"):
        pq._divide(pq.to_poly(parse("y^2 + q^2"), {}), "y", pq.p_var("q"))


def test_generated_program_is_the_pinned_one_node_for_node():
    d = _derived()
    prog, pinned = d.kernel().lean_prog(), load_kernel(pq.PINNED).lean_prog()
    assert prog == pinned
    yes, no = pq.is_pinned(d.kernel()), pq.is_pinned(replace(d, program=pq.program("q", 18)).kernel())
    assert yes and not no


def test_the_literals_are_exact_doubles_in_c():
    """0.5 and 0.25 are single rational literals for Lean and quotients of powers of two in C, so nothing is rounded."""
    K = _derived().kernel()
    prog, c = K.lean_prog(), kernel_c.emit(K)
    assert "(.lit ((1 : ℚ) / 2))" in prog and "(.lit ((1 : ℚ) / 4))" in prog
    assert "(1.0 / 2.0)" in c and "(1.0 / 4.0)" in c


@pytest.mark.parametrize("spec", [
    {**SPEC, "integrator": "midpoint"},
    {**SPEC, "integrator": "euler"},
    {**SPEC, "lagrangian": "q_dot^2/2 - w^2*q^2/2 + lam*q^4/4"},
    {**SPEC, "lagrangian": "q_dot^2/2 - w^2*q^2/2 - lam*q^4/3"},
    {**SPEC, "lagrangian": "q_dot^2/2 - w^2*q^2/2 - lam*q^6/4"},
    {**SPEC, "lagrangian": "q_dot^2/2 - w^2*q^2/2"},
    {**SPEC, "lagrangian": "q_dot^2/2 - w^2*cos(q)"},
    {**SPEC, "domain": ["w > 0"]},
    {**SPEC, "eom": "q_ddot = -w^2*q"},
    {**OSCILLATOR, "integrator": "energy-keeping"},
])
def test_other_input_is_refused(spec, tmp_path, capsys):
    f = tmp_path / "in.json"
    f.write_text(json.dumps(spec))
    assert pl.main([str(f), "--out", str(tmp_path / "out")]) == 3
    assert capsys.readouterr().out.startswith("REFUSED: ")
    assert not (tmp_path / "out").exists()


def test_without_lean_the_lean_rows_are_unknown(no_c):
    rs, _ = pq.run_chain(_derived(), check=_answer(False))
    assert [r.verdict for r in rs] == [pl.UNKNOWN] * 7 + [pl.TESTED]


def test_all_links_when_lean_accepts_everything(no_c):
    rs, worked = pq.run_chain(_derived(), check=_answer(True))
    assert [r.verdict for r in rs] == [pl.VERIFIED] * 7 + [pl.TESTED]
    assert pl.exit_code(rs) == 0
    assert "Links 4 to 6 all hold for 0 < h <= 1/8, 0 <= lam <= 4, 1/4 <= w <= 2, 2^-10 <= H_0 <= 2, N <= 2^37." in pq.summary(rs)
    assert "h = 0.1, w = 1, lam = 1, q = 1, p = 0" in worked and "measured (one run, sampled)" in worked
    assert "proved (every run in the range): 7.2e-9 " in worked
    assert Fraction("7.1e-9") < pl.eps(10 ** 6) <= Fraction("7.2e-9")


def test_no_bound_is_printed_when_link_6_is_not_verified(no_c):
    rs, worked = pq.run_chain(_derived(), check=_answer(True, but=["link6"]))
    assert [r.verdict for r in rs] == [pl.VERIFIED] * 5 + [pl.UNKNOWN, pl.UNKNOWN, pl.TESTED]
    assert pl.exit_code(rs) == 1
    assert pq.summary(rs) == "The chain is NOT complete: link 6 is UNKNOWN; link 7a is UNKNOWN."
    assert "no bound is proved here: link 6 is UNKNOWN" in worked and "7.2e-9" not in worked


def test_a_measured_drift_above_the_bound_fails_link_7b(no_c, monkeypatch):
    monkeypatch.setattr(pl, "drifts", lambda *_: [(5000, pl.eps(5000)), (10000, pl.eps(10000) * 2)])
    rs, _ = pq.run_chain(_derived(), check=_answer(True))
    assert [r.verdict for r in rs] == [pl.VERIFIED] * 7 + [pl.TEST_FAILED]
    assert "after 10000 steps is above eps" in rs[7].backed and pl.exit_code(rs) == 1


@pytest.mark.parametrize("program", [(("p", "-p"),), (("q", "q"), ("p", "p")), pq.program("q", 18), "one iteration"])
def test_no_link_6_proof_is_attempted_for_another_program(program, no_c):
    """Lean's answer cannot matter: there is no theorem to accept."""
    d = _derived()
    if program == "one iteration":
        program = pq.program(pq._slope(pq.to_poly(parse(SPEC["lagrangian"]), {})), 1)
    d = replace(d, program=program)
    items = pq.lean_items(d)
    assert not {6, "7a"} & {i.link for i in items}
    rs, worked = pq.run_chain(d, check=_answer(True), items=items)
    assert rs[5].verdict == pl.UNKNOWN and rs[5].note.startswith("no proof was attempted")
    assert pl.exit_code(rs) == 1 and "7.2e-9" not in worked


@pytest.mark.parametrize("program", [None, (("p", "-p"),), (("q", "q"), ("p", "p")), pq.program("q", 18)],
                         ids=["pinned", "flip", "do-nothing", "wrong-slope"])
def test_the_rounding_proof_is_loaded_only_with_link_6(program, no_c, monkeypatch, tmp_path):
    """Lean, the written file and the notes in the rows must all get the same text in front of the theorems."""
    d = _derived() if program is None else replace(_derived(), program=program)
    items = pq.lean_items(d)
    step, rounding, links = ((pq.HERE / "lean" / f"{f}.lean").read_text() for f in ("QuarticStep", "QuarticRounding", "LinksQuartic"))
    full, short = "\n".join((step, rounding, links)), "\n".join((step, links))
    want = full if program is None else short
    right = pq.preamble() == full and pq.preamble(items) == want
    assert right

    seen, judge = [], pl.judge
    monkeypatch.setattr(pl, "judge", lambda *a: seen.append(a[4]) or judge(*a))

    def check(items, preamble, **_):
        seen.append(preamble)
        return _answer(True)(items)
    pq.run_chain(d, check=check, items=items)
    whole = pl.with_text(want, kernel_c.emit(d.kernel()))
    same = [text == whole for text in seen]
    assert same == [True] * (8 if program is None else 7)   # Lean once, then the rows of links 1 to 6, and 7a
    pq.write(d, items, tmp_path)
    chain = (tmp_path / "Chain.lean").read_text()
    written = want in chain, rounding in chain
    assert written == (True, program is None)


@pytest.mark.parametrize("name, links", [
    (pl.PIN, {4, 5, 6, "7a"}), (pq.ENERGY, {4, 5, 6, "7a"}), ("link2_energy", {2}), ("link3", {3}), ("link4_defect", {4}), ("link4", {4}),
    ("link5", {5}), ("link5_energy", {5, 6, "7a"}), ("link6", {6, "7a"}),
    ("reads_back", {"7a"}), ("text_to_bound", {"7a"})])
def test_each_link_needs_all_its_theorems(name, links, no_c):
    items = pq.lean_items(_derived())
    assert name in [i.name for i in items]
    for rs, _ in (pq.run_chain(_derived(), check=_answer(True, but=[name]), items=items),
                  pq.run_chain(_derived(), check=_answer(True), items=[i for i in items if i.name != name])):
        assert {r.link for r in rs[:7] if r.verdict != pl.VERIFIED} == links


def test_the_bounds_in_the_lean_definitions_are_the_ones_printed():
    text = pq.preamble()
    assert "|rho| ≤ (2 : ℝ) ^ (-55 : ℤ) * √(2 * J.eval env)" in text and "|rho| <= 2^-55 sqrt(2 H(q,p))" in pq.WHAT[4]
    assert "≤ N * (2 : ℝ) ^ (-52 : ℤ) * J.eval (z 0)" in text and "<= N 2^-52 H_0" in pq.WHAT[5]
    assert "0 < env 2 ∧ env 2 ≤ 1 / 8 ∧ 0 ≤ env 3 ∧ env 3 ≤ 4 ∧ 0 ≤ env 4 ∧ env 4 ≤ 2" in text
    for n in (4, 5):
        assert "0 < h <= 1/8, 0 <= lam <= 4, 0 <= w <= 2" in pq.WHAT[n].replace("\n      ", " ")
    assert "≤ N * (2 : ℝ) ^ (-47 : ℤ) * J.eval (z 0)" in text and "eps(N) = N * 2^-47" in pq.WHAT[6]
    assert ("z 0 2 ∈ Set.Icc (0 : ℝ) (1 / 8) → z 0 3 ∈ Set.Icc (0 : ℝ) 4 → z 0 4 ∈ Set.Icc (1 / 4 : ℝ) 2 →\n"
            "    J.eval (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 2 →\n"
            "    (∀ k < N, RExec P (z k) (z (k + 1)) (tr k)) → N ≤ 2 ^ 37 →") in text
    assert "0 <= h <= 1/8, 0 <= lam <= 4, 1/4 <= w <= 2, 2^-10 <= H_0 <= 2, N <= 2^37" in pq.WHAT[6]
    assert pq.RANGE == {"h": (0, Fraction(1, 8)), "lam": (0, 4), "w": (Fraction(1, 4), 2)}
    assert pq.RANGE_H == (Fraction(1, 2 ** 10), 2)


def test_every_start_is_in_the_range():
    d = _derived()
    K = d.kernel()
    inside = [*pq.C_STARTS, pq.RUN_START, ("1", "0", "1/8", "0", "2")]          # lam = 0 is allowed
    outside = [("1", "0", "1/7", "1", "1"), ("2", "0", "1/8", "1", "1"), ("1", "0", "0", "1", "1"),
               ("1", "0", "1/8", "1", "1/5"), ("1", "0", "1/8", "5", "1"), ("1/100", "0", "1/8", "1", "1")]
    got = [pq.in_range(d, K, pl.doubles(K, s)) for s in [*inside, *outside]]
    assert got == [True] * 6 + [False] * 6


@pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler (cc) on PATH")
def test_c_matches_the_python_doubles_bit_for_bit(tmp_path):
    K = _derived().kernel()
    src = kernel_c.emit(K)
    good, _ = pl.c_test(K, src, tmp_path, pq.C_STARTS)
    assert good == pl.TESTED
    bad = src.replace("(1.0 / 4.0)", "(1.0000000000000002 / 4.0)")
    assert bad != src
    got, _ = pl.c_test(K, bad, tmp_path, pq.C_STARTS)
    assert got == pl.TEST_FAILED

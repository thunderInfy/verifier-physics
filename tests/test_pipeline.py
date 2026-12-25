"""From a Lagrangian to a C program (`physverify/pipeline.py`), the parts that need no Lean. The Lean links and the
traps are in `tests/test_lean.py`."""

import json
import math
import re
import shutil
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import kernel_c, lean_backend, pipeline as pl, pipeline_family as pf, pipeline_quartic as pq
from physverify.kernel import load_kernel

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "research/lagrangian-to-code/oscillator.json").read_text())


def _derived():
    return pl.derive(pl.load(SPEC))


def _answer(ok):
    """A stand-in for `lean_backend.check_batch` that accepts everything or nothing."""
    def check(items, **_):
        return {name: lean_backend.LeanResult(ok, set(), "" if ok else "error: stand-in") for name, _, _ in items}
    return check


def test_the_input_holds_no_equation_energy_or_program():
    assert set(SPEC) == pl.KEYS
    assert SPEC["integrator"] == "midpoint"


def _squash(s):
    return "".join(s.split())


def test_what_is_derived():
    d = _derived()
    assert d.eom == "-w^2*q"
    assert d.energy == "(q_dot^2 + w^2*q^2)/2"
    assert d.hamiltonian == "(p^2 + w^2*q^2)/2"
    assert d.program == (("qn", "((4 - h^2*w^2)*q + 4*h*p)/(4 + h^2*w^2)"),
                         ("p", "((4 - h^2*w^2)*p - 4*h*w^2*q)/(4 + h^2*w^2)"),
                         ("q", "qn"))


def test_generated_program_is_the_pinned_one_node_for_node():
    prog = _derived().kernel().lean_prog()
    assert prog == load_kernel(pl.PINNED).lean_prog()
    text = (ROOT / "lean/PhysVerify/MidpointProgram.lean").read_text()
    body, = re.findall(r"def midpointProg : Prog :=(.*?)(?:\n\n|\nend|\Z)", text, re.S)
    assert _squash(body) == _squash(prog)


@pytest.mark.parametrize("change", [
    {"lagrangian": "q_dot^2/2 - w^2*q^4/4"},
    {"lagrangian": "q_dot^2/2 - w^2*q^2/3"},
    {"lagrangian": "q_dot^2/2 - w^2*cos(q)"},
    {"lagrangian": "q_dot^2/2"},
    {"integrator": "euler"},
    {"domain": []},
    {"eom": "q_ddot = -w^2*q"},
])
def test_other_input_is_refused(change, tmp_path, capsys):
    f = tmp_path / "in.json"
    f.write_text(json.dumps({**SPEC, **change}))
    assert pl.main([str(f), "--out", str(tmp_path / "out")]) == 3
    assert capsys.readouterr().out.startswith("REFUSED: ")
    assert not (tmp_path / "out").exists()


def test_without_lean_the_lean_rows_are_unknown():
    rs, worked = pl.run_chain(_derived(), check=_answer(False))
    assert [r.verdict for r in rs[:7]] == [pl.UNKNOWN] * 7
    assert pl.exit_code(rs) == 1
    assert "no bound is proved here: link 6 is UNKNOWN" in worked and "7.2e-9" not in worked


def test_link_6_is_unknown_for_a_program_that_is_not_the_pinned_one():
    """Even if Lean accepts every theorem: the rounding theorem is about one program, so none is attempted."""
    d = replace(_derived(), program=(("q", "q"),))
    assert not [i for i in pl.lean_items(d) if i.link in (6, "7a") or i.name == pl.PIN]
    rs, worked = pl.run_chain(d, check=_answer(True))
    assert rs[5].verdict == pl.UNKNOWN and rs[5].note.startswith("no proof was attempted")
    assert rs[6].verdict == pl.UNKNOWN and rs[6].note.startswith("no proof was attempted")
    assert pl.exit_code(rs) == 1
    assert pl.summary(rs).startswith("The chain is NOT complete:")
    assert "NOT MEASURED" in worked and "7.2e-9" not in worked


@pytest.mark.parametrize("name", [pl.PIN, "link6_energy", "link6"])
def test_links_6_and_7a_need_all_three_theorems_of_link_6(name):
    items = pl.lean_items(_derived())
    assert name in [i.name for i in items]

    def check(its, **_):
        return {n: lean_backend.LeanResult(n != name, set(), "" if n != name else "error: stand-in") for n, _, _ in its}
    left = [i for i in items if i.name != name]
    for rs in (pl.run_chain(_derived(), check=check, items=items)[0],
               pl.run_chain(_derived(), check=_answer(True), items=left)[0]):
        assert [r.verdict for r in rs[5:7]] == [pl.UNKNOWN] * 2


@pytest.mark.parametrize("name", ["reads_back", "text_to_bound"])
def test_7a_needs_both_theorems_and_7b_does_not_stand_in(name, monkeypatch):
    monkeypatch.setattr(pl, "c_test", lambda *_: (pl.TESTED, "stand-in"))
    monkeypatch.setattr(pl, "drifts", lambda *_: [(5000, Fraction(0))])
    items = pl.lean_items(_derived())

    def check(its, **_):
        return {n: lean_backend.LeanResult(n != name, set(), "" if n != name else "error: stand-in") for n, _, _ in its}
    for rs in (pl.run_chain(_derived(), check=check, items=items)[0],
               pl.run_chain(_derived(), check=_answer(True), items=[i for i in items if i.name != name])[0]):
        assert [r.verdict for r in rs] == [pl.VERIFIED] * 6 + [pl.UNKNOWN, pl.TESTED]
        assert "7a does not show that the reader reads that program" in rs[7].note
        assert pl.exit_code(rs) == 1 and pl.summary(rs) == "The chain is NOT complete: link 7a is UNKNOWN."


@pytest.mark.parametrize("system, file", [(pl, "oscillator"), (pq, "quartic"), (pf, "sextic"), (pf, "sextic-other"),
                                          (pf, "sextic-stiff"), (pf, "sextic-stiffer")])
def test_the_items_of_7a_take_everything_from_link_6_and_the_kernel(system, file):
    d = system.derive(system.load(ROOT / f"research/lagrangian-to-code/{file}.json"))
    items, K = {i.name: i for i in system.lean_items(d)}, d.kernel()
    prog, rest = pl.link6_parts(list(items.values()))
    assert items["link6"].statement == f"Link6 {prog} {rest}"
    n, m, base = pl.reader_arguments(K)
    names = K.index()
    assert [names[s] for s in K.state] == list(range(n)) and [names[s] for s in K.params()] == list(range(n, n + m))
    assert [names[t] for t in K.temps] == list(range(base, base + len(K.temps))) and base >= n + m
    read = f"readStep {n} {m} {base} source"
    assert items["reads_back"].statement == f"{read} = some {prog}"
    assert items["text_to_bound"].statement == (
        f"(∃ P, {read} = some P) ∧ ∀ P, {read} = some P → Link6 P {rest}")


def test_one_link_6_statement_is_split_at_its_program():
    def parts(text):
        return pl.link6_parts([pl.Item(6, "link6", pl.VERIFIED, text, "")])
    assert parts("Link6 (f (a) b) (J 1) (2)") == ("(f (a) b)", "(J 1) (2)")
    assert parts("Link6 P J") == ("P", "J") and pl.link6_parts([]) is None
    with pytest.raises(AssertionError):
        parts("Link5 P J")


@pytest.mark.parametrize("file", ["quartic", "sextic"])
@pytest.mark.parametrize("where", ["step.c", "Chain.lean", "Chain.lean, not in the text"])
def test_one_changed_byte_in_the_files_of_the_user(file, where, tmp_path, monkeypatch, capsys):
    """The files of --out are the ones compared. After the change: no 7a, no 7b, no C compiler, exit 1."""
    source = ROOT / f"research/lagrangian-to-code/{file}.json"
    system = pl.system(source)
    write = system.write

    def changed(d, items, out):
        files = write(d, items, out)
        target = out / where.split(",")[0]
        old = target.read_bytes()
        k = old.rindex(b"1.0 / 2.0") if "not in the text" not in where else old.index(b"theorem")
        target.write_bytes(old[:k] + b"3" + old[k + 1:])
        assert len(target.read_bytes()) == len(old)
        return files
    called = []
    monkeypatch.setattr(system, "write", changed)
    monkeypatch.setattr(lean_backend, "check_batch", _answer(True))
    monkeypatch.setattr(pl, "c_test", lambda *_: called.append(1) or (pl.TESTED, ""))
    assert pl.main([str(source), "--out", str(tmp_path / "out")]) == 1
    text = capsys.readouterr().out
    assert "[7a] UNKNOWN" in text and "[7b] NOT TESTED" in text and not called
    why = ("Chain.lean is not the file that Lean checked" if "not in the text" in where
           else "the text in Chain.lean is not the text of step.c")
    assert text.count(why) == 2


def test_the_compiler_gets_the_bytes_that_were_read(tmp_path, monkeypatch):
    """Another step.c in the folder of the compiler is noticed."""
    K = _derived().kernel()

    def cc(args, **_):
        (tmp_path / "step.c").write_text("changed")
    monkeypatch.setattr(pl.subprocess, "run", cc)
    with pytest.raises(pl.NotTheText):
        pl.c_compile(K, kernel_c.emit(K), tmp_path)


def test_without_a_c_compiler_nothing_is_measured(monkeypatch):
    monkeypatch.setattr(pl.shutil, "which", lambda _: None)
    rs, worked = pl.run_chain(_derived(), check=_answer(True))
    assert [r.verdict for r in rs] == [pl.VERIFIED] * 7 + [pl.NOT_TESTED]
    assert pl.exit_code(rs) == 1
    assert "NOT MEASURED" in worked and "measured (" not in worked


def test_which_starts_are_in_the_range_of_link_6():
    K = _derived().kernel()
    assert [pl.in_range(K, pl.doubles(K, s)) for s in pl.C_STARTS] == [True, True, False, False]
    assert pl.in_range(K, pl.doubles(K, pl.RUN_START))
    for start, ok in [(("1", "0", "1/1024", "1/4"), True), (("1", "0", "1", "4"), True),
                      (("1", "0", "1/1025", "1"), False), (("1", "0", "1", "17/4"), False),
                      (("1/1024", "1/1024", "1", "1"), True), (("1/1024", "0", "1", "1"), False),
                      (("0", "1448", "1", "1"), True), (("0", "1449", "1", "1"), False)]:
        assert pl.in_range(K, pl.doubles(K, start)) is ok, start


def test_the_bound_in_the_lean_definition_is_the_one_printed():
    assert "≤ N * (2 : ℝ) ^ (-47 : ℤ) * J.eval (z 0)" in pl.preamble()
    assert pl.eps(3) == Fraction(3, 2 ** 47)
    assert "eps(N) = N * 2^-47" in pl.WHAT[6]


def test_a_measured_drift_above_the_bound_fails_link_7b(monkeypatch):
    assert pl.above_bound([(5000, pl.eps(5000)), (10000, Fraction(0))]) == ""
    assert "after 5000 steps" in pl.above_bound([(5000, pl.eps(5001))])
    assert pl.above_bound([(5000, math.inf)])
    monkeypatch.setattr(pl, "c_test", lambda *_: (pl.TESTED, ""))
    monkeypatch.setattr(pl, "drifts", lambda *_: [(5000, Fraction(1))])
    rs, _ = pl.run_chain(_derived(), check=_answer(True))
    assert rs[6].verdict == pl.VERIFIED and rs[7].verdict == pl.TEST_FAILED and pl.exit_code(rs) == 1


@pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler (cc) on PATH")
def test_the_chain_is_complete_when_every_theorem_is_accepted_and_the_c_test_passes():
    rs, worked = pl.run_chain(_derived(), check=_answer(True))
    assert [r.verdict for r in rs] == [pl.VERIFIED] * 7 + [pl.TESTED]
    assert pl.exit_code(rs) == 0
    assert " ".join(pl.CFLAGS) in rs[7].backed
    assert "1 inside, 2 inside, 3 outside, 4 outside" in rs[7].note
    assert "measured (one run, sampled):     2.13e-10" in worked
    assert "proved (every run in the range): 7.2e-9" in worked


def test_exit_zero_needs_every_link():
    good = [pl.Row(n, "", pl.VERIFIED, "", "") for n in (*range(1, 7), "7a")] + [pl.Row("7b", "", pl.TESTED, "", "")]
    assert pl.exit_code(good) == 0
    for i in range(8):
        for bad in (pl.UNKNOWN, pl.REFUTED, pl.NOT_TESTED, pl.TEST_FAILED):
            assert pl.exit_code([replace(r, verdict=bad) if j == i else r for j, r in enumerate(good)]) == 1
        assert pl.exit_code(good[:i] + good[i + 1:]) == 1


def test_the_lean_file_written_is_the_one_checked(monkeypatch):
    seen = []

    def _run(src, timeout):
        seen.append(src)
        return False, "error: stand-in"
    monkeypatch.setattr(lean_backend, "_run", _run)
    items = pl.lean_items(_derived())
    pl.run_chain(_derived(), items=items)
    assert seen and seen[0].startswith(
        pl.lean_source(items, pl.with_text(pl.preamble(), kernel_c.emit(_derived().kernel()))).rstrip())


@pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler (cc) on PATH")
def test_c_matches_the_python_doubles_bit_for_bit(tmp_path):
    K = _derived().kernel()
    src = kernel_c.emit(K)
    assert pl.c_test(K, src, tmp_path)[0] == pl.TESTED
    bad = src.replace("(4.0 / 1.0) * par[0]", "(4.000000000000001 / 1.0) * par[0]", 1)
    assert bad != src
    assert pl.c_test(K, bad, tmp_path)[0] == pl.TEST_FAILED

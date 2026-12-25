"""From a Lagrangian to a C program (`physverify/pipeline.py`), the parts that need no Lean. The Lean links and the
five traps are in `tests/test_lean.py`."""

import json
import re
import shutil
from dataclasses import replace
from pathlib import Path

import pytest

from physverify import kernel_c, lean_backend, pipeline as pl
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
    assert f"({_squash(body)}:Prog)" == _squash(prog)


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
    rs = pl.run_chain(_derived(), check=_answer(False))
    assert [r.verdict for r in rs[:6]] == [pl.UNKNOWN] * 5 + [pl.OPEN_SLOT]
    assert pl.exit_code(rs) == 1


def test_the_open_slot_keeps_the_chain_incomplete():
    """Even if Lean accepts every theorem: link 6 is open, so no overall success and a non-zero exit."""
    rs = pl.run_chain(_derived(), check=_answer(True))
    assert [r.verdict for r in rs[:6]] == [pl.VERIFIED] * 5 + [pl.OPEN_SLOT]
    assert pl.exit_code(rs) == 1
    assert pl.summary(rs).startswith("The chain is NOT complete: link 6 is NOT PROVED YET")


def test_exit_zero_needs_every_link():
    good = [pl.Row(n, "", pl.VERIFIED, "", "") for n in range(1, 7)] + [pl.Row(7, "", pl.TESTED, "", "")]
    assert pl.exit_code(good) == 0
    for i in range(7):
        for bad in (pl.UNKNOWN, pl.REFUTED, pl.OPEN_SLOT, pl.NOT_TESTED, pl.TEST_FAILED):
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
    assert seen and seen[0].startswith(pl.lean_source(items).rstrip())


@pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler (cc) on PATH")
def test_c_matches_the_python_doubles_bit_for_bit(tmp_path):
    K = _derived().kernel()
    src = kernel_c.emit(K)
    assert pl.c_test(K, src, tmp_path)[0] == pl.TESTED
    bad = src.replace("(4.0 / 1.0) * par[0]", "(4.000000000000001 / 1.0) * par[0]", 1)
    assert bad != src
    assert pl.c_test(K, bad, tmp_path)[0] == pl.TEST_FAILED

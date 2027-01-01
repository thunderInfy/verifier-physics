"""The scan at the constants of the code: a floor on the guessed pressure opens paths that ordinary states never take.

The estimators are ours: "min/max" of `own_estimates.py` with a guessed pressure that has a floor, in float and in double.
`Scan.run` is the scan as it was before; `scan.states` goes on at the constants.
"""
import os
import re
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import own_estimates as own  # noqa: E402
import reading  # noqa: E402
import scan  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

TEST = "  if (empties(ql, qr, dim)) {"
CLOSE_BELOW = "  if (ps > pl && ps > pr && ps < 1.5f * pl && ps < 1.5f * pr) right = right + al;"
FLOOR = own.LINEAR + "  if (ps < {0}) ps = {0};\n" + CLOSE_BELOW


def guard(c):
    return (TEST, f"  if (ql->p < {c} || qr->p < {c} || empties(ql, qr, dim)) {{"),


def in_double(folder):
    """The same solver with every float a double."""
    for name in ("gas.h", "face.c", "estimate.c"):
        path = os.path.join(folder, name)
        with open(path) as f:
            text = re.sub(r"\bfloat\b", "double", re.sub(r"\b(sqrt|pow|fmin|fmax|fabs)f\b", r"\1", f.read()))
        with open(path, "w") as f:
            f.write(re.sub(r"(\d\.\d+(?:e-?\d+)?)f\b", r"\1", text))


def solver(folder, branch, face=(), double=False, name="min/max", head=()):
    path = str(own.solver(folder, own.c_file(name, ("/* before S* */", branch), *head), face))
    if double:
        in_double(folder)
    m = mapping.load(path)
    J, S = w.reading_of(m, 0, str(folder)), reading.read(m, 0)
    return J, S, w._at(J, "estimator", 0)


def joined(J, S):
    given = jj.states_for(J, 60)
    out = w.as_joined(J, given, S, True)
    print(out["verdict"], out["reason"])
    return out, given


def hits(J, given):
    return {k for env, _, _ in given for piece, _, k in w.joined(J, env)["hits"] if piece == "estimator"}


def old_scan(J, r, seconds=60):
    s = scan.Scan(J, r)
    return s.run(range(len(r["paths"])), seconds=seconds), s


@pytest.mark.parametrize("double, c, least", [(False, "0.00003f", "0.00001f"), (True, "0.0000002", "0.0000001")])
def test_a_floor_is_reached(tmp_path, monkeypatch, double, c, least):
    """The floor is taken and lies just above both pressures. The old scan leaves this open, the new one hits it, with states that the
    entry function does not turn away: it has a smaller limit of its own."""
    monkeypatch.setattr(scan, "QUIET", 3)
    J, S, r = solver(tmp_path, FLOOR.format(c), guard(least), double)
    kind = "double" if double else "float"
    floor, limit = (w.nearest(Q(x.rstrip("f")), kind) for x in (c, least))
    old, s = old_scan(J, r)
    out, given = joined(J, S)
    new = set(range(len(r["paths"]))) - hits(J, given) - set(old)
    assert new and new <= set(out["scan"]["hit"]) and out["verdict"] == "TESTED" and not out["open"]
    assert s.kind == kind and scan.constants(J, r, kind) == ([floor, limit], [])
    assert f"then at the constants {floor:.9g}, {limit:.9g} of the code" in out["reason"]
    k = max(new, key=lambda k: sum(taken for _, taken in r["paths"][k].conditions))
    found, _ = s.at_constants([floor, limit], new)
    assert all(limit <= W[3] < floor for x in found[k] for W in x)
    assert hits(J, w.inputs_for(J, found[k])) == {k}


def test_a_floor_from_a_macro(tmp_path, monkeypatch):
    """The constant comes through a macro, as an expression, and the entry function has no limit."""
    monkeypatch.setattr(scan, "QUIET", 3)
    branch = FLOOR.format("TINY")
    J, S, r = solver(tmp_path, branch, head=[('#include "gas.h"', '#include "gas.h"\n#define TINY (1.0f / 4096.0f / 4.0f)')])
    old, _ = old_scan(J, r)
    out, given = joined(J, S)
    new = set(range(len(r["paths"]))) - hits(J, given) - set(old)
    assert new and new <= set(out["scan"]["hit"]) and out["verdict"] == "TESTED"
    assert "then at the constants 6.10351562e-05 of the code" in out["reason"]


def test_without_a_floor_nothing_changes(tmp_path, monkeypatch):
    """The first scan is the old one, state for state. If it leaves nothing open, no more is done and the text is the old one."""
    monkeypatch.setattr(scan, "QUIET", 2)
    J, _, r = solver(tmp_path, "", name="pressure, adaptive")
    old, s = old_scan(J, r)
    everything = scan.states(J, r, sorted(old), seconds=60)
    t = scan.Scan(J, r)
    assert everything[0] == t.run(sorted(old), seconds=60)
    assert everything[1] == f"{len(old)} of {len(old)} paths hit on {t.lines} lines, {t.runs} runs: every path was hit"
    found, said = scan.states(J, r, range(len(r["paths"])), seconds=20)
    assert all(found[k][:len(x)] == x for k, x in old.items())
    assert said.startswith(f"{len(old)} of {len(r['paths'])} paths hit on {s.lines} lines, {s.runs} runs: {s.ended}")


def test_no_constant_no_scan_at_constants(tmp_path, monkeypatch):
    """0 and negative numbers are no constants to start at. The path pL < 0 stays open, and the next scan is the one with colliding gases."""
    monkeypatch.setattr(scan, "QUIET", 1)
    J, _, r = solver(tmp_path, "  if (pl < 0.0f || ur < -3.0f * al) right = right + al;")
    assert scan.constants(J, r, "float") == ([], [])
    found, said = scan.states(J, r, range(len(r["paths"])), seconds=60)
    assert len(found) < len(r["paths"]) and said.endswith("rounds hit no new path")
    assert "at the constants" not in said and "; then with colliding gases: 0 of " in said


def test_more_constants_than_we_start_at(tmp_path, monkeypatch):
    """The first MOST are used, those of the estimator first; the row names the others, and those the time did not reach."""
    monkeypatch.setattr(scan, "QUIET", 1)
    tests = "".join(f"  if (pl == {k}.5f) right = right + al;\n" for k in range(3))
    monkeypatch.setattr(scan, "MOST", 2)
    J, _, r = solver(tmp_path, tests + "  if (pl < 0.0f) right = right + al;", guard("0.0007f"))
    assert scan.constants(J, r, "float") == ([0.5, 1.5], ["2.5", "0.000699999975"])
    _, said = scan.states(J, r, range(len(r["paths"])), seconds=20)
    assert "at the constants 0.5, 1.5 of the code" in said and said.endswith("constants left out: 2.5, 0.000699999975")
    _, said = scan.Scan(J, r).at_constants([0.5, 1.5], range(len(r["paths"])), seconds=1e-3)
    assert re.search("(time|clock) limit of", said) and said.endswith("not begun: 1.5")


@pytest.mark.parametrize("c", ["1e-44f", "3e38f"])
def test_a_constant_at_the_end_of_the_type(tmp_path, monkeypatch, c):
    """Numbers beside it leave the range of a float: said, no crash."""
    monkeypatch.setattr(scan, "QUIET", 1)
    J, _, r = solver(tmp_path, f"  if (pl < {c} && pl < 0.0f) right = right + al;")
    _, said = scan.states(J, r, range(len(r["paths"])), seconds=20)
    assert "at the constants" in said and "left the range of the C type" in said

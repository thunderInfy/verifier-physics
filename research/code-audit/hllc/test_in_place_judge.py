"""The judge on a solver that converts a state to its flux in place, `to_flux(f, dim, f)` (in_place/solver.c).

APART is the same solver with a second array, `to_flux(w, dim, f)`. In PLANTED, to_flux reads entries that it has written: right for
two arrays, wrong in place. Slow (minutes each): -k "table and correct", -k "table and apart", -k "table and planted", -k "table and once".
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import reading  # noqa: E402
import test_judge as tj  # noqa: E402
import test_without_const as tw  # noqa: E402
import wiring  # noqa: E402
sys.path[:] = before

STAR = "  copy(q, f);\n  to_flux(f, dim, f);"
VACUUM = "    vacuum(ql, qr, dim, at, f);\n    to_flux(f, dim, f);"
APART = [(STAR, "  float w[4];\n  copy(q, w);\n  to_flux(w, dim, f);"),
         (VACUUM, "    float w[4];\n    vacuum(ql, qr, dim, at, w);\n    to_flux(w, dim, f);")]
PLANTED = [("  f[in] = m * u + p;\n  f[it] = m * q[it];", "  f[in] = q[0] * u * u + p;\n  f[it] = q[0] * u * q[it];")]
ONCE = [(VACUUM, "    float w[4];\n    vacuum(ql, qr, dim, at, w);\n    if (at > 0.0f) {\n      to_flux(w, dim, f);\n"
                 "    } else {\n      copy(w, f);\n      to_flux(f, dim, f);\n    }")]
NOT_READ = "passed twice, and the body of to_flux is not read here"
H = [f"H{k}" for k in range(1, 8)]


def solver(folder, edits=()):
    shutil.copytree(Path(HERE) / "in_place", folder)
    path = folder / "solver.c"
    text = path.read_text()
    for old, new in edits:
        assert text.count(old) == 1, (old, text.count(old))
        text = text.replace(old, new)
    path.write_text(text)
    return mapping.load(str(folder / "map.json"))


def both(folder, edits, d):
    """(the report of the properties, the report of the joining), with both tables and the times printed."""
    m, start = solver(folder / "s", edits), time.time()
    a = tw.part_a(folder, m, d)
    middle = time.time()
    b = tw.part_b(folder, m, d)
    print(f"\ndirection {d}: properties {middle - start:.0f} s, joining {time.time() - middle:.0f} s")
    for r in (a, b):
        for n, x in r["verdicts"].items():
            print(f"  {n}: {x['verdict']}  {str(x.get('reason', ''))[:300]}")
    print(json.dumps({k: a[k] for k in ("role_check", "refused", "remarks", "blocked", "roles_not_checked")}, indent=1, default=str))
    return a, b


def cut(m, d=0):
    by = {F["function"]: n for n, F in m["pieces"].items() if n != "vacuum_test"}
    return wiring._cut(m["cfile"], m["entry"], {m["entry"]["direction"]: d}, by)


@pytest.mark.parametrize("edits, left_out", [((), False), (ONCE, False), (APART, True)], ids=["correct", "once", "apart"])
def test_the_call_in_place_is_read_as_a_part_of_the_entry(tmp_path, edits, left_out):
    """One call in place is enough: no call of the entry then takes the formulas of to_flux read alone."""
    m = solver(tmp_path / "s", edits)
    entry, uncut = cut(m)
    called = {c.function for p in entry["paths"] for c in p.calls}
    assert ("to_flux" in called) == left_out and {"speeds", "sample", "vacuum"} <= called
    assert set(uncut) == (set() if left_out else {"state_to_flux"}) and all(NOT_READ in x for x in uncut.values())
    S = reading.read(m, 0)
    assert S["refused"] == {}
    assert [NOT_READ in x for x in S["unchecked"] if x.startswith("state_to_flux")] == ([] if left_out else [True])


def arguments(b):
    [name] = [n for n in b["verdicts"] if n.startswith("(i)")]
    return b["verdicts"][name]


@pytest.mark.parametrize("d", [0, 1])
@pytest.mark.parametrize("edits", [(), ONCE, APART], ids=["correct", "once", "apart"])
def test_table_of_a_right_solver(tmp_path, edits, d):
    a, b = both(tmp_path, edits, d)
    short = tj.short(a)
    assert "FAULT" not in {*short.values(), *(v["verdict"] for v in b["verdicts"].values())}
    assert jj.reasons(b["verdicts"]) == [] and not a["blocked"]
    assert {n: short[n] for n in H} == dict.fromkeys(H, "VERIFIED")
    if edits is APART:
        assert arguments(b)["verdict"] == "VERIFIED"
    else:
        assert arguments(b)["verdict"] == "UNKNOWN" and "state_to_flux: its arguments could not be read apart" in arguments(b)["reason"]


@pytest.mark.parametrize("d", [0, 1])
def test_table_of_the_planted_mistake(tmp_path, d):
    a, _ = both(tmp_path, PLANTED, d)
    faults = {n: x for n, x in a["verdicts"].items() if x["verdict"] == "FAULT"}
    assert {"H3", "H4", "V1"} <= set(faults), tj.short(a)
    for x in faults.values():
        rows = [row for row in x["paths"].values() if row["verdict"] == "FAULT"]
        assert rows and all(row["witness"] for row in rows)


def test_table_of_the_planted_mistake_with_two_arrays(tmp_path):
    """There the same to_flux is right."""
    a, b = both(tmp_path, PLANTED + APART, 0)
    assert "FAULT" not in {*tj.short(a).values(), *(v["verdict"] for v in b["verdicts"].values())}
    assert {n: tj.short(a)[n] for n in H} == dict.fromkeys(H, "VERIFIED")

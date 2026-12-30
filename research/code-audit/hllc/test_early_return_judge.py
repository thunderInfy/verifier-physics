"""The judge on a solver whose sampler starts with `if (outside(ql, qr, dim, at, sl, sr, out)) return;` (early_return/face.c).

`outside` writes the flux of the left or the right state and returns 1, or writes nothing and returns 0. The rest of the solver is
that of examples/struct. Slow: -k correct, -k planted.
"""
import os
import sys
from pathlib import Path

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import mapping  # noqa: E402
import test_judge as tj  # noqa: E402
import test_without_const as tw  # noqa: E402
sys.path[:] = before

FACE = (Path(HERE) / "early_return" / "face.c").read_text()
RIGHT = "  if (sr <= at) {\n    flux(qr, dim, out);"
WRONG = RIGHT, RIGHT.replace("qr", "ql")                     # the left flux where the whole fan lies to the left of the face


def judged(tmp_path, *edits):
    path = tj.built(tmp_path / "s", "struct")
    text = FACE
    for old, new in edits:
        assert text.count(old) == 1
        text = text.replace(old, new)
    (Path(path).parent / "face.c").write_text(text)
    return tw.part_a(tmp_path, mapping.load(path), 0)


def test_correct(tmp_path):
    r = judged(tmp_path)
    assert {n: v for n, v in tj.short(r).items() if v != "VERIFIED"} == tj.CORRECT["struct"]
    assert r["role_check"] == [] and r["refused"] == {} and r["remarks"] == [] and not r["blocked"]
    assert r["join_check"]["differ"] == 0 and r["join_check"]["compared"] > 1000


def test_planted_mistake_in_the_helper(tmp_path):
    r = judged(tmp_path, WRONG)
    faults = {n: x for n, x in r["verdicts"].items() if x["verdict"] == "FAULT"}
    assert {"H3", "H5", "H6", "H7", "H10"} <= set(faults), tj.short(r)
    for x in faults.values():
        rows = [row for row in x["paths"].values() if row["verdict"] == "FAULT"]
        assert rows and all(row["witness"] for row in rows)

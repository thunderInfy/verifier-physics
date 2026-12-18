"""Milestone 2B scope (research/milestone-sw/SCOPE.md): the vendored riemann/shallow_1D_py.py is the pinned file, and
two of derive.py's results replay exactly through the vendored PyClaw step. The witness R3 is replayed through Roe and
the same data through HLL at its own Courant number 1. Tests must not import research/, so the bridge (a copy of
derive.py's: pyclaw_step.pyclaw's import table with the shallow-water Riemann module) and the data are in
tests/sw_corpus.py."""
from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction as F

from sw_corpus import R3, R3_ROE_H, SW
from sw_corpus import step as _step

from physverify.solvers import pyclaw_step as P

# Witness R3 (SCOPE.md section c): g = 1, dx = 1, periodic, 4 cells, dt = 2/189 (state CFL exactly 1).
R3_H, R3_HU, R3_DT = R3["h"], R3["m"], R3["lam"]


def test_sw_scope_pins():
    data = (P.VENDOR / SW).read_bytes()
    pin = json.loads((P.VENDOR / "PINS.json").read_text())["files"][SW]
    assert hashlib.sha256(data).hexdigest() == pin["sha256"] == \
        "e49b57ac99af993b6aec3ae734d8d675fdfe1437fa631e38daf2bce4b89c741c"
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == pin["git_blob"] == \
        "64285ec283332a3f5f0447318bab3819cf437a97"


def test_sw_scope_r3_state_cfl_one():
    roots = [math.isqrt(x) for x in R3_H]
    u = [F(m) / x for m, x in zip(R3_HU, R3_H)]
    assert max(abs(v) + r for v, r in zip(u, roots)) * R3_DT == 1


def test_sw_scope_roe_witness_r3():
    out = _step("shallow_roe_1D", R3_H, R3_HU, R3_DT)
    assert out["cflmax"] == F(181, 189)              # accepted: PyClaw's Courant number < 1
    assert tuple(out["h"]) == R3_ROE_H
    assert out["h"][1] < 0


def test_sw_scope_hll_positive_r3():
    # HLL's PyClaw Courant number equals the state CFL (SCOPE.md section b), so this step is at nu = 1 exactly.
    out = _step("shallow_hll_1D", R3_H, R3_HU, R3_DT)
    assert out["cflmax"] == 1
    assert all(x > 0 for x in out["h"])

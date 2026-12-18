"""The checker's verdicts on the order-2 Burgers specs of specs/wave-propagation/, pinned.

These are solver-link specs (PyClaw's classic order-2 step; tests/test_order2_spec_fidelity.py shows the spec
update equals that step exactly), not part of the pinned schemes/ corpus.

The efix-on twin (no claims.courant_speed) has tvd_under_cfl UNKNOWN: its tvd_cfl bounds lam, and the checker has
no TVD route for a nonlinear flux under a bound on lam. The efix-off ("-roe") specs declare claims.courant_speed,
so tvd_cfl bounds the Courant number lam max_j |s_j| (physverify/schemes/courant.py): the five broken ones are
REFUTED by their frozen witnesses, and the minmod [0, 7/8] and MC [0, 3/4] claims stay UNKNOWN until the Lean
theorems of lean/PhysVerify/BurgersOrder2.lean exist. A change to any of that must change this pin."""
from __future__ import annotations

import json
from pathlib import Path

from physverify import schemes

D = Path(__file__).resolve().parent.parent / "specs" / "wave-propagation"

CC = {"consistent": "VERIFIED", "conservative": "VERIFIED"}
PINNED = {
    "burgers-wave-propagation-minmod.json": CC,
    "burgers-wave-propagation-mc.json": CC,
    "broken-burgers-wave-propagation-unlimited-tvd.json": CC | {"tvd_under_cfl": "UNKNOWN"},
    "burgers-wave-propagation-minmod-roe.json": CC | {"tvd_under_cfl": "UNKNOWN"},
    "burgers-wave-propagation-mc-roe.json": CC | {"tvd_under_cfl": "UNKNOWN"},
    "broken-burgers-wave-propagation-minmod-roe-cfl-1.json": CC | {"tvd_under_cfl": "REFUTED"},
    "broken-burgers-wave-propagation-minmod-roe-cfl-9-10.json": CC | {"tvd_under_cfl": "REFUTED"},
    "broken-burgers-wave-propagation-mc-roe-cfl-1.json": CC | {"tvd_under_cfl": "REFUTED"},
    "broken-burgers-wave-propagation-mc-roe-cfl-4-5.json": CC | {"tvd_under_cfl": "REFUTED"},
    "broken-burgers-wave-propagation-unlimited-roe-tvd.json": CC | {"tvd_under_cfl": "REFUTED"},
}


def test_folder_holds_the_pinned_files():
    assert sorted(p.name for p in D.glob("*.json")) == sorted(PINNED)


def test_verdicts_are_pinned():
    got = {name: {c["claim"]: c["verdict"] for c in schemes.check(json.loads((D / name).read_text()))["claims"]}
           for name in PINNED}
    assert got == PINNED

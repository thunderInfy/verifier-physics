"""The checker's verdicts on the order-2 Burgers specs of specs/wave-propagation/, pinned.

These are solver-link specs (PyClaw's classic order-2 step; tests/test_order2_spec_fidelity.py shows the spec
update equals that step exactly), not part of the pinned schemes/ corpus.

The efix-on twin (no claims.courant_speed) has tvd_under_cfl UNKNOWN: its tvd_cfl bounds lam, and the checker has
no TVD route for a nonlinear flux under a bound on lam. The efix-off ("-roe") specs declare claims.courant_speed,
so tvd_cfl bounds the Courant number lam max_j |s_j| (physverify/schemes/courant.py): the five broken ones are
REFUTED by their frozen witnesses, and the minmod [0, 7/8] and MC [0, 3/4] claims are VERIFIED (exact) by the
theorems tvd_burgers_minmod and tvd_burgers_mc of lean/PhysVerify/BurgersOrder2.lean (resting on burgersStep_form,
burgers_coeff_bounds and tvd_burgers_limiter_meaning). They were UNKNOWN before that file existed; the step it is
about is the checker's step cell for cell (tests/test_burgers_o2_seam.py). A change to any of that must change this
pin."""
from __future__ import annotations

import json
from pathlib import Path

from physverify import schemes
from physverify.schemes import courant

D = Path(__file__).resolve().parent.parent / "specs" / "wave-propagation"

CC = {"consistent": "VERIFIED", "conservative": "VERIFIED"}
PINNED = {
    "burgers-wave-propagation-minmod.json": CC,
    "burgers-wave-propagation-mc.json": CC,
    "broken-burgers-wave-propagation-unlimited-tvd.json": CC | {"tvd_under_cfl": "UNKNOWN"},
    "burgers-wave-propagation-minmod-roe.json": CC | {"tvd_under_cfl": "VERIFIED"},
    "burgers-wave-propagation-mc-roe.json": CC | {"tvd_under_cfl": "VERIFIED"},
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


# The whole table with the BurgersOrder2.lean theorems in place: each claim's (verdict, guarantee) and each check
# row's status. Recorded before and after the measured Lean run of the commit that added the file; both agree.
_ROE_CHECKS = {"conservation": "VERIFIED", "consistency": "VERIFIED", "positivity": "NOT_APPLICABLE",
               "tvd_linear": "NOT_APPLICABLE"}
_EXACT = {"conservative": ("VERIFIED", "exact"), "consistent": ("VERIFIED", "exact")}
_REFUTED = (_EXACT | {"tvd_under_cfl": ("REFUTED", "exact")},
            _ROE_CHECKS | {"tv_increase": "REFUTED", "tvd_harten": "UNKNOWN"})
_PROVED = (_EXACT | {"tvd_under_cfl": ("VERIFIED", "exact")},
           _ROE_CHECKS | {"tv_increase": "UNKNOWN", "tvd_harten": "VERIFIED"})
TABLE = {
    "burgers-wave-propagation-minmod": (_EXACT, {"conservation": "VERIFIED", "consistency": "VERIFIED",
                                                 "positivity": "NOT_APPLICABLE"}),
    "burgers-wave-propagation-mc": (_EXACT, {"conservation": "VERIFIED", "consistency": "VERIFIED",
                                             "positivity": "NOT_APPLICABLE"}),
    "broken-burgers-wave-propagation-unlimited-tvd": (
        _EXACT | {"tvd_under_cfl": ("UNKNOWN", "")},
        _ROE_CHECKS | {"tv_increase": "UNKNOWN", "tvd_harten": "UNKNOWN"}),
    "burgers-wave-propagation-minmod-roe": _PROVED,
    "burgers-wave-propagation-mc-roe": _PROVED,
    "broken-burgers-wave-propagation-minmod-roe-cfl-1": _REFUTED,
    "broken-burgers-wave-propagation-minmod-roe-cfl-9-10": _REFUTED,
    "broken-burgers-wave-propagation-mc-roe-cfl-1": _REFUTED,
    "broken-burgers-wave-propagation-mc-roe-cfl-4-5": _REFUTED,
    "broken-burgers-wave-propagation-unlimited-roe-tvd": _REFUTED,
}


def test_burgers_o2_verdict_table_pinned():
    got = {}
    for name in TABLE:
        res = schemes.check(json.loads((D / f"{name}.json").read_text()))
        got[name] = ({c["claim"]: (c["verdict"], c.get("guarantee")) for c in res["claims"]},
                     {r["check"]: r["status"] for r in res["checks"]})
    assert got == TABLE


def test_burgers_o2_verified_rows_cite_the_lean_theorems():
    for name, theorem in (("burgers-wave-propagation-minmod-roe", "tvd_burgers_minmod"),
                          ("burgers-wave-propagation-mc-roe", "tvd_burgers_mc")):
        res = schemes.check(json.loads((D / f"{name}.json").read_text()))
        row = next(r for r in res["checks"] if r["check"] == "tvd_harten")
        assert row["witness"]["lean theorem"] == theorem
        assert list(row["witness"]["rests on"]) == list(courant.SUPPORT)

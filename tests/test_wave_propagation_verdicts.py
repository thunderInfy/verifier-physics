"""The checker's verdicts on the order-2 Burgers specs of specs/wave-propagation/, pinned.

These are solver-link specs (PyClaw's classic order-2 step; tests/test_order2_spec_fidelity.py shows the spec
update equals that step exactly), not part of the pinned schemes/ corpus.

Every spec with a TVD claim declares claims.courant_speed, so tvd_cfl bounds the Courant number lam max_j |s_j|
(physverify/schemes/courant.py): the efix-on twin (phi = 1) and the five broken efix-off ("-roe") ones are REFUTED
by their frozen witnesses. The minmod [0, 7/8] and MC [0, 3/4] claims cite the theorems tvd_burgers_minmod and
tvd_burgers_mc of lean/PhysVerify/BurgersOrder2.lean (resting on burgersStep_form, burgers_coeff_bounds and
tvd_burgers_limiter_meaning): they are VERIFIED (exact) exactly when the registry of the measured Lean store
(paper_numbers.MAIN_STORE) holds each of those names accepted on the standard axioms, and UNKNOWN otherwise
(physverify/schemes/lean_cite.py). The expectation is read here from that store's JSON, not from lean_cite, so the
pin follows the measured run and nothing else; before the run that writes the citations both rows are UNKNOWN. The
step the theorems are about is the checker's step cell for cell (tests/test_burgers_o2_seam.py). The twin was
UNKNOWN before it declared claims.courant_speed. A change to any of that must change this pin."""
from __future__ import annotations

import json
import re
from pathlib import Path

from physverify import schemes
from physverify.schemes import courant

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "specs" / "wave-propagation"
STD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
ROE = {"burgers-wave-propagation-minmod-roe": "tvd_burgers_minmod", "burgers-wave-propagation-mc-roe": "tvd_burgers_mc"}


def _main_store() -> tuple[str, dict]:
    pn = (ROOT / "papers" / "scheme-claims" / "paper_numbers.py").read_text()
    name = re.search(r'^MAIN_STORE\s*=.*?"(lean_measured_\w+\.json)"', pn, re.M)[1]
    return name, json.loads((ROOT / "papers" / "scheme-claims" / name).read_text())


def proved(theorem: str) -> bool:
    """The measured store's registry citations hold the theorem and every SUPPORT name accepted, standard axioms
    only, under PhysVerify.BurgersOrder2 (the file's namespace)."""
    cit = _main_store()[1].get("registry", {}).get("citations", {})
    return all(cit.get(n, {}).get("status") == "accepted" and isinstance(cit[n].get("axioms"), list)
               and set(cit[n]["axioms"]) <= STD_AXIOMS and cit[n].get("theorem") == f"PhysVerify.BurgersOrder2.{n}"
               for n in (theorem, *courant.SUPPORT))


def _tvd(name: str) -> str:
    return "VERIFIED" if proved(ROE[name.removesuffix(".json")]) else "UNKNOWN"

CC = {"consistent": "VERIFIED", "conservative": "VERIFIED"}
PINNED = {
    "burgers-wave-propagation-minmod.json": CC,
    "burgers-wave-propagation-mc.json": CC,
    "broken-burgers-wave-propagation-unlimited-tvd.json": CC | {"tvd_under_cfl": "REFUTED"},
    "burgers-wave-propagation-minmod-roe.json": CC | {"tvd_under_cfl": _tvd("burgers-wave-propagation-minmod-roe")},
    "burgers-wave-propagation-mc-roe.json": CC | {"tvd_under_cfl": _tvd("burgers-wave-propagation-mc-roe")},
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


# The whole table: each claim's (verdict, guarantee) and each check row's status. _PROVED when the measured store's
# registry holds the cited theorems accepted, _AWAITING otherwise (the store on main had no citations when the
# store-backed route came in, so the two Roe specs read _AWAITING until a measured run writes them).
_ROE_CHECKS = {"conservation": "VERIFIED", "consistency": "VERIFIED", "positivity": "NOT_APPLICABLE",
               "tvd_linear": "NOT_APPLICABLE"}
_EXACT = {"conservative": ("VERIFIED", "exact"), "consistent": ("VERIFIED", "exact")}
_REFUTED = (_EXACT | {"tvd_under_cfl": ("REFUTED", "exact")},
            _ROE_CHECKS | {"tv_increase": "REFUTED", "tvd_harten": "UNKNOWN"})
_PROVED = (_EXACT | {"tvd_under_cfl": ("VERIFIED", "exact")},
           _ROE_CHECKS | {"tv_increase": "UNKNOWN", "tvd_harten": "VERIFIED"})
_AWAITING = (_EXACT | {"tvd_under_cfl": ("UNKNOWN", "")},
             _ROE_CHECKS | {"tv_increase": "UNKNOWN", "tvd_harten": "UNKNOWN"})
TABLE = {
    "burgers-wave-propagation-minmod": (_EXACT, {"conservation": "VERIFIED", "consistency": "VERIFIED",
                                                 "positivity": "NOT_APPLICABLE"}),
    "burgers-wave-propagation-mc": (_EXACT, {"conservation": "VERIFIED", "consistency": "VERIFIED",
                                             "positivity": "NOT_APPLICABLE"}),
    "broken-burgers-wave-propagation-unlimited-tvd": _REFUTED,
    "burgers-wave-propagation-minmod-roe": _PROVED if proved("tvd_burgers_minmod") else _AWAITING,
    "burgers-wave-propagation-mc-roe": _PROVED if proved("tvd_burgers_mc") else _AWAITING,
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
    """VERIFIED rows name the theorem, what it rests on and the store; UNKNOWN ones name the store they read."""
    store = _main_store()[0]
    for name, theorem in ROE.items():
        res = schemes.check(json.loads((D / f"{name}.json").read_text()))
        row = next(r for r in res["checks"] if r["check"] == "tvd_harten")
        if proved(theorem):
            assert row["witness"]["lean theorem"] == theorem
            assert list(row["witness"]["rests on"]) == list(courant.SUPPORT)
            assert row["witness"]["measured store"] == store
        else:
            assert row["detail"].startswith(courant.AWAITS) and store in row["detail"], row["detail"]

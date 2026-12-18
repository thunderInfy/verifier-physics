"""The checker's verdicts on the order-2 Burgers specs of specs/wave-propagation/, pinned.

These are solver-link specs (PyClaw's classic order-2 step; tests/test_order2_spec_fidelity.py shows the spec
update equals that step exactly), not part of the pinned schemes/ corpus. The twin's tvd_under_cfl is UNKNOWN
because the checker has no TVD route for a nonlinear flux; a change that closes that gap must change this pin."""
from __future__ import annotations

import json
from pathlib import Path

from physverify import schemes

D = Path(__file__).resolve().parent.parent / "specs" / "wave-propagation"

PINNED = {
    "burgers-wave-propagation-minmod.json": {"consistent": "VERIFIED", "conservative": "VERIFIED"},
    "burgers-wave-propagation-mc.json": {"consistent": "VERIFIED", "conservative": "VERIFIED"},
    "broken-burgers-wave-propagation-unlimited-tvd.json": {"consistent": "VERIFIED", "conservative": "VERIFIED",
                                                           "tvd_under_cfl": "UNKNOWN"},
}


def test_folder_holds_the_pinned_files():
    assert sorted(p.name for p in D.glob("*.json")) == sorted(PINNED)


def test_verdicts_are_pinned():
    got = {name: {c["claim"]: c["verdict"] for c in schemes.check(json.loads((D / name).read_text()))["claims"]}
           for name in PINNED}
    assert got == PINNED

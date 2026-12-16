"""benchmark/differential/fix1/PARTIAL_DOMAIN.md and partial_domain.json are what partial_domain.py writes now:
(a) the committed scheme specs that write a denominator in a state variable, (b) the `times uR/uR` emptying
spellings of the two differential runs, which the partial-domain rule of 2026-12-01 moves from UNKNOWN to
MALFORMED and which are labelled IN-SAMPLE."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX1 = ROOT / "benchmark" / "differential" / "fix1"


def test_the_partial_domain_lists_are_the_scripts():
    out = subprocess.run([sys.executable, str(FIX1 / "partial_domain.py"), "--check"], capture_output=True, text=True,
                         cwd=ROOT)
    assert out.stdout.strip() == "same", out.stdout + out.stderr


def test_the_emptying_spellings_move_to_malformed_and_are_labelled_in_sample():
    data = json.loads((FIX1 / "partial_domain.json").read_text())
    b = data["b"]
    runs = {r["run"].split(" (")[0] for r in b}
    assert runs == {"judged run", "full run"}
    for run in runs:
        assert sum(1 for r in b if r["run"].startswith(run)) == 6
    for r in b:
        assert r["stored"] == "UNKNOWN" and r["before"] == {r["kind"]: "UNKNOWN"} and r["after"] == {r["kind"]: "MALFORMED"}
    md = (FIX1 / "PARTIAL_DOMAIN.md").read_text()
    assert "IN-SAMPLE" in md and "12 spellings; 12 move from UNKNOWN to MALFORMED." in md


def test_every_listed_spec_has_a_replayable_zero_or_says_none_was_found():
    from fractions import Fraction
    from physverify import defined
    from physverify.expr import parse
    from physverify import schemes
    where_defined = {c for c, (kind, _) in schemes.QUANTIFIES.items() if kind == schemes.WHERE_DEFINED}
    for r in json.loads((FIX1 / "partial_domain.json").read_text())["a"]["rows"]:
        z = r["vanishes"]
        if z is not None:
            assert defined.vanishes_at(parse(z["denominator"]), {k: Fraction(v) for k, v in z["state"].items()})
            if r["claims"] and set(r["claims"]) <= where_defined:
                # a claim about the states where every denominator is non-zero (the stated identities, flux_equality
                # rows of specs/generated/burgers since 2026-12-16): the rule does not apply, no answer moves
                assert r["after"] == r["before"], r["file"]
                continue
            assert "MALFORMED" in r["after"].values() and "MALFORMED" not in r["before"].values()

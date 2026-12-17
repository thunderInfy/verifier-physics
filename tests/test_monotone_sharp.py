"""The parametric claim "no CFL bound above 1/3 keeps Rusanov's Burgers update monotone"
(parametric/burgers-rusanov-monotone-sharp.json; physverify/parametric.py: monotonicity_sharp, sharp_statement).

What is proven and what is tested here:
- the check decides the family exactly for every c > 1/3 (polynomials in t = c - 1/3), and Lean proves the
  statement for all real c > 1/3 at once (the record, parametric/*.record.json; re-run when Lean is present);
- the tests below evaluate the family at exact rational values of c, in the spec's own update and in an
  update written independently of it: tested, at those values only."""
import json
import shutil
from fractions import Fraction as F
from pathlib import Path

import pytest

from physverify import lean_backend, parametric
from physverify.expr import parse
from physverify.schemes import checks, lean_cert, load, poly as P

ROOT = Path(__file__).resolve().parent.parent
CLAIM = ROOT / "parametric/burgers-rusanov-monotone-sharp.json"
RECORD = CLAIM.with_suffix(".record.json")
FAMILY = json.loads(CLAIM.read_text())["witness"]
THIRD = F(1, 3)
CS = [THIRD + F(1, 10 ** 12), THIRD + F(1, 10 ** 6), F(334, 1000), F(7, 20), F(1, 2), F(2, 3), F(1), F(3, 2),
      F(2), F(10), F(1000)]


def _rusanov_h(um1, u0, up1, lam):
    """Rusanov for Burgers written independently of the spec, alpha = max(|uL|, |uR|) taken literally."""
    flux = lambda l, r: (l * l + r * r) / 4 - max(abs(l), abs(r)) * (r - l) / 2
    return u0 - lam * (flux(u0, up1) - flux(um1, u0))


def _at(c):
    val = lambda s: P.evaluate(P.from_expr(parse(s)), {"c": c})
    return val(FAMILY["lam"]), [val(s) for s in FAMILY["before"]], [val(s) for s in FAMILY["after"]]


@pytest.mark.parametrize("c", CS, ids=str)
def test_the_family_violates_monotonicity_at_exact_values_of_c(c):
    """At each c (just above 1/3 too) the pair is in the CFL box of c, ordered, and H decreases, in the spec's H
    and in the independent one, by exactly (c - 1/3)^2."""
    lam, s, t = _at(c)
    H = P.from_expr(checks.update(load(ROOT / "specs/generated/burgers/rusanov.json")))
    spec_h = lambda st: P.evaluate(H, {**dict(zip(checks.STENCIL, st)), "lam": lam})
    assert lam > 0 and all(a <= b for a, b in zip(s, t))
    assert all(lam * abs(u) <= c for u in s + t)
    assert spec_h(t) - spec_h(s) == _rusanov_h(*t, lam) - _rusanov_h(*s, lam) == -(c - THIRD) ** 2 < 0


def test_the_family_is_no_violation_at_one_third_and_the_claim_excludes_it():
    """At c = 1/3 the two states coincide (no violation, as the bound 1/3 is VERIFIED); the statement is for
    c > 1/3 only, and the same family claimed from 1/4 is not certified (on (1/4, 1/3] its pair leaves the box
    or does not decrease)."""
    lam, s, t = _at(THIRD)
    assert s == t
    spec = load(ROOT / "specs/generated/burgers/rusanov.json")
    assert checks.monotonicity(spec)["status"] == checks.VERIFIED                        # monotone_cfl = 1/3
    r = parametric.monotonicity_sharp(spec, "1/4", FAMILY)
    assert r["status"] == checks.UNKNOWN and r["guarantee"] == ""
    stmt = parametric.sharp_statement(spec, THIRD)[0]
    assert stmt.startswith("∀ c : ℝ, ((1 : ℝ) / 3) < c → ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 ")
    for c in (F(3, 10), F(1, 4) + F(1, 100)):                     # below 1/3 the family is no counterexample
        lam, s, t = _at(c)
        assert not (all(lam * abs(u) <= c for u in s + t) and _rusanov_h(*t, lam) < _rusanov_h(*s, lam))


def test_the_check_is_exact_and_refuses_what_it_cannot_sign():
    spec, report = parametric.check(json.loads(CLAIM.read_text()))
    r = report["checks"][0]
    assert (r["check"], r["status"], r["guarantee"]) == ("monotonicity_sharp", checks.VERIFIED, checks.EXACT)
    assert r["witness"]["H(after) - H(before) in t"] == "-t^2" and report["claims"] == []
    assert len(r["witness"]["facts (each a polynomial in t of one sign on t > 0)"]) == 11
    broken = {**FAMILY, "after": [FAMILY["after"][0], "c + 1", FAMILY["after"][2]]}        # out of the box
    assert parametric.monotonicity_sharp(spec, "1/3", broken)["status"] == checks.UNKNOWN
    flat = {**FAMILY, "after": FAMILY["before"]}                                          # no decrease
    assert parametric.monotonicity_sharp(spec, "1/3", flat)["status"] == checks.UNKNOWN
    with pytest.raises(ValueError, match="unknown parametric claim"):
        parametric.check({"spec": "specs/generated/burgers/rusanov.json", "claim": "nope"})


def test_the_record_is_what_the_checker_gives_now_and_lean_accepted_it():
    """The committed record: the row and the theorem texts are what the code at hand writes (Lean's fields
    aside), and Lean accepted both theorems with the standard axioms only, so the row is "proven (Lean)"."""
    import importlib.util
    spec_ = importlib.util.spec_from_file_location("parametric_record", ROOT / "tools/parametric_record.py")
    tool = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(tool)
    rec = json.loads(RECORD.read_text())
    assert tool.same_but_lean(tool.build(CLAIM, lean=False), rec)
    assert [t["name"] for t in rec["theorems"]] == ["s0_monotonicity_sharp", "s0_monotonicity_sharp_sqrt"]
    assert all(t["lean"]["accepted"] and set(t["lean"]["axioms"]) <= lean_backend.STD_AXIOMS for t in rec["theorems"])
    assert rec["row"]["guarantee"] == lean_cert.LEAN and rec["row"]["lean"] == "2 theorems accepted"


needs_lean = pytest.mark.skipif(
    shutil.which("lake") is None and not (Path.home() / ".elan/bin/lake").exists()
    or (lean_backend.MODE == "local" and not (lean_backend.LEAN_DIR / ".lake/packages/mathlib").is_dir()),
    reason="no Lean toolchain / Mathlib build")


@needs_lean
def test_lean_accepts_the_sharpness_theorem():
    spec, report = parametric.check(json.loads(CLAIM.read_text()))
    parametric.certify(spec, report)
    assert report["checks"][0]["guarantee"] == lean_cert.LEAN, report["checks"][0].get("lean")

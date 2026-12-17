"""physverify/pools/step2.py: the coarse reading on hand-written keys and on the committed Burgers pool (no checker
call), and the advection wiring."""
import json
from pathlib import Path

import pytest

from physverify.pools import refuted as R, step2 as S2

ROOT = Path(__file__).resolve().parents[1]
CONS = "conservative | conservation EQUIVALENT REFUTED | "


def base(key):
    return {"dedup_key": key}


def test_coarse_key_merges_unparsed_conservation_residuals_only():
    a = base(CONS + "residual unparsed 1/2*sqrt(u0^2 - um1)*lam")
    b = base(CONS + "residual unparsed -1/8*sqrt(u0^4 + 1)*lam*um1")
    parsed = base(CONS + "residual sqrt(u0^2)*lam*um1 - sqrt(um1^2)*lam*u0")
    assert S2.coarse_key(a) == S2.coarse_key(b) == CONS + "non-conservative update"
    assert S2.coarse_key(parsed) == parsed["dedup_key"]


def test_coarse_key_leaves_other_claims_and_checks_alone():
    for key in ("consistent | consistency EQUIVALENT REFUTED | residual unparsed sqrt(u)",
                "monotone_under_cfl | monotonicity EQUIVALENT REFUTED | raise u0 at (shock, shock) sign -",
                "selects_entropy_solution | stationary_rh_violation NECESSARY REFUTED + steady_nonentropy_step "
                "NECESSARY REFUTED | at shock f jump sign +; at sonic f' jump sign +"):
        assert S2.coarse_key(base(key)) == key
    # a non-conservation check on the conservative claim keeps its class, even "unparsed"
    two = ("conservative | conservation EQUIVALENT REFUTED + other NECESSARY REFUTED | "
           "residual unparsed x; residual unparsed y")
    assert S2.coarse_key(base(two)) == ("conservative | conservation EQUIVALENT REFUTED + other NECESSARY REFUTED | "
                                        "non-conservative update; residual unparsed y")


def test_coarse_key_fails_closed_when_checks_and_classes_do_not_pair():
    with pytest.raises(ValueError):
        S2.coarse_key(base(CONS + "residual unparsed a; b; c"))


def test_coarse_reading_of_the_committed_burgers_union_is_34_and_frozen_37():
    doc = json.loads((ROOT / R.OUT).read_bytes())
    r = S2.readings(S2.burgers_bases(doc))
    assert r["frozen"] == doc["union_dedup_keys"]
    assert len(r["frozen"]) == 37
    assert len(r["coarse"]) == 34


def test_advection_rows_by_glob():
    rows = S2.correct_rows(ROOT)
    assert rows and all(s.startswith("advection-") for s in rows)
    assert list(rows) == sorted(rows)
    broken = S2._rows(ROOT, S2.BROKEN_GLOB)
    assert broken and all(s.startswith("broken-advection-") for s in broken)
    assert not set(rows) & set(broken)


# --- the committed advection pool (benchmark/pools/refuted-advection.json) ---

def adv_doc():
    return json.loads((ROOT / S2.OUT).read_bytes())


def test_committed_advection_pool_regenerates_byte_for_byte():
    # the full run takes ~6 s, so the test runs the whole --check, not a subset
    assert S2.main(["--root", str(ROOT), "--check"]) == 0


def test_advection_bases_are_exact_refutations_with_both_keys():
    d = adv_doc()
    bases = d["bases"] + d["existing_pool"]["bases"]
    assert bases
    for b in bases:
        assert b["verdict"] == "REFUTED" and b["guarantee"] != "empirical"
        assert b["negation"].startswith("It is not the case that")
        assert b["coarse_key"] == S2.coarse_key(b)
    assert [b["id"] for b in d["existing_pool"]["bases"]] == sorted(b["id"] for b in d["existing_pool"]["bases"])
    assert all(i["id"].startswith("scheme/broken-advection-") for i in d["existing_pool"]["inputs"])


def test_advection_union_and_gate_line_follow_from_the_keys():
    d = adv_doc()
    burgers = S2.readings(S2.burgers_bases(json.loads((ROOT / R.OUT).read_bytes())))
    adv = S2.readings(d["bases"] + d["existing_pool"]["bases"])
    for reading, field in (("frozen", "union_dedup_keys"), ("coarse", "union_coarse_keys")):
        union = sorted(set(burgers[reading]) | set(adv[reading]))
        assert d[field] == union
        assert d["collapsed_into_burgers"][reading] == sorted(set(burgers[reading]) & set(adv[reading]))
    met = len(d["union_dedup_keys"]) >= R.GATE and len(d["union_coarse_keys"]) >= R.GATE
    gate = "MET" if met else "NOT MET"
    assert d["summary_lines"][-1] == f"gate (>= {R.GATE} distinct exact bases, both readings): {gate}"

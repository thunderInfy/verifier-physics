"""Layer B of the reading policy (benchmark/reading_layer_b.py): a table lookup from a layer-A claim
to a claim kind at a recorded hash of physverify/claimkinds.py. No checker is run."""
import copy
import hashlib
import importlib.util
import json
import re
from pathlib import Path

import pytest

from physverify.claimkinds import KINDS

ROOT = Path(__file__).resolve().parent.parent
POLICY = ROOT / "benchmark" / "READING_POLICY.md"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "benchmark" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load("reading_schema")
B = _load("reading_layer_b")


def _examples():
    items = [json.loads(b) for b in re.findall(r"```json\n(.*?)```", POLICY.read_text(), flags=re.S)]
    return {it["id"]: it for it in items}


def test_recorded_hash_is_the_registry_at_head():
    # If this fails, physverify/claimkinds.py changed: look at ROWS again (a new kind may need a row),
    # then update CLAIMKINDS_SHA256 in benchmark/reading_layer_b.py. Layer A is not re-read.
    assert B.claimkinds_sha256() == B.CLAIMKINDS_SHA256
    assert hashlib.sha256((ROOT / "physverify" / "claimkinds.py").read_bytes()).hexdigest() == B.CLAIMKINDS_SHA256


def test_rows_name_registered_kinds_and_vocabulary_tags():
    ids = [row[0] for row in B.ROWS]
    assert len(ids) == len(set(ids))
    for rid, scope, families, prop, where, kind, params in B.ROWS:
        assert kind in KINDS, (rid, kind)
        assert set(KINDS[kind]["layers"]) & {"schemes", "reconstruction"}, (rid, kind)
        assert scope in ("class", "instance", "any"), rid
        assert prop in S.PROPERTIES, (rid, prop)
        assert families is None or set(families) <= set(S.FAMILIES), rid
        assert set(params) <= set(KINDS[kind]["params"]), (rid, params)
        for path in list(where) + list(params.values()):
            assert path.split(".")[0] in S.FORM_FIELDS, (rid, path)


def test_the_lookup_does_not_import_a_checker():
    src = (ROOT / "benchmark" / "reading_layer_b.py").read_text()
    assert not re.search(r"^\s*(from|import)\s+physverify", src, flags=re.M)


def test_class_sentence_with_a_class_kind():
    claim = _examples()["mfa_oslo_notes:14"]["claims"][0]
    out = B.lookup(claim)
    assert out == {"kind": "tvd_monotone_class", "negated": False, "params": {},
                   "claimkinds_sha256": B.CLAIMKINDS_SHA256, "rule": "B02"}


def test_class_sentences_without_a_kind_are_gaps_not_instances():
    ex = _examples()
    # a free slope: no row for limited_scheme stability or order
    for claim in ex["barsukow_uzh_notes:13"]["claims"]:
        assert B.lookup(claim) == {"kind": "class_kind_missing", "why": "no_row",
                                   "claimkinds_sha256": B.CLAIMKINDS_SHA256}
    assert B.lookup(ex["barsukow_uzh_notes:14"]["claims"][0])["why"] == "direction"
    assert B.lookup(ex["gottlieb_shu_1998_tvdrk:09"]["claims"][0])["why"] == "direction"
    assert all(B.lookup(c)["why"] == "existential_scheme" for c in ex["zhang_shu_2010_maxprinciple:01"]["claims"])


def test_instance_rows_and_polarity():
    ex = _examples()
    upwind = ex["mfa_oslo_notes:04"]["claims"][0]
    assert B.lookup(upwind)["kind"] == "stable_for_small_cfl"
    assert B.lookup(upwind)["negated"] is False
    central = ex["mfa_oslo_notes:02"]["claims"][0]  # 'unconditional' has no row
    assert B.lookup(central) == {"kind": "claim-kind-missing", "why": "no_row",
                                 "claimkinds_sha256": B.CLAIMKINDS_SHA256}
    weno = ex["henrick_aslam_powers_2005_mapped:03"]["claims"][0]  # bound at_most: no row
    assert B.lookup(weno)["kind"] == "claim-kind-missing"
    at_least = copy.deepcopy(weno)
    at_least["property_params"]["bound"] = "at_least"
    at_least["alternative"] = []
    at_least["polarity"] = "negative"
    assert S.validate_claim(at_least) == []
    assert B.lookup(at_least) == {"kind": "reconstruction_order_p", "negated": True,
                                  "params": {"p": 3, "regime": "critical_points"},
                                  "claimkinds_sha256": B.CLAIMKINDS_SHA256, "rule": "B09"}


def test_lookup_reads_only_form_fields():
    claim = _examples()["mfa_oslo_notes:14"]["claims"][0]
    noisy = dict(claim, quote="x", note="y", layer_b={"kind": "anything"})
    assert B.lookup(noisy) == B.lookup(claim)


def test_integer_parameters_do_not_match_booleans():
    claim = copy.deepcopy(_examples()["mfa_oslo_notes:14"]["claims"][0])
    claim["class_params"]["points"] = 5
    assert B.lookup(claim)["kind"] == "class_kind_missing"


# ---------------------------------------------------------------- the rows for v4 (2026-12-01): B32-B34, existential

def _claim(**changes):
    """A valid layer-A class claim: the TVD class sentence of the policy (mfa_oslo_notes:14) with `changes` set at
    dotted paths (a value None for `instance_name` etc. is kept)."""
    c = copy.deepcopy(_examples()["mfa_oslo_notes:14"]["claims"][0])
    for path, value in changes.items():
        *head, last = path.split("__")
        cur = c
        for k in head:
            cur = cur[k]
        cur[last] = value
    assert S.validate_claim(c) == [], S.validate_claim(c)
    return c


def _form(out):
    return (out["kind"], out.get("negated"), out.get("rule"), out.get("why"))


MAXP = dict(property="maximum_principle", property_params={"bounds": "stencil"})
BARRIER = dict(class_family="linear_scheme", class_params={"time": "explicit", "problem": "linear_advection",
                                                            "dimension": 1},
               property="order_of_accuracy", quantifier={"scheme": "universal", "cfl": "not_applicable",
                                                         "params": "none", "data": "universal"},
               hypotheses=["premise:consistency", "premise:monotone", "unstated:smoothness"])
ORDER = {"in": "unspecified", "norm": "unspecified", "region": "unspecified"}
CONS = dict(property="conservation", class_params={"time": "explicit", "problem": "unspecified",
                                                   "dimension": "unspecified"},
            quantifier={"scheme": "universal", "cfl": "not_applicable", "params": "none", "data": "universal"},
            hypotheses=["boundary_condition"])


def test_b32_local_max_principle_class():
    assert _form(B.lookup(_claim(**MAXP))) == ("local_max_principle_monotone_class", False, "B32", None)
    assert _form(B.lookup(_claim(**MAXP, polarity="negative"))) == ("local_max_principle_monotone_class", True,
                                                                    "B32", None)
    # near misses: a global maximum principle (a weaker claim) and a five-point class
    assert B.lookup(_claim(property="maximum_principle", property_params={"bounds": "global"}))["why"] == "no_row"
    five = _claim(**MAXP, class_params={"time": "explicit", "problem": "unspecified", "dimension": "unspecified",
                                        "points": 5})
    assert B.lookup(five)["why"] == "no_row"


def test_b33_b34_order_barrier_both_directions():
    at_most_1 = _claim(**BARRIER, property_params={**ORDER, "order": 1, "bound": "at_most"})
    assert _form(B.lookup(at_most_1)) == ("godunov_order_barrier", False, "B33", None)
    # "monotone linear schemes are second order": the barrier negated (REFUTED when checked)
    second = _claim(**BARRIER, property_params={**ORDER, "order": 2, "bound": "at_least"})
    assert _form(B.lookup(second)) == ("godunov_order_barrier", True, "B34", None)
    high = _claim(**BARRIER, property_params={**ORDER, "order": "high", "bound": "at_least"})
    assert _form(B.lookup(high)) == ("godunov_order_barrier", True, "B34", None)
    # "no monotone linear scheme is second order": the barrier itself
    no_second = _claim(**BARRIER, property_params={**ORDER, "order": 2, "bound": "at_least"}, polarity="negative")
    assert _form(B.lookup(no_second)) == ("godunov_order_barrier", False, "B34", None)
    # near misses: no monotone premise (Lax-Wendroff's class is second order); first order at least; order "p";
    # exactly first order (a stronger claim than the barrier)
    free = _claim(**{**BARRIER, "hypotheses": ["premise:consistency", "unstated:smoothness"]},
                  property_params={**ORDER, "order": 2, "bound": "at_least"})
    assert B.lookup(free)["why"] == "no_row"
    for order, bound in ((1, "at_least"), ("p", "at_least"), (1, "exactly"), (True, "at_most")):
        c = copy.deepcopy(at_most_1)
        c["property_params"].update(order=order, bound=bound)
        assert B.lookup(c)["why"] == "no_row", (order, bound)
    other_problem = copy.deepcopy(second)
    other_problem["class_params"]["problem"] = "scalar_conservation_law"
    assert B.lookup(other_problem)["why"] == "no_row"


def test_conservation_of_a_class_is_a_named_gap():
    """conservation_class decides conservation for periodic data; the closed vocabularies have no tag for periodic
    data (`boundary_condition` does not say which boundary), so no row gives a class conservation claim that kind:
    with a Dirichlet or inflow boundary it would check a different statement. The claim is missing, and the gap is
    named in the docstring."""
    for hyps in (["boundary_condition"], ["premise:consistency"], ["boundary_condition", "premise:consistency"]):
        out = B.lookup(_claim(**{**CONS, "hypotheses": hyps}))
        assert _form(out) == ("class_kind_missing", None, None, "no_row"), (hyps, out)
    assert not any(row[5] == "conservation_class" for row in B.ROWS)
    assert "conservation_class" not in {k for forms in B.EXISTENTIAL.values() for f in forms if f for k in f[:1]}
    assert "conservation_class has no row: the closed vocabularies have no tag for periodic data" in B.__doc__


EXISTS = {"scheme": "existential", "cfl": "universal_range", "params": "none", "data": "universal"}


@pytest.mark.parametrize("changes,positive,negative", [
    ({}, ("tvd_monotone_class_exists", False, "B02"), ("tvd_monotone_class", True, "B02")),
    (MAXP, ("local_max_principle_monotone_class_exists", False, "B32"),
     ("local_max_principle_monotone_class", True, "B32")),
    (dict(class_family="limited_scheme", class_params={"time": "explicit", "problem": "linear_advection",
                                                       "dimension": 1, "limiter": "flux"}),
     ("tvd_limiter_class_exists", False, "B03"), ("tvd_limiter_class", True, "B03")),
    (dict(class_family="runge_kutta", property="ssp", class_params={"time": "explicit", "problem": "ode",
                                                                     "dimension": "not_applicable", "stages": 3}),
     ("ssp_class_preserves_exists", False, "B01"), ("ssp_class_preserves", True, "B01")),
])
def test_existential_claims_get_the_existential_form(changes, positive, negative):
    pos = _claim(**changes, quantifier=dict(EXISTS))
    neg = _claim(**changes, quantifier=dict(EXISTS), polarity="negative")
    assert _form(B.lookup(pos))[:3] == positive
    assert _form(B.lookup(neg))[:3] == negative
    if positive[0] == "ssp_class_preserves_exists":
        assert B.lookup(pos)["params"] == {"stages": 3} and B.lookup(neg)["params"] == {"stages": 3}
    # near miss: the same existential sentence about a general scheme has no row
    other = _claim(**{**changes, "class_family": "general_scheme"}, quantifier=dict(EXISTS))
    assert _form(B.lookup(other)) == ("class_kind_missing", None, None, "existential_scheme")


def test_existential_order_barrier_and_rows_without_an_existential_form():
    q = {**BARRIER["quantifier"], "scheme": "existential"}
    second = _claim(**{**BARRIER, "quantifier": q}, property_params={**ORDER, "order": 2, "bound": "at_least"})
    assert _form(B.lookup(second)) == ("godunov_order_barrier", True, "B34", None)
    neg = copy.deepcopy(second)
    neg["polarity"] = "negative"
    first = _claim(**{**BARRIER, "quantifier": q}, property_params={**ORDER, "order": 1, "bound": "at_most"})
    cons = _claim(**{**CONS, "quantifier": {**CONS["quantifier"], "scheme": "existential"}})
    for c in (neg, first, cons):
        assert _form(B.lookup(c)) == ("class_kind_missing", None, None, "existential_scheme")


def test_existential_forms_are_registered_and_belong_to_their_rows():
    rows = {r[0]: r for r in B.ROWS}
    assert B.FLIP <= set(rows)
    for rid, forms in B.EXISTENTIAL.items():
        assert rows[rid][1] == "class", rid
        for form in forms:
            if form is not None:
                kind, _ = form
                assert kind in KINDS and set(rows[rid][6]) <= set(KINDS[kind]["params"]), (rid, kind)
                assert kind in (rows[rid][5], rows[rid][5] + "_exists"), (rid, kind)
                if kind.endswith("_exists"):
                    assert "there exist" in KINDS[kind]["quantifier"], kind


def test_existential_necessary_keeps_its_old_why():
    c = _claim(quantifier=dict(EXISTS), direction="necessary")
    assert B.lookup(c)["why"] == "existential_scheme"


def test_apply_and_gap_table():
    ex = _examples()
    readings = {"policy_sha256": "0" * 64, "reader": "examples",
                "items": list(ex.values()) + [{"id": "z:01", "reason": "not-checkable", "note": "vague"}]}
    assert S.validate_file(readings) == []
    done = B.apply(readings)
    assert S.validate_file(done) == []           # layer B entries have the shape the validator expects
    assert "layer_b" not in json.dumps(readings)  # the input, and so layer A, is not modified
    for before, after in zip(readings["items"], done["items"]):
        assert S.item_form(before) == S.item_form(after)
    gaps = B.gap_table(readings)
    assert ("class", "limited_scheme", "stability", "no_row", 1) in gaps
    n_missing = sum(c["layer_b"]["kind"] in S.REASONS_B for it in done["items"] for c in it.get("claims", []))
    assert sum(row[-1] for row in gaps) == n_missing
    assert [row[-1] for row in gaps] == sorted((row[-1] for row in gaps), reverse=True)


def test_the_printed_table_lists_the_rows_in_force():
    """About TODAY's files, not about any scored round: the copy of the table printed in
    READING_POLICY_EVIDENCE.md lists the rows of `ROWS` as they are now, and names the registry hash `ROWS` is
    checked against now. When CLAIMKINDS_SHA256 changes, the hash printed in that file changes with it (as it did
    on 2026-11-29); the file is a copy for reading, not a record. What round 2 was scored with is pinned
    elsewhere, against the scored commit (tests/test_policy_dev_round2.py, test_policy_dev_round2_record.py)."""
    text = (ROOT / "benchmark" / "READING_POLICY_EVIDENCE.md").read_text()
    printed = re.findall(r"^\| (B\d\d) \| (\w+) \| ([^|]+) \| `(\w+)` \| [^|]* \| `([\w-]+)` \|", text, flags=re.M)
    in_force = [(rid, scope, ", ".join(fams) if fams else "any", prop, kind)
                for rid, scope, fams, prop, _, kind, _ in B.ROWS]
    assert [tuple(x.strip() for x in row) for row in printed] == in_force
    assert B.CLAIMKINDS_SHA256 in text


def test_the_incremental_form_rows():
    """B35 and B36 (line of 2026-12-02): a class of incremental-form or viscosity-form schemes, TVD or with the
    maximum principle of bounds stencil or global, gets the incremental-form kind; unspecified bounds or an
    existential claim get none. No row gives an all-n kind (no layer-A field says "every n")."""
    import copy
    base = _examples()["mfa_oslo_notes:14"]["claims"][0]
    for fam in ("incremental_form_scheme", "viscosity_form_scheme"):
        c = copy.deepcopy(base)
        c["class_family"] = fam
        assert B.lookup(c) == {"kind": "tvd_incremental_form", "negated": False, "params": {},
                               "claimkinds_sha256": B.CLAIMKINDS_SHA256, "rule": "B35"}
        c["property"] = "maximum_principle"
        for bounds, want in (("stencil", "max_principle_incremental_form"),
                             ("global", "max_principle_incremental_form"), ("unspecified", B.CLASS_MISSING)):
            c["property_params"] = {"bounds": bounds}
            assert B.lookup(c)["kind"] == want, (fam, bounds)
        c["quantifier"]["scheme"] = "existential"
        c["property_params"] = {"bounds": "stencil"}
        assert B.lookup(c) == {"kind": B.CLASS_MISSING, "why": "existential_scheme",
                               "claimkinds_sha256": B.CLAIMKINDS_SHA256}
    all_n_kinds = {k for k, v in KINDS.items() if v["layers"] == ["all_n"]}
    assert len(all_n_kinds) == 4 and not {row[5] for row in B.ROWS} & all_n_kinds

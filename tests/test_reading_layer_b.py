"""Layer B of the reading policy (benchmark/reading_layer_b.py): a table lookup from a layer-A claim
to a claim kind at a recorded hash of physverify/claimkinds.py. No checker is run."""
import copy
import hashlib
import importlib.util
import json
import re
from pathlib import Path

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

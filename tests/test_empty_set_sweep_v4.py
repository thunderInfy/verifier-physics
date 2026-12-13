"""The empty-set sweep at the checker of the v4 pin (benchmark/later_readings/V4_PIN.md, `checker_commit`).

benchmark/later_readings/empty_set_sweep.py --pin <that commit> --table benchmark/later_readings/empty_set_sweep_v4.json
runs the inputs that empty the set of every range, bound and list key of the key file of the v4 pin
(spec_keys_49ecde2.json, the key file of the pin amendment, with its seven class kinds) at that checker and on the working tree. A
measurement only: the pin is frozen, and nothing here changes the checker. The tests: the table is what the sweep
gives; every one of the seven kinds is there with its swept keys (or has none); what each of their inputs reads at
the pin and whether the runner's validation refuses it; which inputs anywhere read VERIFIED or raise without being
refused; and how the kinds of dbcf669 answer at the v4 pin against the record of dbcf669.
"""

from __future__ import annotations

import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

import pytest

from conftest import assert_on_history

ROOT = Path(__file__).resolve().parents[1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


W = _load("empty_set_sweep_at_the_v4_pin", ROOT / "benchmark/later_readings/empty_set_sweep.py")
V4_PIN = re.search(r'"checker_commit": "([0-9a-f]{40})"',
                   (ROOT / "benchmark/later_readings/V4_PIN.md").read_text()).group(1)
W.use_pin(V4_PIN)
L = W.runner()
K = json.loads(W.KEY_FILE.read_text())
TABLE = ROOT / "benchmark/later_readings/empty_set_sweep_v4.json"
T = json.loads(TABLE.read_text())
RECORD = json.loads(W.DEFAULT_KEY_FILE.with_name("empty_set_sweep.json").read_text())   # dbcf669
AFTER = json.loads(W.AFTER.read_text())
OLD_KINDS = json.loads(W.DEFAULT_KEY_FILE.read_text())["kinds"]
V, CLASS = W.VERIFIED, "no scheme (a class claim)"

NEW_KINDS = ("local_max_principle_monotone_class", "tvd_monotone_class_exists",
             "local_max_principle_monotone_class_exists", "tvd_limiter_class_exists", "ssp_class_preserves_exists",
             "godunov_order_barrier", "conservation_class")


def _key(i: dict) -> tuple:
    return (i["kind"], i["key"], i["input"], i["carrier"])


# per input of the seven kinds (all on the class carrier): (verdict at the pin, refused by the runner's validation)
NEW = {
    ("local_max_principle_monotone_class", "claims.local_max_principle_monotone_class.conditions", "empty list"): ("UNKNOWN", False),
    ("tvd_monotone_class_exists", "claims.tvd_monotone_class_exists.conditions", "empty list"): ("UNKNOWN", False),
    ("local_max_principle_monotone_class_exists", "claims.local_max_principle_monotone_class_exists.conditions", "empty list"): ("UNKNOWN", False),
    ("tvd_limiter_class_exists", "claims.tvd_limiter_class_exists.nu_max", "zero"): ("UNKNOWN", True),
    ("tvd_limiter_class_exists", "claims.tvd_limiter_class_exists.nu_max", "negative"): ("UNKNOWN", True),
    ("tvd_limiter_class_exists", "claims.tvd_limiter_class_exists.pieces", "empty list"): ("UNKNOWN", False),
    ("ssp_class_preserves_exists", "claims.ssp_class_preserves_exists.c", "zero"): ("UNKNOWN", True),
    ("ssp_class_preserves_exists", "claims.ssp_class_preserves_exists.c", "negative"): ("UNKNOWN", True),
    ("ssp_class_preserves_exists", "claims.ssp_class_preserves_exists.families", "empty list"): (V, False),
    ("ssp_class_preserves_exists", "claims.ssp_class_preserves_exists.conditions", "empty list"): (V, False),
    ("godunov_order_barrier", "claims.godunov_order_barrier.nu_range", "reversed, inside"): ("UNKNOWN", True),
    ("godunov_order_barrier", "claims.godunov_order_barrier.nu_range", "reversed, outside"): ("UNKNOWN", True),
}

# Every input anywhere that reads VERIFIED (or raises) at the v4 pin and is NOT refused by validation. Each is an
# empty list at a key the runner types `list` (LIST_TYPES of benchmark/run_later.py: the empty list is a larger
# class, not an empty set), and reads VERIFIED by the same check as the carrier it was put on. For the two
# `ssp_class_preserves_exists` keys the class is every one-stage method (`stages` 1, `c` 1): it is not empty, and
# "some member preserves" over a larger class is implied by the claim over the smaller one
NOT_REFUSED_VERIFIED = {
    ("stated_identity", "claims.stated_identity.domain", "empty list", "upwind, flux"),
    ("stated_identity", "claims.stated_identity.domain", "empty list", "upwind, update"),
    ("ssp_class_preserves", "claims.ssp_class.families", "empty list", CLASS),
    ("ssp_class_preserves_exists", "claims.ssp_class_preserves_exists.families", "empty list", CLASS),
    ("ssp_class_preserves_exists", "claims.ssp_class_preserves_exists.conditions", "empty list", CLASS),
}


@pytest.fixture(scope="module")
def now(tmp_path_factory):
    assert_on_history(V4_PIN)                      # skips only in a shallow clone
    return W.sweep(W.pin_tree(tmp_path_factory.mktemp("pin")))


def test_the_v4_table_is_what_the_sweep_gives_at_the_v4_pin(now):
    """The pin column is frozen; the working-tree column differs from the committed table in the three answers
    of tests/test_empty_set_sweep.py::EMPTY_DOMAIN_SINCE_1213 only (2026-12-13, `schemes.empty_domain`: on the
    minmod carrier `monotone_cfl` 0 leaves no lam > 0), which the table, a record, keeps as they were."""
    from test_empty_set_sweep import EMPTY_DOMAIN_SINCE_1213
    expected = json.loads(TABLE.read_text())
    moved = 0
    for i in expected["inputs"]:
        if _key(i) in EMPTY_DOMAIN_SINCE_1213:
            got = next(j for j in now["inputs"] if _key(j) == _key(i))
            word, by = EMPTY_DOMAIN_SINCE_1213[_key(i)]
            assert got["on_main"] == word and got["decided_by"]["on_main"] == by and got["at_pin"] == i["at_pin"], got
            i["on_main"], i["decided_by"] = got["on_main"], got["decided_by"]
            moved += 1
    assert moved == len(EMPTY_DOMAIN_SINCE_1213)
    assert W.text_of(expected) == W.text_of(now), (
        f"run benchmark/later_readings/empty_set_sweep.py --write --pin {V4_PIN} "
        "--table benchmark/later_readings/empty_set_sweep_v4.json")


def test_the_table_is_of_the_v4_pin_and_its_key_file():
    assert T["pin"] == V4_PIN and W.KEY_FILE.name == "spec_keys_49ecde2.json"
    assert T["spec_keys_sha256"] == L.sha256(W.KEY_FILE.read_bytes())
    assert [tuple(p) for p in T["pairs"]] == W.pairs(K, W.list_keys(L))
    assert (len(T["pairs"]), len(T["inputs"]), len(T["carriers"]), len(T["list_keys"])) == (56, 267, 116, 28)
    assert not [i for i in T["inputs"] + T["carriers"] if i["at_pin"].startswith(("raises", "not run"))]
    assert all(i["at_pin"] == i["on_main"] for i in T["inputs"] + T["carriers"])


def test_every_new_kind_is_swept_with_its_keys():
    """The seven class kinds of the pin amendment. `conservation_class` has no range, bound or list key (its one
    key, `stencil`, is typed `other` in the key file), so it has no input and no carrier."""
    assert set(NEW_KINDS) == set(K["kinds"]) - set(OLD_KINDS)
    lists = W.list_keys(L)
    for kind in NEW_KINDS:
        swept = [key for key in K["kinds"][kind]["keys"] if W.swept_type(K, lists, key)]
        assert {i["key"] for i in T["inputs"] if i["kind"] == kind} == set(swept), kind
        assert bool(swept) == (kind != "conservation_class"), kind
    assert K["kinds"]["conservation_class"]["keys"] == ["claims.conservation_class.stencil"]
    # each carrier (the minimal block of docs/spec-format.md 3.3) is accepted and reads VERIFIED
    new_carriers = [c for c in T["carriers"] if c["kind"] in NEW_KINDS]
    assert {c["kind"] for c in new_carriers} == set(NEW_KINDS) - {"conservation_class"}
    assert all(c["carrier"] == CLASS and c["at_pin"] == V and not c["refused_by_validation"] for c in new_carriers)


def test_what_each_input_of_the_new_kinds_reads_at_the_v4_pin():
    got = {(i["kind"], i["key"], i["input"]): (i["at_pin"], i["refused_by_validation"])
           for i in T["inputs"] if i["kind"] in NEW_KINDS}
    assert got == NEW
    assert all(i["carrier"] == CLASS for i in T["inputs"] if i["kind"] in NEW_KINDS)


def test_the_inputs_that_read_verified_or_raise_and_are_not_refused_are_exactly_these():
    """The finding the sweep looks for is a VERIFIED or an exception on an empty set that validation lets through.
    None: every such input is an empty list at a `list` key of the runner (a larger class), VERIFIED by the same
    check as its carrier."""
    free = {_key(i): i for i in T["inputs"] if not i["refused_by_validation"]
            and (i["at_pin"] == V or i["at_pin"].startswith("raises"))}
    assert set(free) == NOT_REFUSED_VERIFIED
    carriers = {(c["kind"], c["carrier"]): c for c in T["carriers"]}
    for k, i in free.items():
        base = carriers[k[0], k[3]]
        assert i["value"] == [] and K["types"][k[1]] == L.LIST and k[1] in L.LIST_TYPES, k
        assert base["at_pin"] == V and base["decided_by"]["at_pin"] == i["decided_by"]["at_pin"] != [], k


def test_the_old_kinds_at_the_v4_pin_against_the_record_of_dbcf669():
    """The inputs of the kinds of dbcf669 are the record's, and at 49ecde2 they read what the working tree read
    after the key-path batch (benchmark/differential/fix1/empty_set_sweep_after.json): 106 answers moved, 105 of
    them to MALFORMED (the fixed empty-set family, each refused by validation) and the one fixed before the batch
    (`reconstruction.hypotheses` empty: VERIFIED -> UNKNOWN)."""
    old = [i for i in T["inputs"] if i["kind"] in OLD_KINDS]
    assert [_key(i) for i in old] == [_key(i) for i in RECORD["inputs"]]
    after = {_key(i): i["on_main"] for i in AFTER["inputs"]}
    assert all(i["at_pin"] == after[_key(i)] for i in old)
    rec = {_key(i): i["at_pin"] for i in RECORD["inputs"]}
    moved = [i for i in old if i["at_pin"] != rec[_key(i)]]
    assert len(moved) == 106
    assert Counter((rec[_key(i)].split(":")[0], i["at_pin"]) for i in moved) == {
        ("UNKNOWN", "MALFORMED"): 54, (V, "MALFORMED"): 26, ("raises ValueError", "MALFORMED"): 18,
        ("NOT_REFUTED", "MALFORMED"): 5, ("REFUTED", "MALFORMED"): 1, ("INCONSISTENT", "MALFORMED"): 1,
        (V, "UNKNOWN"): 1}
    assert all(i["refused_by_validation"] for i in moved if i["at_pin"] == "MALFORMED")
    assert [_key(i) for i in moved if i["at_pin"] == "UNKNOWN"] == [
        ("cell_average_max_principle", "reconstruction.hypotheses", "empty list", W.MINIMAL)]
    assert {(c["kind"], c["carrier"], c["at_pin"]) for c in T["carriers"] if c["kind"] in OLD_KINDS} == {
        (c["kind"], c["carrier"], c["at_pin"]) for c in RECORD["carriers"]}


# Keys of the new kinds that the key file types `other`, so the sweep does not build them, though a value can leave
# the class without a member: a stencil [jmin, jmax] with jmin > jmax, and zero or negative `stages`. Measured at the
# v4 pin on the class carrier: (verdict, refused by validation). None reads VERIFIED; none is refused (docs/
# spec-format.md says a `godunov_order_barrier` range or class with no member is MALFORMED; the pin says UNKNOWN)
OTHER = {
    ("godunov_order_barrier", "claims.godunov_order_barrier.stencil", (1, -1)): ("UNKNOWN", False),
    ("conservation_class", "claims.conservation_class.stencil", (1, -1)): ("UNKNOWN", False),
    ("ssp_class_preserves_exists", "claims.ssp_class_preserves_exists.stages", 0): ("UNKNOWN", False),
    ("ssp_class_preserves_exists", "claims.ssp_class_preserves_exists.stages", -1): ("UNKNOWN", False),
}


def test_the_empty_stencil_and_stages_of_the_new_kinds_at_the_v4_pin(tmp_path):
    assert_on_history(V4_PIN)                      # skips only in a shallow clone
    mini = W.minimal(L)
    assert all(K["types"][key] == L.OTHER for _, key, _ in OTHER)
    js = [{"kind": kind, "spec": W.scheme_spec(K, mini, kind, CLASS, key, list(v) if isinstance(v, tuple) else v)}
          for kind, key, v in OTHER]
    got = W.run_tree(W.pin_tree(tmp_path), js, validate=True)
    assert {k: (W._word(x), x["validation"] != L.OK) for k, x in zip(OTHER, got)} == OTHER

"""The empty-set family (docs/FAULTS.md, 2026-11-30): a claim made over a set the spec leaves empty.

benchmark/later_readings/empty_set_sweep.py builds, for every (claim kind, key) of the key file whose value is a
range, a bound or a list, the inputs that empty the set, and runs them at the pin and on the working tree. Its
table is committed. The tests here: the table is what the sweep gives now; it covers every such key; which inputs
the later-readings runner refuses before any check; and exactly which inputs read `VERIFIED`, each with its
class. The wrong `VERIFIED`s were pinned by a strict xfail; the key-path batch fixed all 18 (they read
`MALFORMED` on the working tree: ill-posed input, `checks.ill_posed`), and the test now asks for that answer. The
column `at_pin` is the record of the pin and does not move; `on_main` is the working tree.
"""

from __future__ import annotations

import importlib.util
import json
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


W = _load("empty_set_sweep_under_test", ROOT / "benchmark/later_readings/empty_set_sweep.py")
L = W.runner()
K = json.loads(W.KEY_FILE.read_text())
# the table of the working tree (after the key-path batch); the record written before it stays at W.TABLE (cited by
# benchmark/READING_POLICY_PREREG.md, read by the paper's numbers) with the same pin column
T = json.loads(W.AFTER.read_text())
RECORD = json.loads(W.TABLE.read_text())
INPUTS, CARRIERS = T["inputs"], {(c["kind"], c["carrier"]): c for c in T["carriers"]}
# the specs are not in the table: the script builds them, in the table's order (compared in the coverage test)
BASE_JOBS, JOBS = W.jobs(K, L)
SPEC = {(j["kind"], j["key"], j["input"], j["carrier"]): j["spec"] for j in JOBS}
V = W.VERIFIED

UPWIND_F, UPWIND_U, LF, MINMOD = "upwind, flux", "upwind, update", "Lax-Friedrichs, flux", "minmod limiter, flux"
EO, BLF, BUP = "Burgers, Engquist-Osher flux", "Burgers, Lax-Friedrichs flux", "Burgers, upwind update"
SW, CLASS, MIN = "shallow water, Lax-Friedrichs", "no scheme (a class claim)", W.MINIMAL

# ---- the inputs that read VERIFIED, by class. Each entry: (kind, key, input, carriers).

# WRONG: the deciding check quantifies over the set the input empties. These are the faults of the family
FAULT_1 = (("positive_under_cfl", "claims.positive_cfl", "reversed, inside", (UPWIND_F, UPWIND_U, LF)),)
FAULT_3 = (("tvd_under_cfl", "claims.tvd_cfl", "reversed, inside", (UPWIND_U,)),
           ("local_max_principle_under_cfl", "claims.tvd_cfl", "reversed, inside", (UPWIND_U,)))
FAULT_4 = (("monotone_under_cfl", "claims.monotone_cfl", "negative", (UPWIND_F, UPWIND_U, LF, EO, BLF, BUP)),
           ("selects_entropy_solution", "claims.monotone_cfl", "negative", (UPWIND_F, UPWIND_U, LF, EO, BLF)))
# found by the sweep: a negative `entropy_stability.cfl` on a flux that contains `lam` (so that the key is read)
FAULT_5 = (("entropy_stable_tadmor", "claims.entropy_stability.cfl", "negative", (BLF,)),
           ("selects_entropy_solution_semidiscrete", "claims.entropy_stability.cfl", "negative", (BLF,)))
# fixed on main, so at the pin only: its own row of docs/FAULTS.md
FAULT_2 = (("cell_average_max_principle", "reconstruction.hypotheses", "empty list", (MIN,)),)
WRONG_ON_MAIN = FAULT_1 + FAULT_3 + FAULT_4 + FAULT_5
WRONG_AT_PIN = WRONG_ON_MAIN + FAULT_2

# ONE_POINT: the bound 0 leaves one point, not the empty set (lam*abs(f'(u)) <= 0 with lam > 0 is u = 0 for
# Burgers' flux; abs(nu) <= 0 is dt = 0 for the five-point update). The answer is true of that point and is no
# statement under a CFL condition; the runner refuses the bound. Since 2026-12-13 the five-point (minmod) one
# is not counted as a point on the working tree: its row also assumes lam = dt/dx > 0, and with a = 1 no lam
# meets both (`schemes.empty_domain`; EMPTY_DOMAIN_SINCE_1213 below)
ONE_POINT = (("monotone_under_cfl", "claims.monotone_cfl", "zero", (MINMOD, EO, BLF, BUP)),
             ("selects_entropy_solution", "claims.monotone_cfl", "zero", (MINMOD, EO, BLF)),
             ("entropy_stable_tadmor", "claims.entropy_stability.cfl", "zero", (BLF,)),
             ("selects_entropy_solution_semidiscrete", "claims.entropy_stability.cfl", "zero", (BLF,)))

# NOT_READ: the verdict is decided by checks that do not read the key, and the carrier as it is has the same
# verdict from the same checks (asserted below). (kind, key, input, carriers, why)
NOT_READ = (
    ("entropy_stable_tadmor", "claims.entropy_stability.cfl", "zero", (EO,), "the flux has no `lam`: the bound is not read, the inequality is certified at all states"),
    ("entropy_stable_tadmor", "claims.entropy_stability.cfl", "negative", (EO,), "as above"),
    ("selects_entropy_solution_semidiscrete", "claims.entropy_stability.cfl", "zero", (EO,), "as above"),
    ("selects_entropy_solution_semidiscrete", "claims.entropy_stability.cfl", "negative", (EO,), "as above"),
    ("correct_shock_speed", "claims.tvd_cfl", "reversed, inside", (UPWIND_U, EO, BLF), "decided by `monotonicity` with `monotone_cfl`; the TVD row gives nothing"),
    ("correct_shock_speed", "claims.tvd_cfl", "reversed, outside", (UPWIND_U, EO, BLF), "as above"),
    ("selects_entropy_solution", "claims.entropy_rarefaction.cases", "empty list", (UPWIND_F, UPWIND_U, LF, EO, BLF), "decided by `monotonicity`; the study can only refute"),
    ("selects_entropy_solution", "claims.entropy_rarefaction.lams", "empty list", (UPWIND_F, UPWIND_U, LF, EO, BLF), "as above"),
    ("limit_is_weak_solution", "claims.shock_speed.cases", "empty list", (UPWIND_F, UPWIND_U, LF, MINMOD, EO, BLF, BUP), "decided by `conservation`; the cases are candidates of a refutation"),
    ("positive_depth_under_cfl", "claims.riemann.cases", "empty list", (SW,), "decided by `depth_positivity_exact`, which reads `riemann.cfl` only"),
    ("positive_depth_under_cfl", "claims.riemann.lams", "empty list", (SW,), "as above"),
    ("stated_identity", "claims.stated_identity.domain", "empty list", (UPWIND_F, UPWIND_U), "no condition is the whole domain, as without the key"),
    ("ssp_class_preserves", "claims.ssp_class.families", "empty list", (CLASS,), "no named family; the class is given by `conditions`, as without the key"),
)

# ---- the inputs the runner's validation does not refuse: every one is an empty list at one of these keys.

# LEGITIMATE: a refusal would be wrong. The empty list is a value with a meaning, the same as the absent key or
# a larger class, never an empty set. The key file gives these the type `list`, and every other list key the
# type `nonempty_list` (a study without a case, a search without data, a set of points without a point), which
# validation refuses when empty
LEGITIMATE = {
    "claims.stated_identity.domain": "no condition: the identity is claimed on the whole domain (the default)",
    "claims.ssp_class.families": "no named family: the class is the one `conditions` gives (the default)",
    "claims.ssp_class.conditions": "no extra condition: the class the families give, or every method; a larger class",
    "claims.tvd_monotone_class.conditions": "no condition: every three-point conservative scheme; a larger class",
    "claims.tvd_limiter_class.pieces": "no piece: every limiter; a larger class",
}

N_INPUTS, N_PAIRS = 255, 47                              # docs/FAULTS.md states these
N_REFUSED, N_LEGITIMATE = 244, 11                        # and these: refused by validation; at a LEGITIMATE key
N_VERIFIED_AT_PIN, N_VERIFIED_ON_MAIN_BEFORE = 60, 59       # docs/FAULTS.md: at the pin, and on main before the batch
N_VERIFIED_ON_MAIN = 33                                   # on the working tree since the key-path batch

# NOT_READ inputs that read MALFORMED on the working tree since the key-path batch, not VERIFIED: a negative
# `entropy_stability.cfl` is ill-posed also where the flux has no `lam` (checks.negative_bound), and a reversed
# `tvd_cfl` makes the `tvd_harten` row MALFORMED (checks.empty_range), which is evidence of `correct_shock_speed`
# (a MALFORMED row makes its claim MALFORMED, schemes.claims.judge_one)
NOT_READ_NOW_MALFORMED = {("entropy_stable_tadmor", "claims.entropy_stability.cfl", "negative", EO),
                          ("selects_entropy_solution_semidiscrete", "claims.entropy_stability.cfl", "negative", EO)} | {
    ("correct_shock_speed", "claims.tvd_cfl", r, c) for r in ("reversed, inside", "reversed, outside")
    for c in (UPWIND_U, EO, BLF)}


def _flat(groups) -> set:
    return {(g[0], g[1], g[2], c) for g in groups for c in g[3]}


def _key(i: dict) -> tuple:
    return (i["kind"], i["key"], i["input"], i["carrier"])


# ---------------------------------------------------------------- the table is the sweep's

@pytest.fixture(scope="module")
def now(tmp_path_factory):
    assert_on_history(W.PIN)                       # skips only in a shallow clone
    return W.sweep(W.pin_tree(tmp_path_factory.mktemp("pin")))


# docs/FAULTS.md, the empty-set family, 2026-12-13: a VERIFIED needs a common point of the restrictions on lam it
# rests on (`schemes.empty_domain`). On the minmod carrier (linear advection, a = 1) `monotone_cfl` 0 makes the
# monotonicity row assume lam = dt/dx > 0 and |nu| = |a*lam| <= 0: no lam, so the row is MALFORMED, and so is
# every claim it decides (correct_shock_speed was UNKNOWN: its other evidence did not decide it). The committed
# table is the record of the working tree after the key-path batch and is also what the v4 pin reads
# (tests/test_empty_set_sweep_v4.py), so it is not rewritten: these three answers of the working tree differ.
EMPTY_DOMAIN_SINCE_1213 = {(kind, "claims.monotone_cfl", "zero", MINMOD): ("MALFORMED", ["monotonicity"])
                           for kind in ("monotone_under_cfl", "selects_entropy_solution", "correct_shock_speed")}


def test_the_committed_table_is_what_the_sweep_gives_at_the_pin_and_on_the_working_tree(now):
    expected = json.loads(W.AFTER.read_text())
    moved = 0
    for i in expected["inputs"]:
        if _key(i) in EMPTY_DOMAIN_SINCE_1213:
            got = next(j for j in now["inputs"] if _key(j) == _key(i))
            word, by = EMPTY_DOMAIN_SINCE_1213[_key(i)]
            assert got["on_main"] == word and got["decided_by"]["on_main"] == by, got
            i["on_main"], i["decided_by"] = got["on_main"], got["decided_by"]
            moved += 1
    assert moved == len(EMPTY_DOMAIN_SINCE_1213)
    assert W.text_of(expected) == W.text_of(now), \
        "run benchmark/later_readings/empty_set_sweep.py --write --table benchmark/differential/fix1/empty_set_sweep_after.json"


def test_the_record_before_the_batch_is_kept_with_the_same_pin_column():
    """W.TABLE is not rewritten: its pin column is the new table's, its main column what main gave before the
    key-path batch (59 VERIFIED, 18 of them wrong; 18 inputs raised)."""
    key = lambda i: (i["kind"], i["key"], i["input"], i["carrier"])  # noqa: E731
    assert [(key(i), i["at_pin"]) for i in RECORD["inputs"]] == [(key(i), i["at_pin"]) for i in INPUTS]
    assert RECORD["carriers"] == T["carriers"] and RECORD["pin"] == T["pin"]
    words = Counter(i["on_main"].split(":")[0] for i in RECORD["inputs"])
    assert (words[V], words["raises ValueError"], words["MALFORMED"]) == (N_VERIFIED_ON_MAIN_BEFORE, 18, 0)


def test_the_table_covers_every_range_bound_and_list_key_of_the_key_file():
    """A new key of one of the three types without inputs in the table fails here; so does a new list key of the
    documents."""
    lists = W.list_keys(L)
    typed = {k: t for k, t in K["types"].items() if t != L.OTHER}
    # the type names the sweep reads are the runner's, and every typed key is swept
    assert set(typed.values()) <= {*W.RANGE_TYPES, *W.BOUND_TYPES, *W.LIST_TYPES} == {
        L.RANGE, L.RANGE_FROM_0, L.POSITIVE, L.NONNEGATIVE, L.NONEMPTY_LIST, L.LIST}
    want = [(kind, key) for kind, v in K["kinds"].items() for key in v["keys"] if key in typed or key in lists]
    assert [tuple(p) for p in T["pairs"]] == want == W.pairs(K, lists) and len(want) == N_PAIRS
    assert {(i["kind"], i["key"]) for i in INPUTS} == set(want)
    assert T["list_keys"] == lists and len(lists) == 22 and T["spec_keys_sha256"] == L.sha256(W.KEY_FILE.read_bytes())
    # every list key has a list type in the key file, or is a range there (`claims[].lam`, a list of two numbers)
    assert {K["types"][k] for k in lists} == {L.NONEMPTY_LIST, L.LIST, L.RANGE_FROM_0}
    assert [k for k in lists if K["types"][k] == L.RANGE_FROM_0] == ["claims[].lam"]
    assert {k for k, t in K["types"].items() if t in (L.NONEMPTY_LIST, L.LIST)} == set(lists) - {"claims[].lam"}
    for i in INPUTS:
        labels = [x for x, _ in W.INPUTS[i["type"]]]
        assert i["input"] in labels and i["type"] == W.swept_type(K, lists, i["key"])
    per = Counter((i["kind"], i["key"], i["carrier"]) for i in INPUTS)
    for (kind, key, _), n in per.items():
        assert n == (1 if K["types"][key] in (L.NONEMPTY_LIST, L.LIST, L.NONNEGATIVE) else 2)
    assert len(INPUTS) == N_INPUTS and len({_key(i) for i in INPUTS}) == N_INPUTS
    same = lambda rows, js: [{k: j[k] for k in j if k != "spec"} for j in js] == [  # noqa: E731
        {k: r[k] for k in r if k not in ("at_pin", "on_main", "decided_by", "refused_by_validation")} for r in rows]
    assert same(INPUTS, JOBS) and same(T["carriers"], BASE_JOBS) and "spec" not in INPUTS[0]
    assert Counter(i["type"] for i in INPUTS) == {"bound": 88, "range": 86, "list": 81}


def test_every_carrier_is_a_spec_the_runner_accepts_and_none_fails():
    """So a refusal of an input is a refusal of the value at the key, and an exception is the input's."""
    assert len(CARRIERS) == len(T["carriers"]) == 110
    assert [c for c in T["carriers"] if c["refused_by_validation"] or not c["at_pin"].isupper() or c["at_pin"] != c["on_main"]] == []
    assert {(i["kind"], i["carrier"]) for i in INPUTS} == set(CARRIERS)


def test_what_the_inputs_give_by_word():
    words = lambda col: Counter(i[col].split(":")[0] for i in INPUTS)  # noqa: E731
    assert words("at_pin") == {"UNKNOWN": 136, V: N_VERIFIED_AT_PIN, "NOT_REFUTED": 25, "raises ValueError": 18,
                               "REFUTED_EMPIRICALLY": 8, "REFUTED": 6, "INCONSISTENT": 2}
    assert words("on_main") == {"MALFORMED": 105, "UNKNOWN": 83, V: N_VERIFIED_ON_MAIN, "NOT_REFUTED": 20,
                                "REFUTED_EMPIRICALLY": 8, "REFUTED": 5, "INCONSISTENT": 1}
    # the one exception at the pin: `tvd_cfl` with lo > hi on a numerical flux of f = a*u (the scheme document,
    # section 4); on the working tree it is ill-posed input, as the other spellings of the family
    raised = [i for i in INPUTS if i["at_pin"].startswith("raises")]
    assert {i["at_pin"] for i in raised} == {"raises ValueError: empty interval"}
    assert {(i["key"], i["type"]) for i in raised} == {("claims.tvd_cfl", "range")}
    assert {i["on_main"] for i in raised} == {"MALFORMED"}
    assert not [i for i in INPUTS if i["on_main"].startswith(("raises", "not run")) or i["at_pin"].startswith("not run")]
    # the two trees differ in the fault fixed on main before the batch, and in inputs that read MALFORMED now:
    # each such input is a range or a bound of the family, refused by the runner's validation
    differ = [i for i in INPUTS if i["at_pin"] != i["on_main"] and _key(i) not in _flat(FAULT_2)]
    assert all(i["on_main"] == "MALFORMED" and i["type"] in ("range", "bound") and i["refused_by_validation"]
               for i in differ)
    assert [_key(i) for i in INPUTS if i["on_main"] == "MALFORMED"] == [_key(i) for i in differ] and len(differ) == 105


# ---------------------------------------------------------------- what the runner refuses

def test_the_runner_refuses_every_range_and_bound_input_and_every_wrong_verified():
    """Before any check (`validate` of benchmark/run_later.py, called at the pin on the spec used for the kind).
    Every swept input is refused or is an empty list at a LEGITIMATE key, and not both."""
    free = [i for i in INPUTS if not i["refused_by_validation"]]
    assert all(i["type"] == "list" and i["value"] == [] for i in free)
    assert {i["key"] for i in free} == set(LEGITIMATE) == {k for k, t in K["types"].items() if t == L.LIST}
    assert all(i["refused_by_validation"] != (i["key"] in LEGITIMATE) for i in INPUTS)
    assert (len(INPUTS) - len(free), len(free)) == (N_REFUSED, N_LEGITIMATE) and N_REFUSED + N_LEGITIMATE == N_INPUTS
    assert Counter(i["key"] for i in free) == {
        "claims.stated_identity.domain": 7, "claims.ssp_class.families": 1, "claims.ssp_class.conditions": 1,
        "claims.tvd_monotone_class.conditions": 1, "claims.tvd_limiter_class.pieces": 1}
    assert all(i["refused_by_validation"] for i in INPUTS if i["type"] in ("range", "bound"))
    assert all(i["refused_by_validation"] for i in INPUTS if _key(i) in _flat(WRONG_AT_PIN))
    # no list of the key file with another fate: a list key is refused on every carrier or on none
    assert not {i["key"] for i in free} & {i["key"] for i in INPUTS if i["refused_by_validation"]}


def test_an_input_the_runner_does_not_refuse_reads_verified_only_as_its_carrier_does():
    """Not VERIFIED at the pin or on main, or VERIFIED by the same checks as the carrier it was put on (a study
    without a case beside an exact row that does not read it)."""
    for i in (i for i in INPUTS if not i["refused_by_validation"]):
        base = CARRIERS[i["kind"], i["carrier"]]
        for col in ("at_pin", "on_main"):
            assert i[col] != V or (base[col] == V and base["decided_by"][col] == i["decided_by"][col] != []), _key(i)
    assert len([i for i in INPUTS if not i["refused_by_validation"]]) == N_LEGITIMATE == N_INPUTS - N_REFUSED


# ---------------------------------------------------------------- the inputs that read VERIFIED

def test_the_inputs_that_read_verified_are_exactly_these():
    groups = (WRONG_AT_PIN, ONE_POINT, NOT_READ)
    assert sum(len(_flat(g)) for g in groups) == len(_flat(sum(groups, ()))) == N_VERIFIED_AT_PIN     # disjoint
    at_pin = {_key(i) for i in INPUTS if i["at_pin"] == V}
    on_main = {_key(i) for i in INPUTS if i["on_main"] == V}
    assert at_pin == _flat(WRONG_AT_PIN) | _flat(ONE_POINT) | _flat(NOT_READ)
    assert on_main == at_pin - _flat(FAULT_2) - _flat(WRONG_ON_MAIN) - NOT_READ_NOW_MALFORMED
    assert len(on_main) == N_VERIFIED_ON_MAIN == N_VERIFIED_ON_MAIN_BEFORE - 18 - len(NOT_READ_NOW_MALFORMED)
    assert (len(_flat(WRONG_AT_PIN)), len(_flat(WRONG_ON_MAIN)), len(_flat(ONE_POINT)), len(_flat(NOT_READ))) == (19, 18, 9, 32)


def test_a_verified_that_is_listed_as_not_read_is_the_carriers_own():
    by = {_key(i): i for i in INPUTS}
    for kind, key, label, on, why in NOT_READ:
        assert why
        for c in on:
            i, base = by[kind, key, label, c], CARRIERS[kind, c]
            moved = (kind, key, label, c) in NOT_READ_NOW_MALFORMED
            for col in ("at_pin",) if moved else ("at_pin", "on_main"):
                assert base[col] == i[col] == V and base["decided_by"][col] == i["decided_by"][col] != [], (kind, key, c)
            if moved:
                assert i["on_main"] == "MALFORMED" and base["on_main"] == V, (kind, key, c)


def test_the_wrong_verdicts_are_decided_by_the_check_that_reads_the_key():
    by = {_key(i): i for i in INPUTS}
    reads = {"claims.positive_cfl": "positivity", "claims.tvd_cfl": "tvd_harten", "claims.monotone_cfl": "monotonicity",
             "claims.entropy_stability.cfl": "entropy_stability"}
    for k in sorted(_flat(WRONG_ON_MAIN)):
        # on the working tree the MALFORMED rows decide; the row of the check that reads the key is one of them
        assert by[k]["decided_by"]["at_pin"] == [reads[k[1]]] and reads[k[1]] in by[k]["decided_by"]["on_main"], k
    # where the code of each is: under a key path of the measured Lean store, or not
    ML = _load("measure_lean_for_the_sweep", ROOT / "papers/scheme-claims/measure_lean.py")
    assert "physverify/schemes" in ML.KEY_PATHS and "physverify/cellaverage.py" not in ML.KEY_PATHS
    assert {K["kinds"][k[0]]["layer"] for k in _flat(WRONG_ON_MAIN)} == {"schemes"}


def _wrong_on_main():
    return [pytest.param(SPEC[k], k[0], id=" | ".join(k)) for k in sorted(_flat(WRONG_ON_MAIN))]


@pytest.mark.parametrize("spec, kind", _wrong_on_main())
def test_a_claim_over_an_empty_set_is_not_verified(spec, kind):
    """docs/FAULTS.md, 2026-11-30, the empty-set family: a range with lo > hi (`positive_cfl`; `tvd_cfl` on an
    update) and a negative bound (`monotone_cfl`; `entropy_stability.cfl` on a flux with `lam`) leave the claim
    about no state, and the checker answered VERIFIED (strict xfails up to the key-path batch). The answer now:
    MALFORMED, ill-posed input, with the reason."""
    from physverify.schemes import check

    verdict = next(v for v in check(json.loads(json.dumps(spec)))["claims"] if v["claim"] == kind)
    assert verdict["verdict"] == "MALFORMED" and "ill-posed: " in verdict["detail"], verdict


def test_the_fault_that_is_fixed_on_main_stays_fixed():
    from physverify import reconstruction

    spec = next(SPEC[k] for k in _flat(FAULT_2))
    got = reconstruction.check(json.loads(json.dumps(spec)))["claims"][0]
    assert got["verdict"] == "UNKNOWN" and "hypotheses is a non-empty list" in got["reason"]


def test_the_row_of_faults_md_states_the_counts_of_the_table():
    row = next(r for r in (ROOT / "docs/FAULTS.md").read_text().splitlines() if "empty-set family" in r)
    for said in (f"{N_INPUTS} inputs", f"{N_PAIRS} (kind, key) pairs", f"{N_VERIFIED_AT_PIN} read `VERIFIED` at the pin",
                 f"{N_VERIFIED_ON_MAIN_BEFORE} on main", f"{N_VERIFIED_ON_MAIN} on the working tree after the batch", "19 of them wrong", "18 of them wrong", "32 are decided by a check",
                 "9 have the bound 0", f"refuses {N_REFUSED} of the {N_INPUTS}", f"The other {N_LEGITIMATE} are",
                 f"at the {len(LEGITIMATE)} keys",
                 "test_the_runner_refuses_every_range_and_bound_input_and_every_wrong_verified",
                 "test_a_claim_over_an_empty_set_is_not_verified"):
        assert said in row, said
    assert len(LEGITIMATE) == 5


def test_no_committed_spec_outside_the_two_unopened_sets_has_a_swept_input():
    """What the row says of the stored verdicts: the scan of every committed JSON and JSON-lines file outside
    benchmark/outside_v3/ and benchmark/outside_v4/ (not opened) for a value of a swept key that empties its
    set. The counts of the row are those of the day it was written; files added since may only add values."""
    got = W.scan()
    assert got["where"] == [] and all(n == 0 for _, n in got["keys"].values())
    assert len(got["keys"]) == 33 and sum(v for v, _ in got["keys"].values()) >= 278 and got["files"] >= 313
    assert (got["keys"]["claims.positive_cfl"][0], got["keys"]["reconstruction.hypotheses"][0]) >= (17, 13)
    row = next(r for r in (ROOT / "docs/FAULTS.md").read_text().splitlines() if "empty-set family" in r)
    assert "0 of the 278 values of the 33 swept keys in the 313 committed JSON and JSON-lines files" in row
    # the scan sees what it looks for
    assert W.empties("range", "range", ["1", "0"]) and not W.empties("range", "range", ["0", "0"])
    assert W.empties("bound", "positive_number", "0") and not W.empties("bound", "nonnegative_number", 0)
    assert W.empties("bound", "nonnegative_number", "-1/2") and W.empties("list", "other", []) and not W.empties("list", "other", ["x"])


# the spec files of the first reading of outside set 3: files, documents that are no JSON, swept keys with a
# value, and [values, emptying] per type. Integers only: that set is displayed to nobody before its later reading
SET_3 = {"files": 1, "not_json": 0, "keys": 1, "range": [0, 0], "bound": [0, 0], "list": [1, 0]}


def test_no_spec_file_of_the_first_reading_of_set_3_has_a_swept_input():
    """A group counted apart from the scan above: `benchmark/outside_v3/specs/*.json`, by the same function with
    the same keys. Every failure message here is made of integers (no file name, key or value of the set)."""
    got = W.scan_set_3()
    assert list(got) == list(SET_3), "the scan of set 3 gives other fields: %d, not %d" % (len(got), len(SET_3))
    flat = lambda d: [int(x) for v in d.values() for x in (v if isinstance(v, list) else [v])]  # noqa: E731
    ints = flat(got)
    emptying = sum(got[t][1] for t in ("range", "bound", "list"))
    assert emptying == 0, "emptying values in the spec files of set 3: %d (name nothing; the leads rule first)" % emptying
    assert ints == flat(SET_3), "the counts of set 3 are %s, pinned %s" % (ints, flat(SET_3))
    row = next(r for r in (ROOT / "docs/FAULTS.md").read_text().splitlines() if "empty-set family" in r)
    assert "only integers reported: 1 spec file, 1 value of the swept keys, 0 emptying" in row
    assert sum(got[t][0] for t in ("range", "bound", "list")) == 1 and got["files"] == 1
    # the scan above still leaves the two sets out
    assert W.NOT_OPENED == ("benchmark/outside_v3/", "benchmark/outside_v4/") and W.SET_3_SPECS.startswith(W.NOT_OPENED[0])


# the specs the scorers of the three outside sets ran for the blind readings of both readers (a spec file with
# the override merged in, and the claim entries built from `params`): distinct specs, distinct files, specs
# with an override, with params, specs behind a reading that reads VERIFIED, how many of those were scanned,
# specs not scanned, components the verdict file does not hold, and [values, emptying] per type
SCORED = {
    1: {"specs": 11, "spec_files": 4, "with_override": 4, "with_params": 7, "behind_verified": 6,
        "behind_verified_scanned": 6, "not_scanned": 0, "not_in_verdicts": 0,
        "range": [1, 0], "bound": [0, 0], "list": [21, 0]},
    2: {"specs": 18, "spec_files": 14, "with_override": 4, "with_params": 1, "behind_verified": 11,
        "behind_verified_scanned": 11, "not_scanned": 0, "not_in_verdicts": 0,
        "range": [15, 0], "bound": [3, 0], "list": [4, 0]},
    3: {"specs": 3, "spec_files": 2, "with_override": 2, "with_params": 1, "behind_verified": 1,
        "behind_verified_scanned": 1, "not_scanned": 0, "not_in_verdicts": 0,
        "range": [4, 0], "bound": [1, 0], "list": [1, 0]},
}


@pytest.mark.parametrize("n", sorted(SCORED))
def test_no_spec_a_scorer_ran_for_a_blind_reading_has_a_swept_input(n):
    """The specs behind the scored blind verdicts are not spec files: the scorer of each set merges an override
    into a file and builds claim entries from `params` (run_heldout.py, run_v2.py, run_v3.py: `key`, `run` or
    `run_group`). `scan_scored` builds them by the scorer's functions and walks them with the keys of the scan.
    Every failure message here is made of integers (no file name, item, key or value: set 3 is displayed to
    nobody before its later reading, and the same messages serve the two public sets)."""
    got, pinned = W.scan_scored(n), SCORED[n]
    assert list(got) == list(pinned), "set %d: the scan gives other fields: %d, not %d" % (n, len(got), len(pinned))
    flat = lambda d: [int(x) for v in d.values() for x in (v if isinstance(v, list) else [v])]  # noqa: E731
    ints = flat(got)
    emptying = sum(got[t][1] for t in ("range", "bound", "list"))
    assert emptying == 0, "set %d: emptying values in the scored specs: %d (name nothing; the leads rule first)" % (n, emptying)
    assert ints == flat(pinned), "set %d: the counts are %s, pinned %s" % (n, ints, flat(pinned))
    # every scored spec was scanned, so every one behind a reading that reads VERIFIED was
    assert got["not_scanned"] == got["not_in_verdicts"] == 0 and got["behind_verified_scanned"] == got["behind_verified"]


def test_the_row_states_the_counts_of_the_scored_specs():
    row = next(r for r in (ROOT / "docs/FAULTS.md").read_text().splitlines() if "empty-set family" in r)
    v = {n: sum(SCORED[n][t][0] for t in ("range", "bound", "list")) for n in SCORED}
    for said in (f"set 1 (held-out half), {SCORED[1]['specs']} specs, {SCORED[1]['behind_verified']} of them behind a "
                 f"reading that reads `VERIFIED`, {v[1]} values of the swept keys, 0 emptying",
                 f"set 2, {SCORED[2]['specs']} specs, {SCORED[2]['behind_verified']} behind such a reading, {v[2]} "
                 "values, 0 emptying",
                 f"set 3, {SCORED[3]['specs']} specs, {SCORED[3]['behind_verified']} behind such a reading, {v[3]} "
                 "values, 0 emptying",
                 "and of set 4 nothing"):
        assert said in row, "the row does not state a count of the scored specs (%d characters looked for)" % len(said)


def test_the_scan_of_the_scored_specs_sees_an_emptying_override_and_an_emptying_entry(tmp_path, monkeypatch):
    """What the scan above would say of a scored spec with a swept input: on a synthetic scorer result, an
    override that reverses a range and a `params` that builds an entry with an empty list are both counted."""
    (tmp_path / "s.json").write_text(json.dumps({"claims": {"positive_cfl": ["0", "1"]}}))
    every = W.list_keys(W.runner())
    lists = [k for k in every if k.startswith("claims[].") and W.swept_type(K, every, k) == "list"]
    assert lists, "no swept list key of a claim entry"
    made = {"a": {"path": "s.json", "override": {}, "params": {}, "claims": ["k"], "behind": True},
            "b": {"path": "s.json", "override": {"claims": {"positive_cfl": ["1", "0"]}}, "params": {}, "claims": ["k"],
                  "behind": True},
            "c": {"path": "s.json", "override": {}, "params": {lists[0].removeprefix("claims[]."): []}, "claims": ["k"],
                  "behind": False},
            "d": {"path": "benchmark/outside_v4/x.json", "override": {}, "params": {}, "claims": ["k"], "behind": True}}
    monkeypatch.setattr(W, "_scored", lambda n, root: (made, 0))
    got = W.scan_scored(1, tmp_path)
    assert (got["specs"], got["not_scanned"], got["behind_verified"], got["behind_verified_scanned"]) == (4, 1, 3, 2)
    assert got["range"] == [3, 1] and got["list"] == [1, 1]

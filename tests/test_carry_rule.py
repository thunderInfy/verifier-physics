"""The carry rule of the later readings (benchmark/later_readings/carry_rule.json): when a verdict of the checker
on a specification passes to the claim read from the printed sentence.

The file is data and the scorer is a lookup, so the logic is tested here, and it is tested INDEPENDENTLY of the
rows: `situations` below enumerates small finite models from the principle alone (sets of points for one slot, a
truth value of the property at each point) and `follows` says whether a verdict follows in every one of them. No
function of this file reads a row to decide what a row should say.

What a model is. One slot is looked at; the others are held fixed. The slot has a few points. The sentence has a
set S of them, the specification a set S'. The decided statement is the property (never its denial) with the
quantifier of the slot's class over S': 'for every' on a universal slot, 'for some' on an existential one. The
claim is the same quantifier over S, of the property (positive) or of its failure (negative). A row may say
`passes: true` only if the claim has the passed truth value in EVERY model in which the checker's verdict is
right; it must say `passes: false` when some model is a counterexample; and a record that no model satisfies at
all is an input error.

Nothing here opens an item, a view or a reading of any set.
"""

import ast
import hashlib
import importlib.util
import itertools
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
LATER = ROOT / "benchmark" / "later_readings"
RULE = LATER / "carry_rule.json"
PREREG = ROOT / "benchmark" / "READING_POLICY_PREREG.md"

V, R = "VERIFIED", "REFUTED"
OTHER = {V: R, R: V}
POLARITIES = ("positive", "negative")
SLOTS = ("scheme", "cfl", "params", "data")
RELATIONS = ("same", "narrowed", "widened", "incomparable")
KNOWN_CLASSES = {"universal", "existential", "existential_bound", "fixed", "neither"}
KEY = ("polarity", "slot", "class", "relation", "spec_cfl", "verdict")


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


D = json.loads(RULE.read_text())
ROWS = D["rows"]
SCHEMA = _load(ROOT / "benchmark" / "reading_schema.py")


def spec_cfls(slot: str) -> tuple:
    return ("range", "value") if slot == "cfl" else ("any",)


def enumeration() -> list:
    """Every case the scorer can meet: one per (polarity, slot, class of that slot, relation, spec_cfl, verdict)."""
    return [(p, slot, cls, rel, spec, v)
            for p in POLARITIES for slot in SLOTS for cls in sorted(set(D["classes"][slot].values()))
            for rel in RELATIONS for spec in spec_cfls(slot) for v in (V, R)]


def lookup(*key) -> dict:
    """What the scorer does: exactly one row, or a refusal."""
    found = [r for r in ROWS if tuple(r[k] for k in KEY) == key]
    assert len(found) == 1, (key, len(found))
    return found[0]


# ------------------------------------------------------------------------------------------------ the file's shape

def test_every_quantifier_value_of_the_schema_has_a_class_and_no_class_is_unknown():
    assert set(D["classes"]) == set(SCHEMA.QUANTIFIER) == set(SLOTS)
    for slot, values in SCHEMA.QUANTIFIER.items():
        assert set(D["classes"][slot]) == set(values), slot
        assert set(D["classes"][slot].values()) <= KNOWN_CLASSES, slot
    # the classes as they were decided, value by value
    assert D["classes"] == {
        "scheme": {"universal": "universal", "existential": "existential", "single": "fixed"},
        "cfl": {"universal_range": "universal", "unconditional": "universal",
                "existential_bound": "existential_bound", "some_value": "existential", "fixed": "fixed",
                "not_applicable": "fixed", "unstated": "neither"},
        "params": {"universal": "universal", "listed": "universal", "existential": "existential", "none": "fixed"},
        "data": {"universal": "universal", "restricted": "universal", "specific": "fixed",
                 "not_applicable": "fixed"},
    }


def test_exactly_one_row_for_every_case_and_no_row_outside_the_enumeration():
    keys = [tuple(r[k] for k in KEY) for r in ROWS]
    want = enumeration()
    assert len(keys) == len(set(keys)), "a double row"
    assert set(keys) == set(want)
    assert len(ROWS) == len(want) == 288


def test_rows_have_the_fields_of_the_shape_and_a_reason_each():
    for r in ROWS:
        if r.get("error"):
            assert list(r) == [*KEY, "passes", "error", "why"] and r["passes"] is None and r["error"] is True
        else:
            assert list(r) == [*KEY, "passes", "why"] and isinstance(r["passes"], bool)
        why = r["why"]
        assert isinstance(why, str) and len(why) > 30 and "brief" not in why.lower(), r
        assert why.endswith(".") and ". " not in why, r  # one sentence


def test_order_direction_and_sensitivity_are_data_of_the_file():
    assert D["order"] == {"before_flip": ["data"], "after_flip": ["scheme", "cfl", "params"]}
    assert sorted(D["order"]["before_flip"] + D["order"]["after_flip"]) == sorted(SLOTS)
    assert D["direction"] == {"scored": ["sufficient", "none"], "unscored": ["necessary", "equivalent"]}
    assert sorted(D["direction"]["scored"] + D["direction"]["unscored"]) == sorted(SCHEMA.DIRECTION)
    assert tuple(sorted({r["polarity"] for r in ROWS})) == tuple(sorted(SCHEMA.POLARITY))
    assert len(D["sensitivity"]) == 1
    s = D["sensitivity"][0]
    assert {k: s[k] for k in ("slot", "value", "class")} == {"slot": "cfl", "value": "unstated",
                                                             "class": "existential_bound"}
    assert s["label"] and D["classes"]["cfl"]["unstated"] == "neither"
    assert set(D["relations"]) == set(RELATIONS) | {"note"} and set(D["spec_cfl"]) == {"range", "value", "any"}
    for phrase in ("a missing row", "AT THAT STAGE", "Only the verdict words of `decisive` have rows",
                   "the scorer makes no lookup and the field is undecided", "A word in neither list is a refusal",
                   "never its denial", "if and only if the rows of all four slots"):
        assert phrase in D["about"], phrase


def _checker_verdict_words() -> set:
    """The verdict words the checker defines, read from its source without importing it: every module-level
    assignment of physverify whose names are their own string values (A, B = "A", "B") and which names VERIFIED,
    REFUTED or UNKNOWN. That is where each module of the checker lists the verdicts of a claim or of a check."""
    words: set = set()
    for path in sorted((ROOT / "physverify").rglob("*.py")):
        for node in ast.parse(path.read_text()).body:
            if not (isinstance(node, ast.Assign) and len(node.targets) == 1):
                continue
            target, value = node.targets[0], node.value
            names = [target] if isinstance(target, ast.Name) else list(getattr(target, "elts", []))
            values = [value] if isinstance(value, ast.Constant) else list(getattr(value, "elts", []))
            if len(names) != len(values) or not all(isinstance(n, ast.Name) for n in names):
                continue
            if not all(isinstance(v, ast.Constant) and v.value == n.id for n, v in zip(names, values)):
                continue
            if {n.id for n in names} & {V, R, "UNKNOWN"}:
                words |= {n.id for n in names}
    return words


def _runner_verdict_words() -> set:
    """The words the runner of the later readings puts in the place of a verdict by itself: the names it writes
    as a `verdict` and the names it tests an instance verdict against. They are attributes of a module this test
    does not open; their string values are taken to be their names (the runner's own texts print them so)."""
    text = (ROOT / "benchmark" / "run_later.py").read_text()
    names = set(re.findall(r'"verdict": RV3\.([A-Z_]+)', text))
    for group in re.findall(r"\bin \(((?:RV3\.[A-Z_]+(?:, )?)+)\)", text):
        names |= set(re.findall(r"RV3\.([A-Z_]+)", group))
    return names


def test_the_verdict_words_are_data_and_cover_what_the_checker_and_the_runner_can_return():
    decisive, nothing = D["decisive"], D["carries_nothing"]
    assert decisive == [V, R] and {r["verdict"] for r in ROWS} == set(decisive)
    assert len(set(nothing)) == len(nothing) and not set(decisive) & set(nothing)
    checker, runner = _checker_verdict_words(), _runner_verdict_words()
    assert checker == {V, R, "UNKNOWN", "NOT_REFUTED", "REFUTED_EMPIRICALLY", "SUSPICIOUS", "INCONSISTENT",
                       "NOT_APPLICABLE"}
    assert runner == {"UNKNOWN", "SPEC_ERROR", "NOT_STATABLE"}
    assert set(decisive) | set(nothing) == checker | runner
    assert "scored SPEC_ERROR" in (ROOT / "benchmark" / "LATER_RUNNER.md").read_text()


def test_the_slot_applied_before_the_exchange_has_the_same_rows_under_both_polarities():
    def strip(p):
        return [{k: r[k] for k in r if k not in ("polarity", "why")} for r in ROWS
                if r["polarity"] == p and r["slot"] in D["order"]["before_flip"]]
    assert strip("positive") == strip("negative")


# --------------------------------------------------------------------------------- the model checker (no row read)

POINTS = (0, 1, 2)
# For "there is a bound below which it holds": the CFL numbers below any bound are infinitely many, so no single
# number decides the claim. Two points stand for the two halves of "every sufficiently small CFL number" (the
# property may hold on both, on neither, or on one only, which is how it can fail to hold AND fail to fail
# throughout below every bound); two more stand for definite CFL numbers, the smaller first.
SMALL, DEFINITE = (0, 1), (2, 3)


def subsets(points) -> list:
    return [frozenset(c) for n in range(1, len(points) + 1) for c in itertools.combinations(points, n)]


def related(rel: str, sentence: frozenset, spec: frozenset) -> bool:
    if rel == "same":
        return spec == sentence
    if rel == "narrowed":
        return spec < sentence
    if rel == "widened":
        return spec > sentence
    return not (spec <= sentence or spec >= sentence)


def sized(spec_cfl: str, spec: frozenset) -> bool:
    return {"any": True, "range": len(spec) >= 2, "value": len(spec) == 1}[spec_cfl]


def truths(points):
    for bits in itertools.product((True, False), repeat=len(points)):
        yield dict(zip(points, bits))


def bound_spec_sets(rel: str, spec_cfl: str) -> list:
    """The sets a specification can have against 'for some bound', by what the writer recorded."""
    small, (lo, hi) = frozenset(SMALL), DEFINITE
    if spec_cfl == "value":
        # one CFL number: never the statement 'for some bound', never more than every number below a bound
        return [] if rel in ("same", "widened") else [frozenset({lo}), frozenset({hi})]
    if rel == "same":            # the specification itself says 'for some bound'
        return [small]
    if rel == "narrowed":        # every CFL number in (0, c] at a chosen c
        return [small | {lo}, small | {lo, hi}]
    if rel == "widened":         # every CFL number below a bound, and more: here every CFL number
        return [small | {lo, hi}]
    return [frozenset({lo}), frozenset({hi}), frozenset({lo, hi})]  # a range that does not reach down to 0


def situations(cls: str, rel: str, spec_cfl: str):
    """Every model of one slot: (the decided statement is true, the positive claim is true, the negative claim
    is true). Empty when no specification can be what the record says."""
    if cls in ("universal", "existential"):
        q = all if cls == "universal" else any
        for s, sp in itertools.product(subsets(POINTS), repeat=2):
            if related(rel, s, sp) and sized(spec_cfl, sp):
                for p in truths(POINTS):
                    yield q(p[x] for x in sp), q(p[x] for x in s), q(not p[x] for x in s)
    elif cls == "fixed":
        assert rel == "same"
        for p in truths(POINTS[:1]):
            yield p[0], p[0], not p[0]
    elif cls == "neither":
        # the sentence states no condition: its set and its quantifier are unknown, whatever was recorded
        for q, q_spec in itertools.product((all, any), repeat=2):
            for s, sp in itertools.product(subsets(POINTS), repeat=2):
                if sized(spec_cfl, sp):
                    for p in truths(POINTS):
                        yield q_spec(p[x] for x in sp), q(p[x] for x in s), q(not p[x] for x in s)
    elif cls == "existential_bound":
        for sp in bound_spec_sets(rel, spec_cfl):
            for p in truths(SMALL + DEFINITE):
                yield all(p[x] for x in sp), all(p[x] for x in SMALL), all(not p[x] for x in SMALL)
    else:
        raise AssertionError(cls)


def follows(models: list, negative: bool, verdict: str) -> bool:
    """Does `verdict` (the verdict at the row's stage) hold for the claim in every model in which the checker's
    verdict on the decided statement is right? Under negative polarity the stage verdict is the exchanged one."""
    checker = OTHER[verdict] if negative else verdict
    consistent = [m for m in models if m[0] == (checker == V)]
    assert consistent
    return all((m[2] if negative else m[1]) == (verdict == V) for m in consistent)


def expected(polarity, slot, cls, rel, spec_cfl, verdict):
    """What the principle gives for a case: True, False or 'error'."""
    if cls == "fixed" and rel != "same":
        return "error"  # by decision: a fixed slot admits `same` only
    models = list(situations(cls, rel, spec_cfl))
    if not models:
        return "error"  # the record contradicts itself
    negative = polarity == "negative" and slot in D["order"]["after_flip"]
    return follows(models, negative, verdict)


@pytest.mark.parametrize("key", enumeration(), ids=lambda k: "-".join(k))
def test_every_row_is_what_the_brute_force_over_finite_models_gives(key):
    row = lookup(*key)
    want = expected(*key)
    got = "error" if row.get("error") else row["passes"]
    assert got == want, row["why"]


def test_the_model_checker_is_not_vacuous():
    counts = {x: sum(expected(*k) == x for k in enumeration()) for x in (True, False, "error")}
    assert counts == {True: 89, False: 123, "error": 76}
    # the trap of the negative polarity, spelled out: a refutation of 'holds for every one' is one failure
    for slot, spec in (("scheme", "any"), ("cfl", "range"), ("params", "any")):
        assert expected("negative", slot, "universal", "same", spec, V) is False
        assert expected("negative", slot, "universal", "same", spec, R) is True
        assert expected("positive", slot, "universal", "same", spec, V) is True


@pytest.mark.xfail(strict=True, reason=(
    "Known hole of the wide reading of the words, kept on record. If `narrowed` on an existential_bound slot is "
    "read as 'any proper part of what the sentence covers' and spec_cfl `range` as 'any stated range', a range "
    "that does not reach down to 0 can be recorded as narrowed + range, and the decided row (VERIFIED passes) is "
    "then wrong: the property may hold on that range and fail for every smaller CFL number. The row stays as "
    "decided; the file closes the hole by its definitions (`relations`: such a range is `incomparable`)."))
def test_bound_narrowed_range_verified_under_the_wide_reading_of_narrowed():
    lo, hi = DEFINITE
    away_from_zero = [frozenset({lo}), frozenset({hi}), frozenset({lo, hi})]
    models = [(all(p[x] for x in sp), all(p[x] for x in SMALL), all(not p[x] for x in SMALL))
              for sp in bound_spec_sets("narrowed", "range") + away_from_zero for p in truths(SMALL + DEFINITE)]
    row = lookup("positive", "cfl", "existential_bound", "narrowed", "range", V)
    assert row["passes"] is True
    assert follows(models, False, V)


# ----------------------------------------------------------------- two slots at once: the conjunction is sound

PAIR = (0, 1)
QUANT = {"universal": all, "existential": any, "fixed": all}


def _slot_records(slot: str):
    """(class, sentence set, specification set, relation, spec_cfl) on two points; a fixed slot is one point."""
    for cls in sorted(set(D["classes"][slot].values()) & set(QUANT)):
        for s, sp in itertools.product(subsets(PAIR), repeat=2):
            if cls == "fixed" and not (len(s) == 1 and sp == s):
                continue
            rel = next(r for r in RELATIONS if related(r, s, sp))
            spec = "any" if slot != "cfl" else "value" if len(sp) == 1 else "range"
            yield cls, s, sp, rel, spec


@pytest.mark.parametrize("outer,inner", [("scheme", "params"), ("params", "scheme"), ("scheme", "cfl"),
                                         ("cfl", "scheme"), ("cfl", "params"), ("scheme", "data"),
                                         ("cfl", "data"), ("params", "data")])
@pytest.mark.parametrize("polarity", POLARITIES)
def test_when_the_rows_of_two_slots_both_pass_the_verdict_follows_in_every_joint_model(outer, inner, polarity):
    """The claim nests the two quantifiers (outer slot outside); the decided statement nests them the same way
    over the specification's sets. The data slot is always inside: the property is itself a statement over data,
    and under negative polarity the denial stands outside it, which is why data is applied before the exchange."""
    grid = list(itertools.product(PAIR, PAIR))
    negative = polarity == "negative"
    inner_before = inner in D["order"]["before_flip"]
    checked = 0
    for (c1, s1, sp1, rel1, spec1), (c2, s2, sp2, rel2, spec2) in itertools.product(_slot_records(outer),
                                                                                  _slot_records(inner)):
        q1, q2 = QUANT[c1], QUANT[c2]
        for checker in (V, R):
            stage = OTHER[checker] if negative else checker
            r1 = lookup(polarity, outer, c1, rel1, spec1, stage)
            r2 = lookup(polarity, inner, c2, rel2, spec2, checker if inner_before else stage)
            if r1.get("error") or r2.get("error") or not (r1["passes"] and r2["passes"]):
                continue
            checked += 1
            for bits in itertools.product((True, False), repeat=len(grid)):
                p = dict(zip(grid, bits))
                decided = q1(q2(p[x, y] for y in sp2) for x in sp1)
                if decided != (checker == V):
                    continue
                if not negative:
                    claim = q1(q2(p[x, y] for y in s2) for x in s1)
                elif inner_before:
                    claim = q1(not q2(p[x, y] for y in s2) for x in s1)
                else:
                    claim = q1(q2(not p[x, y] for y in s2) for x in s1)
                assert claim == (stage == V), (c1, sorted(s1), sorted(sp1), c2, sorted(s2), sorted(sp2), checker, p)
    assert checked > 20


# --------------------------------------------------------------------------------------- the page and the record

def carry(polarity: str, relations: dict, classes: dict, checker: str):
    """The lookup a scorer makes, written out once for the worked cases of the page: the verdict that passes to
    the claim, or None. `relations[slot]` is (relation, spec_cfl)."""
    verdict = checker
    for slot in D["order"]["before_flip"]:
        if not lookup(polarity, slot, classes[slot], *relations[slot], verdict)["passes"]:
            return None
    if polarity == "negative":
        verdict = OTHER[verdict]
    for slot in D["order"]["after_flip"]:
        if not lookup(polarity, slot, classes[slot], *relations[slot], verdict)["passes"]:
            return None
    return verdict


def test_the_three_worked_cases_of_the_page():
    same = {"scheme": ("same", "any"), "cfl": ("same", "range"), "params": ("same", "any"), "data": ("same", "any")}
    base = {"scheme": "universal", "cfl": "universal", "params": "fixed", "data": "universal"}
    one = dict(same, scheme=("narrowed", "any"))
    assert carry("positive", one, base, R) == R and carry("positive", one, base, V) is None
    two, method = dict(same, cfl=("widened", "range")), dict(base, scheme="fixed")
    assert carry("positive", two, method, V) == V and carry("positive", two, method, R) is None
    assert carry("negative", same, base, R) is None and carry("negative", same, base, V) == R
    # the same negative sentence against one scheme at one CFL number: a failure there proves nothing either
    point = dict(same, scheme=("narrowed", "any"), cfl=("narrowed", "value"))
    assert carry("negative", point, base, R) is None and carry("negative", point, base, V) == R


def test_the_page_is_what_the_script_writes_from_the_json_and_is_short():
    page = (LATER / "CARRY_RULE.md").read_text()
    assert page == _load(LATER / "carry_rule_doc.py").render()
    assert len(page.splitlines()) <= 60
    assert "`decisive`" in page and "`carries_nothing`" in page and all(w in page for w in D["carries_nothing"])
    for cls in KNOWN_CLASSES:
        assert page.count(f"| {cls}") >= 2, cls  # in the positive and in the negative table


def test_the_sha256_of_the_file_is_the_one_recorded_in_section_11():
    block = PREREG.read_text().split("<!-- later-readings-followup:begin -->", 1)[1]
    block = block.split("<!-- later-readings-followup:end -->", 1)[0]
    recorded = re.findall(r"`benchmark/later_readings/carry_rule\.json`\s+\(sha256\s+`([0-9a-f]{64})`\)", block)
    assert recorded, "no follow-up line of section 11 records the file"
    assert recorded[-1] == hashlib.sha256(RULE.read_bytes()).hexdigest(), (
        "benchmark/later_readings/carry_rule.json changed: a change needs a new dated follow-up line in section 11")

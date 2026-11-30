"""The carry rule of the later readings (benchmark/later_readings/carry_rule.json, second version): when a verdict
of the checker on a specification passes to the claim read from the printed sentence.

The file is data and the scorer is a lookup, so the logic is tested here, and it is tested INDEPENDENTLY of the
rows: the model checker below is written from four points and reads no row to decide what a row should say.

1. A relation is a relation of sets, per slot: the specification's set S' against the sentence's set S (`same`,
   `narrowed`, `widened`, `incomparable`). Both are non-empty.
2. The decided statement is always "for every member of S', in every slot, the property holds". VERIFIED: it is
   true. REFUTED: it is false. The one other form is spec_cfl `some_bound`: "there is a bound below which the
   property holds for every CFL number".
3. spec_cfl on the cfl slot: `range` (S' has more than one member), `value` (one member), `some_bound`, `none`
   (no CFL number in the specification's statement); `any` on the other slots.
4. The quantifier is the sentence's, by the class of the slot: universal ("for every member of S", S with more
   than one member), existential ("for some member of S", S with more than one member), fixed (S has one
   member), not_applicable (the claim has nothing in the slot), existential_bound ("there is c > 0 such that for
   every CFL number in (0, c]"), neither (nothing is known). A negative claim says the property FAILS, with the
   same quantifiers.

What a model is. A slot has a few points and the property a truth value at each. A set of the sentence or of the
specification is a non-empty set of points. "Nothing in the slot" is one extra point, NONE, that no set of real
members contains: the property has a truth value there too, unrelated to the others.

How "there is a bound below which" is modelled. On a finite ordered set, "for every sufficiently small CFL number"
would be the property at the smallest point alone, and then one CFL number would decide it, which is false of the
real line. So the cfl slot has two kinds of points: a few GERM points, which together stand for the CFL numbers
below every bound that could be named (the property may hold at all of them, at none, or at some only, which is
how it can fail below every bound without failing throughout), and a few DEFINITE points, ordered, which stand for
CFL numbers one can name. "There is a bound below which the property holds" is: the property holds at every germ
point. The interval (0, c] is the germ points with an initial segment of the definite points. Every set of real CFL
numbers contains at least one definite point (a real number is never below every bound), so a single CFL number is
a definite point; a set may contain all germ points (it contains (0, c] for some c), some (it has members below
every bound but contains no interval) or none (it is bounded away from 0).

A row may say `passes: true` only if the claim has the passed truth value in EVERY model in which the checker's
verdict is right; it must say `passes: false` when some model is a counterexample; it is an input error exactly
when no pair of sets is what the record says.

Nothing here opens an item, a view or a reading of any set.
"""

import ast
import functools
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
CFL_SPECS = ("range", "value", "some_bound", "none")
KNOWN_CLASSES = {"universal", "existential", "existential_bound", "fixed", "not_applicable", "neither"}
KEY = ("polarity", "slot", "class", "relation", "spec_cfl", "verdict")
TOP_KEYS = ["about", "classes", "class_reasons", "relations", "spec_cfl", "order", "exchange", "decisive",
            "carries_nothing", "direction", "sensitivity", "rows"]
FIRST_VERSION_SHA256 = "fdf5cb883addde44af58c977093eb865ef2477feb065637078f9a3b33e3d3fd0"


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


D = json.loads(RULE.read_text())
ROWS = D["rows"]
BY_KEY: dict = {}
for _row in ROWS:
    BY_KEY.setdefault(tuple(_row[k] for k in KEY), []).append(_row)
SCHEMA = _load(ROOT / "benchmark" / "reading_schema.py")


def spec_cfls(slot: str) -> tuple:
    return CFL_SPECS if slot == "cfl" else ("any",)


def enumeration() -> list:
    """Every case the scorer can meet: one per (polarity, slot, class of that slot, relation, spec_cfl, verdict)."""
    return [(p, slot, cls, rel, spec, v)
            for p in POLARITIES for slot in SLOTS for cls in sorted(set(D["classes"][slot].values()))
            for rel in RELATIONS for spec in spec_cfls(slot) for v in (V, R)]


def lookup(*key) -> dict:
    """What the scorer does: exactly one row, or a refusal."""
    found = BY_KEY.get(key, [])
    assert len(found) == 1, (key, len(found))
    return found[0]


# ------------------------------------------------------------------------------------------------ the file's shape

def test_every_quantifier_value_of_the_schema_has_a_class_and_a_reason_and_no_class_is_unknown():
    assert set(D["classes"]) == set(SCHEMA.QUANTIFIER) == set(SLOTS) == set(D["class_reasons"])
    for slot, values in SCHEMA.QUANTIFIER.items():
        assert set(D["classes"][slot]) == set(values) == set(D["class_reasons"][slot]), slot
        assert set(D["classes"][slot].values()) <= KNOWN_CLASSES, slot
        for value, reason in D["class_reasons"][slot].items():
            assert reason.endswith(".") and ". " not in reason and len(reason) > 20, (slot, value)
            # a value that means "one named member" or "nothing in the slot" says so in its reason
            assert reason.startswith("one named member") == (D["classes"][slot][value] == "fixed"), (slot, value)
            assert reason.startswith("nothing in the slot") == (D["classes"][slot][value] == "not_applicable")
    # the classes as they were decided, value by value
    assert D["classes"] == {
        "scheme": {"universal": "universal", "existential": "existential", "single": "fixed"},
        "cfl": {"universal_range": "universal", "unconditional": "universal",
                "existential_bound": "existential_bound", "some_value": "existential", "fixed": "fixed",
                "not_applicable": "not_applicable", "unstated": "neither"},
        "params": {"universal": "universal", "listed": "universal", "existential": "existential",
                   "none": "not_applicable"},
        "data": {"universal": "universal", "restricted": "universal", "specific": "fixed",
                 "not_applicable": "not_applicable"},
    }


def test_exactly_one_row_for_every_case_and_no_row_outside_the_enumeration():
    keys = [tuple(r[k] for k in KEY) for r in ROWS]
    want = enumeration()
    assert len(keys) == len(set(keys)), "a double row"
    assert set(keys) == set(want)
    assert len(ROWS) == len(want) == 528


def test_rows_have_the_fields_of_the_shape_and_a_reason_each():
    for r in ROWS:
        if r.get("error"):
            assert list(r) == [*KEY, "passes", "error", "why"] and r["passes"] is None and r["error"] is True
            assert r["why"].endswith(": an input error."), r
        else:
            assert list(r) == [*KEY, "passes", "why"] and isinstance(r["passes"], bool)
            assert "input error" not in r["why"], r
        why = r["why"]
        assert isinstance(why, str) and len(why) > 30 and "brief" not in why.lower(), r
        assert why.endswith(".") and ". " not in why, r  # one sentence


def test_the_keys_the_scorer_reads_are_there_under_their_names():
    assert list(D) == TOP_KEYS
    assert D["order"] == {"before_flip": ["data"], "after_flip": ["scheme", "cfl", "params"]}
    assert sorted(D["order"]["before_flip"] + D["order"]["after_flip"]) == sorted(SLOTS)
    assert D["exchange"] == OTHER
    assert D["direction"] == {"scored": ["sufficient", "none"], "unscored": ["necessary", "equivalent"]}
    assert sorted(D["direction"]["scored"] + D["direction"]["unscored"]) == sorted(SCHEMA.DIRECTION)
    assert tuple(sorted({r["polarity"] for r in ROWS})) == tuple(sorted(SCHEMA.POLARITY))
    assert len(D["sensitivity"]) == 1
    s = D["sensitivity"][0]
    assert {k: s[k] for k in ("slot", "value", "class")} == {"slot": "cfl", "value": "unstated",
                                                             "class": "existential_bound"}
    assert s["label"] and D["classes"]["cfl"]["unstated"] == "neither"
    # relations are relations of sets: the four words and no note beside them
    assert list(D["relations"]) == list(RELATIONS)
    assert list(D["spec_cfl"]) == [*CFL_SPECS, "any"]
    assert {r["spec_cfl"] for r in ROWS if r["slot"] != "cfl"} == {"any"}
    assert {r["spec_cfl"] for r in ROWS if r["slot"] == "cfl"} == set(CFL_SPECS)
    for phrase in ("a missing row", "AT THAT STAGE", "Only the verdict words of `decisive` have rows",
                   "the scorer makes no lookup and the field is undecided", "A word in neither list is a refusal",
                   "never its denial", "if and only if the rows of all four slots",
                   "A relation is a relation of SETS and of nothing else",
                   "for every member of the specification's set, in every slot",
                   "The checker never decides a 'for some' statement",
                   "That exchange is the only one",
                   "the words of `carries_nothing` are never exchanged and never looked up",
                   "in the order scheme, params, cfl, data"):
        assert phrase in D["about"], phrase
    assert "the kind of quantifier the sentence has there" not in D["about"]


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
    # The runner's words are scraped from its text; a later change of the runner replaces the scrape by a tuple
    # RUNNER_WORDS in run_later.py. `carries_nothing` covers every non-decisive word of the checker and every word
    # of the runner; it may hold more (a word that carries nothing is harmless there), so this is no equality.
    assert runner, "the scrape found no word of the runner"
    assert set(nothing) >= (checker - set(decisive)) | runner
    assert {"UNKNOWN", "SPEC_ERROR", "NOT_STATABLE"} <= set(nothing)
    assert "scored SPEC_ERROR" in (ROOT / "benchmark" / "LATER_RUNNER.md").read_text()


def test_the_slot_applied_before_the_exchange_has_the_same_rows_under_both_polarities():
    def strip(p):
        return [{k: r[k] for k in r if k not in ("polarity", "why")} for r in ROWS
                if r["polarity"] == p and r["slot"] in D["order"]["before_flip"]]
    assert strip("positive") == strip("negative")


# --------------------------------------------------------------------------------- the model checker (no row read)

NONE = "nothing in the slot"
BOUND = "there is a bound below which"     # in the place of a set: the sentence's, or the specification's


class World:
    """The points of one slot, or the cells of two slots, with every assignment of truth values to them. A
    statement is the set of the assignments in which it is true, held as the bits of one integer, so "follows in
    every model" is one test on two integers."""

    def __init__(self, germ=(), definite=(), cells=None):
        self.germ, self.definite = tuple(germ), tuple(definite)
        self.cells = list(cells) if cells is not None else [*self.germ, *self.definite, NONE]
        n = len(self.cells)
        self.true = (1 << (1 << n)) - 1
        self.atom = {}
        for i, c in enumerate(self.cells):
            block = ((1 << (1 << i)) - 1) << (1 << i)
            self.atom[c] = block * (self.true // ((1 << (1 << (i + 1))) - 1))
        self.models = 1 << n

    def no(self, statement: int) -> int:
        return self.true ^ statement

    def every(self, statements) -> int:
        return functools.reduce(int.__and__, statements, self.true)

    def some(self, statements) -> int:
        return functools.reduce(int.__or__, statements, 0)

    def quantify(self, q: str, members, body) -> int:
        """`q` over `members` of body(member); BOUND is 'at every germ point'."""
        if q == BOUND:
            return self.every(body(g) for g in self.germ)
        return (self.every if q == "every" else self.some)(body(m) for m in members)

    def real_sets(self) -> list:
        """Every set of real members: non-empty, and with a definite point (see the module docstring)."""
        points = self.germ + self.definite
        sets = [frozenset(c) for n in range(1, len(points) + 1) for c in itertools.combinations(points, n)]
        return [s for s in sets if s & set(self.definite)]


def test_the_bit_sets_are_the_truth_tables():
    w = World(definite=(0, 1))                                         # cells 0, 1, NONE: eight assignments
    assert w.models == 8 and w.true == 0b11111111
    assert w.atom[0] == 0b10101010 and w.atom[1] == 0b11001100 and w.atom[NONE] == 0b11110000
    assert w.every([w.atom[0], w.atom[1]]) == 0b10001000 and w.some([w.atom[0], w.atom[1]]) == 0b11101110
    assert w.no(w.atom[0]) == 0b01010101


def sentences(cls: str, w: World) -> list:
    """(quantifier, set) for every sentence of a class."""
    real = w.real_sets()
    if cls == "universal":
        return [("every", s) for s in real if len(s) >= 2]
    if cls == "existential":
        return [("some", s) for s in real if len(s) >= 2]
    if cls == "fixed":
        return [("every", s) for s in real if len(s) == 1]
    if cls == "not_applicable":
        return [("every", frozenset({NONE}))]
    if cls == "existential_bound":
        return [(BOUND, None)]
    if cls == "neither":                    # neither the set nor the quantifier is known
        return [(q, s) for q in ("every", "some") for s in real] + ([(BOUND, None)] if w.germ else [])
    raise AssertionError(cls)


def specifications(spec_cfl: str, w: World) -> list:
    real = w.real_sets()
    return {"any": real + [frozenset({NONE})],
            "range": [s for s in real if len(s) >= 2],
            "value": [s for s in real if len(s) == 1],
            "none": [frozenset({NONE})],
            "some_bound": [BOUND]}[spec_cfl]


def relation_of(w: World, q: str, s, sp) -> str:
    """The one relation the writer records. Sets against sets: the relation of sets. Where one side names no set
    ('there is a bound'), the intervals (0, c] stand in for it."""
    germ = frozenset(w.germ)
    if sp == BOUND:
        if q == BOUND:
            return "same"
        return "narrowed" if germ <= s else "incomparable"            # S contains (0, c] for some c, or not
    if q == BOUND:
        if not germ <= sp:
            return "incomparable"                                     # S' contains no interval (0, c]
        rest = sp - germ
        return "narrowed" if rest == frozenset(w.definite[:len(rest)]) else "widened"   # S' = (0, c], or more
    if sp == s:
        return "same"
    if sp < s:
        return "narrowed"
    if sp > s:
        return "widened"
    return "incomparable"


def decided(w: World, sp) -> int:
    """The statement the checker decided: the property at every member of S' (at every germ point for a bound)."""
    return w.every(w.atom[x] for x in (w.germ if sp == BOUND else sp))


def claim(w: World, q: str, s, negative: bool) -> int:
    return w.quantify(q, s, lambda x: w.no(w.atom[x]) if negative else w.atom[x])


PLAIN = World(definite=(0, 1, 2))
CFL = World(germ=("g1", "g2", "g3"), definite=("d1", "d2", "d3"))


@functools.lru_cache(maxsize=None)
def expected(cfl_slot: bool, cls: str, rel: str, spec_cfl: str, negative: bool):
    """'error' when no pair of sets is what the record says; otherwise the verdicts (at the row's stage) that
    follow for the claim in every model, with the number of models looked at."""
    w = CFL if cfl_slot else PLAIN
    follows, pairs = {V: True, R: True}, 0
    for q, s in sentences(cls, w):
        for sp in specifications(spec_cfl, w):
            if cls != "neither" and relation_of(w, q, s, sp) != rel:
                continue    # for `neither` the sentence's set is unknown, so no recorded relation says anything
            pairs += 1
            d, c = decided(w, sp), claim(w, q, s, negative)
            for stage in (V, R):
                checker = OTHER[stage] if negative else stage
                right = d if checker == V else w.no(d)          # the models in which the checker's verdict is right
                wanted = c if stage == V else w.no(c)
                assert right, "a verdict no model allows"
                if right & w.no(wanted):
                    follows[stage] = False
    if not pairs:
        return "error", 0
    return frozenset(v for v in (V, R) if follows[v]), pairs * w.models


def expected_row(polarity, slot, cls, rel, spec_cfl, verdict):
    negative = polarity == "negative" and slot in D["order"]["after_flip"]
    got, _ = expected(slot == "cfl", cls, rel, spec_cfl, negative)
    return "error" if got == "error" else verdict in got


@pytest.mark.parametrize("key", enumeration(), ids=lambda k: "-".join(k))
def test_every_row_is_what_the_search_over_finite_models_gives(key):
    row = lookup(*key)
    got = "error" if row.get("error") else row["passes"]
    assert got == expected_row(*key), row["why"]


def test_the_model_checker_is_not_vacuous():
    counts = {x: sum(expected_row(*k) == x for k in enumeration()) for x in (True, False, "error")}
    assert counts == {True: 95, False: 225, "error": 208}
    cases = {(k[1] == "cfl", k[2], k[3], k[4], k[0] == "negative" and k[1] != "data") for k in enumeration()}
    assert sum(expected(*c)[1] for c in cases) > 1_000_000
    pos = lambda cls, rel, spec="range": expected(True, cls, rel, spec, False)[0]   # noqa: E731
    neg = lambda cls, rel, spec="range": expected(True, cls, rel, spec, True)[0]    # noqa: E731
    both, none = frozenset({V, R}), frozenset()
    # the checks of the derivation, spelled out (positive)
    assert [pos("universal", r) for r in RELATIONS] == [both, {R}, {V}, none]
    assert [pos("existential", r) for r in RELATIONS] == [{V}, {V}, {V}, none]       # REFUTED never proves 'no one'
    assert [pos("fixed", r, "value") for r in RELATIONS] == [both, "error", "error", none]
    assert [pos("fixed", r) for r in RELATIONS] == ["error", "error", {V}, none]     # one value, a verified range
    assert [pos("existential_bound", r) for r in RELATIONS] == ["error", {V}, {V}, none]
    assert [pos("existential_bound", r, "value") for r in RELATIONS] == ["error", "error", "error", none]
    assert [pos("not_applicable", r, "none") for r in RELATIONS] == [both, "error", "error", "error"]
    assert [pos("not_applicable", r) for r in RELATIONS] == ["error", "error", "error", none]
    assert pos("universal", "same", "value") == pos("existential", "same", "value") == "error"
    assert pos("universal", "widened", "value") == "error"
    # the specification that states 'there is a bound below which'
    assert [pos("existential_bound", r, "some_bound") for r in RELATIONS] == [both, "error", "error", "error"]
    assert [pos("universal", r, "some_bound") for r in RELATIONS] == ["error", {R}, "error", none]
    assert [pos("existential", r, "some_bound") for r in RELATIONS] == ["error", {V}, "error", none]
    assert [pos("fixed", r, "some_bound") for r in RELATIONS] == ["error", "error", "error", none]
    # negative polarity, after the exchange: a refutation of 'holds for every one' is one failure
    assert [neg("universal", r) for r in RELATIONS] == [{R}, {R}, {R}, none]
    assert [neg("existential", r) for r in RELATIONS] == [both, {V}, {R}, none]
    assert [neg("fixed", r) for r in RELATIONS] == ["error", "error", {R}, none]
    assert [neg("existential_bound", r) for r in RELATIONS] == ["error", {R}, {R}, none]
    assert neg("existential_bound", "same", "some_bound") == {R}
    assert neg("universal", "narrowed", "some_bound") == {R} and neg("existential", "narrowed", "some_bound") == {V}
    assert {expected(True, "neither", r, s, n)[0] for r in RELATIONS for s in CFL_SPECS for n in (False, True)} == {none}


def test_one_cfl_number_never_decides_there_is_a_bound_and_a_coarser_model_would_say_it_does():
    """Why the germ points are there. With 'sufficiently small' read as 'on an initial segment of a finite ordered
    set', the claim is the property at the smallest point, and a specification at that one CFL number would decide
    it. The model used here has no such row: against 'there is a bound', one value passes nothing."""
    coarse = World(definite=(1, 2, 3))
    claim_coarse = coarse.some(coarse.every(coarse.atom[x] for x in coarse.definite[:k]) for k in (1, 2, 3))
    assert claim_coarse == coarse.atom[1]
    for negative in (False, True):
        assert expected(True, "existential_bound", "incomparable", "value", negative)[0] == frozenset()
        assert expected(True, "fixed", "incomparable", "some_bound", negative)[0] == frozenset()


# ----------------------------------------------------------------- two slots at once: the product rule is sound

SMALL_PLAIN = World(definite=(0, 1, 2))
SMALL_CFL = World(germ=("g1", "g2"), definite=("d1", "d2"))


def _records(slot: str, w: World) -> list:
    """(class, quantifier, sentence set, specification set, relation, spec_cfl) for every sentence and every
    specification of one slot; the class `neither` passes nothing and is left out."""
    out = []
    for cls in sorted(set(D["classes"][slot].values()) - {"neither"}):
        for q, s in sentences(cls, w):
            for sp in specifications("any", w) + ([BOUND] if slot == "cfl" else []):
                spec = ("any" if slot != "cfl" else "some_bound" if sp == BOUND else "none" if NONE in sp
                        else "value" if len(sp) == 1 else "range")
                out.append((cls, q, s, sp, relation_of(w, q, s, sp), spec))
    return out


PAIRS = [("scheme", "cfl"), ("params", "cfl"), ("scheme", "params"), ("scheme", "data"), ("cfl", "data"),
         ("params", "data")]
PAIR_COUNTS: dict = {}


@pytest.mark.parametrize("first,second", PAIRS)
@pytest.mark.parametrize("polarity", POLARITIES)
def test_when_the_rows_of_two_slots_both_pass_the_verdict_follows_in_every_joint_model(first, second, polarity):
    """Two slots, each with its class, its sets and its relation; the property has a truth value on every cell of
    the product of the two slots' points. The decided statement is the property on every cell of S'1 x S'2 (for a
    bound: at every germ point of the cfl slot, for every member of the other set). The claim nests the two
    quantifiers of the sentence. For two slots of scheme, cfl, params both orders of nesting are tried and the
    verdict must follow under each. The data slot is always inside: the property is itself a statement over
    data, and under negative polarity the denial stands outside it, which is why data is applied before the
    exchange. Whenever the rows of both slots say `passes: true`, the claim must have the passed truth value in
    every assignment in which the checker's verdict is right."""
    w1, w2 = (SMALL_CFL if s == "cfl" else SMALL_PLAIN for s in (first, second))
    w = World(cells=itertools.product(w1.cells, w2.cells))
    negative = polarity == "negative"
    data_inside = second in D["order"]["before_flip"]
    members = lambda wx, q, s: wx.germ if q == BOUND else s          # noqa: E731
    quant = lambda q, ms, body: (w.every if q in ("every", BOUND) else w.some)(body(m) for m in ms)  # noqa: E731

    @functools.lru_cache(maxsize=None)
    def decided2(sp1, sp2):
        return w.every(w.atom[x, y] for x in members(w1, sp1, sp1) for y in members(w2, sp2, sp2))

    @functools.lru_cache(maxsize=None)
    def claims(q1, s1, q2, s2):
        m1, m2 = members(w1, q1, s1), members(w2, q2, s2)
        if data_inside:   # Q1 x: [not] (Q2 d: property)
            inner = lambda x: quant(q2, m2, lambda y: w.atom[x, y])   # noqa: E731
            return (quant(q1, m1, lambda x: w.no(inner(x)) if negative else inner(x)),)
        cell = lambda x, y: w.no(w.atom[x, y]) if negative else w.atom[x, y]   # noqa: E731
        return (quant(q1, m1, lambda x: quant(q2, m2, lambda y: cell(x, y))),
                quant(q2, m2, lambda y: quant(q1, m1, lambda x: cell(x, y))))

    checked = 0
    for (c1, q1, s1, sp1, rel1, spec1), (c2, q2, s2, sp2, rel2, spec2) in itertools.product(_records(first, w1),
                                                                                          _records(second, w2)):
        for checker in (V, R):
            stage = OTHER[checker] if negative else checker
            r1 = lookup(polarity, first, c1, rel1, spec1, stage)
            r2 = lookup(polarity, second, c2, rel2, spec2, checker if data_inside else stage)
            if not (r1["passes"] and r2["passes"]):
                continue
            checked += 1
            d = decided2(sp1, sp2)
            right = d if checker == V else w.no(d)
            assert right
            for c in claims(q1, s1, q2, s2):
                wanted = c if stage == V else w.no(c)
                assert not right & w.no(wanted), (polarity, first, c1, q1, s1, sp1, second, c2, q2, s2, sp2, checker)
    PAIR_COUNTS[polarity, first, second] = (checked, w.models)
    assert checked > 100


def test_the_rows_of_one_slot_alone_would_be_unsound_without_the_other_slot():
    """The product rule needs every slot: with scheme `same` (universal) and cfl `narrowed` (universal), VERIFIED
    passes on the scheme slot and not on the cfl slot, and there is an assignment in which the decided statement
    is true and the claim false."""
    assert lookup("positive", "scheme", "universal", "same", "any", V)["passes"] is True
    assert lookup("positive", "cfl", "universal", "narrowed", "range", V)["passes"] is False
    w = World(cells=itertools.product((0, 1), ("d1", "d2", "d3")))
    d = w.every(w.atom[x, y] for x in (0, 1) for y in ("d1", "d2"))
    c = w.every(w.atom[x, y] for x in (0, 1) for y in ("d1", "d2", "d3"))
    assert d & w.no(c)


# --------------------------------------------------------------------------------------- the page and the record

def carry(polarity: str, relations: dict, classes: dict, checker: str):
    """The lookup a scorer makes, written out once for the worked cases of the page: the verdict that passes to
    the claim, or None. `relations[slot]` is (relation, spec_cfl)."""
    verdict = checker
    assert verdict in D["decisive"]
    for slot in D["order"]["before_flip"]:
        if not lookup(polarity, slot, classes[slot], *relations[slot], verdict)["passes"]:
            return None
    if polarity == "negative":
        verdict = D["exchange"][verdict]
    for slot in D["order"]["after_flip"]:
        if not lookup(polarity, slot, classes[slot], *relations[slot], verdict)["passes"]:
            return None
    return verdict


def test_the_worked_cases_of_the_page():
    same = {"scheme": ("same", "any"), "cfl": ("same", "range"), "params": ("same", "any"), "data": ("same", "any")}
    base = {"scheme": "universal", "cfl": "universal", "params": "not_applicable", "data": "universal"}
    method = dict(base, scheme="fixed")
    # 1. narrowed, universal
    one = dict(same, scheme=("narrowed", "any"))
    assert carry("positive", one, base, R) == R and carry("positive", one, base, V) is None
    # 2. widened
    two = dict(same, cfl=("widened", "range"))
    assert carry("positive", two, method, V) == V and carry("positive", two, method, R) is None
    # 3. negative, with the trap
    assert carry("negative", same, base, R) is None and carry("negative", same, base, V) == R
    point = dict(same, scheme=("narrowed", "any"), cfl=("narrowed", "value"))
    assert carry("negative", point, base, R) is None and carry("negative", point, base, V) == R
    # 4. verified on a wider set proves 'for some'; a refutation never refutes 'for some'
    some = dict(method, cfl="existential")
    for rel in ("same", "narrowed", "widened"):
        four = dict(same, cfl=(rel, "range"))
        assert carry("positive", four, some, V) == V and carry("positive", four, some, R) is None
    # 5. the sentence at one value, the specification on a range
    at_value = dict(method, cfl="fixed")
    five = dict(same, cfl=("widened", "range"))
    assert carry("positive", five, at_value, V) == V and carry("positive", five, at_value, R) is None
    assert carry("positive", dict(same, cfl=("same", "value")), at_value, R) == R
    # the small-CFL kind: it decides 'there is a bound', refutes 'for every CFL number up to 1', proves 'for some'
    small = dict(method, cfl="existential_bound")
    bound = dict(same, cfl=("same", "some_bound"))
    assert carry("positive", bound, small, V) == V and carry("positive", bound, small, R) == R
    reaches_zero = dict(same, cfl=("narrowed", "some_bound"))
    assert carry("positive", reaches_zero, method, R) == R and carry("positive", reaches_zero, method, V) is None
    assert carry("positive", reaches_zero, some, V) == V and carry("positive", reaches_zero, some, R) is None


def test_the_page_is_what_the_script_writes_from_the_json():
    page = (LATER / "CARRY_RULE.md").read_text()
    assert page == _load(LATER / "carry_rule_doc.py").render()
    assert len(page.splitlines()) <= 130
    assert "`decisive`" in page and "`carries_nothing`" in page and all(w in page for w in D["carries_nothing"])
    for cls in KNOWN_CLASSES:
        assert page.count(f"| {cls}") >= 2, cls  # in the positive and in the negative table
    for name in ("stable_for_small_cfl", "limiter_accuracy", "ssp_coefficient", "converges_order_p",
                 "converges_to_riemann_solution", "correct_shock_speed", "property_params"):
        assert name in page, name


def test_the_sha256_of_the_file_is_the_one_recorded_last_in_section_11():
    block = PREREG.read_text().split("<!-- later-readings-followup:begin -->", 1)[1]
    block = block.split("<!-- later-readings-followup:end -->", 1)[0]
    recorded = re.findall(r"`benchmark/later_readings/carry_rule\.json`\s+\(sha256\s+`([0-9a-f]{64})`\)", block)
    assert len(recorded) >= 2, "section 11 records the first version and the second, each in its own line"
    assert recorded[0] == FIRST_VERSION_SHA256, "the line of the first version stays as history"
    assert recorded[-1] != FIRST_VERSION_SHA256 and block.count(FIRST_VERSION_SHA256) == 2  # recorded, then voided
    # the LAST line that records the file is the one in force
    assert recorded[-1] == hashlib.sha256(RULE.read_bytes()).hexdigest(), (
        "benchmark/later_readings/carry_rule.json changed: a change needs a new dated follow-up line in section 11")

"""The no-answer sweep: tools/no_answer_sweep.py and its table docs/no_answer_sweep.json.

A short expression string can make the checker give NO verdict: no answer within the time, a death at the
memory limit, or an exception that is no refusal. That is not a wrong verdict; a caller without a time limit
waits for ever. The table records, for 67 inputs in 9 classes on 8 carriers, what the pin of the later readings
and the tree it was written from give, each probe in its own subprocess with a 10 s and a 2 GB limit.

Nothing here is fixed: physverify/expr.py and physverify/schemes are key paths of the measured Lean store, so
the fixes are scheduled with the next real Lean measurement. The strict xfails below are what they must turn
green, one per root cause, each naming the functions at fault.

SLOW ON PURPOSE. `test_a_small_fixed_subset_gives_today_what_the_table_says` runs 8 probes (4 of them wait
for the 10 s limit) and each strict xfail waits for the limit once while its fault is there: about two minutes
in all on a quiet machine. The probes use `expr.parse` and `physverify.schemes.check` only, so they do not
depend on whether Lean is built where the tests run."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load("no_answer_sweep_for_the_test", ROOT / "tools" / "no_answer_sweep.py")
T = json.loads(S.TABLE.read_text())
ROWS = {(r["class"], r["input"], r["carrier"]): r for r in T["probes"]}
NO_VERDICT = S.OUTCOMES[2:]
PARSE, FLUX, NUMERICAL, PARAM = list(S.CARRIERS)[:4]
LAW, DYNAMICS, LAGRANGIAN, EOM = list(S.CARRIERS)[4:]

LITERAL = "a literal with a huge exponent"
NEGATIVE = "a literal with a huge negative exponent"
EXPONENT = "an exponent written as a literal with an exponent"
TOWER = "a power tower, an exponent that is no literal"
POWER = "a power with a huge integer exponent"
RATIONAL = "a power with a huge rational exponent"
EXPANSION = "a product or a quotient whose expansion explodes"
FUNCTION = "a function of a huge exact argument"
NESTING = "deep nesting"


# ---------------------------------------------------------------- (i) the table is the module's

def test_the_table_has_the_classes_carriers_and_limits_the_module_declares():
    assert T["pin"] == S.PIN == "dbcf669"
    assert T["limits"] == {"wall_seconds": S.WALL, "address_space_bytes": S.MEMORY, "max_chars": S.MAX_CHARS}
    assert (S.WALL, S.MEMORY, S.MAX_CHARS) == (10, 2 << 30, 80)
    assert T["classes"] == {c: list(t) for c, t in S.CLASSES.items()}
    assert T["carriers"] == {c: {"x": x, "example": f} for c, (x, f) in S.CARRIERS.items()}
    assert list(S.CLASSES) == [S.CONTROL, LITERAL, NEGATIVE, EXPONENT, TOWER, POWER, RATIONAL, EXPANSION, FUNCTION, NESTING]
    # one row per (class, input, carrier), in the module's order, each of a known kind
    want = [(cls, text, c) for cls, text in S.inputs() for c in S.CARRIERS]
    assert [(r["class"], r["input"], r["carrier"]) for r in T["probes"]] == want and len(ROWS) == len(want)
    for r in T["probes"]:
        assert len(r["input"]) <= S.MAX_CHARS and r["written"] == S.placed(r["input"], r["carrier"])
        for col in ("at_pin", "on_main"):
            assert S.kind(r[col]) in S.OUTCOMES and (r["at"][col] == "" or S.kind(r[col]) in NO_VERDICT), r
    # the carriers are the repository's examples, none of them under benchmark/
    for _, f in S.CARRIERS.values():
        assert f is None or ((ROOT / f).is_file() and not f.startswith("benchmark/"))
    assert (ROOT / S.DATA).is_file()


def test_every_control_input_gets_an_answer_on_every_carrier_on_both_trees():
    """The sweep's check of its own carriers: an input of ordinary size is answered everywhere, within the limits."""
    rows = [r for r in T["probes"] if r["class"] == S.CONTROL]
    assert len(rows) == len(S.CLASSES[S.CONTROL]) * len(S.CARRIERS) == 40
    assert all(S.kind(r[col]) == "answer" for r in rows for col in ("at_pin", "on_main"))


# every count a row of docs/FAULTS.md or a report may state, from the table (the control class apart)
COUNTS = {"inputs": 67, "classes": 9, "carriers": 8, "probes per tree": 536,
          "at_pin": {"answer": (314, 62), "refusal": (35, 5), S.NO_ANSWER: (173, 42), S.MEMORY_LIMIT: (0, 0),
                     "exception": (14, 4), "no verdict": (187, 45)},
          "on_main": {"answer": (314, 62), "refusal": (35, 5), S.NO_ANSWER: (172, 41), S.MEMORY_LIMIT: (0, 0),
                      "exception": (15, 4), "no verdict": (187, 45)}}
# inputs of the class with no verdict on the carrier, the same at the pin and on main; a carrier not named: 0
BY_CLASS = {
    LITERAL: (6, {PARSE: 4, FLUX: 5, NUMERICAL: 5, PARAM: 4, LAW: 5, DYNAMICS: 4, LAGRANGIAN: 5, EOM: 5}),
    NEGATIVE: (4, {PARSE: 2, FLUX: 3, NUMERICAL: 3, PARAM: 3, LAW: 3, DYNAMICS: 2, LAGRANGIAN: 3, EOM: 3}),
    EXPONENT: (5, {PARSE: 3, FLUX: 4, NUMERICAL: 4, LAW: 4, DYNAMICS: 3, LAGRANGIAN: 3, EOM: 3}),
    TOWER: (5, {}),
    POWER: (13, {FLUX: 10, NUMERICAL: 10, LAW: 6, LAGRANGIAN: 1, EOM: 3}),
    RATIONAL: (4, {}),
    EXPANSION: (8, {FLUX: 8, NUMERICAL: 8, LAW: 1}),
    FUNCTION: (14, {PARSE: 3, FLUX: 10, NUMERICAL: 10, LAW: 6, DYNAMICS: 3, LAGRANGIAN: 3, EOM: 7}),
    NESTING: (8, {FLUX: 4, NUMERICAL: 4, LAW: 1, DYNAMICS: 1, LAGRANGIAN: 4, EOM: 1}),
}
# the one probe whose two columns are of different kinds. The code probed is the same on both trees (the two
# differ in physverify/cellaverage.py only, which no carrier reaches), so this is one input near both limits:
# no answer in the time at the pin, a death at the memory limit on main
NEAR_A_LIMIT = [["x^100000", NUMERICAL]]


def test_the_counts_of_the_table():
    got = S.counts(T)
    assert {k: got[k] for k in ("inputs", "classes", "carriers", "probes per tree")} == \
        {k: COUNTS[k] for k in ("inputs", "classes", "carriers", "probes per tree")}
    for col in ("at_pin", "on_main"):
        for k in S.OUTCOMES:
            assert (got[f"{col}: probes, {k}"], got[f"{col}: inputs with a probe, {k}"]) == COUNTS[col][k], (col, k)
        assert (got[f"{col}: probes with no verdict"], got[f"{col}: inputs with no verdict on some carrier"]) == \
            COUNTS[col]["no verdict"]
        assert sum(n for n, _ in (COUNTS[col][k] for k in S.OUTCOMES)) == COUNTS["probes per tree"]
    assert got["by class and carrier"] == {
        cls: {"inputs": n, **{c: [bad.get(c, 0)] * 2 for c in S.CARRIERS}} for cls, (n, bad) in BY_CLASS.items()}
    assert sum(n for n, _ in BY_CLASS.values()) == COUNTS["inputs"]
    assert got["the two trees differ in kind"] == NEAR_A_LIMIT
    assert S.MEMORY_LIMIT not in {r[col] for r in T["probes"] for col in ("at_pin", "on_main")}


def test_no_scheme_answer_on_a_number_of_ten_digits_decides_more_than_the_flux_form():
    """What was looked for and not found: a WRONG verdict. Outside the control class, where a scheme carrier
    answers on an input with a number of ten digits or more in it, every named claim reads `UNKNOWN`, but for
    `conservative`, which may read `VERIFIED`: the update is in flux form whatever the flux is."""
    import re

    seen = 0
    for r in T["probes"]:
        if r["class"] != S.CONTROL and r["carrier"].startswith("scheme") and re.search(r"[0-9]{10}", r["input"]):
            for col in ("at_pin", "on_main"):
                if S.kind(r[col]) == "answer":
                    got = dict(part.split("=") for part in r[col].removeprefix("answer: ").split())
                    assert got.pop("conservative") in ("VERIFIED", "UNKNOWN") and set(got.values()) == {"UNKNOWN"}, r
                    seen += 1
    assert seen == 74


# ---------------------------------------------------------------- (ii) a small fixed subset, run now

# (class, input, carrier): four that answer or refuse at once and four that wait for the limit, each far from it
SUBSET = [
    (S.CONTROL, "x^2/2", FLUX),
    (TOWER, "9^9^9", PARSE),
    (POWER, "0^(-1000000000)", NUMERICAL),
    (RATIONAL, "x^(1/1000000000)", FLUX),
    (LITERAL, "70e7408073140154", PARSE),
    (NEGATIVE, "1e-999999999", PARAM),
    (EXPONENT, "x^1e999999999", PARSE),
    (POWER, "x^1000000000", FLUX),
]


def test_a_small_fixed_subset_gives_today_what_the_table_says():
    """Slow on purpose (see the module docstring): 8 probes on this tree, at most 10 s each after the import,
    one at a time. The outcome is compared as a string. Of the function on the stack only the file (the
    innermost frame of a loop depends on the instant of the dump). For `no answer` and `memory limit` the file
    is compared only when the probe gave one: that `at` comes from a faulthandler dump shortly before the
    limit, and on another machine (CI) it came back empty (no frame of physverify/ in the dump) while the
    outcome was the same. For an `exception` the file is always compared (it comes from the traceback)."""
    assert len(SUBSET) == 8 and all(k in ROWS for k in SUBSET)
    assert [S.kind(ROWS[k]["on_main"]) for k in SUBSET] == ["answer", "refusal", "answer", "answer"] + [S.NO_ANSWER] * 4
    for k in SUBSET:
        got = S.probe(ROOT, k[2], k[1])
        assert got["outcome"] == ROWS[k]["on_main"], (k, got)
        if S.kind(got["outcome"]) in (S.NO_ANSWER, S.MEMORY_LIMIT) and not got["at"]:
            continue
        assert got["at"].split(":")[0] == ROWS[k]["at"]["on_main"].split(":")[0], (k, got)


# ---------------------------------------------------------------- (iii) the root causes, one strict xfail each

def _answers(carrier: str, text: str) -> None:
    """The right behaviour: an answer or a refusal within the limits."""
    got = S.probe(ROOT, carrier, text)
    assert S.kind(got["outcome"]) in ("answer", "refusal"), got


def _stack(cls: str, text: str, carrier: str) -> tuple[str, str]:
    r = ROWS[cls, text, carrier]
    return S.kind(r["on_main"]), r["at"]["on_main"]


def test_the_table_names_the_functions_of_each_root_cause():
    """The rows the reasons below rest on (no probe here: the table as committed)."""
    # 1. Fraction(text) on a literal, whatever its exponent: three places
    assert _stack(LITERAL, "70e7408073140154", PARSE) == (S.NO_ANSWER, "physverify/expr.py:atom")
    assert _stack(EXPONENT, "x^1e999999999", PARSE) == (S.NO_ANSWER, "physverify/expr.py:_exponent")
    assert _stack(LITERAL, "1e999999999", PARAM) == (S.NO_ANSWER, "physverify/schemes/__init__.py:undefined")
    # 2. an integer power carried out whatever the exponent: one place per carrier
    assert _stack(POWER, "x^1000000000", FLUX)[1].startswith("physverify/defined.py:")          # _pow and its _mul
    assert _stack(POWER, "x^1000000000", LAW) == (S.NO_ANSWER, "physverify/tools/algebra.py:node")
    assert _stack(POWER, "2^1000000000", EOM) == (S.NO_ANSWER, "physverify/tools/eulerlagrange.py:qeval")
    # 3. an exact expansion without a budget
    assert _stack(EXPANSION, "(1+x)^200*(1-x)^200", FLUX)[1].startswith("physverify/schemes/poly.py:")
    assert _stack(POWER, "(1+x)^3000", FLUX) == (S.NO_ANSWER, "physverify/defined.py:_mul")
    # 4. a number too long to print
    assert _stack(LITERAL, "1e100000", FLUX) == ("exception", "physverify/schemes/poly.py:show")
    assert _stack(LITERAL, "1e100000", LAW) == ("exception", "physverify/expr.py:to_str")
    assert _stack(LITERAL, "1e100000", LAGRANGIAN) == ("exception", "physverify/expr.py:_lean_rat")
    assert _stack(POWER, "x^100000", FLUX) == ("exception", "physverify/schemes/checks.py:consistency")
    assert all("Exceeds the limit (4300 digits)" in ROWS[LITERAL, "1e100000", c]["on_main"] for c in (FLUX, LAW, LAGRANGIAN))
    # 5. min, max and minmod nested
    deep = "max(" * 11 + "x" + ",1)" * 11
    assert _stack(NESTING, deep, FLUX) == (S.NO_ANSWER, "physverify/schemes/poly.py:_key")
    assert _stack(NESTING, deep, LAGRANGIAN)[1] == "physverify/expr.py:simplify"
    assert _stack(NESTING, "minmod(" * 7 + "x" + ",1)" * 7, DYNAMICS) == (S.NO_ANSWER, "physverify/expr.py:variables")
    # 6. an exception of the numeric library that nothing catches
    tower = "exp(" * 8 + "1000" + ")" * 8
    assert _stack(FUNCTION, tower, EOM) == ("exception", "physverify/tools/eulerlagrange.py:neval")
    assert "OverflowError" in ROWS[FUNCTION, tower, EOM]["on_main"]


_NOT_FIXED = ("Not fixed here: a key path of the measured Lean store; the fix goes with the next real Lean "
              "measurement. docs/no_answer_sweep.json has the rows.")


@pytest.mark.xfail(strict=True, reason=(
    "Root cause 1, the places other than the parser's atom: a decimal literal is converted with Fraction(text), "
    "which computes 10**exponent exactly whatever the exponent. `physverify.expr._Parser._exponent` does it for "
    "an exponent (x^1e999999999) and `physverify.schemes.undefined` (and `expressions`) for a value under "
    "`params`. The parser's atom (`_Parser.atom`) is the same root cause and has its own strict xfail, "
    "tests/test_division_by_zero.py::test_a_number_with_a_huge_exponent_gets_an_answer_from_the_parser. " + _NOT_FIXED))
@pytest.mark.parametrize("carrier, text", [(PARSE, "x^1e999999999"), (PARAM, "1e999999999")],
                         ids=["expr._Parser._exponent", "schemes.undefined"])
def test_a_literal_with_a_huge_exponent_gets_an_answer_wherever_it_is_read(carrier, text):
    _answers(carrier, text)


@pytest.mark.xfail(strict=True, reason=(
    "Root cause 2: an integer power is carried out whatever its exponent. In a scheme spec the first to meet "
    "it is `physverify.defined._pow` (k multiplications; LIMIT bounds the monomials, not k), then "
    "`physverify.schemes.poly.power`; in a theory with data `physverify.tools.algebra` (`node`: l ** n exactly); "
    "in a claim `physverify.tools.eulerlagrange.qeval`. " + _NOT_FIXED))
def test_a_power_with_a_huge_integer_exponent_gets_an_answer():
    _answers(FLUX, "x^1000000000")


@pytest.mark.xfail(strict=True, reason=(
    "Root cause 3: an exact expansion has no budget of time or size. `physverify.schemes.poly.mul` (under "
    "`power` and `from_expr`) and `physverify.defined._mul` (under `_pow`) multiply out whatever is written: "
    "(1+x)^3000 as a flux gives no answer in 150 s, (1+x)^300 answers after about 20 s on the machine of the "
    "sweep. " + _NOT_FIXED))
def test_a_product_whose_expansion_is_large_gets_an_answer():
    _answers(FLUX, "(1+x)^3000")


@pytest.mark.xfail(strict=True, reason=(
    "Root cause 4: a number of more than 4300 digits cannot be printed (the language raises a ValueError: "
    "`sys.set_int_max_str_digits`), and what prints numbers does not expect it: `physverify.schemes.poly.show`, "
    "`physverify.expr.to_str`, `physverify.expr._lean_rat`, the detail string of "
    "`physverify.schemes.checks.consistency`. The ValueError leaves `physverify.schemes.check` (and the theory "
    "and claim judges) uncaught; from the command lines it is a traceback and exit code 1, which is also the "
    "code of a refuted claim. " + _NOT_FIXED))
def test_a_number_too_long_to_print_gets_an_answer():
    _answers(FLUX, "1e100000")


@pytest.mark.xfail(strict=True, reason=(
    "Root cause 5: min, max and minmod nested. `physverify.expr.piecewise` writes each argument several times "
    "(max twice, minmod eight times), so the tree grows as a power of the depth, and the walks that do not "
    "share subtrees pay for it (`expr.simplify`, `expr.substitute`, `expr.variables`, `expr.to_str`); in a "
    "scheme the sign cells of `physverify.schemes.poly` double with every absolute value (`_key` on the stack). "
    "max nested 11 deep is 78 characters. " + _NOT_FIXED))
def test_min_and_max_nested_deep_get_an_answer():
    _answers(FLUX, "max(" * 11 + "x" + ",1)" * 11)


@pytest.mark.xfail(strict=True, raises=OverflowError, reason=(
    "Root cause 6: `physverify.tools.eulerlagrange.neval` evaluates exp of a huge number with the numeric "
    "library, whose OverflowError ('too many digits in integer') nothing catches: "
    "`physverify.claims.check_claim` raises it for an equation of motion with exp nested 8 deep on 1000. "
    "No hang, so this one is asked in the test's own process. " + _NOT_FIXED))
def test_an_overflow_of_the_numeric_library_is_not_an_uncaught_exception(tmp_path):
    from physverify import claims

    doc = json.loads((ROOT / S.CLAIM).read_text())
    doc["eom"][0]["rhs"] = "exp(" * 8 + "1000" + ")" * 8
    (tmp_path / "claim.json").write_text(json.dumps(doc))
    assert claims.check_claim(tmp_path / "claim.json")[1].verdict in ("VERIFIED", "REFUTED", "UNKNOWN")


def test_the_existing_xfail_of_the_parser_is_still_there():
    """Root cause 1 at `_Parser.atom` is pinned in tests/test_division_by_zero.py and not duplicated here."""
    text = (ROOT / "tests/test_division_by_zero.py").read_text()
    at = text.index("def test_a_number_with_a_huge_exponent_gets_an_answer_from_the_parser")
    assert "@pytest.mark.xfail(strict=True" in text[at - 600:at] and "70e7408073140154" in text[at:at + 900]

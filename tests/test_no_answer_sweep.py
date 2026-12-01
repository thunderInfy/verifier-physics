"""The no-answer sweep: tools/no_answer_sweep.py and its table docs/no_answer_sweep.json.

A short expression string can make the checker give NO verdict: no answer within the time, a death at the
memory limit, or an exception that is no refusal. That is not a wrong verdict; a caller without a time limit
waits for ever. The table records, for 67 inputs in 9 classes on 8 carriers, what the pin of the later readings
and the tree it was written from give, each probe in its own subprocess with a 10 s and a 2 GB limit.

docs/no_answer_sweep.json is the record before the key-path batch and is not rewritten. The batch bounds the
checker (physverify/limits.py, the bounds fixed by the team); the sweep on the working tree after it is
benchmark/differential/fix1/no_answer_after.json (AFTER). The six root causes had one strict xfail each; their
marks are removed, the tests pass. One family was still without an answer (minmod nested 7 deep, inside the depth
bound 8); since the walks share repeated subtrees it gets one (no_answer_after_nesting.json, section (v)), and its
strict xfail mark is removed.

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
AFTER_TABLE = ROOT / "benchmark" / "differential" / "fix1" / "no_answer_after.json"
AFTER = json.loads(AFTER_TABLE.read_text())
AROWS = {(r["class"], r["input"], r["carrier"]): r for r in AFTER["probes"]}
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
    # the working tree since the key-path batch (AFTER): the four that waited for the limit are refused
    assert [S.kind(AROWS[k]["on_main"]) for k in SUBSET] == ["answer", "refusal", "answer", "answer"] + ["refusal"] * 4
    for k in SUBSET:
        got = S.probe(ROOT, k[2], k[1])
        assert got["outcome"] == AROWS[k]["on_main"], (k, got)
        if S.kind(got["outcome"]) in (S.NO_ANSWER, S.MEMORY_LIMIT) and not got["at"]:
            continue
        assert got["at"].split(":")[0] == AROWS[k]["at"]["on_main"].split(":")[0], (k, got)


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


# Root causes 1 to 6 (the rows above): each test below was a strict xfail up to the key-path batch, which bounds
# the checker (physverify/limits.py); the marks are removed and each now passes.

@pytest.mark.parametrize("carrier, text", [(PARSE, "x^1e999999999"), (PARAM, "1e999999999")],
                         ids=["expr._Parser._exponent", "schemes.undefined"])
def test_a_literal_with_a_huge_exponent_gets_an_answer_wherever_it_is_read(carrier, text):
    _answers(carrier, text)


def test_a_power_with_a_huge_integer_exponent_gets_an_answer():
    _answers(FLUX, "x^1000000000")


def test_a_product_whose_expansion_is_large_gets_an_answer():
    _answers(FLUX, "(1+x)^3000")


def test_a_number_too_long_to_print_gets_an_answer():
    _answers(FLUX, "1e100000")


def test_min_and_max_nested_deep_get_an_answer():
    _answers(FLUX, "max(" * 11 + "x" + ",1)" * 11)


def test_an_overflow_of_the_numeric_library_is_not_an_uncaught_exception(tmp_path):
    from physverify import claims

    doc = json.loads((ROOT / S.CLAIM).read_text())
    doc["eom"][0]["rhs"] = "exp(" * 8 + "1000" + ")" * 8
    (tmp_path / "claim.json").write_text(json.dumps(doc))
    assert claims.check_claim(tmp_path / "claim.json")[1].verdict in ("VERIFIED", "REFUTED", "UNKNOWN")


def test_the_test_of_the_parser_is_still_there_and_no_longer_an_xfail():
    """Root cause 1 at `_Parser.atom` is tested in tests/test_division_by_zero.py and not duplicated here; its
    strict xfail mark was removed with the key-path batch."""
    text = (ROOT / "tests/test_division_by_zero.py").read_text()
    at = text.index("def test_a_number_with_a_huge_exponent_gets_an_answer_from_the_parser")
    assert "@pytest.mark.xfail" not in text[at - 600:at] and "70e7408073140154" in text[at:at + 900]


# ---------------------------------------------------------------- (iv) bar (f) of the key-path batch, on AFTER

# the probes with no verdict on the working tree after the batch: minmod nested 7 deep (inside
# limits.MAX_PIECEWISE_DEPTH = 8). `expr.piecewise` writes each argument of minmod eight times, so the tree has
# about 8^7 nodes and the walks that do not share subtrees (`expr.substitute`, `expr.variables`, `poly.show`) run
# out of time. Not fixed: the depth bound is the team's, and sharing subtrees is a change of its own.
MINMOD7 = "minmod(" * 7 + "x" + ",1)" * 7
MINMOD_TREE = "minmod(minmod(minmod(x,1),minmod(x,2)),minmod(minmod(x,3),minmod(x,4)))"
STILL_NO_VERDICT = sorted([(NESTING, MINMOD7, c) for c in (FLUX, NUMERICAL, LAGRANGIAN, EOM)]
                          + [(NESTING, MINMOD_TREE, c) for c in (FLUX, NUMERICAL, LAGRANGIAN)])


def test_bar_f_every_other_probe_gets_an_answer_or_a_refusal_on_the_working_tree():
    """PREREG_FIX1.md (f): every probe gets a verdict or a refusal within 10 s. Met for every probe but those
    of STILL_NO_VERDICT. The table is the same rows as the record (same classes, inputs, carriers)."""
    assert [(r["class"], r["input"], r["carrier"]) for r in AFTER["probes"]] == list(ROWS)
    assert AFTER["pin"] == T["pin"] and AFTER["limits"] == T["limits"]
    bad = sorted(k for k, r in AROWS.items() if S.kind(r["on_main"]) not in ("answer", "refusal"))
    assert bad == STILL_NO_VERDICT
    # no answer in the time, or (the nested tree on the Lagrangian) the process dies on its stack: either is no verdict
    assert all(S.kind(AROWS[k]["on_main"]) in NO_VERDICT for k in bad)


# ---------------------------------------------------------------- (v) after the walks share subtrees

# benchmark/differential/fix1/no_answer_after_nesting.json: the sweep again, after the walks of the checker share
# repeated subtrees (expr, schemes/poly, defined, units, tools/eulerlagrange), a Lean term past
# limits.MAX_LEAN_TERM_CHARS is refused and a sign-cell split past checks.MAX_SIGN_CELLS is undecided, with
# limits.MAX_PIECEWISE_DEPTH = 7 (benchmark/differential/fix1/nesting_after.json). Its pin column is the one of
# no_answer_after.json (the pin's code is the same), carried into the sweep's state file; the working tree's
# column was probed.
NESTING_TABLE = ROOT / "benchmark" / "differential" / "fix1" / "no_answer_after_nesting.json"


def test_after_the_shared_walks_every_probe_gets_an_answer_or_a_refusal_on_the_working_tree():
    """PREREG_FIX1.md (f), now met for every probe: STILL_NO_VERDICT answers or is refused."""
    t = json.loads(NESTING_TABLE.read_text())
    assert [(r["class"], r["input"], r["carrier"]) for r in t["probes"]] == list(AROWS)
    assert t["pin"] == AFTER["pin"] and t["limits"] == AFTER["limits"]
    assert all(r["at_pin"] == AROWS[r["class"], r["input"], r["carrier"]]["at_pin"] for r in t["probes"])
    assert [r for r in t["probes"] if S.kind(r["on_main"]) not in ("answer", "refusal")] == []
    # every probe that had an answer or a refusal before has the same one now, except in the nesting class (the
    # depth bound's message says 7, a Lean term is refused) and one probe that main moved before this change (the
    # partial-domain amendment of 2026-12-01: `conservative` UNKNOWN -> MALFORMED; the same on main's tree)
    moved = [(r["class"], r["input"], r["carrier"]) for r in t["probes"]
             if S.kind(AROWS[r["class"], r["input"], r["carrier"]]["on_main"]) in ("answer", "refusal")
             and AROWS[r["class"], r["input"], r["carrier"]]["on_main"] != r["on_main"]]
    assert [k for k in moved if k[0] != NESTING] == [(RATIONAL, "x^(-1000000001/2)", FLUX)]


def test_minmod_nested_seven_deep_gets_an_answer():
    """Was a strict xfail (bar (f) of the key-path batch not met for this family): minmod nested 7 deep, inside
    the depth bound, gave no answer within 10 s. About 7.5 s as a numerical flux on the VM of the measurement."""
    _answers(FLUX, MINMOD7)


def test_the_balanced_minmod_tree_gets_an_answer_as_a_numerical_flux():
    _answers(NUMERICAL, MINMOD_TREE)

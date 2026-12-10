"""The stage 3 tie rule (prereg addendum (t) item (1); physverify/literal_expr.py, TIE MODE, decisions T1-T7): one
test per clause, plus both readers in tie mode and the mode-off guarantee."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from physverify import identify, imex_box, imex_box_recheck, literal_expr as le

ROOT = Path(__file__).resolve().parents[1]
Z2 = [["0", "0"], ["0", "0"]]


def tab(literals=None, AE=None, bE=None, AI=None, bI=None, **kw):
    return le.Tables(literals or {}, AE or [["0", "0"], ["1/2", "0"]], bE or ["1/2", "1/2"],
                     AI or [["1/4", "0"], ["1/2", "1/4"]], bI or ["1/2", "1/2"], tie="text", **kw)


def tie(literals=None, AE=None, bE=None, AI=None, bI=None, **kw):
    return le.tie_text(literals or {}, AE or [["0", "0"], ["1/2", "0"]], bE or ["1/2", "1/2"],
                       AI or [["1/4", "0"], ["1/2", "1/4"]], bI or ["1/2", "1/2"], **kw)


# ---------------------------------------------------------------- (t)(1) the normalised text

@pytest.mark.parametrize("a, b", [
    ("0.5", "0.50"), ("0.5", "0.500000"), ("+0.5", "0.5"), ("5.0e-1", "0.5"), ("5e-1", "0.5"), ("0.05E1", "0.5"),
    ("1_000.5", "1000.5"), ("1.000_0", "1.0"), ("1.0", "1.00"), ("1.5e2", "150.0"), ("-0.5", "0.5"),
])
def test_normalised_text_equal(a, b):
    assert le.normalised_text(a)[1] == le.normalised_text(b)[1]


@pytest.mark.parametrize("a, b", [
    ("0.5", "0.49999999999999999"), ("0.5", "0.51"), ("0.5", "00.5"), ("1.0", "10.0"), ("0.05", "0.5"),
])
def test_normalised_text_not_equal(a, b):
    """Numerically equal but textually different ("00.5") is NOT the same text; no value is computed."""
    assert le.normalised_text(a)[1] != le.normalised_text(b)[1]


def test_normalised_text_sign_is_kept_apart():
    assert le.normalised_text("-0.50") == (-1, "0.5")
    assert le.normalised_text("+0.50") == (1, "0.5")
    assert le.normalised_text("0.0") == (1, "0")


@pytest.mark.parametrize("text", ["1f0", "0.5f0", "-0.5f0", "1.5F-3"])
def test_float32_refused(text):
    with pytest.raises(le.Refused, match="Float32"):
        le.normalised_text(text)


@pytest.mark.parametrize("text", ["5", "abc", "", ".5", "5.", "1__0.5", "0x10"])
def test_not_a_decimal_refused(text):
    with pytest.raises(le.Refused):
        le.normalised_text(text)


# ---------------------------------------------------------------- (t)(1) the tie

def test_identical_unnamed_strings_are_one_variable():
    t = tab(AE=[["0", "0"], ["0.3", "0"]], bE=["0.3", "0.7"])
    assert list(t.variables) == ["A_E_2_1", "b_E_2"]
    assert t.variables["A_E_2_1"]["literal"] == "0.3"
    assert t.trees["b_E[1]"] == ("var", "A_E_2_1")


def test_mode_off_keeps_identical_strings_apart():
    t = le.Tables({}, [["0", "0"], ["0.3", "0"]], ["0.3", "0.7"], [["1/4", "0"], ["1/2", "1/4"]], ["1/2", "1/2"])
    assert list(t.variables) == ["A_E[2][1]", "b_E[1]", "b_E[2]"]
    assert t.tie is None


def test_trailing_zeros_tie():
    t = tab(AE=[["0", "0"], ["0.5", "0"]], bE=["0.50", "0.5"])
    assert len(t.variables) == 1
    (v,) = t.variables
    assert t.variables[v]["literal"] == "0.50"           # T5: the longest printing (the boxes' intersection)
    assert [m["text"] for m in t.tie["classes"][v]] == ["0.5", "0.50", "0.5"]


def test_numerically_equal_textually_different_not_tied():
    t = tab(AE=[["0", "0"], ["0.5", "0"]], bE=["00.5", "0.49999999999999999"])
    assert len(t.variables) == 3


def test_sign_only_negative_occurrence():
    """A key where only -0.5 occurs: one variable of the unsigned text, the entry reads -v."""
    t = tab(AE=[["0", "0"], ["-0.5", "0"]])
    assert list(t.variables) == ["A_E_2_1"]
    assert t.variables["A_E_2_1"]["literal"] == "0.5"
    assert t.trees["A_E[2][1]"] == ("neg", ("var", "A_E_2_1"))
    assert t.tie["classes"]["A_E_2_1"] == [{"position": "A_E[2][1]", "literal": None, "text": "-0.5", "sign": "-"}]


def test_sign_fold_minus_and_trailing_zero():
    """-0.5 and 0.50 in one key: ONE variable (not two plus an equality), read as -v and v."""
    t = tab(AE=[["0", "0"], ["-0.5", "0"]], bE=["0.50", "1/2"])
    assert len(t.variables) == 1
    (v,) = t.variables
    assert v == "A_E_2_1" and t.variables[v]["literal"] == "0.50"
    assert t.trees["A_E[2][1]"] == ("neg", ("var", v))
    assert t.trees["b_E[1]"] == ("var", v)
    assert [m["sign"] for m in t.tie["classes"][v]] == ["-", "+"]
    assert [n for n, d in t.variables.items() if d["literal"].lstrip("-") in ("0.5", "0.50")] == [v]


def test_sign_fold_inside_expressions():
    t = tab(AE=[["0", "0"], ["2*-0.5", "0"]], bE=["1 - 0.5", "--0.5"])
    assert len(t.variables) == 1
    (v,) = t.variables
    assert [m["sign"] for m in t.tie["classes"][v]] == ["-", "+", "-"]
    assert t.trees["A_E[2][1]"] == ("mul", ("num", 2), ("neg", ("var", v)))
    assert t.trees["b_E[2]"] == ("neg", ("neg", ("var", v)))


def test_minus_before_power_is_not_a_sign():
    t = tab(AE=[["0", "0"], ["-0.5^2", "0"]], bE=["0.5", "1/2"])
    (v,) = t.variables
    assert [m["sign"] for m in t.tie["classes"][v]] == ["+", "+"]


def test_named_literals_unchanged():
    """A literal bound to a name stays its own variable, also when its text equals an unnamed one's."""
    t = tab({"x": "0.5", "y": "0.5"}, AE=[["0", "0"], ["x", "0"]], bE=["y", "0.5"])
    assert list(t.variables) == ["x", "y", "b_E_2"]
    assert set(t.tie["classes"]) == {"b_E_2"}


def test_named_zero_stays_a_variable_in_reading_b():
    """A NAMED literal printed 0 is outside the tie; reading (b)'s _NAMED_ZERO switch keeps it a variable."""
    tv = tie({"z": "0.0"}, AI=[["z", "0"], ["1/2", "1/4"]], unnamed=[])
    assert tv["literals"] == {"z": "0.0"} and tv["classes"] == {}
    names = [n for n, _t in identify.variable_list(tv["literals"], tv["A_E"], tv["b_E"], tv["A_I"], tv["b_I"])]
    assert names == ["z"]


def test_unnamed_listed_names_tie():
    """Listed names flagged as unnamed source literals (the stage 2 inputs' named: false) tie by their text."""
    lits = {"a": "0.3", "b": "0.30", "c": "0.3"}
    t = tab(lits, AE=[["0", "0"], ["a", "0"]], bE=["-b", "c"], unnamed=["a", "b"])
    assert list(t.variables) == ["a", "c"]                 # c is a named literal: not tied
    assert t.tie["literals"] == {"a": "0.30", "c": "0.3"}
    assert [(m["literal"], m["sign"]) for m in t.tie["classes"]["a"]] == [("a", "+"), ("b", "-")]
    assert t.trees["b_E[1]"] == ("neg", ("var", "a"))


def test_unnamed_listed_name_with_negative_text():
    t = tab({"a": "-0.3", "b": "0.3"}, AE=[["0", "0"], ["a", "0"]], bE=["b", "-a"], unnamed=["a", "b"])
    assert list(t.variables) == ["a"] and t.variables["a"]["literal"] == "0.3"
    assert t.trees["A_E[2][1]"] == ("neg", ("var", "a"))
    assert t.trees["b_E[2]"] == ("neg", ("neg", ("var", "a")))
    # a's own sign times the unary minus before it; listed order (a's uses first, then b's)
    assert [(m["position"], m["sign"]) for m in t.tie["classes"]["a"]] == [("A_E[2][1]", "-"), ("b_E[2]", "+"),
                                                                           ("b_E[1]", "+")]


def test_unnamed_must_be_listed():
    with pytest.raises(le.Refused, match="not a listed literal"):
        tie({"a": "0.3"}, unnamed=["q"])


def test_ties_never_cross_keys():
    k1 = tie(AE=[["0", "0"], ["0.3", "0"]])
    k2 = tie(AE=[["0", "0"], ["0.3", "0"]], bE=["0.3", "1/2"])
    assert list(k1["classes"]) == ["A_E_2_1"] and len(k1["classes"]["A_E_2_1"]) == 1
    assert list(k2["classes"]) == ["A_E_2_1"] and len(k2["classes"]["A_E_2_1"]) == 2


def test_naming_first_occurrence_d3_order():
    t = tab({"A_E_2_1": "0.9"}, AE=[["0", "0"], ["A_E_2_1 + 0.1*0.2", "0"]], bE=["0.2", "0.1"],
            AI=[["0.4", "0"], ["1/2", "0.4"]])
    # listed first, then leaves in table order (A_E, b_E, A_I, b_I), each named after its first position
    assert list(t.variables) == ["A_E_2_1", "A_E_2_1_k1", "A_E_2_1_k2", "A_I_1_1"]
    assert [m["position"] for m in t.tie["classes"]["A_E_2_1_k2"]] == ["A_E[2][1]#2", "b_E[1]"]
    assert t.variables["A_E_2_1"]["literal"] == "0.9"


def test_alias_collision_gets_suffix():
    t = tab({"A_E_2_1": "0.9"}, AE=[["0", "0"], ["0.1", "0"]], bE=["A_E_2_1", "1/2"])
    assert list(t.variables) == ["A_E_2_1", "A_E_2_1_t"]


def test_structural_leaf_stays_structural():
    t = tab(AI=[["0.0", "0"], ["0.0", "1/4"]])
    assert t.tie["A_I"][0][0] == "0.0"                    # not rewritten
    assert [c[6] for c in t.cells if c[3] == "A_I[1][1]"] == [True]
    assert list(t.variables) == ["A_I_2_1"]               # the lower one is a variable


@pytest.mark.parametrize("entry", ["5.0e-1", "1_000.5", "0.5f0", "1f0"])
def test_exponent_underscore_float32_entries_refused(entry):
    """D9 is kept in tie mode: these forms never reach the tie (see literal_expr T2)."""
    with pytest.raises(le.Refused):
        tab(AE=[["0", "0"], [entry, "0"]])
    with pytest.raises(le.Refused):
        tab({"a": entry}, AE=[["0", "0"], ["a", "0"]], unnamed=["a"])


def test_unknown_mode_refused():
    with pytest.raises(le.Refused, match="tie mode"):
        tie(mode="value")


def test_view_reads_back_to_the_same_values():
    """T6: the printed cells are read back to the same polynomial (values at the printed literals)."""
    AE = [["0", "0"], ["-(0.5 - 1/3)^2 * 2", "0"]]
    t = tab(AE=AE, bE=["0.5/3", "0.5"])
    plain = le.Tables({}, AE, ["0.5/3", "0.5"], [["1/4", "0"], ["1/2", "1/4"]], ["1/2", "1/2"])
    plain_lits = {n: d["literal"] for n, d in plain.variables.items()}
    assert len(t.variables) == 1 and len(plain.variables) == 3
    for w in plain.trees:
        assert le.value(t.trees[w], t.tie["literals"]) == le.value(plain.trees[w], plain_lits)


# ---------------------------------------------------------------- the readers in tie mode

PAIR = dict(literals={"g": "0.5"}, AE=[["0", "0"], ["0.5", "0"]], bE=["0.50", "-0.5 + 1"],
            AI=[["g", "0"], ["0.5", "g"]], bI=["1/2", "1/2"])


def test_reading_a_tie_certificate_rechecks():
    a = imex_box.imex_order_box_lit(PAIR["literals"], PAIR["AE"], PAIR["bE"], PAIR["AI"], PAIR["bI"], 1, tie="text")
    c = a["certificate"]
    assert a["n"] == 2                                     # g, and the one tied 0.5
    assert c["tie"]["tag"] == "[tie:text]" and list(c["tie"]["classes"]) == ["A_E_2_1"]
    assert c["input"]["literals"] == {"g": "0.5", "A_E_2_1": "0.50"}
    assert c["tie"]["source_input"]["b_E"] == PAIR["bE"]
    assert a["text"].endswith("[tie:text]") and "[T]" not in a["text"]
    assert imex_box_recheck.recheck(a) == (True, "")
    off = imex_box.imex_order_box_lit(PAIR["literals"], PAIR["AE"], PAIR["bE"], PAIR["AI"], PAIR["bI"], 1)
    assert off["n"] == 5 and "tie" not in off and "tie" not in off["certificate"]


def test_reading_b_tie_certificate():
    b = identify.decide_imex_b(PAIR["literals"], PAIR["AE"], PAIR["bE"], PAIR["AI"], PAIR["bI"], 1, tie="text")
    assert b["tie"]["tag"] == "[tie:text]" and b["certificate"]["tie"]["classes"] == b["tie"]["classes"]
    assert b["certificate"]["n_variables"] == 2
    assert b["text"].endswith("[tie:text]") and "[T]" not in b["text"]
    off = identify.decide_imex_b(PAIR["literals"], PAIR["AE"], PAIR["bE"], PAIR["AI"], PAIR["bI"], 1)
    assert off["certificate"]["n_variables"] == 5 and "tie" not in off


def test_reading_refusal_in_tie_mode():
    a = imex_box.imex_order_box_lit({}, [["0", "0"], ["0.5f0", "0"]], ["1/2", "1/2"], Z2, ["1/2", "1/2"], 1,
                                    tie="text")
    assert a["refused"] and a["verdict"] == "UNKNOWN" and "refused" in a["tie"]
    b = identify.decide_imex_b({}, [["0", "0"], ["0.5f0", "0"]], ["1/2", "1/2"], Z2, ["1/2", "1/2"], 1, tie="text")
    assert b["verdict"] == "UNKNOWN" and b["reason"].startswith("input:")


def test_inputs_hold_no_exponent_float32_or_digit_underscore_literal():
    """(t)(1)'s statement about the stage 2 inputs: only the trailing-zero and sign clauses can apply."""
    doc = json.loads((ROOT / "benchmark/imex_s2/out/INPUTS.json").read_text(encoding="utf-8"))
    for k in doc["keys"]:
        lit = k.get("literal")
        if not lit:
            continue
        cells = [x for A in (lit["A_E"], lit["A_I"]) for r in A for x in r] + lit["b_E"] + lit["b_I"]
        for txt in list(lit["literals"].values()) + [x for x in cells if isinstance(x, str)]:
            for tok in re.findall(r"(?<!\w)[0-9][0-9_.eEfF+-]*", txt):
                assert "_" not in tok and not any(ch in tok for ch in "eEfF"), (k["key"], txt)

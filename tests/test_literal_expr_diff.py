"""Differential test of the two readers of the literal-variable entry language (IMEX stage 2, addendum (c) item 3):
reading (a)'s imex_box.LitProblem and reading (b)'s identify._Parser, fed the same tables.

Per input we compare
  (a) accept / refuse of the whole table (for (b): identify._Parser.parse raising NotLiteral, or a division by zero
      when the entry is evaluated, which decide_imex_b reports as UNKNOWN('input: ...'));
  (b) the box variables, in each reader's own order, as [name, printed literal text] (named literals and unnamed
      inline literals);
  (c) the exact value of every cell at a few rational points. A variable with printed text v takes the value
      v * (1 + t), t a rational fixed per variable key (the name for a named literal; (entry, k), the k-th unnamed
      literal of the entry from the left, otherwise) and per point. So a literal "-0.5" read as one variable and
      the same text read as minus the variable "0.5" get the same value; reading (a)'s cells are its expanded
      polynomials (imex_box's tabs, structural zeros {} = 0), reading (b)'s its trees evaluated over Q.

Inputs: every literal-variable table of benchmark/imex_s2/out/INPUTS.json (whole tables, with the key's literals) and
the targeted entries of CASES, each placed alone in a cell of a fixed exact 2-stage pair at the cells listed in
POSITIONS (below the diagonal, on the diagonal of A_I, above the diagonal of A_E, in b_E), plus the literal-dict
cases of LITERAL_CASES.

`python tests/test_literal_expr_diff.py` prints every difference (`--pin` prints KNOWN_DIFFERENCES). The test pins
the set of differences: KNOWN_DIFFERENCES maps each kind of difference to the inputs showing it; a new or vanished
difference fails the test.

THE DIFFERENCES AS THEY STAND (2026-12-09, before the two parsers are unified). None occurs in INPUTS.json: every
INPUTS table reads the same in both (names, printed texts, order, values). Values never differ where the variables
agree.
  D1  naming. A lone unnamed literal in an entry: (a) names it by the entry ("A_I[2][1]"), (b) "A_I[2][1]#1".
      Several in one entry: both "entry#k", k-th from the left.
  D2  sign. A minus written directly before a decimal ("-0.5", "2*-0.5", "+-0.5", "--0.5", "- 0.5",
      "1 - -0.5 - 1"): (a) one literal with printed text "-0.5"; (b) minus the literal "0.5". Same value, same box
      up to sign; the printed text (and so reading (b)'s identified number) differs. A minus before a power
      ("-0.5^2") is the minus of the power in both.
  D3  order. (a): listed literals used (listed order), then unnamed ones (A_E row-major, b_E, A_I, b_I); (b): by the
      first entry using the variable, within an entry by name string ("x*0.5*0.5": (b) puts A_I[2][1]#1, #2 before x).
  D4  structural zeros on or above the diagonal. (a): an entry whose VALUE at the printed literals is 0 ("0.5-0.5",
      "x-x", "0*x", "0*0.5") is an exact structural zero and gives no variable; (b): only a whole decimal zero
      ("0.000") or an integer 0 is; the others keep their variables.
  D5  A_E on or above the diagonal not 0 ("upE:*" rows of refuse(a)/accept(b)): (a) refuses the table; (b)'s parser
      reads it (decide_imex_b leaves the check to irk_imex.imex_order).
  D6  exponents. (a): any constant expression with an integer value 0..16 ("x^(1+1)", "x^(4/2)", "x^2^2" =
      x^(2^2)); (b): only an integer constant written as such (parentheses allowed), no cap ("x^17").
      Both refuse "x^-1", "x^0.5", "2^x", "x**2.0".
  D7  "x//2": (a) refuses; (b) exact division.
  D8  division by an expression holding a literal ("1/x", "x/x", "0.5/0.5"): (a) refuses (its reader expands
      polynomials; rational-function entries not implemented); (b) exact division in the field.
  D9  Python number syntax. "1_000", "0x10": (b) integers, (a) refuses. "1e-3", "1.5e2", ".5", "5.", "1.": (b)
      inline literals (identify_literal later refuses them: not d.ddd, so UNKNOWN), (a) refuses. "007": (a) 7,
      (b) refuses (Python syntax).
  D10 a newline inside an entry ("0.5\\n+0.5"): (a) whitespace, (b) refuses.
  D11 non-ASCII digits ("٣", "٠.٥"): (a) reads them as digits (re's \\d), (b) refuses.
  D12 the literals dict. (a) refuses a name that is not an NFKC identifier or is a keyword, and a text that is not a
      decimal d.ddd (text, not a float); (b)'s parser checks neither (a non-decimal text reaches identify_literal:
      UNKNOWN). (b) NFKC-normalises names in entries (Python identifiers), so "ℌ" matches a literal "H"; (a)
      refuses. A text " 0.25 ": (a) strips it, (b) keeps the spaces as the printed text.

AFTER THE UNIFICATION (physverify/literal_expr.py: one parser, one naming rule, one structure rule; the decision per
Dk is in its docstring). Both readers now read through literal_expr.Tables; the differences left, pinned below:
  "naming"            D1: reading (b) still names a lone unnamed literal "entry#1" (compatibility switch
                      identify._ALWAYS_INDEX, kept because existing stage 2 tests pin that name).
  "variables"         D4: reading (b) still keeps a NAMED literal printed 0 on or above the diagonal as a variable
                      (identify._NAMED_ZERO = False, pinned by the runner's STOP test #7).
  "refuse(a)/accept(b)" D8: a divisor holding a literal; by design (reading (a) expands polynomials only).
"""
from __future__ import annotations

import json
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from physverify import identify, imex_box  # noqa: E402
from physverify.rk_box import Unsupported, _peval  # noqa: E402

INPUTS = ROOT / "benchmark" / "imex_s2" / "out" / "INPUTS.json"
LITERALS = {"x": "0.25", "γ": "0.4358665215084590"}
BASE = {"A_E": [["0", "0"], ["1", "0"]], "b_E": ["1/2", "1/2"], "A_I": [["1/2", "0"], ["0", "1/2"]],
        "b_I": ["1/2", "1/2"]}
POSITIONS = {"low": ("A_I", 1, 0), "diag": ("A_I", 0, 0), "upE": ("A_E", 0, 1), "bE": ("b_E", 0, None)}
POINTS = 3

CASES = [
    # signs and powers
    "-0.5", "-0.5^2", "-0.5**2", "-(0.5)", "2*-0.5", "0.5**2", "0.5^2", "+0.5", "+-0.5", "--0.5", "- 0.5",
    "-x", "-x^2", "1 - -0.5 - 1", "0.25 + 0.25", "x*0.5*0.5", "2*(0.5+x)", "((x))",
    # exponents
    "x^-1", "x^(-1)", "x**-1", "x^0", "x^2", "x^16", "x^17", "x^(1+1)", "x^2^2", "x**2**2", "x^0.5", "2^x",
    "x**2.0", "x^(4/2)", "2^-1",
    # division
    "x//2", "x / 2", "11/18", "-5/6", "1/0", "x/0", "1/(1-1)", "0.5/0.5", "x/x", "1/x", "(1-γ)/2", "1/2*γ",
    # functions, implicit products, unknown names
    "sqrt(x)", "sqrt(2)", "abs(x)", "x(1)", "2x", "2 x", "x x", "0.5 0.5", "y", "True", "None", "lambda: 1",
    "x if x else x", "x%2", "x@x", "[x]", "x,", "()", "(x", "x)",
    # literal shapes
    "1", "-1", "0", "007", "1_000", "0x10", "1e-3", "1.5e2", ".5", "5.", "1.", "1.5j", "00.5", "0.50",
    # zeros
    "0.000", "-0.000", "0.5-0.5", "x-x", "0*x", "0*0.5",
    # whitespace, empty
    " 0.5 ", "\t0.5\n", "0.5\n+0.5", "", "   ",
    # unicode
    "γ", "γ^2", "ℌ", "٣", "٠.٥", "x²",
]
NON_STRING = [3, Fraction(1, 3), 0.5, True]
LITERAL_CASES = {
    "lit_exact_text": ({"x": "1/2"}, "x"),
    "lit_int_text": ({"x": "2"}, "x"),
    "lit_bad_name": ({"x": "0.25", "1y": "0.5"}, "x"),
    "lit_keyword": ({"x": "0.25", "if": "0.5"}, "x"),
    "lit_non_nfkc": ({"ℌ": "0.5"}, "ℌ"),
    "lit_nfkc_alias": ({"H": "0.5"}, "ℌ"),
    "lit_spaces": ({"x": " 0.25 "}, "x"),
    "lit_negative": ({"x": "-0.25"}, "x"),
    "lit_float": ({"x": 0.25}, "x"),
    "lit_unused": ({"x": "0.25", "z": "0.5"}, "x"),
    "lit_named_zero": ({"x": "0.25", "z": "0.000"}, "z"),
    "lit_named_zero_minus": ({"x": "0.25", "z": "0.000"}, "-z"),
}
LITERAL_CASES_DIAG = {                  # placed on the diagonal of A_I (POSITIONS["diag"])
    "diag_named_zero": ({"x": "0.25", "z": "0.000"}, "z"),
    "diag_named_zero_minus": ({"x": "0.25", "z": "0.000"}, "-z"),
    "diag_named_zero_sum": ({"x": "0.25", "z": "0.000"}, "z + z"),
}


# ---------------------------------------------------------------- inputs

def _table(cells: dict) -> dict:
    t = json.loads(json.dumps(BASE))
    for (tab, i, j), x in cells.items():
        if j is None:
            t[tab][i] = x
        else:
            t[tab][i][j] = x
    return t


def inputs() -> dict:
    """label -> (literals, table)."""
    out = {}
    doc = json.loads(INPUTS.read_text(encoding="utf-8"))
    for k in doc["keys"]:
        lit = k.get("literal")
        if lit is not None:
            out[f"INPUTS:{k['key']}"] = (lit["literals"], {t: lit[t] for t in ("A_E", "b_E", "A_I", "b_I")})
    for x in CASES + NON_STRING:
        for pos, cell in POSITIONS.items():
            out[f"{pos}:{x!r}"] = (LITERALS, _table({cell: x}))
    for label, (lits, x) in LITERAL_CASES.items():
        out[label] = (lits, _table({POSITIONS["low"]: x}))
    for label, (lits, x) in LITERAL_CASES_DIAG.items():
        out[label] = (lits, _table({POSITIONS["diag"]: x}))
    return out


def _cells(s):
    for tab in ("A_E", "b_E", "A_I", "b_I"):
        for i in range(s):
            if tab.startswith("A"):
                for j in range(s):
                    yield f"{tab}[{i + 1}][{j + 1}]", tab, i, j
            else:
                yield f"{tab}[{i + 1}]", tab, i, None


def _key(name: str, literals: dict):
    """The variable key: a named literal's name; for an unnamed one (entry, k), k-th from the left."""
    if name in literals:
        return name
    m = re.fullmatch(r"(.*?)(?:#(\d+))?", name)
    return (m[1], int(m[2] or 1))


def _t(key, point: int) -> Fraction:
    h = sum(ord(c) for c in repr(key))
    return Fraction(h % 97 + 1, 113) * (point + 1)


def _point_value(text, key, point):
    return Fraction(str(text).strip()) * (1 + _t(key, point))


# ---------------------------------------------------------------- the two readers

def read_a(literals: dict, t: dict) -> dict:
    """Reading (a)'s problem builder: refusal, variables, cell values (as imex_box expands them)."""
    try:
        prob = imex_box.LitProblem(literals, t["A_E"], t["b_E"], t["A_I"], t["b_I"], 1)
    except Unsupported as e:
        return {"refused": str(e)}
    variables = [[n, d["literal"]] for n, d in prob.variables.items()]
    s = prob.s
    values = []
    for point in range(POINTS):
        x = [_point_value(d["literal"], _key(n, literals), point) for n, d in prob.variables.items()]
        row = {}
        for w, tab, i, j in _cells(s):
            side = "E" if tab.endswith("E") else "I"
            P = prob.tabs[side][0][i][j] if j is not None else prob.tabs[side][1][i]
            row[w] = _peval(P, x)
        values.append(row)
    return {"refused": None, "variables": variables, "values": values}


def _ev(node, vals):
    k = node[0]
    if k == "c":
        return node[1]
    if k == "v":
        return vals[node[1]]
    if k == "neg":
        return -_ev(node[1], vals)
    if k == "pow":
        return _ev(node[1], vals) ** node[2]
    a, b = _ev(node[1], vals), _ev(node[2], vals)
    if k == "/":
        if b == 0:
            raise ZeroDivisionError
        return a / b
    return {"+": a + b, "-": a - b, "*": a * b}[k]


def read_b(literals: dict, t: dict) -> dict:
    """Reading (b)'s reader as decide_imex_b drives it: refusal, variables (decide_imex_b's order), cell values.
    (Before the unification this drove identify._Parser cell by cell, ordered by identify._order; both were
    decide_imex_b's reading then. Now decide_imex_b reads through identify._tables.)"""
    try:
        tab = identify._tables(literals, t["A_E"], t["b_E"], t["A_I"], t["b_I"])
    except identify.NotLiteral as e:
        return {"refused": str(e)}
    trees = {w: ("c", Fraction(0)) if st else identify._from_tree(tab.trees[w])
             for _n, _i, _j, w, _x, _t, st in tab.cells}
    used = list(tab.variables)
    texts = {n: d["literal"] for n, d in tab.variables.items()}
    variables = [[n, texts[n]] for n in used]
    values = []
    try:
        for point in range(POINTS):
            vals = {n: _point_value(texts[n], _key(n, literals), point) for n in used}
            values.append({w: _ev(tr, vals) for w, tr in trees.items()})
    except ZeroDivisionError:
        return {"refused": "division by 0 in an entry (decide_imex_b: UNKNOWN 'input: ...')"}
    except (ValueError, TypeError) as e:          # a printed text Fraction() cannot read (e.g. "1e-3" is fine)
        return {"refused": None, "variables": variables, "values": f"not evaluable: {e}"}
    return {"refused": None, "variables": variables, "values": values}


def compare(literals, t) -> list[str]:
    """The kinds of difference between the readers on one input (empty: they agree)."""
    a, b = read_a(literals, t), read_b(literals, t)
    if (a["refused"] is None) != (b["refused"] is None):
        return ["accept(a)/refuse(b)" if b["refused"] else "refuse(a)/accept(b)"]
    if a["refused"]:
        return []
    out = []
    ka = {_key(n, literals): str(x) for n, x in a["variables"]}
    kb = {_key(n, literals): str(x) for n, x in b["variables"]}
    if set(ka) != set(kb):
        out.append("variables")
    else:
        if [n for n, _ in a["variables"]] != [n for n, _ in b["variables"]]:
            same = sorted(n for n, _ in a["variables"]) == sorted(n for n, _ in b["variables"])
            out.append("order" if same else "naming")
        if ka != kb:
            out.append("texts")
    if not (isinstance(b["values"], list) and a["values"] == b["values"]):
        out.append("values")
    return out


def differences() -> dict:
    """{kinds: [labels]} over every input; kinds joined by '+'."""
    out: dict = {}
    for label, (lits, t) in inputs().items():
        d = compare(lits, t)
        if d:
            out.setdefault("+".join(d), []).append(label)
    return out


# ---------------------------------------------------------------- the pinned differences (after unification)

KNOWN_DIFFERENCES: dict = {
    'naming': [
        "low:'-0.5'",
        "diag:'-0.5'",
        "bE:'-0.5'",
        "low:'-0.5^2'",
        "diag:'-0.5^2'",
        "bE:'-0.5^2'",
        "low:'-0.5**2'",
        "diag:'-0.5**2'",
        "bE:'-0.5**2'",
        "low:'-(0.5)'",
        "diag:'-(0.5)'",
        "bE:'-(0.5)'",
        "low:'2*-0.5'",
        "diag:'2*-0.5'",
        "bE:'2*-0.5'",
        "low:'0.5**2'",
        "diag:'0.5**2'",
        "bE:'0.5**2'",
        "low:'0.5^2'",
        "diag:'0.5^2'",
        "bE:'0.5^2'",
        "low:'+0.5'",
        "diag:'+0.5'",
        "bE:'+0.5'",
        "low:'+-0.5'",
        "diag:'+-0.5'",
        "bE:'+-0.5'",
        "low:'--0.5'",
        "diag:'--0.5'",
        "bE:'--0.5'",
        "low:'- 0.5'",
        "diag:'- 0.5'",
        "bE:'- 0.5'",
        "low:'1 - -0.5 - 1'",
        "diag:'1 - -0.5 - 1'",
        "bE:'1 - -0.5 - 1'",
        "low:'2*(0.5+x)'",
        "diag:'2*(0.5+x)'",
        "bE:'2*(0.5+x)'",
        "low:'00.5'",
        "diag:'00.5'",
        "bE:'00.5'",
        "low:'0.50'",
        "diag:'0.50'",
        "bE:'0.50'",
        "low:'0.000'",
        "bE:'0.000'",
        "low:'-0.000'",
        "bE:'-0.000'",
        "low:'0*0.5'",
        "diag:'0*0.5'",
        "bE:'0*0.5'",
        "low:' 0.5 '",
        "diag:' 0.5 '",
        "bE:' 0.5 '",
        "low:'\\t0.5\\n'",
        "diag:'\\t0.5\\n'",
        "bE:'\\t0.5\\n'",
    ],
    'refuse(a)/accept(b)': [
        "low:'0.5/0.5'",
        "diag:'0.5/0.5'",
        "bE:'0.5/0.5'",
        "low:'x/x'",
        "diag:'x/x'",
        "bE:'x/x'",
        "low:'1/x'",
        "diag:'1/x'",
        "bE:'1/x'",
    ],
    'variables': [
        'diag_named_zero',
        'diag_named_zero_minus',
    ],
}


def test_differences_pinned():
    assert differences() == KNOWN_DIFFERENCES


def test_identify_entry_parser_matches_its_table_reader():
    """identify._Parser, entry by entry (as benchmark/imex_s2/rank_diag.py uses it), gives decide_imex_b's trees and
    printed texts on every input reading (b) accepts."""
    for label, (lits, t) in inputs().items():
        try:
            tab = identify._tables(lits, t["A_E"], t["b_E"], t["A_I"], t["b_I"])
        except identify.NotLiteral:
            continue
        parser = identify._Parser(lits)
        for nm, i, j, w, x, _t, st in tab.cells:
            tree = parser.parse(x, w, j is not None and j >= i)
            assert tree == (("c", Fraction(0)) if st else identify._from_tree(tab.trees[w])), (label, w)
        texts = {**parser.literals, **parser.inline}
        assert all(texts[n] == d["literal"] for n, d in tab.variables.items()), label


def test_decisions():
    """The rule per former difference (physverify/literal_expr.py, D2-D12), on the shared parser."""
    from physverify import literal_expr as LE
    P = lambda x, names=("x",): LE.read_entry(x, set(names), "e")       # noqa: E731
    assert P("-0.5") == ("lit", "-0.5") and P("2*-0.5") == ("mul", ("num", 2), ("lit", "-0.5"))
    assert P("--0.5") == ("neg", ("lit", "-0.5")) and P("-0.5^2")[0] == "neg"
    assert P("1 - 0.5") == ("sub", ("num", 1), ("lit", "0.5"))
    assert P("x//2") == P("x/2") and P("x^(2)") == P("x^2")
    for bad in ("x^-1", "x^(1+1)", "x^(4/2)", "x^2^2", "x^0.5", "2^x", "x^17", "1/0", "x/(1-1)", "1e-3", ".5",
                "5.", "1_000", "0x10", "007", "٣", "٠.٥", "sqrt(x)", "2x", "y", "ℌ", "", 0.5, True):
        try:
            P(bad)
        except LE.Refused:
            continue
        raise AssertionError(f"{bad!r} read")
    assert P("0.5\n+0.5") == ("add", ("lit", "0.5"), ("lit", "0.5")) and P("00.5") == ("lit", "00.5")
    z = {"z": "0.000", "x": "0.25"}
    for x, st in (("0", True), ("1 - 1", True), ("0.000", True), ("-0.0", True), ("z", True), ("-z", True),
                  ("0.5 - 0.5", False), ("x - x", False), ("0*x", False), ("z + z", False)):
        assert LE.structural_zero(P(x, z), z) is st, x
    assert LE.structural_zero(P("z", z), z, named_zero=False) is False
    assert LE.unnamed_names("w", 1) == ["w"] and LE.unnamed_names("w", 2) == ["w#1", "w#2"]
    assert LE.check_literals({"x": " 0.25 "}) == {"x": "0.25"}
    for bad in ({"x": "1/2"}, {"x": "2"}, {"1y": "0.5"}, {"if": "0.5"}, {"ℌ": "0.5"}, {"x": 0.25}, {"x": "٠.٥"}):
        try:
            LE.check_literals(bad)
        except LE.Refused:
            continue
        raise AssertionError(f"{bad!r} accepted")


def test_inputs_json_tables_agree():
    """Every literal-variable table of INPUTS.json reads the same in both readers (run 1's variable check)."""
    assert not [x for v in differences().values() for x in v if x.startswith("INPUTS:")]


if __name__ == "__main__":
    labels = inputs()
    diff = differences()
    if "--pin" in sys.argv:
        print("KNOWN_DIFFERENCES = {")
        for kinds, ls in diff.items():
            print(f"    {kinds!r}: [")
            for x in ls:
                print(f"        {x!r},")
            print("    ],")
        print("}")
        raise SystemExit
    for kinds, ls in diff.items():
        print(f"== {kinds} ({len(ls)})")
        for label in ls:
            lits, t = labels[label]
            a, b = read_a(lits, t), read_b(lits, t)
            print(f"  {label}")
            for nm, r in (("a", a), ("b", b)):
                print(f"    ({nm}) " + (f"refused: {r['refused']}" if r["refused"] else
                                        f"variables {r['variables']}"))

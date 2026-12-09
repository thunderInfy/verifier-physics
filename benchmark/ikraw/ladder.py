"""The ikraw known-answer ladder (benchmark/prereg/20261209T112416Z-prereg-ikraw-ladder.md) as data: 23 rows, 41
claims, in the registered run order of (j): N1-N7d, then M1, M2, M2b with C1-C5, then P1-P5.

TRANSCRIPTION. Every printed table of (e) is the verbatim line of the entry (PRINTED); the inputs are parsed from
those strings (ast.literal_eval of the "A = [...]" and "b = [...]" parts), so the transcription IS the quote. Each
claim carries a `quote`, a verbatim substring of its row. tests/test_ikraw_runner.py checks every PRINTED line and
every quote against the entry text, the 23 rows and the 41 claims. Steps that are ours and not the entry's are
marked "ours" below (the N7 inputs built from their row's words, the mutants, the exact values that the order
REFUTED enclosures must contain, and the Gill table of C3, which the entry names but does not print).

This file never imports benchmark/ikraw/expected_oracle.py nor physverify (it is data).

A claim (dict):
  id         "<row>.<what>", unique; row = the entry's row ID
  call       "order" -> rk_box.order(method, p[, witness=False]); "stable" -> rk_box.stable(method, p, kind[,
             witness=False])
  input      a key of INPUTS; p (int or None); kind ("A" | "L" | None); witness (False where the row forces
             route (ii); True otherwise)
  expect     "VERIFIED" | "REFUTED" | "UNKNOWN" | "REFUSED" (a refusal: an UNKNOWN verdict or a raised
             Unsupported, whose reason must contain every string of `reason_has`; clarification item 3)
  conditions REFUTED: the set of conditions naming which is right (order: trees; stability: POLE / AXIS / R_INF)
  route      "i" (exact witness) | "ii" (Krawczyk) | None (not graded)
  detail     the certificate details and values the row states (graded: a difference or a missing field is a
             miss), except three report-only keys: "report" and "report_fixed_contains" (printed as extras) and
             "box_wide" (a row's reason why no box-wide refutation applies: a miss only if the verdict carries
             the box-wide certificate and contradicts it); see grade_ladder.py and the clarification entry
  quote      verbatim from the row
"""

from __future__ import annotations

import ast
import copy
import re
from fractions import Fraction

ENTRY = "benchmark/prereg/20261209T112416Z-prereg-ikraw-ladder.md"

# ---------------------------------------------------------------- (e) the printed tables, verbatim lines

PRINTED = {
    "R2@10": 'R2@10: A = [["0.4166666667", "-0.0833333333"], ["0.7500000000", "0.2500000000"]], '
             'b = ["0.7500000000", "0.2500000000"].',
    "R2@16": 'R2@16: A = [["0.4166666666666667", "-0.0833333333333333"], ["0.7500000000000000", '
             '"0.2500000000000000"]], b = ["0.7500000000000000", "0.2500000000000000"].',
    "SD2@16": 'SD2@16: A = [["0.2928932188134525", "0"], ["0.7071067811865475", "0.2928932188134525"]], '
              'b = ["0.7071067811865475", "0.2928932188134525"].',
    "SD2@2": 'SD2@2: A = [["0.29", "0"], ["0.71", "0.29"]], b = ["0.71", "0.29"].',
    "G2@16": 'G2@16: A = [["0.2500000000000000", "-0.0386751345948129"], ["0.5386751345948129", '
             '"0.2500000000000000"]], b = ["0.5000000000000000", "0.5000000000000000"].',
    "CR3@16": 'CR3@16: A = [["0.7886751345948129", "0"], ["-0.5773502691896258", "0.7886751345948129"]], '
              'b = ["0.5000000000000000", "0.5000000000000000"].',
    "CRm@16": 'CRm@16: A = [["0.2113248654051871", "0"], ["0.5773502691896258", "0.2113248654051871"]], '
              'b = ["0.5000000000000000", "0.5000000000000000"].',
    "IM@16": 'IM@16: A = [["0.5000000000000000"]], b = ["1.0000000000000000"].',
    "HEUN3@3": 'HEUN3@3 (explicit; the zero below the diagonal and the zero weight printed "0.000"): A = [["0", '
               '"0", "0"], ["0.333", "0", "0"], ["0.000", "0.667", "0"]], b = ["0.250", "0.000", "0.750"].',
    "RK4_B15": 'RK4_B15 (explicit; tests/test_rk_box.py): A = [["0", "0", "0", "0"], ["1/2", "0", "0", "0"], '
               '["0", "1/2", "0", "0"], ["0", "0", "1", "0"]], b = ["0.166666666666667", "0.333333333333333", '
               '"0.333333333333333", "0.166666666666667"].',
}


def _balanced(s: str, start: int) -> str:
    depth = 0
    for k in range(start, len(s)):
        depth += s[k] == "["
        depth -= s[k] == "]"
        if depth == 0:
            return s[start:k + 1]
    raise ValueError(s)


def grab(quote: str, key: str):
    """The Python literal after '<key> = ' in a quote (a bracketed list)."""
    k = quote.index(key + " = [") + len(key) + 3
    return ast.literal_eval(_balanced(quote, k))


def _butcher(quote: str) -> dict:
    return {"butcher": {"A": grab(quote, "A"), "b": grab(quote, "b")}}


# ---------------------------------------------------------------- inputs that are not a printed table of (e)

# N7a (ours: built from the row's words): R2@16 with A[1][1] the Python float 0.4166666666666667
N7A_QUOTE = "N7a R2@16 with A[1][1] given as the Python float 0.4166666666666667 (type float, not text)"
# N7b (verbatim alpha, beta)
N7B_QUOTE = 'N7b implicit Shu-Osher input alpha = [["1", "0"]], beta = [["0", "1"]]'
# N7c (ours: A built from the row's words; b verbatim)
N7C_QUOTE = ('N7c a 5-stage implicit table (s = 5), A[i][i] = "1/2", every other entry of A "0", b = ["1/5", '
             '"1/5", "1/5", "1/5", "1/5"]')
# M1, M2 (ours: R2@16 with one entry replaced by the row's printed text)
M1_QUOTE = 'M1 R2@16 with A[2][1] printed "0.7500010000000000"'
M2_QUOTE = 'A[2][1] = "0.75000000000000000001" (half-width 5e-21), every other entry as R2@16'


def _n7c():
    m = re.search(r"\(s = (\d)\), A\[i\]\[i\] = \"(.+?)\", every other entry of A \"(.+?)\"", N7C_QUOTE)
    s, diag, other = int(m[1]), m[2], m[3]
    return {"butcher": {"A": [[diag if i == j else other for j in range(s)] for i in range(s)],
                        "b": grab(N7C_QUOTE, "b")}}


def _replace(base: str, i: int, j: int, text) -> dict:
    t = _butcher(PRINTED[base])
    t["butcher"]["A"][i - 1][j - 1] = text
    return t


# Gill at 15 places (ours: the entry names it, C3, but prints no table; it points to the test
# test_gill_rounded_to_15_digits_is_not_refuted_for_order_4, whose table GILL is copied here and checked equal to
# tests/test_rk_box.py's by tests/test_ikraw_runner.py). Source (clarification item 5): GILL in tests/test_rk_box.py
# at commit GILL15_SOURCE["commit"] (main when the clarification was written), pinned by the test named there.
GILL15_SOURCE = {"file": "tests/test_rk_box.py", "commit": "c5713fb6a86d89b16e68e8124f11624d1093d6d1",
                 "table": "GILL", "test": "test_gill_rounded_to_15_digits_is_not_refuted_for_order_4"}
GILL15 = {"butcher": {
    "A": [["0", "0", "0", "0"],
          ["0.500000000000000", "0", "0", "0"],
          ["0.207106781186548", "0.292893218813452", "0", "0"],
          ["0.000000000000000", "-0.707106781186548", "1.707106781186548", "0"]],
    "b": ["0.166666666666667", "0.097631072937817", "0.569035593728849", "0.166666666666667"]}}


def _inputs() -> dict:
    out = {name: _butcher(q) for name, q in PRINTED.items()}
    m = re.search(r"Python float (\d\.\d+)", N7A_QUOTE)
    out["N7a"] = _replace("R2@16", 1, 1, float(m[1]))
    out["N7b"] = {"shu_osher": {"alpha": grab(N7B_QUOTE, "alpha"), "beta": grab(N7B_QUOTE, "beta")}}
    out["N7c"] = _n7c()
    out["M1"] = _replace("R2@16", 2, 1, re.search(r'printed "(.+?)"', M1_QUOTE)[1])
    out["M2"] = _replace("R2@16", 2, 1, re.search(r'A\[2\]\[1\] = "(.+?)"', M2_QUOTE)[1])
    out["GILL15"] = GILL15
    return out


INPUTS = _inputs()


def method(name: str) -> dict:
    """A fresh copy of an input (the verifier never sees a shared object)."""
    return copy.deepcopy(INPUTS[name])


# ---------------------------------------------------------------- exact values (ours, from the entry's numbers)
# An order REFUTED certificate's enclosure is of the condition's expression (residual + 1/gamma) and "must contain
# the exact value given here" ((f) header). A value is (a, b, d) = a + b sqrt(d) (d = 0: rational), or
# ("decimal", "x") when the row gives only a 10-place decimal of the RESIDUAL (then the expression is x + 1/gamma
# and only an overlap with x +- 5e-11 can be checked).

F = Fraction


def rat(x) -> tuple:
    return (F(x), F(0), 0)


# ---------------------------------------------------------------- the claims, in run order

V, R, U, REF = "VERIFIED", "REFUTED", "UNKNOWN", "REFUSED"
NO_WITNESS = {"points_tried": 512, "bound": 512, "bound_hit": True, "found": False}

R2_WITNESS = {"A[1][1]": "5/12", "A[1][2]": "-1/12", "A[2][1]": "3/4", "A[2][2]": "1/4", "b[1]": "3/4",
              "b[2]": "1/4"}
C1_WITNESS = {"A[1][1]": "7/24", "A[2][1]": "5/7", "A[2][2]": "2/7", "b[1]": "12/17", "b[2]": "5/17"}
C1_L_WITNESS = {"A[1][1]": "7/24", "A[2][1]": "12/17", "A[2][2]": "5/17", "b[1]": "12/17", "b[2]": "5/17"}
P3_WITNESS = {"A[1][1]": "54608393/186444716", "A[2][1]": "93222358/131836323", "A[2][2]": "38613965/131836323",
              "b[1]": "93222358/131836323", "b[2]": "38613965/131836323"}
# exact stability values the rows state at the route (i) witness (coefficients from t^0 / z^0)
R2_STAB = {"routh": [F(1, 6), F(2, 3), F(1)], "E": [F(0), F(0), F(1, 36)]}     # Routh column 1/6, 2/3, 1; E = t^2/36
P3_E2 = F(4446390382511295358038307980025, 604185533973300936360036878455824)
HEUN3_WITNESS = {"A[2][1]": "1/3", "A[3][1]": "0", "A[3][2]": "2/3", "b[1]": "1/4", "b[2]": "0", "b[3]": "3/4"}


def claim(cid, call, inp, p, expect, quote, *, kind=None, witness=True, conditions=None, route=None, **detail):
    return {"id": cid, "row": cid.split(".")[0], "call": call, "input": inp, "p": p, "kind": kind,
            "witness": witness, "expect": expect, "conditions": conditions, "route": route, "detail": detail,
            "quote": quote}


ORDER4 = ["[[[t]]]", "[[t,t]]", "[[t],t]", "[t,t,t]"]

NEGATIVES = [
    claim("N1.order4", "order", "R2@16", 4, R, "N1 R2@16 claimed order 4: REFUTED, first excluded [[[t]]]",
          conditions=ORDER4, half_widths={"*": F(5, 10 ** 17)},       # "the box half-width is 5e-17 per entry"
          # values: residual + 1/gamma (gamma 24, 12, 8, 4), residuals -1/72, -1/36, +1/72, +1/36 of the row
          values={"[[[t]]]": rat(F(1, 24) - F(1, 72)), "[[t,t]]": rat(F(1, 12) - F(1, 36)),
                  "[[t],t]": rat(F(1, 8) + F(1, 72)), "[t,t,t]": rat(F(1, 4) + F(1, 36))}),
    claim("N2.order3", "order", "SD2@16", 3, R, "N2 SD2@16 claimed order 3: REFUTED, first excluded [[t]]",
          conditions=["[[t]]", "[t,t]"],
          # sum b A c = sqrt 2/2 - 1/2; [t,t]: residual sqrt 2/4 - 1/3, so sum b c^2 = sqrt 2/4
          values={"[[t]]": (F(-1, 2), F(1, 2), 2), "[t,t]": (F(0), F(1, 4), 2)}),
    claim("N3.order4", "order", "CR3@16", 4, R, "N3 CR3@16 claimed order 4: REFUTED, first excluded [[[t]]]",
          conditions=["[[[t]]]", "[[t],t]"],
          # [[[t]]]: residual -1/24 - sqrt 3/36, expression -sqrt 3/36; [[t],t]: residual +0.0897791891 (decimal)
          values={"[[[t]]]": (F(0), F(-1, 36), 3), "[[t],t]": ("decimal", "0.0897791891")}),
    claim("N4.L3", "stable", "CR3@16", 3, R, "N4 CR3@16 claimed L-stable with order 3: REFUTED at R_INF over the "
          "whole box (Q10)", kind="L", conditions=["R_INF"],
          status={"pole": "PASS", "axis": "UNKNOWN"}, undecided_before=["axis"], failed_first="r_inf",
          signs={"r_inf.p_s": "<0", "r_inf.q_s": ">0"},
          # the values at CR3 (in the box), printed to 10 places: their half-ulp intervals must meet the enclosures
          enclosure_values={"r_inf.p_s": ("decimal", "-0.4553418013"), "r_inf.q_s": ("decimal", "0.6220084679")}),
    claim("N5.L", "stable", "G2@16", None, R, "N5 G2@16 claimed L-stable, no order given: REFUTED at R_INF over the "
          "whole box (Q10; the Q9 exception: no order needed)", kind="L", conditions=["R_INF"],
          status={"pole": "PASS", "axis": "UNKNOWN"}, undecided_before=["axis"], failed_first="r_inf",
          signs={"r_inf.p_s": ">0", "r_inf.q_s": ">0"},
          enclosure_values={"r_inf.p_s": rat(F(1, 12)), "r_inf.q_s": rat(F(1, 12))}),      # 1/12 and 1/12 at G2
    claim("N6.order3", "order", "CRm@16", 3, V, "Claim order 3: VERIFIED by route (ii): no witness in 512 points "
          "(bound reached), n = 5, m = 4 (4 free, 1 fixed)", route="ii",
          witness_search=NO_WITNESS, n=5, m=4, free=4, fixed=1),
    claim("N6.A3", "stable", "CRm@16", 3, R, "Claim A-stable with order 3: REFUTED at AXIS over the whole box (Q4)",
          kind="A", conditions=["AXIS"], status={"pole": "PASS"}, signs={"axis.lead": "<0"},
          # -0.0128917115 at CRm, exactly 1/12 - sqrt 3/18 ((d), CRm)
          enclosure_values={"axis.lead": (F(1, 12), F(-1, 18), 3)}),
    claim("N7a.order3", "order", "N7a", 3, REF, 'claimed order 3: refused (UNKNOWN / Unsupported), reason contains '
          '"binary float"', reason_has=["binary float"]),
    claim("N7b.order1", "order", "N7b", 1, REF, 'claimed order 1: refused (Q8), reason contains "implicit Shu-Osher"',
          reason_has=["implicit Shu-Osher"]),
    # "reason names the limit 4": graded as the reason containing the token 4 and the word "stage" (ours)
    claim("N7c.order1", "order", "N7c", 1, REF, "claimed order 1: refused with the implicit stage limit 4 (Q7), "
          "reason names the limit 4", reason_has=["stage"], reason_regex=[r"(?<![\d.])4(?![\d.])"]),
    # "reason names the missing order": graded as the reason containing "order" (ours)
    claim("N7d.A", "stable", "R2@16", None, REF, "N7d R2@16 claimed A-stable, no order given: refused (Q9), reason "
          "names the missing order", kind="A", reason_has=["order"],
          # why no box-wide refutation applies: checked if the verdict carries the box-wide certificate
          box_wide={"pole.status": "PASS", "axis.lead": ">0"}),
]

MUTANTS_CONTROLS = [
    claim("M1.order3", "order", "M1", 3, R, "claimed order 3: REFUTED, first excluded [t]",
          conditions=["[t]", "[[t]]", "[t,t]"],
          # [t] 1/2 + 1/4000000, [[t]] 1/6 + 1/12000000, [t,t] 1/3 + 2000001/4000000000000 (row M1)
          values={"[t]": rat(F(1, 2) + F(1, 4000000)), "[[t]]": rat(F(1, 6) + F(1, 12000000)),
                  "[t,t]": rat(F(1, 3) + F(2000001, 4000000000000))}),
    claim("M2.order3", "order", "M2", 3, V, 'Certificate: method "Krawczyk", conditions [t, [t], [[t]], [t,t]], '
          "n = 6, m = 4: 4 free entries, 2 fixed", route="ii", witness_search=NO_WITNESS,
          condition_list=["t", "[t]", "[[t]]", "[t,t]"], n=6, m=4, free=4, fixed=2,
          half_widths={"A[1][1]": F(5, 10 ** 17), "A[1][2]": F(5, 10 ** 17), "A[2][1]": F(5, 10 ** 21),
                       "A[2][2]": F(5, 10 ** 17), "b[1]": F(5, 10 ** 17), "b[2]": F(5, 10 ** 17)},
          report_fixed_contains="A[2][1]"),          # the fixed set is recorded, not graded (clarification 9)
    claim("M2b.order3", "order", "R2@16", 3, V, "the input text is identical, so the verdict, certificate and text "
          "must equal P2's order-3 ones (seconds aside)", same_as="P2.order3"),
    claim("C1.order2", "order", "SD2@2", 2, V, "Order 2: VERIFIED by route (i), witness {A[1][1]: 7/24, A[2][1]: 5/7, "
          "A[2][2]: 2/7, b[1]: 12/17, b[2]: 5/17}, points_tried 109", route="i", witness_point=C1_WITNESS,
          points_tried=109),
    claim("C1.A2", "stable", "SD2@2", 2, V, "A-stable with order 2: VERIFIED by route (i) at that witness", kind="A",
          route="i", witness_point=C1_WITNESS,
          # P = 1 + 71z/168 + z^2/168, Q = 1 - 97z/168 + z^2/12, Routh column 1/12, 97/168, 1; E = 65/9408 t^2
          exact_stability={"P": [F(1), F(71, 168), F(1, 168)], "Q": [F(1), F(-97, 168), F(1, 12)],
                           "routh": [F(1, 12), F(97, 168), F(1)], "E": [F(0), F(0), F(65, 9408)]}),
    claim("C1.L2", "stable", "SD2@2", 2, V, "L-stable with order 2: VERIFIED by route (i) at a DIFFERENT witness, "
          'found with "R(inf) = 0" in the system: {A[1][1]: 7/24, A[2][1]: 12/17, A[2][2]: 5/17, b[1]: 12/17, '
          "b[2]: 5/17}, points_tried 324", kind="L", route="i", witness_point=C1_L_WITNESS, points_tried=324,
          exact_stability={"E": [F(0), F(0), F(1225, 166464)]},                     # E = 1225/166464 t^2
          box_wide={"r_inf.p_s": "has0"}),        # "the z^2 coefficient of P contains 0 over the box"
    claim("C2.order2", "order", "SD2@16", 2, V, 'Order 2: VERIFIED by route (ii), method "Krawczyk", conditions '
          "[t, [t]], n = 5, m = 2 (2 free, 3 fixed)", witness=False, route="ii",
          condition_list=["t", "[t]"], n=5, m=2, free=2, fixed=3),
    claim("C2.A2", "stable", "SD2@16", 2, V, "A-stable with order 2: VERIFIED by (ii): Routh column of Q(-z) > 0 "
          "over the box", kind="A", witness=False, route="ii", status={"pole": "PASS", "axis": "PASS"},
          axis_method="coefficient_signs",
          report={"conditions.axis.g": "the kept E' enclosure over X x {fixed}; the row's 0.0073593129 is the value "
                                       "at SD2, which X x {fixed} need not contain"}),
    claim("C2.L2", "stable", "SD2@16", 2, V, 'L-stable with order 2: VERIFIED by (ii) with "R(inf) = 0" '
          "(det(A - 1 b^T) = 0, which holds at SD2) as a third row: n = 5, m = 3 (3 free, 2 fixed)", kind="L",
          witness=False, route="ii", n=5, m=3, free=3, fixed=2, condition_includes=["R(inf) = 0"],
          status={"r_inf": "PASS"},                # "the z^2 coefficient of Q ... excluding 0 (det A != 0)"
          report={"conditions.r_inf.q_s": "q_s over X x {fixed}; the row's 0.0857864376 is the value at SD2"}),
    claim("C3.rk4_order4", "order", "RK4_B15", 4, V, "RK4_B15 order 4: VERIFIED by exact witness {b[1]: 1/6, "
          "b[2]: 1/3, b[3]: 1/3, b[4]: 1/6}, points_tried 1, text exactly as asserted in tests/test_rk_box.py",
          route="i", witness_point={"b[1]": "1/6", "b[2]": "1/3", "b[3]": "1/3", "b[4]": "1/6"}, points_tried=1,
          # the text asserted in tests/test_rk_box.py (test_rounded_rk4_with_exact_short_entries_...)
          text="VERIFIED: a method in the box has order 4 (witness: b[1] = 1/6, b[2] = 1/3, b[3] = 1/3, b[4] = 1/6)"),
    claim("C3.rk4_order5", "order", "RK4_B15", 5, R, 'RK4_B15 order 5: REFUTED, first excluded [[[[t]]]] (residual '
          '-1/120; the test pins the verdict and the box text, the oracle the condition), text ending "box per '
          'entry: +-5e-16 on b[1], b[2], b[3], b[4]; every other entry exact)"', conditions=["[[[[t]]]]"],
          values={"[[[[t]]]]": rat(F(1, 120) - F(1, 120))},
          text_endswith="box per entry: +-5e-16 on b[1], b[2], b[3], b[4]; every other entry exact)"),
    claim("C3.gill_order4", "order", "GILL15", 4, V, "Gill at 15 places, order 4: the verdict and text pinned by "
          "test_gill_rounded_to_15_digits_is_not_refuted_for_order_4, unchanged", route="ii",
          witness_search=NO_WITNESS, free=8, condition_count=8, text_krawczyk=True),
    claim("C4.order3", "order", "HEUN3@3", 3, V, "Order 3: VERIFIED by route (i), witness {A[2][1]: 1/3, A[3][1]: 0, "
          "A[3][2]: 2/3, b[1]: 1/4, b[2]: 0, b[3]: 3/4}, points_tried 1", route="i", witness_point=HEUN3_WITNESS,
          points_tried=1, n=6, half_widths={"A[3][1]": F(1, 2000), "b[2]": F(1, 2000)},
          text="VERIFIED: a method in the box has order 3 (witness: A[2][1] = 1/3, A[3][1] = 0, A[3][2] = 2/3, "
               "b[1] = 1/4, b[2] = 0, b[3] = 3/4)"),
    claim("C4.order4", "order", "HEUN3@3", 4, R, "Order 4: REFUTED, condition [[[t]]] (first excluded), "
          "interval_form natural", conditions=["[[[t]]]"], interval_form="natural", n=6,
          half_widths={"A[3][1]": F(1, 2000), "b[2]": F(1, 2000)},
          text="REFUTED: no method in the box has order 4 (condition [[[t]]] excluded over the box; box per entry: "
               "+-5e-4 on A[2][1], A[3][1], A[3][2], b[1], b[2], b[3]; every other entry exact)"),
    claim("C5.order2", "order", "IM@16", 2, V, "Order 2: VERIFIED by route (ii), n = 2, m = 2 (2 free, 0 fixed; "
          "x* = the exact IM)", witness=False, route="ii", n=2, m=2, free=2, fixed=0),
    claim("C5.A2", "stable", "IM@16", 2, V, "A-stable with order 2: VERIFIED by (ii): pole PASS", kind="A",
          witness=False, route="ii", status={"pole": "PASS", "axis": "PASS"}, axis_method="nothing_kept",
          axis_why=True),
]

POSITIVES = [
    claim("P1.order3", "order", "R2@10", 3, V, "P1 R2@10. Order 3: VERIFIED by route (i): the all-simplest point is "
          "the exact R2", route="i", witness_point=R2_WITNESS, points_tried=1),
    claim("P1.A3", "stable", "R2@10", 3, V, "A-stable with order 3: VERIFIED by (i) (Routh column 1/6, 2/3, 1; "
          "E = 1/36 t^2)", kind="A", route="i", exact_stability=R2_STAB),
    claim("P1.L3", "stable", "R2@10", 3, V, 'L-stable with order 3: VERIFIED by (i) (the same witness with "R(inf) '
          '= 0" in the system, points_tried 1', kind="L", route="i", witness_point=R2_WITNESS, points_tried=1,
          exact_stability={"deg_P": 1, "deg_Q": 2}),                                # "deg P = 1 < deg Q = 2"
    claim("P2.order3", "order", "R2@16", 3, V, "P2 R2@16: as P1: order 3 VERIFIED by (i), witness {A[1][1]: 5/12, "
          "A[1][2]: -1/12, A[2][1]: 3/4, A[2][2]: 1/4, b[1]: 3/4, b[2]: 1/4}, points_tried 1", route="i",
          witness_point=R2_WITNESS, points_tried=1),
    claim("P2.A3", "stable", "R2@16", 3, V, "A-stable with order 3 VERIFIED by (i) (Routh column 1/6, 2/3, 1; E = "
          "1/36 t^2)", kind="A", route="i", exact_stability=R2_STAB),
    # "L-stable with order 3 VERIFIED by (i), points_tried 1": the witness is not restated; P1's "the same
    # witness" is read as applying here too ("P2 R2@16: as P1") (ours)
    claim("P2.L3", "stable", "R2@16", 3, V, "L-stable with order 3 VERIFIED by (i), points_tried 1", kind="L",
          route="i", witness_point=R2_WITNESS, points_tried=1),
    claim("P3.order2", "order", "SD2@16", 2, V, "P3 SD2@16. Order 2: VERIFIED by route (i), NOT (ii)", route="i",
          witness_point=P3_WITNESS, points_tried=6),
    claim("P3.A2", "stable", "SD2@16", 2, V, "A-stable with order 2: VERIFIED by (i) at the witness", kind="A",
          route="i", witness_point=P3_WITNESS, exact_stability={"E": [F(0), F(0), P3_E2]}),
    claim("P3.L2", "stable", "SD2@16", 2, V, "L-stable with order 2: VERIFIED by (i): the same witness, points_tried "
          "6", kind="L", route="i", witness_point=P3_WITNESS, points_tried=6),
    claim("P4.order4", "order", "G2@16", 4, U, 'reason contains "fewer decimal entries (6) than conditions that '
          'involve them (8)"', witness_search=NO_WITNESS,
          reason_has=["fewer decimal entries (6) than conditions that involve them (8)"]),
    claim("P4.order3", "order", "G2@16", 3, V, "Order 3: VERIFIED by route (ii) (no witness in 512 points (bound "
          "reached); n = 6, m = 4: 4 free, 2 fixed)", route="ii", witness_search=NO_WITNESS, n=6, m=4, free=4,
          fixed=2),
    # the reason is not checked (clarification 4); why no box-wide refutation applies is checked if present
    claim("P4.A4", "stable", "G2@16", 4, U, "A-stable with order 4: UNKNOWN (Q9: no order-4 certificate, so no x*",
          kind="A", box_wide={"pole.status": "PASS", "axis.lead": "has0"}),
    claim("P5.order3", "order", "CR3@16", 3, V, "P5 CR3@16. Order 3: VERIFIED by route (ii) (no witness in 512 points "
          "(bound reached); n = 5, m = 4: 4 free, 1 fixed)", route="ii", witness_search=NO_WITNESS, n=5, m=4,
          free=4, fixed=1),
    claim("P5.A3", "stable", "CR3@16", 3, V, "A-stable with order 3: VERIFIED by (ii): Routh column of Q(-z) > 0 "
          "over the box", kind="A", route="ii", status={"pole": "PASS", "axis": "PASS"},
          axis_method="coefficient_signs",
          report={"conditions.axis.g": "the kept E' enclosure over X x {fixed}; the row's 0.1795583782 is the value "
                                       "at CR3"}),
]

GROUPS = [("negatives N1-N7d", NEGATIVES), ("mutants M1, M2, M2b and controls C1-C5", MUTANTS_CONTROLS),
          ("positives P1-P5", POSITIVES)]
CLAIMS = [c for _, g in GROUPS for c in g]
ROWS = list(dict.fromkeys(c["row"] for c in CLAIMS))
BY_ID = {c["id"]: c for c in CLAIMS}

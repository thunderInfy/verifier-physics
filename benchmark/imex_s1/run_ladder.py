"""Run the IMEX stage-1 known-answer ladder (benchmark/prereg/20261209T084957Z-prereg-imex-s1-ladder.md) through
physverify/irk.py and physverify/irk_imex.py.

    uv run python benchmark/imex_s1/run_ladder.py --run 2    # run 2: writes results_run2.json and RESULTS_run2.md
    uv run python benchmark/imex_s1/run_ladder.py --stdout   # prints the JSON, writes nothing (with --run too)
    uv run python benchmark/imex_s1/run_ladder.py            # run 1: refused (a stored record, never rewritten)

RUNS. Run 1 (the default) was the first, blind run: results.json, with RESULTS.md written by hand; both are kept as
they were. Run 2 is a SECOND run after a fix, not a fresh blind test: after run 1's one miss (ARS443 IMEX order 4)
irk_imex.imex_order was capped at the stage-1 IMEX order 3 (the erratum entry RUN2_ERRATUM). It runs the whole
ladder again from scratch in the same order, with the entry, the oracle and this transcription unchanged, and writes
its own labelled files. The run label changes only the output files and the labelling fields, never a claim or a
grade. Since the cap, the default (run 1) no longer reproduces run 1's ARS443 IMEX order 4 row (it now gives the
expected UNKNOWN / LIMIT); tests/test_imex_s1_results.py pins run 1 to its stored files instead, and run(write=True,
label=1) exits without writing, so the stored first-run record cannot be overwritten (run(write=False) still runs it).

TRANSCRIPTION. Every table, constant, perturbation and expectation below is a string copied verbatim from the entry
(the `quote` of each item); the tables are built by parsing those strings, so the transcription IS the quote, and
tests/test_imex_s1_results.py checks that every quote occurs in the entry text (a substring match). The few steps
that are ours and not the entry's:
  - the defining polynomial of a constant is divided by its leading coefficient (irk.make_field takes a monic m;
    same root, same field), and the closed interval [lo, hi] of (c) is passed as irk's (lo, hi] (no endpoint is a
    root: every m in (c) has no rational root);
  - an entry is reduced to its coordinates in the power basis 1, alpha, ... of its field (exact Fraction arithmetic
    here, independent of physverify);
  - a tree the entry names as [t,[t]] is compared with physverify's label after sorting the children ([[t],t]);
  - the claim "c_E = c_I" has no claim kind of its own: it is read from certificate["c"] of irk_imex.imex_order(...,
    check_c=True); the named stage is the first i with c_E,i != c_I,i.
This file never imports benchmark/imex_s1/expected_oracle.py (the expectations come from the entry text alone).

MISS RULE (entry (j)): MATCH iff the verdict equals the expected one AND, for a REFUTED, the named condition is in the
expected set (stability: physverify's verdict code POLE / AXIS / R_INF; order: the failing tree; c: the stage), AND,
for an expected UNKNOWN, the refusal code is the expected one. Values (R(inf), the cancelled gcd) are recorded and
compared in "value_match", which does not change MATCH / MISS.
"""

from __future__ import annotations

import ast
import json
import re
import sys
import time
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from physverify import irk, irk_imex  # noqa: E402

OUT = ROOT / "benchmark" / "imex_s1" / "results.json"
ENTRY = "benchmark/prereg/20261209T084957Z-prereg-imex-s1-ladder.md"
RUN2_ERRATUM = "benchmark/prereg/20261209T102918Z-erratum-imex-s1-ladder.md"
RUNS = {1: {"json": OUT, "md": None},
        2: {"json": OUT.parent / "results_run2.json", "md": OUT.parent / "RESULTS_run2.md",
            "label": "second run after a fix (not a fresh blind test)", "erratum": RUN2_ERRATUM}}

# ---------------------------------------------------------------- exact arithmetic for the transcription


class Num:
    """An element of Q[x]/(m) (m monic, low -> high) as a tuple of d Fractions in the power basis."""

    def __init__(self, m, v):
        self.m, self.v = m, tuple(Fraction(x) for x in v)

    @property
    def d(self):
        return len(self.m) - 1

    def _c(self, o):
        if isinstance(o, Num):
            return o
        return Num(self.m, (Fraction(o),) + (Fraction(0),) * (self.d - 1))

    def __add__(self, o):
        o = self._c(o)
        return Num(self.m, [x + y for x, y in zip(self.v, o.v)])

    __radd__ = __add__

    def __neg__(self):
        return Num(self.m, [-x for x in self.v])

    def __sub__(self, o):
        return self + (-self._c(o))

    def __rsub__(self, o):
        return self._c(o) - self

    def __mul__(self, o):
        o, d = self._c(o), self.d
        prod = [Fraction(0)] * (2 * d - 1)
        for i, x in enumerate(self.v):
            for j, y in enumerate(o.v):
                prod[i + j] += x * y
        for k in range(2 * d - 2, d - 1, -1):
            c = prod[k]
            for j in range(d + 1):
                prod[k - d + j] -= c * self.m[j]
        return Num(self.m, prod[:d])

    __rmul__ = __mul__

    def inv(self):
        """Solve (multiplication-by-self matrix) x = e_1 by Gaussian elimination over Q."""
        d = self.d
        cols = []
        basis = [Num(self.m, [1 if k == j else 0 for k in range(d)]) for j in range(d)]
        for e in basis:
            cols.append((self * e).v)
        M = [[cols[j][i] for j in range(d)] + [Fraction(1 if i == 0 else 0)] for i in range(d)]
        for c in range(d):
            piv = next(r for r in range(c, d) if M[r][c] != 0)
            M[c], M[piv] = M[piv], M[c]
            M[c] = [x / M[c][c] for x in M[c]]
            for r in range(d):
                if r != c and M[r][c] != 0:
                    M[r] = [x - M[r][c] * y for x, y in zip(M[r], M[c])]
        return Num(self.m, [M[i][d] for i in range(d)])

    def __truediv__(self, o):
        return self * self._c(o).inv()

    def __rtruediv__(self, o):
        return self._c(o) / self

    def __pow__(self, k):
        out = self._c(1)
        for _ in range(abs(k)):
            out = out * self
        return out if k >= 0 else out.inv()

    def __eq__(self, o):
        return self.v == self._c(o).v

    def api(self):
        """The irk entry: a rational string, or the list of power-basis coordinates."""
        if self.d == 1 or all(x == 0 for x in self.v[1:]):
            return str(self.v[0])
        return [str(x) for x in self.v]


RAT = (Fraction(0), Fraction(1))          # Q as Q[x]/(x)


def _prep(s: str) -> str:
    s = re.sub(r"(\d|\))\s+(?=[a-z(])", r"\1*", s.strip())       # "7 r6" -> "7*r6", "2 g2" -> "2*g2"
    return s.replace("^", "**")


def evaluate(expr: str, m=RAT, names=None):
    """A Num (or a nested list of Nums) from an entry expression: numbers, + - * / ^, names, [..] and (.., ..)."""
    names = names or {}

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, (ast.List, ast.Tuple)):
            return [ev(x) for x in n.elts]
        if isinstance(n, ast.Constant) and isinstance(n.value, int) and not isinstance(n.value, bool):
            return Num(m, [n.value] + [0] * (len(m) - 2))
        if isinstance(n, ast.Name):
            return names[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            x = ev(n.operand)
            return -x if isinstance(n.op, ast.USub) else x
        if isinstance(n, ast.BinOp):
            if isinstance(n.op, ast.Pow):
                k = ev(n.right)
                assert all(x == 0 for x in k.v[1:]) and k.v[0].denominator == 1, "integer exponent"
                return ev(n.left) ** int(k.v[0])
            a, b = ev(n.left), ev(n.right)
            return {ast.Add: a.__add__, ast.Sub: a.__sub__, ast.Mult: a.__mul__, ast.Div: a.__truediv__}[
                type(n.op)](b)
        raise ValueError(f"unsupported expression {expr!r}")

    return ev(ast.parse(_prep(expr), mode="eval"))


def poly(text: str) -> list[Fraction]:
    """'6x^3 - 18x^2 + 9x - 1' -> coefficients low -> high."""
    coeffs: dict[int, Fraction] = {}
    for sign, c, x, k in re.findall(r"([+-]?)\s*(\d*)\s*(x?)(?:\^(\d+))?", text.replace(" ", "")):
        if not c and not x:
            continue
        deg = (int(k) if k else 1) if x else 0
        coeffs[deg] = coeffs.get(deg, 0) + Fraction(int(c) if c else 1) * (-1 if sign == "-" else 1)
    return [coeffs.get(k, Fraction(0)) for k in range(max(coeffs) + 1)]


def _balanced(s: str, start: int) -> str:
    """The bracketed group starting at s[start] ('[' or '(')."""
    depth = 0
    for k in range(start, len(s)):
        depth += s[k] in "[("
        depth -= s[k] in "])"
        if depth == 0:
            return s[start:k + 1]
    raise ValueError(s)


def grab(quote: str, key: str) -> str:
    """The bracketed value after 'key = ' in a quote."""
    k = quote.index(key + " = ") + len(key) + 3
    return _balanced(quote, k)


# ---------------------------------------------------------------- (c) algebraic constants (verbatim)

CONSTANTS = {
    # entry (c)
    "g2": "g2 = root of 2x^2 - 4x + 1 in [29/100, 3/10]",
    "g3": "g3 = root of 6x^3 - 18x^2 + 9x - 1 in [43/100, 11/25]",
    "r3": "r3 = root of x^2 - 3 in [17/10, 9/5]",
    "r15": "r15 = root of x^2 - 15 in [387/100, 97/25]",
    "r6": "r6 = root of x^2 - 6 in [61/25, 49/20]",
}


def _field_from(mtext: str, lo: str, hi: str):
    m = poly(mtext)
    monic = [c / m[-1] for c in m]
    return monic, {"m": [str(c) for c in monic], "interval": [lo, hi]}


def constant_field(name):
    q = CONSTANTS[name]
    mt, lo, hi = re.fullmatch(r"\w+ = root of (.+) in \[(.+), (.+)\]", q).groups()
    monic, spec = _field_from(mt, lo, hi)
    return monic, spec, {name: Num(monic, [0, 1] + [0] * (len(monic) - 3))}


# ---------------------------------------------------------------- (d), (f), (h) tables (verbatim quotes)

TABLES = {
    # entry (d) BE
    "BE": {"quote": "BE backward Euler: A = [[1]], b = (1)."},
    # entry (d) IM
    "IM": {"quote": "IM implicit midpoint (1-stage Gauss): A = [[1/2]], b = (1)."},
    # entry (d) TR
    "TR": {"quote": "A = [[0, 0], [1/2, 1/2]], b = (1/2, 1/2)."},
    # entry (d) G2
    "G2": {"quote": "G2 2-stage Gauss: A = [[1/4, 1/4 - r3/6], [1/4 + r3/6, 1/4]], b = (1/2, 1/2).",
           "field": "r3"},
    # entry (d) G3
    "G3": {"quote": "G3 3-stage Gauss: A = [[5/36, 2/9 - r15/15, 5/36 - r15/30], [5/36 + r15/24, 2/9, "
                    "5/36 - r15/24], [5/36 + r15/30, 2/9 + r15/15, 5/36]], b = (5/18, 4/9, 5/18).", "field": "r15"},
    # entry (d) R2
    "R2": {"quote": "R2 2-stage Radau IIA: A = [[5/12, -1/12], [3/4, 1/4]], b = (3/4, 1/4)."},
    # entry (d) R3
    "R3": {"quote": "R3 3-stage Radau IIA: A = [[(88 - 7 r6)/360, (296 - 169 r6)/1800, (-2 + 3 r6)/225], "
                    "[(296 + 169 r6)/1800, (88 + 7 r6)/360, (-2 - 3 r6)/225], [(16 - r6)/36, (16 + r6)/36, 1/9]], "
                    "b = ((16 - r6)/36, (16 + r6)/36, 1/9).", "field": "r6"},
    # entry (d) SD2
    "SD2": {"quote": "SD2 2-stage SDIRK: A = [[g2, 0], [1 - g2, g2]], b = (1 - g2, g2).", "field": "g2"},
    # entry (d) SD3 (b1, b2 defined in the same paragraph)
    "SD3": {"quote": "SD3 3-stage L-stable SDIRK: A = [[g3, 0, 0], [(1 - g3)/2, g3, 0], [b1, b2, g3]], "
                     "b = (b1, b2, g3), b1 = -(6 g3^2 - 16 g3 + 1)/4", "field": "g3",
            "defs": ["b1 = -(6 g3^2 - 16 g3 + 1)/4", "b2 = (6 g3^2 - 20 g3 + 5)/4"]},
    # entry (d) ARS222 (g, d defined in the paragraph header)
    "ARS222": {"quote": "implicit A_I = [[0, 0, 0], [0, g, 0], [0, 1 - g, g]], b_I = (0, 1 - g, g); explicit "
                        "A_E = [[0, 0, 0], [g, 0, 0], [d, 1 - d, 0]], b_E = (d, 1 - d, 0).", "field": "g2",
               "defs": ["g = g2", "d = 1 - 1/(2 g2)"], "imex": True},
    # entry (d) ARS443
    "ARS443": {"quote": "implicit A_I = [[0, 0, 0, 0, 0], [0, 1/2, 0, 0, 0], [0, 1/6, 1/2, 0, 0], "
                        "[0, -1/2, 1/2, 1/2, 0], [0, 3/2, -3/2, 1/2, 1/2]], b_I = (0, 3/2, -3/2, 1/2, 1/2); "
                        "explicit A_E = [[0, 0, 0, 0, 0], [1/2, 0, 0, 0, 0], [11/18, 1/18, 0, 0, 0], "
                        "[5/6, -5/6, 1/2, 0, 0], [1/4, 7/4, 3/4, -7/4, 0]], b_E = (1/4, 7/4, 3/4, -7/4, 0).",
               "imex": True},
    # entry (f) N1
    "RK4": {"quote": "N1 explicit RK4, A = [[0, 0, 0, 0], [1/2, 0, 0, 0], [0, 1/2, 0, 0], [0, 0, 1, 0]], "
                     "b = (1/6, 1/3, 1/3, 1/6)"},
    # entry (h) C3
    "C3": {"quote": "C3 pole ON the imaginary axis (not a ladder table): A = [[1/2, -1/2], [1, -1/2]], "
                    "b = (1/2, 1/2)."},
}


def build(name):
    """{"field": spec or None, "A": Num matrix, "b": Num vector} (and "A_E", "b_E" for a pair)."""
    t = TABLES[name]
    m, spec, names = (RAT, None, {}) if "field" not in t else constant_field(t["field"])
    for d in t.get("defs", []):
        k, expr = d.split(" = ", 1)
        names[k] = evaluate(expr, m, names)
    out = {"field": spec, "m": m, "names": names}
    if t.get("imex"):
        for key in ("A_I", "b_I", "A_E", "b_E"):
            out[key] = evaluate(grab(t["quote"], key), m, names)
    else:
        out["A"] = evaluate(grab(t["quote"], "A"), m, names)
        b = evaluate(grab(t["quote"], "b"), m, names)
        out["b"] = b if isinstance(b, list) else [b]          # "(1)" is a parenthesised number
    return out


def mutate(base, quote):
    """A copy of a built table with one cell changed; quote = 'A_I[3][2]: 1/6 -> 103/600' (verbatim). The old
    value must equal the transcribed cell (else the run stops: a transcription error, not a verdict)."""
    key, i, j, old, new = re.fullmatch(r"(A(?:_[EI])?)\[(\d)\]\[(\d)\]: (.+) -> (.+)", quote).groups()
    t = {k: ([list(r) for r in v] if k.startswith("A") else v) for k, v in base.items()}
    i, j = int(i) - 1, int(j) - 1
    assert t[key][i][j] == evaluate(old, base["m"], base["names"]), f"{quote}: old value differs"
    t[key][i][j] = evaluate(new, base["m"], base["names"])
    return t


def api(t, key="A"):
    bkey = "b" + key[1:]
    return [[x.api() for x in r] for r in t[key]], [x.api() for x in t[bkey]]


# ---------------------------------------------------------------- tree names


def canon(label: str) -> str:
    """Sort the children of an entry tree label recursively (rk_box / irk_imex label order)."""
    colour = label[0] if label[0] in "EI" else ""
    body = label[len(colour):]
    if body in ("", "t"):
        return label
    inner, kids, depth, cur = body[1:-1], [], 0, ""
    for ch in inner:
        if ch == "," and depth == 0:
            kids.append(cur)
            cur = ""
            continue
        depth += ch == "["
        depth -= ch == "]"
        cur += ch
    kids.append(cur)
    return colour + "[" + ",".join(sorted(canon(k.strip()) for k in kids)) + "]"


def tree_order(label: str) -> int:
    """Number of vertices: leaves 't' plus one per '[' (each bracket opens an inner vertex); coloured: E/I count."""
    return label.count("t") + label.count("[") if "t" in label else sum(label.count(c) for c in "EI")


# ---------------------------------------------------------------- claims


def claim(label, group, table, kind, expected, *, quote, name=None, p=None, which="A", value=None, mut=None,
          field_spec=None):
    """One row. `name`: the expected named condition: a code (POLE/AXIS/R_INF), a list of trees, "any order n",
    a stage number, or a refusal code for an expected UNKNOWN."""
    return {"label": label, "group": group, "table": table, "mutation": mut, "kind": kind, "p": p, "which": which,
            "expected": expected, "expected_name": name, "expected_value": value, "quote": quote,
            "field_spec": field_spec}


def run_claim(c, tables):
    t = tables[c["table"]] if c["table"] else None
    if c["mutation"]:
        t = mutate(t, c["mutation"])
    kind, f = c["kind"], (t or {}).get("field")
    if kind in ("order", "a_stable", "l_stable", "stiffly_accurate"):
        A, b = api(t, c["which"])
        fn = {"order": lambda: irk.order(A, b, c["p"], field=f), "a_stable": lambda: irk.a_stable(A, b, field=f),
              "l_stable": lambda: irk.l_stable(A, b, field=f),
              "stiffly_accurate": lambda: irk.stiffly_accurate(A, b, field=f)}[kind]
        return fn()
    if kind in ("imex_order", "c_equal"):
        AE, bE = api(t, "A_E")
        AI, bI = api(t, "A_I")
        return irk_imex.imex_order(AE, bE, AI, bI, c["p"] or 1, field=f, check_c=True)
    if kind == "field":
        return irk.field_check(c["field_spec"]["m"], c["field_spec"]["interval"])
    if kind == "field_table":
        return irk.order([["1"]], ["1"], 1, field=c["field_spec"])
    if kind == "refuse":
        return irk.decide(c["p"])
    if kind == "parametrised_order":
        return irk.order([["gamma"]], ["1"], 1)
    raise ValueError(kind)


def key_fields(c, v):
    """The certificate's key fields for the report."""
    cert = v.get("certificate") or {}
    out = {}
    if c["kind"] in ("a_stable", "l_stable"):
        conds = cert.get("conditions", {})
        out = {"P_reduced": cert.get("P_reduced"), "Q_reduced": cert.get("Q_reduced"), "R_inf": cert.get("R_inf"),
               "failed_first": cert.get("failed_first"),
               "cancelled_gcd": (cert.get("cancelled") or {}).get("gcd"),
               "status": {k: conds[k]["status"] for k in conds},
               "routh_first_column": [r[0] for r in conds.get("pole", {}).get("routh", [])],
               "F_axis": conds.get("axis", {}).get("F"), "axis_witness_t": conds.get("axis", {}).get("witness_t")}
    elif c["kind"] in ("order", "imex_order"):
        fail = cert.get("failing")
        res = next((r[2] for r in cert.get("residuals", []) if r[0] == fail), None)
        out = {"failing_tree": fail, "residual": res}
        if c["kind"] == "imex_order":
            out["c"] = cert.get("c")
    elif c["kind"] == "c_equal":
        out = {"c": cert.get("c")}
    elif c["kind"] == "stiffly_accurate":
        out = {"differing_columns": cert.get("differing_columns")}
    return out


def _first_c_stage(cc):
    return next((i + 1 for i, (x, y) in enumerate(zip(cc["c_E"], cc["c_I"])) if x != y), None)


def grade(c, v):
    """(actual verdict, actual name, MATCH/MISS, value_match)."""
    cert = v.get("certificate") or {}
    verdict, actual_name = v["verdict"], None
    if c["kind"] == "c_equal" and verdict in ("VERIFIED", "REFUTED"):
        cc = cert["c"]
        verdict = "VERIFIED" if cc["equal"] else "REFUTED"
        actual_name = _first_c_stage(cc)
    elif verdict == "REFUTED":
        if c["kind"] in ("a_stable", "l_stable"):
            actual_name = v["code"]
        elif c["kind"] in ("order", "imex_order"):
            actual_name = cert.get("failing")
        elif c["kind"] == "stiffly_accurate":
            actual_name = cert.get("differing_columns")
    elif verdict == "UNKNOWN":
        actual_name = v.get("code")
    exp, nm = c["expected"], c["expected_name"]
    ok = verdict == exp
    if ok and nm is not None and exp in ("REFUTED", "UNKNOWN"):
        if isinstance(nm, list):
            ok = actual_name in [canon(x) for x in nm]
        elif isinstance(nm, str) and nm.startswith("any order "):
            ok = isinstance(actual_name, str) and tree_order(actual_name) == int(nm.split()[-1])
        else:
            ok = actual_name == nm
    value_match = None
    if c["expected_value"] is not None:
        if c["kind"] in ("a_stable", "l_stable") and "R_inf" in c["expected_value"]:
            got = cert.get("R_inf")
            got = got[0] if isinstance(got, list) and len(got) == 1 or isinstance(got, list) and all(
                x == "0" for x in got[1:]) else got
            value_match = got == c["expected_value"]["R_inf"]
        if "cancelled_gcd" in c["expected_value"]:
            g = (cert.get("cancelled") or {}).get("gcd")
            if g:
                g0 = Fraction(g[0][0])
                g = [str(Fraction(x[0]) / g0) for x in g]
            value_match = g == c["expected_value"]["cancelled_gcd"]
        if "reason_has" in c["expected_value"]:
            value_match = c["expected_value"]["reason_has"] in (v.get("reason") or "")
    return verdict, actual_name, "MATCH" if ok else "MISS", value_match


# ---------------------------------------------------------------- the ladder claims, in run order (entry (i))

V, R, U = "VERIFIED", "REFUTED", "UNKNOWN"
N7 = {
    # entry (f) N7 (a)-(d)
    "a": ("(a) m = x^2 - 4 on [19/10, 21/10]", "FIELD_REDUCIBLE", None),
    "b": ("(b) m = x^2 - 2 on [3/2, 2]", "FIELD_INTERVAL", "holds 0 real roots"),
    "c": ("(c) m = x^2 - 2 on [-2, 2]", "FIELD_INTERVAL", "holds 2 real roots"),
    "d": ("(d) m = x^5 - 2 on [1, 3/2]", "FIELD_DEGREE", None),
}


def _n7_spec(q):
    mt, lo, hi = re.fullmatch(r"\(\w\) m = (.+) on \[(.+), (.+)\]", q).groups()
    return _field_from(mt, lo, hi)[1]


def negatives():
    q = "claim A-stable: REFUTED at the AXIS"
    rows = [claim("N1 A-stable", "N", "RK4", "a_stable", R, name="AXIS", quote=q),
            claim("N1 L-stable", "N", "RK4", "l_stable", R, name="AXIS",
                  quote="Claim L-stable: REFUTED at the axis (A-stability fails first"),
            claim("N2 TR L-stable", "N", "TR", "l_stable", R, name="R_INF", value={"R_inf": "-1"},
                  quote="N2 TR claimed L-stable: REFUTED at R(infinity) = -1")]
    q3 = "N3 Gauss claimed L-stable: IM (s = 1) REFUTED at R(infinity) = -1; G2 REFUTED at R(infinity) = +1"
    for t, r in (("IM", "-1"), ("G2", "1"), ("G3", "-1")):
        rows.append(claim(f"N3 {t} L-stable", "N", t, "l_stable", R, name="R_INF", value={"R_inf": r},
                          quote=q3 if t != "G3" else "G3 REFUTED at R(infinity) = -1 ((1/120)/(-1/120))"))
    rows.append(claim("N4 IM order 3", "N", "IM", "order", R, p=3, name=["[t,t]", "[[t]]"],
                      quote="N4 IM claimed order 3: REFUTED at an order-3 tree; both fail: [t,t]"))
    for lab, t, p, nm, which, q in [
            ("BE order 2", "BE", 2, ["[t]"], "A", "BE order 2 REFUTED at [t] (sum b c = 1)"),
            ("TR order 3", "TR", 3, ["[t,t]", "[[t]]"], "A", "TR order 3 REFUTED at [t,t] (1/2) or [[t]] (1/4)"),
            ("R2 order 4", "R2", 4, "any order 4", "A", "R2 order 4 REFUTED at any of the 4 order-4 trees"),
            ("G2 order 5", "G2", 5, "any order 5", "A", "G2 order 5 REFUTED at any of the 9 order-5 trees"),
            ("SD2 order 3", "SD2", 3, ["[t,t]", "[[t]]"], "A", "SD2 order 3 REFUTED at [t,t] or [[t]] (both fail)"),
            ("SD3 order 4", "SD3", 4, "any order 4", "A", "SD3 order 4 REFUTED at any of the 4 order-4 trees"),
            ("ARS443 implicit order 4", "ARS443", 4, "any order 4", "A_I",
             "ARS443 implicit order 4 REFUTED at any order-4 tree (all 4 fail)")]:
        rows.append(claim("N5 " + lab, "N", t, "order", R, p=p, name=nm, which=which, quote=q))
    rows.append(claim("N5 ARS222 IMEX order 3", "N", "ARS222", "imex_order", R, p=3, name="any order 3",
                      quote="ARS222 IMEX order 3 REFUTED at any order-3 bicoloured tree (all 14 fail)"))
    q6 = "N6 out of scope (decision 6): a BDF2 claim, a Rosenbrock (ROS2) claim, a \"Newton converges to tolerance\""
    for lab, k, code in (("BDF2", "bdf", "OUT_OF_SCOPE_MULTISTEP"), ("ROS2", "rosenbrock", "OUT_OF_SCOPE_ROSENBROCK"),
                         ("Newton tolerance", "solver_tolerance", "OUT_OF_SCOPE_SOLVER_TOLERANCE")):
        rows.append(claim(f"N6 {lab}", "N", None, "refuse", U, p=k, name=code, quote=q6))
    rows.append(claim("N6 parametrised-family order", "N", None, "parametrised_order", U,
                      name="OUT_OF_SCOPE_PARAMETRISED_FAMILY", quote="a parametrised-family order claim"))
    for k, (q, code, has) in N7.items():
        spec = _n7_spec(q)
        val = {"reason_has": has} if has else None
        rows.append(claim(f"N7({k}) field", "N", None, "field", U, name=code, quote=q, field_spec=spec, value=val))
        rows.append(claim(f"N7({k}) table on it (BE, order 1)", "N", None, "field_table", U, name=code, quote=q,
                          field_spec=spec, value=val))
    return rows


def mutants_controls():
    rows = []

    def add(lab, table, mut, kind, exp, q, **kw):
        rows.append(claim(lab, "M" if lab[0] == "M" else "C", table, kind, exp, quote=q, mut=mut, **kw))

    m = "A_I[3][2]: 1/6 -> 103/600"            # entry (g) M1
    add("M1 order 3", "ARS443", m, "order", R, "Order 3: REFUTED at [t]: sum b c = 97/200", p=3, name=["[t]"],
        which="A_I")
    add("M1 A-stable", "ARS443", m, "a_stable", R, "A-stable: REFUTED at the AXIS (Q unchanged, poles fine",
        name="AXIS", which="A_I")
    add("M1 L-stable", "ARS443", m, "l_stable", R, "L-stable: REFUTED at the axis (stiff accuracy kept",
        name="AXIS", which="A_I")
    add("M1 stiffly accurate", "ARS443", m, "stiffly_accurate", V, "R(inf) = 0). Stiffly accurate: yes.",
        which="A_I")
    m = "A[2][1]: 3/4 -> 19/25"                # entry (g) M2
    add("M2 L-stable", "R2", m, "l_stable", R, "L-stable: REFUTED at R(INFINITY) = 4/201", name="R_INF",
        value={"R_inf": "4/201"})
    add("M2 A-stable", "R2", m, "a_stable", V, "A-stable: VERIFIED (Routh first column of Q(-z): 67/400")
    add("M2 order 3", "R2", m, "order", R, "Order 3: REFUTED at [t] (sum b c = 1/2 + 1/400)", p=3, name=["[t]"])
    add("M2 stiffly accurate", "R2", m, "stiffly_accurate", R, "(sum b c = 1/2 + 1/400). Stiffly accurate: no.")
    m = "A_I[5][2]: 3/2 -> 151/100"            # entry (g) M3
    add("M3 L-stable", "ARS443", m, "l_stable", R, "L-stable: REFUTED at R(INFINITY) = 1/50", name="R_INF",
        value={"R_inf": "1/50"}, which="A_I")
    add("M3 A-stable", "ARS443", m, "a_stable", V, "A-stable: VERIFIED (Q unchanged; E = t/100", which="A_I")
    add("M3 order 3", "ARS443", m, "order", R, "Order 3: REFUTED at [t] (sum b c = 1/2 + 1/200)", p=3,
        name=["[t]"], which="A_I")
    add("M3 stiffly accurate", "ARS443", m, "stiffly_accurate", R,
        "(sum b c = 1/2 + 1/200). Stiffly accurate: no.", which="A_I")
    m = "A_I[3][5]: 0 -> -1/4"                 # entry (g) M4
    add("M4 A-stable", "ARS443", m, "a_stable", R, "A-stable: REFUTED at the POLE (Q = 1 - 2z + 9z^2/8",
        name="POLE", which="A_I")
    add("M4 L-stable", "ARS443", m, "l_stable", R, "L-stable: REFUTED at the pole (R(inf) = 0: P = 1 - z + z^3/6",
        name="POLE", which="A_I")
    add("M4 order 3", "ARS443", m, "order", R, "Order 3: REFUTED at [t] (sum b c = 7/8", p=3, name=["[t]"],
        which="A_I")
    add("M4 stiffly accurate", "ARS443", m, "stiffly_accurate", V, "= 3/8). Stiffly accurate: yes.", which="A_I")
    m = "A[1][1]: 1 -> -1/100"                 # entry (g) M4b
    add("M4b A-stable", "BE", m, "a_stable", R, "A-stable: REFUTED at the POLE z = -100", name="POLE")
    add("M4b L-stable", "BE", m, "l_stable", R, "L-stable: REFUTED at the pole (R(inf) = 101)", name="POLE")
    add("M4b order 1", "BE", m, "order", V, "Order 1: VERIFIED (sum b = 1)", p=1)
    add("M4b stiffly accurate", "BE", m, "stiffly_accurate", R, "Order 1: VERIFIED (sum b = 1). Stiffly accurate: no.")
    m = "A[1][1]: 1/2 -> 49/100"               # entry (g) M5
    add("M5 A-stable", "IM", m, "a_stable", R, "A-stable: REFUTED at the AXIS (pole 100/49 > 0 fine", name="AXIS")
    add("M5 order 2", "IM", m, "order", R, "Order 2: REFUTED at [t] (sum b c = 49/100)", p=2, name=["[t]"])
    add("M5 L-stable", "IM", m, "l_stable", R, "(sum b c = 49/100). L-stable: REFUTED at the axis.", name="AXIS")
    m = "A[1][1]: 1/4 -> 6/25"                 # entry (g) M6
    add("M6 A-stable", "G2", m, "a_stable", R, "A-stable: REFUTED at the AXIS (Q = 1 - 49z/100", name="AXIS")
    add("M6 order 4", "G2", m, "order", R, "Order 4: REFUTED at [t] (sum b c = 1/2 - 1/200)", p=4, name=["[t]"])
    m = "A[2][1]: (1 - g3)/2 -> (1 - g3)/2 + 1/100"   # entry (g) M7
    add("M7 order 3", "SD3", m, "order", R, "Order 3: REFUTED at [t] (residual b2/100", p=3, name=["[t]"])
    add("M7 A-stable", "SD3", m, "a_stable", R, "A-stable: REFUTED at the AXIS (Q = (1 - g3 z)^3 unchanged",
        name="AXIS")
    add("M7 L-stable", "SD3", m, "l_stable", R, "< 0). L-stable: REFUTED at the axis. Stiffly accurate: yes.",
        name="AXIS")
    add("M7 stiffly accurate", "SD3", m, "stiffly_accurate", V,
        "< 0). L-stable: REFUTED at the axis. Stiffly accurate: yes.")
    m = "A_E[3][1]: d -> d + 1/100"            # entry (g) M8
    add("M8 explicit order 2", "ARS222", m, "order", V, "Explicit table order 2: VERIFIED (b_E,3 = 0", p=2,
        which="A_E")
    add("M8 implicit order 2", "ARS222", m, "order", V, "Implicit table order 2: VERIFIED (unchanged)", p=2,
        which="A_I")
    add("M8 IMEX order 2", "ARS222", m, "imex_order", R, "IMEX order 2: REFUTED at the coupling tree I[E] only",
        p=2, name=["I[E]"])
    m = "A_E[2][1]: 1/2 -> 51/100"             # entry (g) M9
    add("M9 c_E = c_I", "ARS443", m, "c_equal", R, "Claim c_E = c_I: REFUTED at stage 2", name=2)
    add("M9 IMEX order 3", "ARS443", m, "imex_order", R,
        "IMEX order 3: REFUTED at order 2, trees E[E] (1/2 + 7/400) and I[E] (1/2 + 3/200); either is right", p=3,
        name=["E[E]", "I[E]"])
    add("M9 explicit order 3", "ARS443", m, "order", R, "Explicit table order 3: REFUTED at [t] (1/2 + 7/400)", p=3,
        name=["[t]"], which="A_E")
    m = "A_E[5][1]: 1/4 -> 13/50"              # entry (g) M10
    add("M10 explicit order 3", "ARS443", m, "order", V, "(b_E,5 = 0). Explicit order 3: VERIFIED", p=3,
        which="A_E")
    add("M10 implicit order 3", "ARS443", m, "order", V, "Implicit order 3: VERIFIED. IMEX order 3", p=3,
        which="A_I")
    add("M10 IMEX order 3", "ARS443", m, "imex_order", R, "IMEX order 3: REFUTED at I[E] only (1/2 + 1/200)", p=3,
        name=["I[E]"])
    add("M10 c_E = c_I", "ARS443", m, "c_equal", R, "c_E = c_I: REFUTED at stage 5 (101/100 against 1)", name=5)
    m = "A[2][1]: 3/4 -> 3/4 + 2^-60"          # entry (g) M11
    add("M11 order 3", "R2", m, "order", R, "Order 3: REFUTED at [t] (sum b c = 1/2 + 2^-62", p=3, name=["[t]"])
    add("M11 L-stable", "R2", m, "l_stable", R, "L-stable: REFUTED at R(INFINITY) = 4/(2^61 + 1)", name="R_INF",
        value={"R_inf": "4/2305843009213693953"})
    add("M11 A-stable", "R2", m, "a_stable", V, "A-stable: VERIFIED (pole test: Routh first column of Q(-z) "
        "768614336404564651/4611686018427387904")
    add("M11 stiffly accurate", "R2", m, "stiffly_accurate", R, "both coefficients positive). Stiffly accurate: no.")
    m = "A[1][1]: 1/2 -> 51/100"               # entry (h) C1
    add("C1 A-stable", "IM", m, "a_stable", V, "A-stable: VERIFIED (E = t/50)")
    add("C1 L-stable", "IM", m, "l_stable", R, "L-stable: REFUTED at R(infinity) = -49/51", name="R_INF",
        value={"R_inf": "-49/51"})
    add("C1 order 2", "IM", m, "order", R, "Order 2: REFUTED at [t] (51/100)", p=2, name=["[t]"])
    m = "A[1][1]: 1/4 -> 13/50"                # entry (h) C2
    add("C2 A-stable", "G2", m, "a_stable", V, "A-stable: VERIFIED (E = t/100 + t^2/1200")
    add("C2 L-stable", "G2", m, "l_stable", R, "L-stable: REFUTED at R(infinity) = 97/103", name="R_INF",
        value={"R_inf": "97/103"})
    add("C3 A-stable", "C3", None, "a_stable", R, "A-stable: REFUTED at the POLE (Q = 1 + z^2/4", name="POLE")
    m = "A_I[1][1]: 0 -> -1/100"               # entry (h) C4
    q4 = "Order 3: VERIFIED (column 1 of A_I is 0 below the diagonal"
    add("C4 order 3", "ARS443", m, "order", V, q4, p=3, which="A_I")
    gcd = {"cancelled_gcd": ["1", "1/100"]}
    q4s = "A-stable: VERIFIED. L-stable: VERIFIED. Stiffly accurate: yes. Expected certificate note: gcd(P, Q) = " \
          "1 + z/100 is reported as a cancelled factor"
    add("C4 A-stable (+ cancelled gcd 1 + z/100)", "ARS443", m, "a_stable", V, q4s, which="A_I", value=gcd)
    add("C4 L-stable (+ cancelled gcd 1 + z/100)", "ARS443", m, "l_stable", V, q4s, which="A_I", value=gcd)
    add("C4 stiffly accurate", "ARS443", m, "stiffly_accurate", V, q4s, which="A_I")
    return rows


POSITIVES = {
    # entry (e), one line per table
    "BE": "BE: order 1 VERIFIED; A-stable VERIFIED; L-stable VERIFIED; stiffly accurate yes.",
    "IM": "IM: order 2 VERIFIED; A-stable VERIFIED (E = 0 identically); L-stable REFUTED (N3); stiffly accurate no.",
    "TR": "TR: order 2 VERIFIED; A-stable VERIFIED (E = 0 identically); L-stable REFUTED (N2); stiffly accurate YES",
    "G2": "G2: order 4 VERIFIED; A-stable VERIFIED (E = 0 identically); L-stable REFUTED (N3); stiffly accurate no.",
    "G3": "G3: order 5 VERIFIED (every condition up to MAX_ORDER = 5 holds); order 6 UNKNOWN (limit",
    "R2": "R2: order 3 VERIFIED; A-stable VERIFIED; L-stable VERIFIED; stiffly accurate yes.",
    "R3": "R3: order 5 VERIFIED; order 6 UNKNOWN (limit;",
    "SD2": "SD2: order 2 VERIFIED; A-stable VERIFIED; L-stable VERIFIED; stiffly accurate yes.",
    "SD3": "SD3: order 3 VERIFIED; A-stable VERIFIED; L-stable VERIFIED; stiffly accurate yes.",
    "ARS222": "ARS222: implicit table order 2 VERIFIED; explicit table order 2 VERIFIED; IMEX order 2 VERIFIED; "
              "c_E = c_I VERIFIED; A-stable (implicit table) VERIFIED; L-stable (implicit table) VERIFIED; implicit "
              "table stiffly accurate yes.",
    "ARS443": "ARS443: implicit table order 3 VERIFIED; explicit table order 3 VERIFIED; IMEX order 3 VERIFIED; "
              "IMEX order 4 UNKNOWN (limit: above the stage 1 IMEX order 3;",
}
G3_TAIL = "A-stable VERIFIED (E = 0 identically); L-stable REFUTED (N3); stiffly accurate no."
R3_TAIL = "so the true order is 5, but stage 1 cannot say \"not order 6\"); A-stable VERIFIED; L-stable VERIFIED; " \
          "stiffly accurate yes."
ARS443_TAIL = "c_E = c_I VERIFIED; A-stable (implicit table) VERIFIED; L-stable (implicit table) VERIFIED; " \
              "implicit table stiffly accurate yes."


def positives():
    rows = []

    def add(t, kind, exp, q, **kw):
        lab = f"{t} " + {"order": f"order {kw.get('p')}", "a_stable": "A-stable", "l_stable": "L-stable",
                         "stiffly_accurate": "stiffly accurate", "imex_order": f"IMEX order {kw.get('p')}",
                         "c_equal": "c_E = c_I"}[kind]
        if kw.get("which") == "A_E":
            lab = lab.replace(t, t + " explicit")
        elif kw.get("which") == "A_I" and kind == "order":
            lab = lab.replace(t, t + " implicit")
        rows.append(claim(lab, "P", t, kind, exp, quote=q, **kw))

    for t, p, l_ok, stiff in (("BE", 1, True, True), ("IM", 2, False, False), ("TR", 2, False, True),
                              ("G2", 4, False, False), ("R2", 3, True, True), ("SD2", 2, True, True),
                              ("SD3", 3, True, True)):
        q = POSITIVES[t]
        add(t, "order", V, q, p=p)
        add(t, "a_stable", V, q)
        if l_ok:                         # L-stable REFUTED rows for IM, TR, G2 are N2 / N3 (run once, above)
            add(t, "l_stable", V, q)
        add(t, "stiffly_accurate", V if stiff else R, q)
    for t, tail in (("G3", G3_TAIL), ("R3", R3_TAIL)):
        q = POSITIVES[t]
        add(t, "order", V, q, p=5)
        add(t, "order", U, q, p=6, name="LIMIT")
        add(t, "a_stable", V, tail)
        if t == "R3":
            add(t, "l_stable", V, tail)
        add(t, "stiffly_accurate", R if t == "G3" else V, tail)
    for t, p in (("ARS222", 2), ("ARS443", 3)):
        q = POSITIVES[t]
        tail = q if t == "ARS222" else ARS443_TAIL
        add(t, "order", V, q, p=p, which="A_I")
        add(t, "order", V, q, p=p, which="A_E")
        add(t, "imex_order", V, q, p=p)
        if t == "ARS443":
            add(t, "imex_order", U, q, p=4, name="LIMIT")
        add(t, "c_equal", V, tail)
        add(t, "a_stable", V, tail, which="A_I")
        add(t, "l_stable", V, tail, which="A_I")
        add(t, "stiffly_accurate", V, tail, which="A_I")
    return rows


GROUPS = [("negatives N1-N7", negatives), ("mutants M1-M11, M4b and controls C1-C4", mutants_controls),
          ("positives (e)", positives)]


def all_claims():
    return [c for _, fn in GROUPS for c in fn()]


def run(write=True, label=1):
    spec = RUNS[label]
    if write and label == 1:
        raise SystemExit("run 1 is a stored record (results.json, RESULTS.md) and is never rewritten; "
                         "use --run 2 or --stdout")
    tables = {n: build(n) for n in TABLES}
    out = {"entry": ENTRY, "groups": [], "rows": []}
    if label != 1:
        out = {"run": label, "label": spec["label"], "erratum": spec["erratum"],
               "first_run": "benchmark/imex_s1/results.json (RESULTS.md)", **out}
    t0 = time.monotonic()
    for gname, fn in GROUPS:
        start = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        for c in fn():
            v = run_claim(c, tables)
            verdict, name, mm, vm = grade(c, v)
            out["rows"].append({
                "label": c["label"], "group": c["group"], "table": c["table"], "mutation": c["mutation"],
                "claim": c["kind"] + (f" p={c['p']}" if isinstance(c["p"], int) else "")
                + (f" on {c['which']}" if c["which"] != "A" else ""),
                "expected": c["expected"], "expected_name": c["expected_name"],
                "expected_value": c["expected_value"], "entry_quote": c["quote"],
                "actual": verdict, "actual_name": name, "code": v.get("code"), "reason": v.get("reason"),
                "result": mm, "value_match": vm,
                "recheck": "passed" if v["verdict"] in (V, R) else
                ("failed" if v.get("code") == "RECHECK_FAILED" else "not run (UNKNOWN)"),
                "key": key_fields(c, v)})
        end = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        out["groups"].append({"group": gname, "started": start, "finished": end})
        if write:          # each group's results are on disk before the next group runs (entry (i))
            spec["json"].write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    out["run_seconds"] = round(time.monotonic() - t0, 1)
    out["miss_count"] = sum(r["result"] == "MISS" for r in out["rows"])
    out["row_count"] = len(out["rows"])
    if write:
        spec["json"].write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
        if spec["md"] is not None:
            spec["md"].write_text(render_md(out), encoding="utf-8")
    return out


def _shown(verdict, name):
    if name is None or name == []:
        return verdict
    return f"{verdict} ({' or '.join(map(str, name)) if isinstance(name, list) else name})"


def table_rows(out) -> list[str]:
    """The per-row table of a run, one markdown line per claim (the format of RESULTS.md's table)."""
    return [f"| {i} | {r['label']} | {r['claim']}{'; ' + r['mutation'] if r['mutation'] else ''} | "
            f"{_shown(r['expected'], r['expected_name'])} | {_shown(r['actual'], r['actual_name'])} | {r['result']} |"
            for i, r in enumerate(out["rows"], 1)]


def changed_rows(out, first) -> list[tuple[dict, dict]]:
    """(row of run 1, row of this run) for every claim whose verdict, named condition or result differs."""
    was = {r["label"]: r for r in first["rows"]}
    key = ("actual", "actual_name", "result")
    return [(was[r["label"]], r) for r in out["rows"] if [r[k] for k in key] != [was[r["label"]][k] for k in key]]


def render_md(out) -> str:
    """RESULTS_run<N>.md of a labelled run after the first: the label line, the miss count, the rows that changed
    from run 1, the run order and every row, all from the run's own JSON (and run 1's results.json)."""
    first = json.loads(OUT.read_text(encoding="utf-8"))
    misses = [r["label"] for r in out["rows"] if r["result"] == "MISS"]
    changed = changed_rows(out, first)
    n = out["run"]
    lines = [f"# IMEX stage 1: known-answer ladder, run {n}", "",
             f"Second run, after the checker was capped at IMEX order 3 (erratum entry {out['erratum']}). The first "
             f"run's {first['miss_count']} miss stands in RESULTS.md.", "",
             f"This is a {out['label']}. The whole ladder ({out['entry']}) was run again from scratch by "
             f"`uv run python benchmark/imex_s1/run_ladder.py --run {n}`, in the entry's order (negatives, then "
             f"mutants and controls, then positives), each group written to results_run{n}.json before the next "
             "started. The entry, benchmark/imex_s1/expected_oracle.py and the transcription in run_ladder.py are "
             "those of run 1; the one change to physverify/ is irk_imex.IMEX_MAX_ORDER = 3. This file is generated "
             f"from results_run{n}.json by run_ladder.py; tests/test_imex_s1_results.py reruns the ladder and checks "
             "that every row reproduces (it does not assert zero misses).", "",
             f"**Result: {out['miss_count']} miss{'' if out['miss_count'] == 1 else 'es'} in {out['row_count']} "
             "claims.**" + (f" Misses: {'; '.join(misses)}." if misses else ""), "",
             f"Rows whose verdict, named condition or result differ from run 1: {len(changed)}."]
    lines += [f"- {r['label']}: run 1 {_shown(w['actual'], w['actual_name'])} ({w['result']}), run {n} "
              f"{_shown(r['actual'], r['actual_name'])} ({r['result']}); reason: {r['reason']}" for w, r in changed]
    lines += ["", "## Run order (entry (i))", "", "| group | started (UTC) | finished (UTC) |", "|---|---|---|"]
    lines += [f"| {g['group']} | {g['started']} | {g['finished']} |" for g in out["groups"]]
    lines += ["", f"Run time: {out['run_seconds']} s for the whole ladder.", "", "## Every row", "",
              "| # | label | claim | expected | actual | result |", "|---|---|---|---|---|---|"]
    return "\n".join(lines + table_rows(out)) + "\n"


if __name__ == "__main__":
    label = int(sys.argv[sys.argv.index("--run") + 1]) if "--run" in sys.argv else 1
    res = run(write="--stdout" not in sys.argv, label=label)
    if "--stdout" in sys.argv:
        print(json.dumps(res, indent=1))
    else:
        for r in res["rows"]:
            print(f"{r['result']:5} {r['label']:45} exp {r['expected']:8} {str(r['expected_name']):30} "
                  f"got {r['actual']:8} {r['actual_name']}")
        print(f"misses: {res['miss_count']} of {res['row_count']}; {res['run_seconds']} s")

"""The pool of exactly refuted Burgers bases, grown by mutation operators (milestone M5, v2).

A base is a pair (scheme row, named claim) on which `physverify.schemes.check` gives the claim REFUTED with an exact
guarantee. REFUTED_EMPIRICALLY is not a base (it is listed apart, as float-only); MALFORMED and INCONSISTENT never are.

This file holds, fixed before any mutant was generated or checked:
  - OPERATORS: the mutation operators. Each is a pure syntactic function of a scheme row (its `scheme` block and its
    `claims` block) with a precondition the code checks; when it does not hold the operator raises Skip with the
    reason, and the generator records the skip. Each operator states the named claims it is expected to refute.
  - `mutant_key`: two mutants whose numerical fluxes (or updates) have the same normal form, with the same claims
    block, are one mutant.
  - `dedup_key`: when two refuted bases are the same base (its docstring states the rule in words).

Untrusted (services): nothing here decides a verdict. A mutant is an input the checker judges as written, and a
base's verdict is the checker's, copied; this file makes the inputs and counts what the checker says."""
from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Callable

from physverify import expr as X, schemes, spec as S
from physverify.expr import E
from physverify.schemes import checks, claims as C, poly as P

SCALE = Fraction(101, 100)      # scale_physical: the central part times 101/100
SHIFT = Fraction(1, 100)        # add_constant: the flux plus 1/100
CFL_FACTOR = 2                  # widen_cfl: the claimed monotone CFL bound times 2


class Skip(Exception):
    """An operator's precondition does not hold on this row; the message is the reason the generator records."""


# ---------------------------------------------------------------- expressions

def nf(e: E) -> P.Poly:
    """The normal form of e (square-root atoms for |.|); Skip if e is outside the fragment it decides."""
    try:
        return P.from_expr(e)
    except P.Undecided as ex:
        raise Skip(f"outside the polynomial normal form: {ex}") from None


def _add(a: E, b: E) -> E: return E("add", (a, b))
def _sub(a: E, b: E) -> E: return E("sub", (a, b))
def _mul(a: E, b: E) -> E: return E("mul", (a, b))
def _div(a: E, b: E) -> E: return E("div", (a, b))


def is_abs(e: E) -> bool:
    """e is |x| as the spec writes it, sqrt(x^2)."""
    return e.kind == "sqrt" and e.args[0].kind == "powi" and e.args[0].q == 2


def nodes(e: E):
    """Every node of e, parents before children (a parsed flux is a tree: each occurrence is its own node)."""
    yield e
    for a in e.args:
        yield from nodes(a)


def rewrite(e: E, at: Callable[[E], E | None]) -> E:
    """e with each outermost node n for which at(n) is not None replaced by at(n)."""
    new = at(e)
    if new is not None:
        return new
    if not e.args:
        return e
    return E(e.kind, tuple(rewrite(a, at) for a in e.args), e.name, e.q)


def _prec(e: E) -> int:
    if e.kind in ("add", "sub"):
        return 1
    if e.kind in ("mul", "div"):
        return 2
    if e.kind == "neg":
        return 3
    if e.kind == "lit":
        q = Fraction(e.q)
        return 2 if q.denominator != 1 else 3 if q < 0 else 5
    if e.kind in ("powi", "rpow"):
        return 4
    return 5


def _text(e: E) -> str:
    def w(x: E, need: int) -> str:
        s = _text(x)
        return s if _prec(x) >= need else f"({s})"
    k, a = e.kind, e.args
    if k == "var":
        return e.name
    if k == "pi":
        return "pi"
    if k == "lit":
        return str(Fraction(e.q))
    if k == "neg":
        return "-" + w(a[0], 3)
    if k == "add" and a[1].kind == "neg":
        return f"{w(a[0], 1)} - {w(a[1].args[0], 2)}"
    if k == "add":
        return f"{w(a[0], 1)} + {w(a[1], 1)}"
    if k == "sub":
        return f"{w(a[0], 1)} - {w(a[1], 2)}"
    if k in ("mul", "div"):
        return f"{w(a[0], 2)}{'*' if k == 'mul' else '/'}{w(a[1], 3)}"
    if k == "powi":
        return f"{w(a[0], 5)}^{e.q}"
    if k == "rpow":
        return f"{w(a[0], 5)}^({Fraction(e.q)})"
    if k == "sqrt":
        return f"sqrt({_text(a[0])})"
    if k == "app":
        return f"{e.name}({_text(a[0])})"
    raise ValueError(k)


def text(e: E) -> str:
    """e as spec text with the fewest parentheses the parser needs; the text read back has e's normal form (checked
    here, so a printer bug raises instead of making a different mutant)."""
    s = _text(e)
    if nf(X.parse(s)) != nf(e):
        raise AssertionError(f"printer: {s!r} does not read back as {X.to_str(e)}")
    return s


def _lin(terms: list) -> E:
    """sum of c * e over the (c, e) of terms with c != 0, written c*e, e/n for c = 1/n, and with - for c < 0."""
    def term(c: Fraction, e: E) -> E:
        if c == 1:
            return e
        if c.numerator == 1:
            return _div(e, X.lit(c.denominator))
        return _mul(X.lit(c), e)
    out = None
    for c, e in terms:
        c = Fraction(c)
        if c == 0:
            continue
        if out is None:
            out = term(c, e) if c > 0 else E("neg", (term(-c, e),))
        else:
            out = _add(out, term(c, e)) if c > 0 else _sub(out, term(-c, e))
    return out if out is not None else X.lit(0)


# ---------------------------------------------------------------- the flux and its split

def flux(row: dict) -> E:
    """The row's two-point numerical flux F(uL, uR), as written (parameters by name). Skip unless the scheme block
    is a numerical flux alone, over uL, uR, lam and the row's params."""
    s = row.get("scheme") or {}
    if set(s) != {"numerical_flux"}:
        raise Skip("the scheme block is not a numerical flux alone")
    F = X.parse(s["numerical_flux"])
    if X.variables(F) - {"uL", "uR", "lam"} - set(row.get("params") or {}):
        raise Skip("the flux reads variables other than uL, uR, lam and its params: not a two-point flux")
    return F


def central(row: dict) -> E:
    """(f(uL) + f(uR))/2, f the row's PDE flux in u."""
    f = X.parse(row["pde"]["flux"])
    if X.variables(f) != {"u"}:
        raise Skip("the PDE flux is not a function of u alone")
    at = lambda v: X.substitute(f, {"u": X.var(v)})
    return _div(_add(at("uL"), at("uR")), X.lit(2))


def split(row: dict, F: E) -> tuple[E, E, bool]:
    """(A, D, written): F = A - D with A the central part (f(uL) + f(uR))/2 and D the dissipation. written is True
    when F is literally A - D with A's normal form the central part's (that A and D are then edited as written);
    otherwise A is the central part and D is (A - F), written out."""
    c = central(row)
    if F.kind == "sub" and nf(F.args[0]) == nf(c):
        return F.args[0], F.args[1], True
    return c, _sub(c, F), False


def recompose(row: dict, F: E, a: Fraction, d: Fraction) -> E:
    """a*A - d*D for F's split (A, D): written from F's own A and D when F is A - D as written, else as
    d*F + (a - d)*(f(uL) + f(uR))/2 (the same function, since there D = A - F)."""
    A, D, written = split(row, F)
    if written:
        return _lin([(a, A), (-Fraction(d), D)])
    return _lin([(d, F), (Fraction(a) - d, A)])


def with_flux(row: dict, G: E) -> dict:
    new = copy.deepcopy(row)
    new["scheme"] = {"numerical_flux": text(G)}
    return new


# ---------------------------------------------------------------- the operators

def scale_physical(row: dict) -> dict:
    """F = A - D -> (101/100)*A - D: the central part scaled."""
    return with_flux(row, recompose(row, flux(row), SCALE, 1))


def add_constant(row: dict) -> dict:
    """F -> F + 1/100."""
    return with_flux(row, _add(flux(row), X.lit(SHIFT)))


def flip_dissipation(row: dict) -> dict:
    """F = A - D -> A + D."""
    F = flux(row)
    if not nf(split(row, F)[1]):
        raise Skip("no dissipation: the flux is its central part")
    return with_flux(row, recompose(row, F, 1, -1))


def halve_dissipation(row: dict) -> dict:
    """F = A - D -> A - D/2."""
    F = flux(row)
    if not nf(split(row, F)[1]):
        raise Skip("no dissipation: the flux is its central part")
    return with_flux(row, recompose(row, F, 1, Fraction(1, 2)))


def swap_lr(row: dict) -> dict:
    """F(uL, uR) -> F(uR, uL)."""
    F = flux(row)
    return with_flux(row, X.substitute(F, {"uL": X.var("uR"), "uR": X.var("uL")}))


def widen_cfl(row: dict) -> dict:
    """claims.monotone_cfl -> 2 * monotone_cfl; the flux is unchanged."""
    if "monotone_under_cfl" not in (row.get("named_claims") or ()):
        raise Skip("monotone_under_cfl is not a named claim")
    c = (row.get("claims") or {}).get("monotone_cfl")
    if c is None:
        raise Skip("no monotone_cfl in the claims block")
    if isinstance(c, float) or not isinstance(c, (str, int)):
        raise Skip("monotone_cfl is not an exact number")
    try:
        q = Fraction(c)
    except ValueError:
        raise Skip("monotone_cfl is not a number") from None
    new = copy.deepcopy(row)
    new["claims"]["monotone_cfl"] = str(q * CFL_FACTOR)
    return new


def remove_entropy_fix(row: dict) -> dict:
    """The one term carrying the parameters dropped: the flux must contain exactly one sum of a parameter-free term
    and a term that reads a parameter; it is replaced by the parameter-free term, no parameter may be left, and the
    mutant has no params."""
    params = set(row.get("params") or {})
    if not params:
        raise Skip("no parameters: no entropy fix to remove")
    F = flux(row)
    hits = [n for n in nodes(F) if n.kind == "add" and len({bool(X.variables(a) & params) for a in n.args}) == 2]
    if len(hits) != 1:
        raise Skip(f"{len(hits)} sums of a parameter-free term and a parameter term (need exactly one)")
    node = hits[0]
    keep = next(a for a in node.args if not X.variables(a) & params)
    G = rewrite(F, lambda n: keep if n is node else None)
    if X.variables(G) & params:
        raise Skip("a parameter is left after the term is removed")
    new = with_flux(row, G)
    new.pop("params", None)
    return new


def nonconservative(row: dict) -> dict:
    """The update u0 - lam*(F(u0, up1) - F(u0, um1)): the left interface flux with its arguments in the wrong order
    (an index bug), so the two interfaces no longer share one flux."""
    F = flux(row)
    at = lambda a, b: X.substitute(F, {"uL": X.var(a), "uR": X.var(b)})
    U = _sub(X.var("u0"), _mul(X.var("lam"), _sub(at("u0", "up1"), at("u0", "um1"))))
    new = copy.deepcopy(row)
    new["scheme"] = {"update": text(U)}
    return new


def _innermost_abs(e: E) -> list:
    return [n for n in nodes(e) if is_abs(n) and not any(is_abs(m) for m in nodes(n.args[0]))]


def abs_to_signed(row: dict) -> dict:
    """(a) |a| -> a in the dissipation (Roe, Engquist-Osher). With F = A - D as written: every innermost |x| of D has
    the same argument x, and each is replaced by x. Else, a flux splitting F = F+(uL) + F-(uR) (a sum of a term in
    uL alone and a term in uR alone): every innermost |x| of F is replaced by x."""
    F = flux(row)
    A, D, written = split(row, F)
    if written:
        inner = {n.args[0].args[0] for n in _innermost_abs(D)}
        if not inner:
            raise Skip("no |.| in the dissipation")
        if len(inner) > 1:
            raise Skip("the innermost |.| of the dissipation have different arguments")
        x, = inner
        return with_flux(row, _sub(A, rewrite(D, lambda n: x if is_abs(n) and n.args[0].args[0] == x else None)))
    sides = [X.variables(a) for a in F.args] if F.kind == "add" else []
    if sorted(map(sorted, sides)) != [["uL"], ["uR"]]:
        raise Skip("neither A - D as written nor a flux splitting F+(uL) + F-(uR)")
    inner = set(_innermost_abs(F))
    if not inner:
        raise Skip("no |.| in the flux splitting")
    return with_flux(row, rewrite(F, lambda n: n.args[0].args[0] if n in inner and is_abs(n) else None))


def max_speed_to_mean(row: dict) -> dict:
    """(b) max(|uL|, |uR|) -> |(uL + uR)/2| (Rusanov, local Lax-Friedrichs): every outermost term whose normal form
    is k * max(|uL|, |uR|), k a rational != 0, is replaced by k * |(uL + uR)/2|."""
    F = flux(row)
    uL, uR = X.var("uL"), X.var("uR")
    target = nf(X.piecewise("max", X.piecewise("abs", uL), X.piecewise("abs", uR)))
    m0 = next(iter(target))
    mean = X.piecewise("abs", _div(_add(uL, uR), X.lit(2)))
    found = []

    def at(n: E) -> E | None:
        if not {"uL", "uR"} <= X.variables(n):
            return None
        try:
            p = P.from_expr(n)
        except P.Undecided:
            return None
        k = p.get(m0, 0) / target[m0]
        if not k or p != P.scale(target, k):
            return None
        found.append(n)
        return mean if k == 1 else _mul(X.lit(k), mean)
    G = rewrite(F, at)
    if not found:
        raise Skip("no term equal to a rational multiple of max(|uL|, |uR|)")
    return with_flux(row, G)


def drop_half(row: dict) -> dict:
    """(c) the 1/2 of (f(uL) + f(uR))/2 dropped. With F = A - D as written and A = X/n, n a literal: A -> X/(n/2).
    Otherwise F = A - D -> 2*A - D, written F + (f(uL) + f(uR))/2."""
    F = flux(row)
    A, D, written = split(row, F)
    if written and A.kind == "div" and A.args[1].kind == "lit":
        n = Fraction(A.args[1].q) / 2
        A2 = A.args[0] if n == 1 else _div(A.args[0], X.lit(n))
        return with_flux(row, _sub(A2, D))
    return with_flux(row, recompose(row, F, 2, 1))


def _max_form(n: E) -> bool:
    """n is P + |Z| (either order) with P = x + y and Z = +-(x - y), or P = x - y and Z = +-(x + y), compared by
    normal form: 2 max(x, y), or 2 max(x, -y)."""
    if n.kind != "add":
        return False
    for p, z in ((n.args[0], n.args[1]), (n.args[1], n.args[0])):
        if not is_abs(z) or p.kind not in ("add", "sub"):
            continue
        x, y = p.args
        other = _sub(x, y) if p.kind == "add" else _add(x, y)
        try:
            nz, no = P.from_expr(z.args[0].args[0]), P.from_expr(other)
        except P.Undecided:
            continue
        if nz == no or nz == P.scale(no, -1):
            return True
    return False


def max_to_min(row: dict) -> dict:
    """(d) max -> min in the Godunov max form: exactly one node P + |Z| that is a max (`_max_form`) in the flux,
    replaced by P - |Z| (the same pair's min, times 2). More than one is ambiguous and skipped."""
    F = flux(row)
    hits = [n for n in nodes(F) if _max_form(n)]
    if len(hits) != 1:
        raise Skip(f"{len(hits)} max(a, b) forms P + |Z| in the flux (need exactly one)")
    node = hits[0]

    def at(n: E) -> E | None:
        if n is not node:
            return None
        p, z = (n.args[0], n.args[1]) if is_abs(n.args[1]) and n.args[0].kind in ("add", "sub") else (n.args[1], n.args[0])
        return _sub(p, z)
    return with_flux(row, rewrite(F, at))


@dataclass(frozen=True)
class Operator:
    name: str
    label: str                  # what it does, in words
    precondition: str           # when it applies (checked by the code; otherwise Skip with the reason)
    expected_refutes: tuple     # named claims it is expected to refute, written before any verdict
    expected_mode: str          # "all": each of them, where named; "any": at least one of them, where named
    source: str                 # who wrote the prediction
    apply: Callable[[dict], dict]


_TWO_POINT = "the scheme block is a numerical flux alone, over uL, uR, lam and the row's params"
_SPLIT = (_TWO_POINT + "; the split F = A - D uses F's own A and D when F is written A - D with A's normal form "
          "(f(uL) + f(uR))/2, else A = (f(uL) + f(uR))/2 and D = A - F")
_TEAM = "stated in the task"
_OURS = "written with the operator"

OPERATORS = (
    Operator("scale_physical", "the central part (f(uL) + f(uR))/2 scaled by 101/100", _SPLIT,
             ("consistent",), "all", _OURS, scale_physical),
    Operator("add_constant", "the constant 1/100 added to the flux", _TWO_POINT,
             ("consistent", "entropy_stable_tadmor"), "all", _OURS, add_constant),
    Operator("flip_dissipation", "the sign of the dissipation flipped: A - D -> A + D",
             _SPLIT + "; D is not 0", ("monotone_under_cfl", "entropy_stable_tadmor"), "all", _OURS,
             flip_dissipation),
    Operator("halve_dissipation", "the dissipation halved: A - D -> A - D/2", _SPLIT + "; D is not 0",
             ("monotone_under_cfl",), "all", _OURS, halve_dissipation),
    Operator("swap_lr", "uL and uR swapped in the flux", _TWO_POINT,
             ("monotone_under_cfl", "entropy_stable_tadmor"), "all", _OURS, swap_lr),
    Operator("widen_cfl", f"the claimed monotone CFL bound multiplied by {CFL_FACTOR}, the flux unchanged",
             "monotone_under_cfl is a named claim and claims.monotone_cfl is an exact number",
             ("monotone_under_cfl",), "all", _OURS, widen_cfl),
    Operator("remove_entropy_fix", "the entropy fix removed: the one term reading a parameter dropped",
             _TWO_POINT + "; the row has params; exactly one sum of a parameter-free term and a parameter term, "
             "and no parameter is left once it is replaced by its parameter-free term",
             ("selects_entropy_solution", "selects_entropy_solution_semidiscrete"), "all", _OURS,
             remove_entropy_fix),
    # Expected to miss where F(a, b) - F(b, a) = h(b) - h(a) for some h (Lax-Friedrichs: h(x) = -x/lam;
    # Engquist-Osher: h = f- - f+): then F(u0, um1) = F(um1, u0) + h(um1) - h(u0), the mutant's update is
    # u0 - lam*(G(u0, up1) - G(um1, u0)) with G(a, b) = F(a, b) + h(a), and it telescopes: conservative holds.
    Operator("nonconservative", "a non-conservative update: u0 - lam*(F(u0, up1) - F(u0, um1)), the left "
             "interface flux with its arguments in the wrong order", _TWO_POINT,
             ("conservative",), "all", _OURS, nonconservative),
    Operator("abs_to_signed", "(a) |a| -> a in the dissipation (Roe, Engquist-Osher)",
             _SPLIT + "; as written: every innermost |x| of D has one argument x; else F is a sum of a term in uL "
             "alone and a term in uR alone, with a |.| in it", ("monotone_under_cfl",), "all", _TEAM, abs_to_signed),
    Operator("max_speed_to_mean", "(b) max(|uL|, |uR|) -> |(uL + uR)/2| (Rusanov, local Lax-Friedrichs)",
             _TWO_POINT + "; a term whose normal form is a rational multiple of max(|uL|, |uR|)",
             ("monotone_under_cfl",), "all", _TEAM, max_speed_to_mean),
    Operator("drop_half", "(c) the 1/2 of (f(uL) + f(uR))/2 dropped",
             _SPLIT + "; A = X/n with a literal n is written X/(n/2), else F + (f(uL) + f(uR))/2",
             ("consistent",), "all", _TEAM, drop_half),
    Operator("max_to_min", "(d) max -> min in the Godunov max form",
             _TWO_POINT + "; exactly one node P + |Z| with P = x + y, Z = +-(x - y) or P = x - y, Z = +-(x + y)",
             ("consistent", "entropy_stable_tadmor", "selects_entropy_solution",
              "selects_entropy_solution_semidiscrete"), "any", _TEAM, max_to_min),
)


# ---------------------------------------------------------------- mutants

def mutant_key(row: dict) -> str:
    """What makes two mutants one mutant: the kind of scheme block, the normal form of its flux (or update) with the
    params substituted, and the claims block. Equal normal forms are equal functions, so two such mutants are the
    same input to every check (the name and the named claims aside)."""
    if "numerical_flux" in row["scheme"]:
        kind, e = "flux", checks.numerical_flux(row)
    else:
        kind, e = "update", checks.update(row)
    return f"{kind}: {P.show(nf(e))} | claims {json.dumps(row.get('claims') or {}, sort_keys=True)}"


def mutate(row: dict, op: Operator) -> dict:
    """The mutant of row by op, named after both; Skip if op's precondition fails or the mutant's normal form and
    claims are the row's own ("normal form unchanged")."""
    new = op.apply(row)
    if mutant_key(new) == mutant_key(row):
        raise Skip("normal form unchanged")
    new["name"] = f"MUTANT {op.name} of: {row['name']}"
    return new


# ---------------------------------------------------------------- the dedup rule

def regime(a: Fraction, b: Fraction) -> str:
    """The wave regime of the states (a, b) = (uL, uR) for Burgers: constant (a = b), shock (a > b), transonic
    (a < 0 < b), sonic (a < b with a or b = 0), rarefaction (a < b otherwise)."""
    if a == b:
        return "constant"
    if a > b:
        return "shock"
    if a < 0 < b:
        return "transonic"
    if 0 in (a, b):
        return "sonic"
    return "rarefaction"


def sign(q: Fraction) -> str:
    return "+" if q > 0 else "-" if q < 0 else "0"


def _q(s) -> Fraction:
    if isinstance(s, float):
        raise ValueError("a float in a witness")
    return Fraction(str(s))


def residual_class(text_: str) -> str:
    """A residual's class: its normal form divided by the absolute value of the coefficient of its leading monomial
    (the first in the normal form's own order), so (k - 1) f(u) is one class for every k > 1 and another for every
    k < 1: the sign is kept. Text the parser
    cannot read, or outside the normal form, is its own class, "unparsed <text>"."""
    try:
        p = P.from_expr(X.parse(text_))
    except (ValueError, P.Undecided):
        return f"unparsed {text_}"
    if not p:
        return "0"
    lead = min(p, key=P._key)
    return P.show(P.scale(p, 1 / abs(p[lead])))


def failing_class(check: str, witness: dict) -> str:
    """The failing-condition class of one exact refuting check row, from its witness:
      consistency, conservation: "residual <residual_class>" of F(u, u) - f(u), resp. the telescoping residual;
      monotonicity: "raise <argument> at (<regime(um1, u0)>, <regime(u0, up1)>) sign <sign(H after - H before)>";
      entropy_stability: "at <regime(uL, uR)> Q sign <sign(Q)>";
      steady_nonentropy_step(_semidiscrete): "at <regime(uL, uR)> f' jump sign <sign(f'(uR) - f'(uL))>";
      stationary_rh_violation, stationary_shock_rh_violation: "at <regime(uL, uR)> f jump sign <sign(f(uL) - f(uR))>";
      stated_identity: "at <regime(uL, uR)> LHS - target sign <sign> on <branch conditions, or all states>".
    Any other check, or a witness without the fields read, is "unclassified <check>"."""
    try:
        if check == "consistency":
            return "residual " + residual_class(witness["residual_normal_form"])
        if check == "conservation":
            return "residual " + residual_class(witness["telescoping_residual"])
        if check == "monotonicity":
            cx = witness["counterexample"]
            um1, u0, up1 = map(_q, cx["state (um1, u0, up1)"])
            return (f"raise {cx['increased']} at ({regime(um1, u0)}, {regime(u0, up1)}) "
                    f"sign {sign(_q(cx['H after']) - _q(cx['H before']))}")
        if check == "entropy_stability":
            cx = witness["counterexample"]
            return f"at {regime(_q(cx['point']['uL']), _q(cx['point']['uR']))} Q sign {sign(_q(cx['Q']))}"
        if check in ("steady_nonentropy_step", "steady_nonentropy_step_semidiscrete"):
            jump = _q(witness["f'(uR)"]) - _q(witness["f'(uL)"])
            return f"at {regime(_q(witness['uL']), _q(witness['uR']))} f' jump sign {sign(jump)}"
        if check in ("stationary_rh_violation", "stationary_shock_rh_violation"):
            return (f"at {regime(_q(witness['uL']), _q(witness['uR']))} f jump sign "
                    f"{sign(_q(witness['f(uL)']) - _q(witness['f(uR)']))}")
        if check == "stated_identity":
            cx = witness["counterexample"]
            branch = " and ".join(cx.get("branch") or []) or "all states"
            return (f"at {regime(_q(cx['point']['uL']), _q(cx['point']['uR']))} LHS - target sign "
                    f"{sign(_q(cx['LHS - target']))} on {branch}")
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        pass
    return f"unclassified {check}"


def exact_refuted(claim: dict) -> bool:
    return claim["verdict"] == C.REFUTED and claim["guarantee"].startswith(C.EXACT)


def checker_path(claim: dict) -> list:
    """The claim's exact refuting evidence rows, "check RELATION STATUS", sorted."""
    return sorted(f"{e['check']} {e['relation']} {e['status']}" for e in claim["evidence"]
                  if e["polarity"] == "refuted" and e["guarantee"] == C.EXACT)


def dedup_key(claim: dict, check_rows: list) -> str | None:
    """When two refuted bases are the same base. In words: two exact refutations are one base when they refute the
    same named claim, by the same checker path (the same exact refuting evidence rows: check, relation and status),
    with the same failing-condition class for each of those checks. The class is algebraic where the check finds an
    algebraic residual (the residual's normal form divided by the absolute value of its leading coefficient, so a
    flux scaled by 101/100 and one scaled by 2 fail the same way), and otherwise the witness state's wave regime
    (shock, rarefaction, transonic, sonic, constant) with the sign of the violation (`failing_class`). No float
    enters the key. Mutants whose fluxes have one normal form are one mutant before this rule is applied
    (`mutant_key`). None if the claim is not REFUTED with an exact guarantee.

    check_rows: the `checks` list of the same `schemes.check` report, where the witnesses are."""
    if not exact_refuted(claim):
        return None
    path = checker_path(claim)
    by_check = {r["check"]: r for r in check_rows}
    classes = [failing_class(e.split(" ")[0], (by_check.get(e.split(" ")[0]) or {}).get("witness") or {})
               for e in path]
    return f"{claim['claim']} | {' + '.join(path)} | {'; '.join(classes)}"


# ---------------------------------------------------------------- the generator (milestone M5, commit 2)

SPEC = "specs/burgers.json"
OUT = "benchmark/pools/refuted-burgers.json"
CORRECT = ("engquist-osher", "lax-friedrichs", "roe-harten-fix", "rusanov", "godunov", "godunov-max-form")
GATE = 40
SUBSET = ("lax-friedrichs/scale_physical", "rusanov/widen_cfl")     # what the test reruns (`main --check-subset`)


def _spec(root: Path) -> tuple[dict, dict, bytes]:
    data = (root / SPEC).read_bytes()
    spec = S.loads(data)
    rows = dict(zip(S.slugs(spec), S.scheme_rows(spec)))
    ids = dict(zip(S.identity_slugs(spec), S.identity_rows(spec)))
    return rows, ids, data


def mutants(rows: dict) -> tuple[list, list]:
    """(made, skipped): every (scheme, operator) of CORRECT x OPERATORS in that order. made: (id, scheme, op, row);
    skipped: (id, scheme, operator, reason). A mutant whose `mutant_key` an earlier one has is skipped as "same
    mutant as <id>" (one mutant), unless it names a claim the earlier one does not (then it is checked too)."""
    made, skipped, seen = [], [], {}
    for slug in CORRECT:
        for op in OPERATORS:
            mid = f"{slug}/{op.name}"
            try:
                m = mutate(rows[slug], op)
            except Skip as ex:
                skipped.append((mid, slug, op.name, str(ex)))
                continue
            key = mutant_key(m)
            first = seen.get(key)
            if first and set(m["named_claims"]) <= set(first[3]["named_claims"]):
                skipped.append((mid, slug, op.name, f"same mutant as {first[0]}"))
                continue
            seen.setdefault(key, (mid, slug, op, m))
            made.append((mid, slug, op, m))
    return made, skipped


def _flux_text(row: dict) -> str:
    s = row["scheme"]
    return f"F(uL, uR) = {s['numerical_flux']}" if "numerical_flux" in s else f"H = {s['update']}"


def negation(row: dict, claim: str) -> str:
    """The faithful negated claim: "It is not the case that" + the claim's statement (claims.CLAIMS) for the row."""
    said = C.CLAIMS[claim][0]
    extra = ""
    if claim == "monotone_under_cfl":
        extra = f", with c = {row['claims']['monotone_cfl']}"
    return f"It is not the case that, for the scheme {_flux_text(row)}{extra}, {said}."


def _witnesses(path: list, check_rows: list) -> dict:
    """Each check on the path's witness, less its "cells" (the whole piecewise case split of H or Q, up to 36 KB a
    base; the checker rebuilds it from the input)."""
    by = {r["check"]: r for r in check_rows}
    out = {}
    for e in path:
        w = (by.get(e.split(" ")[0]) or {}).get("witness")
        out[e.split(" ")[0]] = {k: v for k, v in w.items() if k != "cells"} if isinstance(w, dict) else w
    return out


def judge(mid: str, slug: str, op: str, row: dict) -> dict:
    """One input checked: its claims' verdicts, the exact bases it gives and its float-only refutations."""
    import sys
    print(f"checking {mid}", file=sys.stderr, flush=True)
    rec = {"id": mid, "base_scheme": slug, "operator": op, "input": _flux_text(row), "bases": [], "float_only": []}
    try:
        report = schemes.check(row)
    except ValueError as ex:                    # the checker refuses the input (parser or bounds): no verdict
        rec["verdicts"] = {c: f"refused: {ex}" for c in row["named_claims"]}
        return rec
    rec["verdicts"] = {c["claim"]: c["verdict"] for c in report["claims"]}
    for c in report["claims"]:
        key = dedup_key(c, report["checks"])
        if key is not None:
            path = checker_path(c)
            rec["bases"].append({
                "id": f"{mid}/{c['claim']}", "base_scheme": slug, "operator": op, "mutant_flux": _flux_text(row),
                "claim": c["claim"], "verdict": c["verdict"], "guarantee": c["guarantee"], "checker_path": path,
                "failing_class": key.split(" | ")[2], "witness": _witnesses(path, report["checks"]),
                "dedup_key": key, "negation": negation(row, c["claim"])})
        elif c["verdict"] == C.REFUTED_EMPIRICALLY or (c["verdict"] == C.REFUTED and not exact_refuted(c)):
            rec["float_only"].append({"id": f"{mid}/{c['claim']}", "claim": c["claim"], "verdict": c["verdict"],
                                      "guarantee": c["guarantee"]})
    return rec


def _distinct(bases: list) -> list:
    return sorted({b["dedup_key"] for b in bases})


def _expected(op: Operator, row: dict, verdicts: dict) -> tuple[list, list]:
    """(expected but not refuted, refuted but not expected) for one checked mutant, over its named claims."""
    named = [c for c in op.expected_refutes if c in row["named_claims"]]
    exact = {c for c, v in verdicts.items() if v == C.REFUTED}
    missed = [c for c in named if c not in exact]
    if op.expected_mode == "any" and len(missed) < len(named):
        missed = []
    extra = sorted(exact - set(op.expected_refutes))
    return missed, extra


def build(root: Path, only: tuple = ()) -> dict:
    """The pool document. only: restrict the mutants to these ids (and skip the existing pool): the test's subset."""
    rows, ids, data = _spec(root)
    made, skipped = mutants(rows)
    if only:
        made = [m for m in made if m[0] in only]
    checked = [judge(mid, slug, op.name, m) for mid, slug, op, m in made]
    existing = [] if only else (
        [judge(f"scheme/{s}", s, "none (hand-written)", r) for s, r in rows.items() if s.startswith("broken-")] +
        [judge(f"identity/{s}", s, "none (hand-written)", r) for s, r in ids.items() if s.startswith("broken-")])
    bases = sorted((b for r in checked for b in r["bases"]), key=lambda b: b["id"])
    old = sorted((b for r in existing for b in r["bases"]), key=lambda b: b["id"])
    by_op = {op.name: {"made": 0, "skipped": 0, C.MALFORMED: 0, C.INCONSISTENT: 0, "exact bases": 0}
             for op in OPERATORS}
    for mid, slug, op, reason in skipped:
        by_op[op]["skipped"] += 1
    for r in checked:
        by_op[r["operator"]]["made"] += 1
        by_op[r["operator"]]["exact bases"] += len(r["bases"])
        for v in (C.MALFORMED, C.INCONSISTENT):
            by_op[r["operator"]][v] += any(x == v for x in r["verdicts"].values())
    reasons: dict = {}
    for mid, slug, op, reason in skipped:
        reasons.setdefault("same mutant as an earlier one" if reason.startswith("same mutant as") else reason,
                           []).append(mid)
    ops = {op.name: op for op in OPERATORS}
    rows_of = {mid: m for mid, slug, op, m in made}
    missed, unexpected = [], []
    for r in checked:
        miss, extra = _expected(ops[r["operator"]], rows_of[r["id"]], r["verdicts"])
        missed += [f"{r['id']}: {c} ({r['verdicts'].get(c)})" for c in miss]
        unexpected += [f"{r['id']}: {c}" for c in extra]
    new_keys, old_keys = _distinct(bases), _distinct(old)
    union = sorted(set(new_keys) | set(old_keys))
    summary = {
        "mutants attempted": len(CORRECT) * len(OPERATORS),
        "mutants made (checked)": len(checked),
        "mutants skipped": len(skipped),
        "skipped by reason": {k: sorted(v) for k, v in sorted(reasons.items())},
        "mutants with a MALFORMED claim": sum(any(v == C.MALFORMED for v in r["verdicts"].values()) for r in checked),
        "mutants with an INCONSISTENT claim": sum(any(v == C.INCONSISTENT for v in r["verdicts"].values())
                                                  for r in checked),
        "by operator": by_op,
        "exact bases (before dedup)": len(bases),
        "exact bases (distinct)": len(new_keys),
        "float-only refutations": len([f for r in checked for f in r["float_only"]]),
        "existing pool: exact bases (before dedup)": len(old),
        "existing pool: exact bases (distinct)": len(old_keys),
        "union: exact bases (distinct)": len(union),
        "expected but not refuted": missed,
        "refuted but not expected": unexpected,
    }
    gate = "MET" if len(union) >= GATE else "NOT MET"
    lines = [f"mutants: {summary['mutants made (checked)']} made, {summary['mutants skipped']} skipped, of "
             f"{summary['mutants attempted']} (scheme, operator) pairs",
             f"MALFORMED: {summary['mutants with a MALFORMED claim']} mutants; INCONSISTENT: "
             f"{summary['mutants with an INCONSISTENT claim']} mutants",
             f"exact bases from mutants: {len(bases)} before dedup, {len(new_keys)} distinct",
             f"float-only refutations (not counted): {summary['float-only refutations']}",
             f"existing pool (broken-* schemes and identities): {len(old)} exact bases, {len(old_keys)} distinct",
             f"union: {len(union)} distinct exact bases",
             f"gate (>= {GATE} distinct exact bases): {gate}"]
    return {
        "about": ("The pool of exactly refuted Burgers bases grown by the mutation operators of "
                  "physverify/pools/refuted.py (milestone M5), generated by `python -m physverify.pools.refuted`. A "
                  "base is (mutant, named claim) with the claim REFUTED, guarantee exact, by physverify.schemes.check; "
                  "bases are one base when their dedup_key is equal (the rule in `dedup_key`'s docstring, fixed "
                  "before any mutant was generated)."),
        "spec": {"path": SPEC, "sha256": hashlib.sha256(data).hexdigest(), "schemes": list(CORRECT)},
        "operators": [{"name": op.name, "label": op.label, "precondition": op.precondition,
                       "expected_refutes": list(op.expected_refutes), "expected_mode": op.expected_mode,
                       "source": op.source} for op in OPERATORS],
        "dedup_rule": " ".join(dedup_key.__doc__.split()),
        "summary_lines": lines,
        "summary": summary,
        "mutants": sorted(({k: r[k] for k in ("id", "base_scheme", "operator", "input", "verdicts")} for r in checked),
                          key=lambda r: r["id"]),
        "skipped": [{"id": mid, "reason": reason} for mid, slug, op, reason in sorted(skipped)],
        "bases": bases,
        "float_only": sorted((f for r in checked for f in r["float_only"]), key=lambda f: f["id"]),
        "existing_pool": {"inputs": sorted(({k: r[k] for k in ("id", "input", "verdicts")} for r in existing),
                                           key=lambda r: r["id"]),
                          "bases": old},
        "union_dedup_keys": union,
    }


def dump(doc: dict) -> bytes:
    return (json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False, default=str) + "\n").encode()


def _records(doc: dict, only: tuple) -> bytes:
    """The parts of a pool document that belong to the mutants `only`, dumped: what --check-subset compares."""
    mine = lambda r: r["id"] in only or r["id"].rsplit("/", 1)[0] in only
    return dump({k: [r for r in doc[k] if mine(r)] for k in ("mutants", "bases", "float_only")})


def check_subset(root: Path, only: tuple = SUBSET) -> bool:
    """Regenerate the mutants `only` and compare their records with the committed file's, byte for byte."""
    committed = json.loads((root / OUT).read_bytes())
    return _records(build(root, only), only) == _records(committed, only)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="grow the refuted Burgers pool by the mutation operators")
    ap.add_argument("--root", default=".")
    ap.add_argument("--check", action="store_true", help="regenerate and compare with the committed file, byte "
                    "for byte")
    ap.add_argument("--check-subset", action="store_true", help=f"regenerate only {', '.join(SUBSET)} and compare "
                    "their records with the committed file's")
    a = ap.parse_args(argv)
    root = Path(a.root)
    if a.check_subset:
        same = check_subset(root)
        print("refuted pool subset: " + ("matches" if same else f"DIFFERS from {OUT}"))
        return 0 if same else 1
    out = dump(build(root))
    if a.check:
        same = (root / OUT).read_bytes() == out
        print("refuted pool: " + ("matches" if same else f"DIFFERS from {OUT}"))
        return 0 if same else 1
    (root / OUT).parent.mkdir(parents=True, exist_ok=True)
    (root / OUT).write_bytes(out)
    print("\n".join(json.loads(out)["summary_lines"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

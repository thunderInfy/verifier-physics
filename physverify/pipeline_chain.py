"""Links 1 to 7 for n particles between two walls, joined by equal springs V(s) = a1 s^2 + a2 s^4 + a3 s^6.

    uv run python -m physverify.pipeline_chain research/lagrangian-to-code/chain-sextic.json --out DIR

The input has n, the potential of one spring, the coefficients, the step size h and the largest start energy H_max. Python
writes the Lagrangian in n coordinates, and derives from it the equations of motion, the energy and the midpoint discrete
Lagrangian (untrusted). LinksChainGeneral.lean defines these expressions in Lean for every n >= 1 and proves links 1 to 3 about
them. A run has the printed expressions in its statements: Lean compares them with the defined ones for this n, and applies the
general theorems and the theorem of LinksChainStep.lean. The program is `chainProg n springD J` of ChainProgram.lean, where
springD has the numbers of the input in it.

Links 1 to 3 are symbolic in a1, a2, a3. Links 4 to 6 hold at the numbers of the input. They rest on a certificate, which
ChainBoundGen.py searches for this input (untrusted) and Lean checks. The search also picks J, the number of rounds. If it
finds nothing, the input is refused: our bound does not close there, which does not say that the scheme fails. n above LARGEST
is refused too: it is the largest n that we ran with Lean, and a run checks one n.

Link 7 is about the C that `chain_c.py` writes for this input. 7a: Lean reads the bytes of step.c back as the program of link 6,
so link 6 holds for what the reader reads. 7b: the same bytes are compiled and compared, bit for bit, with the program in Python
doubles; that is a test. The one-particle chain is in `pipeline.py`, which this module only imports.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from fractions import Fraction
from functools import cache, wraps
from math import isqrt
from pathlib import Path

from . import chain_c, conserved, derivation, lean_backend, pipeline, pipeline_family, variational
from .expr import E, diff, parse, substitute, to_lean, to_str, variables
from .pipeline import LEAN, NOT_TESTED, TEST_FAILED, TESTED, UNKNOWN, VERIFIED, Item, NotTheText, Refused, Row, exit_code
from .variational import NotPolynomial, p_add, to_poly

HERE = pipeline.ROOT / "research/lagrangian-to-code/lean"
RULE = "energy-keeping chain"
FORM = "a1*s^2 + a2*s^4 + a3*s^6"
COEFFICIENTS = ("a1", "a2", "a3")
KEYS = {"name", "integrator", "n", "potential", "values"}
OPTIONAL = {"masses", "springs"}
VALUES = (*COEFFICIENTS, "h", "H_max")
LARGEST = 128              # the largest n that was run with Lean, all links; CHAIN_LINKS.md has the times
ROOM = 2 ** 10             # links 4 to 6 hold up to H_max (1 + 1/ROOM), so they allow a drift of H_max / ROOM


@dataclass(frozen=True)
class Window:
    """The numbers of links 4 to 6, all from the certificate, rounded up. `window` is the only place that makes one."""
    rounds: int                                   # J, for the program, the C text and the test of the C
    rho: Fraction                                 # link 4: |rho_i| <= rho
    momentum: Fraction                            # at least Pb + √n rho
    drift: Fraction                               # link 5: H changes by at most drift √n per step
    rounded: tuple[Fraction, Fraction, Fraction]  # link 6: by at most (A + B √n + C √n √(n+1)) 2^-53 per step


# Three import lines, as in pipeline.py, whose `judge` counts the lines of the file. Conserved imports EulerLagrange.
MODULES = "PhysVerify.Conserved\nimport LinksChainGeneral\nimport CLoopReaderDefined"
OPENS = "PhysVerify PhysVerify.LagrangianToCode.StepBound PhysVerify.LagrangianToCode.StepBound.Links"


@cache
def checker():
    """check_links_chain.py, which knows the import lines of the Lean files and compiles them."""
    spec = importlib.util.spec_from_file_location("check_links_chain", HERE / "check_links_chain.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- input

def load(spec: dict | str | Path) -> dict:
    """The input with `values` as Fractions. Refused if it is not a chain that we handle. `derive` looks for the certificate."""
    if not isinstance(spec, dict):
        spec = json.loads(Path(spec).read_text())
    if not isinstance(spec, dict) or not KEYS <= set(spec) <= KEYS | OPTIONAL:
        got = sorted(spec) if isinstance(spec, dict) else type(spec).__name__
        raise Refused(f"the input must have the keys {sorted(KEYS)} and may have {sorted(OPTIONAL)}, got {got}")
    if spec["integrator"] != RULE:
        raise Refused(f"integrator {spec['integrator']!r}: only {RULE!r} is handled")
    n = spec["n"]
    if type(n) is not int or n < 1:
        raise Refused(f"n must be a whole number, at least 1; got {n!r}")
    _potential(spec["potential"])
    values = spec["values"]
    if not isinstance(values, dict) or set(values) != {*VALUES}:
        got = sorted(values) if isinstance(values, dict) else type(values).__name__
        raise Refused(f"`values` must have exactly the keys {[*VALUES]}, got {got}")
    values = {k: _value(k, values[k]) for k in VALUES}
    _masses(spec.get("masses"), n)
    _springs(spec.get("springs"), n, values)
    if n > LARGEST:
        raise Refused(f"n = {n} is above {LARGEST}, the largest n that was run with Lean. This is a limit of what we ran, not of the "
                      "theorems for links 1 to 3 or of the bound in links 4 to 6")
    return {"name": spec["name"], "integrator": RULE, "n": n, "potential": spec["potential"], "values": values}


def _number(name: str, text) -> Fraction:
    try:
        x = Fraction(text) if isinstance(text, str) else None
    except (ValueError, ZeroDivisionError):
        x = None
    if x is None:
        raise Refused(f"{name} must be a rational number in quotes, like \"1/8\"; got {text!r}")
    if x < 0:
        raise Refused(f"{name} = {x} is negative")
    return x


def _value(name: str, text) -> Fraction:
    x, bits, most = _number(name, text), pipeline_family.MAX_BITS, pipeline_family.MAX_NUMERATOR
    if x == 0 and name == "a1":
        raise Refused("a1 = 0: our bound needs a1 > 0, because it bounds each stretch by the energy through a1 s^2")
    if x == 0 and name in ("h", "H_max"):
        raise Refused(f"{name} = 0: it must be positive")
    if 2 ** bits % x.denominator or x.numerator > most:
        raise Refused(f"{name} = {x} is not a short dyadic rational (m/2^k, k <= {bits}, m <= {most}). A number that is not "
                      "dyadic would be another number as a double in the C text")
    return x


def _potential(text: str) -> None:
    try:
        V = to_poly(parse(text), {})
    except NotPolynomial as ex:
        raise Refused(f"the potential is not a polynomial: {ex}") from ex
    if V != to_poly(parse(FORM), {}):
        raise Refused(f"the potential of a spring must be {FORM} in its stretch s, got {text}")


def _masses(masses, n: int) -> None:
    if masses is None:
        return
    if not isinstance(masses, list) or len(masses) != n:
        raise Refused(f"`masses` must be a list of {n} numbers")
    found = [_number(f"mass {i}", m) for i, m in enumerate(masses, 1)]
    if len(set(found)) > 1:
        raise Refused(f"unequal masses: {', '.join(map(str, found))}. Every mass must be 1")
    if found[0] != 1:
        raise Refused(f"the masses are {found[0]}. Every mass must be 1")


def _springs(springs, n: int, values: dict[str, Fraction]) -> None:
    """An optional list {"between": [j, k], "a1": ..., ...}: particles are 1..n, the walls are 0 and n + 1. It must be the
    list that is meant when there is none: one spring between each two neighbours, all with the coefficients of `values`."""
    if springs is None:
        return
    if not isinstance(springs, list):
        raise Refused("`springs` must be a list")
    seen = []
    for s in springs:
        ends = s.get("between") if isinstance(s, dict) else None
        if (not isinstance(ends, list) or len(ends) != 2 or any(type(e) is not int or not 0 <= e <= n + 1 for e in ends)
                or not set(s) <= {"between", *COEFFICIENTS}):
            raise Refused(f"a spring must be like {{\"between\": [1, 2]}}, with ends from 0 to {n + 1} (0 and {n + 1} are the "
                          f"walls), and may have a1, a2, a3; got {s!r}")
        j, k = sorted(ends)
        if k - j != 1:
            raise Refused(f"the spring between {j} and {k} does not join neighbours: only springs between {j} and {j + 1} "
                          "and the like are handled")
        for a in COEFFICIENTS:
            if a in s and _number(a, s[a]) != values[a]:
                raise Refused(f"unequal springs: {a} = {s[a]} between {j} and {k}, {values[a]} elsewhere")
        if (j, k) in seen:
            raise Refused(f"two springs between {j} and {k}")
        seen.append((j, k))
    for j in range(n + 1):
        if (j, j + 1) not in seen:
            raise Refused(f"no spring between {j} and {j + 1}" + (" (a wall)" if j in (0, n) else ""))


# ---------------------------------------------------------------- derivation (Python, untrusted)

@dataclass(frozen=True)
class Derived:
    """Everything the chain is about, as text. The traps of the tests replace one field."""
    spec: dict
    lagrangian: str             # in q1..qn, q1_dot..qn_dot, a1, a2, a3
    eom: tuple[str, ...]        # qi_ddot = eom[i-1]
    energy: str                 # in q, q_dot
    discrete_lagrangian: str    # in q1_0.., q1_1.., h
    hamiltonian: str            # in q1..qn, p1..pn
    slope: str                  # the spring's D(q, y) of the program, with the numbers in it and without the terms that are 0
    cert: dict                  # the proposed certificate of links 4 to 6, and J

    @property
    def n(self) -> int:
        return self.spec["n"]

    @property
    def coordinates(self) -> list[str]:
        return [f"q{i}" for i in range(1, self.n + 1)]

    def claims(self) -> dict[str, dict]:
        """The derived claim files, in the formats the other commands read."""
        symbols = {q: {"dim": "L"} for q in self.coordinates}
        symbols |= {a: pipeline_family.SYMBOLS[a] for a in COEFFICIENTS}
        base = {"name": self.spec["name"], "coordinates": self.coordinates, "symbols": symbols,
                "lagrangian": self.lagrangian, "domain": []}
        return {
            "1-equations-of-motion": {**base, "eom": [{"lhs": f"{q}_ddot", "rhs": e}
                                                      for q, e in zip(self.coordinates, self.eom, strict=True)]},
            "2-energy": {**base, "kind": "conserved", "quantity": self.energy},
            "3-discrete-lagrangian": {**base, "kind": "variational", "symbols": {**symbols, "h": {"dim": "T"}},
                                      "discrete_lagrangian": self.discrete_lagrangian,
                                      "claims": [{"claim": "consistent_order_p", "p": 2}]},
        }


def stretches(n: int) -> list[str]:
    """The stretches of the n + 1 springs. The walls do not move."""
    return ["q1", *(f"(q{b + 1} - q{b})" for b in range(1, n)), f"(-q{n})"]


def certificate(slope: str, v: dict[str, Fraction], n: int) -> dict:
    """What ChainBoundGen.py proposes for N = n. Refused, with the reason, if it finds nothing. Lean checks the rest."""
    gen, a = checker().bound.gen, tuple(v[k] for k in COEFFICIENTS)
    limit = "This is a limit of our bound, not a failure of the scheme: we do not know how the scheme does here"
    try:
        cert = gen.propose((slope, a), v["H_max"] / 2, v["h"], n)
    except gen.Refused as ex:
        why = str(ex)
        if why.startswith("no window"):
            why = "no window: the search found no bound of |m|, up to 100, that one more round keeps"
        raise Refused(f"no certificate for these numbers: {why}. {limit}") from ex
    if gen.fam_v(a, cert["Qb"]) < cert["Hb"]:
        raise Refused(f"no certificate for these numbers: a stretch may be above {cert['Qb']}, where the search ends. {limit}")
    return cert


def summands(e: E, sign: int = 1) -> Iterator[tuple[int, E]]:
    """The terms of a sum, each with its sign."""
    while e.kind in ("add", "sub"):
        yield from summands(e.args[1], sign if e.kind == "add" else -sign)
        e = e.args[0]
    yield sign, e


def check_motion(L: E, qs: list[str], eom: tuple[str, ...]) -> None:
    """Each equation is dL/dq (the mass is 1), as polynomials. A term of L without q has derivative 0, so it is not looked at."""
    terms = {q: [] for q in qs}
    for sign, t in summands(L):
        for q in variables(t) & terms.keys():
            terms[q].append((sign, t))
    for q, e in zip(qs, eom, strict=True):
        rest = to_poly(parse(f"-({e})"), {})
        for sign, t in terms[q]:
            rest = p_add(rest, to_poly(diff(t, q), {}), sign)
        if rest:
            raise AssertionError(f"dL/d{q} is not {e}")


def deep(function: Callable) -> Callable:
    """For a function of an input or of a `Derived`: its sums are nested about 3n deep, so it gets a higher recursion limit, and the
    old limit is back when it ends, also by an error. Other code of the package refuses a sum that is too deep by that limit."""
    @wraps(function)
    def run(given):
        before, n = sys.getrecursionlimit(), given["n"] if isinstance(given, dict) else given.n
        sys.setrecursionlimit(max(before, 2000 + 40 * n))
        try:
            return function(given)
        finally:
            sys.setrecursionlimit(before)
    return run


@deep
def derive(spec: dict) -> Derived:
    """Refused if the search finds no certificate."""
    n, s = spec["n"], stretches(spec["n"])
    qs = [f"q{i}" for i in range(1, n + 1)]
    V = " + ".join(f"a1*{x}^2 + a2*{x}^4 + a3*{x}^6" for x in s)
    force = [f"2*a1*{x} + 4*a2*{x}^3 + 6*a3*{x}^5" for x in s]          # V' of each spring
    L = " + ".join(f"{q}_dot^2/2" for q in qs) + f" - ({V})"
    eom = tuple(f"{force[i + 1]} - ({force[i]})" for i in range(n))
    Le = parse(L)
    check_motion(Le, qs, eom)
    middle = {q: parse(f"({q}_0 + {q}_1)/2") for q in qs} | {f"{q}_dot": parse(f"({q}_1 - {q}_0)/h") for q in qs}
    v = spec["values"]
    slope = pipeline_family.slope({a: pipeline_family.decimal(v[a]) for a in COEFFICIENTS if v[a]})
    return Derived(spec, L, eom, " + ".join(f"{q}_dot^2/2" for q in qs) + f" + {V}",
                   f"h*({to_str(substitute(Le, middle))})",
                   " + ".join(f"p{i}^2/2" for i in range(1, n + 1)) + f" + {V}",
                   slope, certificate(slope, v, n))


# ---------------------------------------------------------------- Lean statements and proofs

def lag_index(d: Derived, second: str) -> dict[str, int]:
    """q_i = i, then v_i or p_i = n + i, and the coefficients from 3n: the layout of the claims of links 1 and 2."""
    n = d.n
    return ({q: i for i, q in enumerate(d.coordinates)} | {second.format(i + 1): n + i for i in range(n)}
            | {a: 3 * n + i for i, a in enumerate(COEFFICIENTS)})


@deep
def preamble(d: Derived) -> str:
    """The texts of L, H and Ld as functions of vectors, in the layouts that links 1 to 3 use."""
    n, v = d.n, d.spec["values"]
    L = to_lean(parse(d.lagrangian), lag_index(d, "q{}_dot"))
    H = to_lean(parse(d.hamiltonian), lag_index(d, "p{}"))
    Ld = variational.lean_terms(variational.load_variational(d.claims()["3-discrete-lagrangian"]))["Ld"]
    return f"""/-- Positions, then velocities or momenta, then the coefficients. -/
def lagAt (a q v : ℕ → ℝ) : ℕ → ℝ := fun k => if k < {n} then q k else if k < {2 * n} then v (k - {n}) else a (k - {3 * n})
/-- Positions before the step, positions after it, the coefficients, and h. -/
def stepAt (a : ℕ → ℝ) (h : ℝ) (q0 q1 : ℕ → ℝ) : ℕ → ℝ := fun k =>
  if k < {n} then q0 k else if k < {2 * n} then q1 (k - {n}) else if k = {3 * n + 3} then h else a (k - {3 * n})
noncomputable def LF (a q v : ℕ → ℝ) : ℝ := ({L} : Expr).eval (lagAt a q v)
noncomputable def HF (a q p : ℕ → ℝ) : ℝ := ({H} : Expr).eval (lagAt a q p)
noncomputable def LdF (a : ℕ → ℝ) (h : ℝ) (q0 q1 : ℕ → ℝ) : ℝ := ({Ld} : Expr).eval (stepAt a h q0 q1)
/-- The coefficients of the input. -/
noncomputable def coef : ℕ → ℝ := fun k => if k = 0 then {v['a1']} else if k = 1 then {v['a2']} else {v['a3']}
"""


def slope_definition(d: Derived) -> str:
    return ("/-- The slope D(r, s) of a spring in the program, with the coefficients of the input. -/\n"
            f"def springD : Expr := {to_lean(parse(d.slope), {'q': 0, 'y': 6})}\n")


def spring_definitions(d: Derived) -> str:
    """The slope D of the program, the springs that belong to it, and the certificate."""
    v, c, rat = d.spec["values"], d.cert, checker().bound.gen.rat
    numbers = ",\n    ".join(", ".join(f"{k} := {c[k] if k in ('N', 'cells') else rat(c[k])}" for k in row)
                              for row in checker().bound.gen.ROWS)
    return f"""{slope_definition(d)}def springs : Springs where
  D := springD
  a₁ := {v['a1']}
  a₂ := {v['a2']}
  a₃ := {v['a3']}
  reads := by decide
  hD := by intro r s; simp only [springD, Expr.eval, famD, springEnv]; push_cast; ring
/-- The certificate for this input, from an untrusted search. -/
def cert : ChainNums ℚ :=
  {{ {numbers} }}
"""


def c_text(d: Derived) -> str:
    v, D = d.spec["values"], substitute(parse(d.slope), {"q": parse("r"), "y": parse("s")})
    kind = "sextic" if v["a3"] else "quartic" if v["a2"] else "harmonic"
    return chain_c.emit(d.n, window(d).rounds, D, f"{kind} chain")


def definitions(d: Derived, text: str) -> str:
    """What stands in front of the theorems: the preamble, the springs with their certificate, and the text of step.c as
    `source`. The options (no style checks, two limits on the search for proofs) do not change what the kernel accepts."""
    return (f"set_option linter.all false\nset_option maxRecDepth 1000000\nset_option maxHeartbeats 20000000\n{preamble(d)}{spring_definitions(d)}\n"
            "open PhysVerify.LagrangianToCode.CLoopReader (readLoops readLoops_defined Defined)\n"
            f"/-- The text of step.c, byte for byte. -/\n{pipeline.SOURCE}{pipeline.literal(text)}\n")


def window(d: Derived) -> Window:
    c, up = d.cert, pipeline_family._up
    rho = up(c["L"] ** c["J"] * c["_first"])
    momentum = up(c["Pb"] + root_above(d.n) * rho)
    return Window(c["J"], rho, momentum, up(2 * momentum * rho), tuple(c[k] * c["E"] for k in "ABC"))


def program(d: Derived) -> str:
    return f"(chainProg {d.n} springD {window(d).rounds})"


@deep
def lean_items(d: Derived) -> list[Item]:
    """Links 1 to 3 come from the theorems of LinksChainGeneral.lean, which hold for every n >= 1. What is left for this file is
    that its printed expressions are the ones of those theorems; the kernel computes that (`same`)."""
    n, files = d.n, d.claims()
    c1 = derivation.load_claim(files["1-equations-of-motion"])
    c2 = conserved.load_conserved(files["2-energy"])
    t = variational.lean_terms(variational.load_variational(files["3-discrete-lagrangian"]))
    def by(name: str, sames: int) -> str:
        return f"General.{name} (n := {n}) (by norm_num)" + " (by decide +kernel)" * sames
    lag = f"have e1 : LF a = lag {n} (a 0) (a 1) (a 2) := {by('lag_of_same', 1)} rfl\n"
    items = [
        Item(1, "link1", VERIFIED, derivation.statement("verified", c1), "exact " + by("link1_of_same", 3)),
        Item(2, "link2", VERIFIED, conserved.statement("verified", c2), "exact " + by("link2_of_same", 3)),
        Item(2, "energy_of_lagrangian", VERIFIED, f"∀ a : ℕ → ℝ, IsHamiltonian {n} (LF a) (HF a)",
             f"intro a\n{lag}have e2 : HF a = energy {n} (a 0) (a 1) (a 2) := {by('energy_of_same', 1)} rfl\n"
             "rw [e1, e2]\nexact hamiltonian_chain _ _ _ _"),
        Item(3, "is_the_chain", VERIFIED, f"∀ a : ℕ → ℝ, IsLagrangian {n} (LF a) (a 0) (a 1) (a 2)",
             f"intro a\n{lag}rw [e1]\nexact lag_chain _ _ _ _"),
        Item(3, "link3", VERIFIED,
             f"(Expr.dimOf {t['ctx']} {t['Ld']}).isSome = true ∧ ∀ (a : ℕ → ℝ) (h : ℝ), Link3 (LF a) (LdF a h) h",
             f"refine ⟨{by('units_of_same', 2)}, fun a h => ?_⟩\n{lag}"
             f"have e2 : LdF a h = dlag {n} (a 0) (a 1) (a 2) h := {by('dlag_of_same', 1)} rfl\n"
             "rw [e1, e2]\nexact link3_chain _ _ _ _ _"),
        Item(4, "spring_physOK", VERIFIED, "∀ env : ℕ → ℝ, springD.physOK env", "intro env\nsimp [springD, Expr.physOK]"),
        Item(4, "spring_roundable", VERIFIED, "springD.Roundable",
             "unfold springD\nrepeat' first | exact trivial | exact lit_roundable (by decide +kernel) | refine ⟨?_, ?_⟩"),
        Item(4, "certificate", VERIFIED, f"cert.check springs {window(d).rounds} = true", "decide +kernel"),
    ]
    links = link_statements(d)
    items += [Item(4, "links_4_to_6", VERIFIED, " ∧\n  ".join(f"({s})" for s in links), links_proof(d))]
    items += [Item(4 + i, f"link{4 + i}", VERIFIED, s, f"exact links_4_to_6.{p}") for i, (s, p) in enumerate(zip(links, ("1", "2.1", "2.2")))]
    return items + text_items(d, items[-1].statement)


def _dyadic(x: Fraction) -> str:
    k = x.denominator.bit_length() - 1
    return f"({x.numerator} / 2 ^ {k})" if k else f"({x})"


def link_statements(d: Derived) -> list[str]:
    """Links 4, 5 and 6 at the numbers of the input."""
    n, v, w, root = d.n, d.spec["values"], window(d), f"√(({d.n} : ℕ) : ℝ)"
    a, h, H = " ".join(f"({v[k]})" for k in COEFFICIENTS), f"({v['h']})", f"({v['H_max']})"
    P, E, top, (A, B, C) = program(d), f"({v['H_max'] / 2})", f"({H} * (1 + 1 / 2 ^ 10))", w.rounded
    exact = f"({_dyadic(w.drift)} * {root})"
    rounded = f"(({A} + {B} * {root} + {C} * ({root} * √((({n} : ℕ) : ℝ) + 1))) * MidpointRounding.u)"
    return [f"Link4 {n} {P} (LdF coef {h}) (HF coef) (defect {n} {a} {h}) {h} {top} {_dyadic(w.rho)}",
            f"∀ M : ℕ, M * {exact} ≤ {H} / 2 ^ 10 → Link5 {n} {P} (HF coef) {h} {E} {top} {exact} M",
            f"∀ M : ℕ, M * {rounded} ≤ {E} / 2 ^ 10 → Link6 {n} {P} (HF coef) {h} {E} {rounded} M"]


def links_proof(d: Derived) -> str:
    """The theorem `links_of_check`, with r = rho, d = drift √n and e = the bound of link 6. Lean proves that they are large enough."""
    n, v, w, J = d.n, d.spec["values"], window(d), window(d).rounds
    (a1, a2, a3), h, H, E = [f"({v[k]})" for k in COEFFICIENTS], f"({v['h']})", f"({v['H_max']})", f"({v['H_max'] / 2})"
    root, r, p, m = f"√(({n} : ℕ) : ℝ)", _dyadic(w.rho), _dyadic(w.momentum), _dyadic(w.drift)
    return f"""have s0 := Real.sqrt_nonneg (({n} : ℕ) : ℝ)
have r0 := (facts certificate).r0
have s1 : {root} ≤ ({root_above(n)}) := (Real.sqrt_le_left (by norm_num)).mpr (by norm_num)
have hr : resid springs cert {J} ≤ {r} := by norm_num [resid, famD, cert, springs]
have t : {root} * resid springs cert {J} ≤ {root} * {r} := mul_le_mul_of_nonneg_left hr s0
have t1 : {root} * {r} ≤ ({root_above(n)}) * {r} := mul_le_mul_of_nonneg_right s1 (by norm_num)
have pb : (cert.Pb : ℝ) + ({root_above(n)}) * {r} ≤ {p} := by norm_num [cert]
have a : (cert.Pb : ℝ) + {root} * resid springs cert {J} ≤ {p} := by linarith
have hd : drift springs cert {J} {n} ≤ {m} * {root} := by
  unfold drift
  calc _ ≤ 2 * ({p} * ({root} * {r})) :=
        mul_le_mul_of_nonneg_left (mul_le_mul a t (mul_nonneg s0 r0) (by norm_num)) (by norm_num)
    _ = (2 * {p} * {r}) * {root} := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_right (by norm_num) s0
have k := links_of_check (S := springs) spring_physOK spring_roundable certificate (n := {n}) (by norm_num)
  (by norm_num [cert]) (a1 := {a1}) (a2 := {a2}) (a3 := {a3}) (h := {h}) (E := {E})
  (by norm_num [springs]) (by norm_num [springs]) (by norm_num [springs]) (by norm_num) (by norm_num [cert])
  (by norm_num [cert]) (by norm_num) hr hd rfl
  (by simpa [coef] using is_the_chain coef) (link3.2 coef {h}) (energy_of_lagrangian coef)
have e : cert.cn {n} * MidpointRounding.u * {E} = ({w.rounded[0]} + {w.rounded[1]} * {root} +
    {w.rounded[2]} * ({root} * √((({n} : ℕ) : ℝ) + 1))) * MidpointRounding.u := by
  simp only [ChainNums.cn, cert]
  push_cast
  ring
have top : 2 * {E} * (1 + 1 / 2 ^ 10) = ({H} * (1 + 1 / 2 ^ 10) : ℝ) := by norm_num
have room : 2 * {E} / 2 ^ 10 = ({H} / 2 ^ 10 : ℝ) := by norm_num
rw [e, top, room] at k
exact k"""


def text_items(d: Derived, link6: str) -> list[Item]:
    """Link 7a. `link6`: the statement of link 6, which is said again of every program that the text reads back as."""
    if link6.count(program(d)) != 1:
        raise AssertionError("the program is not once in the statement of link 6")
    read = f"readLoops {2 * d.n} 1 source = some"
    return [
        Item("7a", "reads_back", VERIFIED, f"{read} {program(d)}", "read_chain source"),
        Item("7a", "text_to_bound", VERIFIED, f"(∃ P, {read} P) ∧ ∀ P, {read} P → {link6.replace(program(d), 'P')}",
             "refine ⟨⟨_, reads_back⟩, fun P h => ?_⟩\nobtain rfl := Option.some.inj (reads_back.symm.trans h)\nexact link6"),
        Item("7a", "text_defined", VERIFIED, f"∀ P, {read} P → Defined (· < {2 * d.n} + 1) P", "exact fun _ => readLoops_defined"),
    ]


def lean_source(items: list[Item], before: str) -> str:
    """The Lean file, character for character what `lean_backend.check_batch` runs. `before`: the definitions."""
    return (f"import {MODULES}\nopen {OPENS}\n\n{before}\n"
            + "".join(lean_backend._theorem(i.name, i.statement, i.proof) + "\n" for i in items))


def lean_check(items: list[Item], before: str, folder: Path) -> dict:
    """Lean's answer to each item. The chain's Lean files are compiled into `folder` first, unless they are there already."""
    failed = checker().compile_into(folder)
    if failed:
        return {i.name: lean_backend.LeanResult(False, set(), failed) for i in items}
    old = os.environ.get("LEAN_PATH")
    os.environ["LEAN_PATH"] = str(folder.resolve())            # `lake env` puts its own paths after these
    try:
        return lean_backend.check_batch([(i.name, i.statement, i.proof) for i in items], preamble=before,
                                        module=MODULES, opens=OPENS)
    finally:
        if old is None:
            del os.environ["LEAN_PATH"]
        else:
            os.environ["LEAN_PATH"] = old


# ---------------------------------------------------------------- link 7b: the test of the C

def energy(v: dict[str, Fraction], z: list[float], number: type = Fraction) -> Fraction | float:
    """H at z = (q, p); exact in Fractions."""
    n = len(z) // 2
    q = [number(0), *map(number, z[:n]), number(0)]
    s2 = [(b - a) ** 2 for a, b in zip(q, q[1:])]
    return sum(number(p) ** 2 for p in z[n:]) / 2 + sum(v["a1"] * x + v["a2"] * x ** 2 + v["a3"] * x ** 3 for x in s2)


SHARES = (1 - 2 ** -20, 1 - 2 ** -20, 1 / 2, 1 / 1000)      # H_0 / H_max of the starts of the test


def starts(d: Derived) -> list[list[float]]:
    """Random directions, each scaled until H_0 is just below its share of H_max. `c_test` computes H_0 again, exactly."""
    v, rng, out = d.spec["values"], random.Random(d.n), []
    for share in SHARES:
        z, low, high = [rng.gauss(0, 1) for _ in range(2 * d.n)], 0.0, 1.0
        while energy(v, [high * x for x in z], float) <= share * v["H_max"]:
            high *= 2
        for _ in range(60):
            middle = (low + high) / 2
            inside = energy(v, [middle * x for x in z], float) <= share * v["H_max"]
            low, high = (middle, high) if inside else (low, middle)
        out.append([low * x for x in z])
    return out


def _python(e, names: dict[str, str]) -> str:
    """An expression as Python text, with a bracket around every operation."""
    if e.kind in ("add", "sub", "mul"):
        a, b = (_python(x, names) for x in e.args)
        return f"({a} {dict(add='+', sub='-', mul='*')[e.kind]} {b})"
    return names[e.name] if e.kind == "var" else f"({e.q.numerator} / {e.q.denominator})"


def assignments(d: Derived) -> list[str]:
    """`chainProg n springD J` of ChainProgram.lean as Python assignments, in its order, with its variable numbers: q_i = i,
    p_i = n + i, h = 2n, then m, y, r, s and d. It is written from the Lean definition, not from the C printer."""
    n, J, D = d.n, window(d).rounds, parse(d.slope)
    v, h, m, y, r, s, slope = "v[{}]".format, 2 * d.n, 2 * d.n + 1, 3 * d.n + 1, 4 * d.n + 1, 5 * d.n + 2, 6 * d.n + 3

    def stretch(to: int, x: int) -> list[str]:
        ends = [v(x), *(f"({v(x + b)} - {v(x + b - 1)})" for b in range(1, n)), f"(-{v(x + n - 1)})"]
        return [f"{v(to + b)} = {e}" for b, e in enumerate(ends)]
    moved = [f"({v(i)} + ({v(h)} * {v(m + i)}))" for i in range(n)]
    one = [*(f"{v(y + i)} = {e}" for i, e in enumerate(moved)), *stretch(s, y),
           *(f"{v(slope + b)} = {_python(D, {'q': v(r + b), 'y': v(s + b)})}" for b in range(n + 1)),
           *(f"{v(m + i)} = ({v(n + i)} - (((1 / 2) * {v(h)}) * ({v(slope + i)} - {v(slope + i + 1)})))" for i in range(n))]
    return [*stretch(r, 0), *(f"{v(m + i)} = {v(n + i)}" for i in range(n)), *(J * one),
            *(f"{v(i)} = {e}" for i, e in enumerate(moved)), *(f"{v(n + i)} = (((2 / 1) * {v(m + i)}) - {v(n + i)})" for i in range(n))]


def c_bits(exe: Path, z: list[float], h: float, steps: int) -> list[list[str]]:
    """The state after every step of the compiled C, as hex doubles."""
    done = subprocess.run([exe, str(steps), "1", *(x.hex() for x in [*z, h])], capture_output=True, text=True, check=True, timeout=600)
    return [[float.fromhex(x).hex() for x in line.split()] for line in done.stdout.splitlines()]


def python_bits(lines: list[str], z: list[float], h: float, steps: int) -> list[list[str]]:
    n, code, out = len(z) // 2, compile("\n".join(lines), "chainProg", "exec"), []
    v = [float("nan")] * (7 * n + 4)
    v[:2 * n + 1] = [*z, h]
    for _ in range(steps):
        exec(code, {"v": v})
        out.append([x.hex() for x in v[:2 * n]])
    return out


def c_test(d: Derived, text: str, workdir: Path) -> tuple[str, str, str]:
    """(verdict, what backs it, note). Compile the text and compare every number after every step, bit for bit, with the
    assignment list of the program of link 6 in Python doubles. That list is written from ChainProgram.lean, not from the C."""
    if shutil.which("cc") is None:
        return NOT_TESTED, "no C compiler here", ""
    try:
        exe = checker().reader.build(text, d.n, workdir, pipeline.CFLAGS)
    except subprocess.CalledProcessError as ex:
        return TEST_FAILED, "the C file does not compile: " + " ".join(ex.stderr.split())[:200], ""
    if (workdir / "step.c").read_bytes() != text.encode():
        raise NotTheText("the file given to the C compiler is not the text of step.c")
    zs, steps, lines = starts(d), min(1000, max(10, 8000 // d.n)), assignments(d)
    H, H_max = [energy(d.spec["values"], z) for z in zs], d.spec["values"]["H_max"]
    h = float(d.spec["values"]["h"])
    if max(H) > H_max:
        raise AssertionError("a start is outside the range of link 6")
    for i, z in enumerate(zs, 1):
        try:
            got = c_bits(exe, z, h, steps)
        except subprocess.CalledProcessError as ex:
            return TEST_FAILED, f"start {i}: the C program stopped with exit code {ex.returncode}", ""
        want = python_bits(lines, z, h, steps)
        if got != want:
            k = next((k for k, (a, b) in enumerate(zip(got, want), 1) if a != b), len(got) + 1)
            return TEST_FAILED, f"start {i}, step {k}: the C and the Python doubles differ", ""
    return (TESTED, f"{len(zs)} starts x {steps} steps x {2 * d.n} doubles, every bit equal to the Python doubles; {pipeline.compiler()}",
            f"the starts are inside the range of link 6. H_0 / H_max, from exact fractions: {', '.join(f'{float(x / H_max):.7g}' for x in H)}")


# ---------------------------------------------------------------- the report

SIDE = ["energy_of_lagrangian", "is_the_chain", "link3", "spring_physOK", "spring_roundable", "certificate", "links_4_to_6"]
NEED = {1: ["link1"], 2: ["link2", "energy_of_lagrangian"], 3: ["is_the_chain", "link3"],
        4: [*SIDE, "link4"], 5: [*SIDE, "link5"], 6: [*SIDE, "link6"],
        "7a": ["reads_back", "text_to_bound", "text_defined"]}
WHAT = {
    1: "L gives the {n} equations of motion qi_ddot = V'(s_(i+1)) - V'(s_i), symbolic in a1, a2, a3.\n"
       "      L = {lagrangian}",
    2: "along the motion the energy sum qi_dot^2/2 + sum V(s) never changes, and it is sum v_i dL/dv_i - L",
    3: "with the midpoint rule, an input and not derived from L, the discrete Lagrangian is h L((q0+q1)/2, (q1-q0)/h).\n"
       "      L is the chain of {n} particles, {springs} equal springs and two walls. Link 4 compares the program with it",
    4: "at {values}: one step (q,p) -> (q',p') of {program} in exact arithmetic satisfies, for each i,\n"
       "        p_i  = -D1_i Ld(q,q') + defect_i - rho_i,   p'_i = D2_i Ld(q,q') - defect_i + rho_i,   |rho_i| <= {rho}\n"
       "      with the same defect_i and rho_i in both. The defect is written out in LinksChainStep.lean (`defect`).\n"
       "      So the program solves the midpoint discrete Euler-Lagrange equations only up to the defect (and rho).\n"
       "      Range: h = {h}, H(q,p) <= {H} (1 + 2^-10)",
    5: "exact arithmetic, at {values}: |H_k - H_0| <= k * {exact}\n"
       "      after k steps of the program, H the energy of L. This is not exact conservation: the iteration stops after\n"
       "      {rounds} rounds. Range: h = {h}, H_0 <= {H}, k <= {exact_steps}",
    6: "doubles, at {values}: with every operation rounded to nearest, |H_k - H_0| <= k * {rounded}\n"
       "      after k steps of the program, H evaluated exactly on the computed states; no operation overflows or divides\n"
       "      by 0. The bound is absolute: for H_0 far below {H} it is weak. Range: h = {h}, H_0 <= {H}, k <= {rounded_steps}",
    "7a": "the text of step.c reads back as the program of link 6 ({program}): theorem reads_back.\n"
          "      Link 6 holds for the program that our reader reads: theorem text_to_bound. That program reads no variable\n"
          "      before it has a value: theorem text_defined.\n"
          "      NOT proved: that every index is inside its own array. The trusted reader `readLoops` checks that",
    "7b": pipeline.WHAT["7b"],
}
DEFINITIONS = {3: "Link3, IsLagrangian", 4: "Link4, IsLagrangian, IsHamiltonian, defect, chainProg",
               5: "Link5, IsLagrangian, IsHamiltonian, chainProg",
               6: "Link6, IsLagrangian, IsHamiltonian, chainProg, RExec, IsNearest, Check"}
TRUST = pipeline.TRUST | {
    "7a": f"{LEAN}; our reader `readLoops` with its index check (CLoopReader.lean, CReader.lean): what this small\n"
          "                 part of C means; REval and RExec (what a rounded run of a program is); the comparison of the bytes of\n"
          "                 step.c with the text in Chain.lean, in Python",
}


def root_above(n: int) -> Fraction:
    """A rational that is at least √n, by less than 10^-9."""
    return Fraction(isqrt(n * 10 ** 18) + 1, 10 ** 9)


def step_bounds(n: int, w: Window) -> tuple[Fraction, Fraction]:
    """Rationals at least the bounds per step of links 5 and 6."""
    a, b, (A, B, C) = root_above(n), root_above(n + 1), w.rounded
    return w.drift * a, (A + B * a + C * a * b) / 2 ** 53


def _up(x: Fraction) -> str:
    """Three digits, rounded up."""
    text = f"{float(x):.2e}"
    if Fraction(text) < x:
        m, e = text.split("e")
        text = f"{float(m) + 0.01:.2f}e{e}"
    if Fraction(text) < x:
        raise AssertionError(f"{text} is below {float(x)}")
    return text


def _what(d: Derived, link: int | str) -> str:
    v, w = d.spec["values"], window(d)
    exact, rounded = step_bounds(d.n, w)
    return WHAT[link].format(
        n=d.n, springs=d.n + 1, lagrangian=d.lagrangian if d.n <= 4 else f"(in {d.n} coordinates, see 1-equations-of-motion.json)",
        values=", ".join(f"{a} = {v[a]}" for a in COEFFICIENTS), h=v["h"], H=v["H_max"], rounds=w.rounds,
        program=program(d)[1:-1], rho=_up(w.rho), exact=_up(exact), rounded=_up(rounded),
        exact_steps=f"{v['H_max'] / ROOM // exact:,}", rounded_steps=f"{v['H_max'] / 2 / ROOM // rounded:,}")


def _trust(link: int | str) -> str:
    if link in DEFINITIONS:
        return (f"{LEAN}; the definitions {DEFINITIONS[link]} and the generated expressions in Chain.lean"
                + (". It says nothing about C: that is link 7" if link == 6 else ""))
    return TRUST[link]


def rows(d: Derived, items: list[Item], results: dict, before: str, c_result: tuple[str, str, str], mismatch: str = "") -> list[Row]:
    """`before`: the definitions that Lean checked. `mismatch`: why the files are not about one text, else empty."""
    out = []
    for link in (*range(1, 7), "7a"):
        mine = [i for i in items if i.name in NEED[link] or (i.link == link and i.name not in SIDE)]
        verdict, backed, note = pipeline.judge(items, mine, NEED[link], results, before)
        if link == "7a" and (mismatch or out[5].verdict != VERIFIED and not note.startswith("reads_back")):
            verdict, backed = UNKNOWN, "nothing"
            note = mismatch or f"text_to_bound rests on link 6, which is {out[5].verdict}"
        out.append(Row(link, _what(d, link), verdict, backed, _trust(link), note))
    tested, backed, note = c_result
    if tested == TESTED and out[6].verdict != VERIFIED:
        note += ".\n                 Tested against the program of link 6 only: 7a does not show that the reader reads that program"
    return [*out, Row("7b", _what(d, "7b"), tested, backed, _trust("7b"), note)]


def summary(rs: list[Row]) -> str:
    if exit_code(rs):
        left = [f"link {r.link} is {r.verdict}" for r in rs if r.verdict not in (VERIFIED, TESTED)]
        return "The chain of links is NOT complete: " + "; ".join(left) + "."
    return ("Links 1 to 6 are proved for this n, at these coefficients and this h, for energies and steps up to the limits in the\n"
            "rows. Link 7a is proved, given our reader of C: the bytes of step.c mean the program of link 6. Not covered: the C\n"
            "compiler and the hardware are tested (7b), not proved. That each index is inside its array is checked by the trusted\n"
            "reader, not proved. Links 5 and 6 bound the energy only: nothing is claimed about phase or position, and the program\n"
            "is not shown to be symplectic. Other numbers need another certificate; where our search finds none, they are refused.")


def write(d: Derived, items: list[Item], out: Path, text: str | None = None) -> list[Path]:
    """The claim files, step.c, and Chain.lean with the bytes of step.c as they are on the disk. `text`: a wrong C, for the traps."""
    out.mkdir(parents=True, exist_ok=True)
    claims = {out / f"{k}.json": json.dumps(c, indent=2) + "\n" for k, c in d.claims().items()}
    for path, claim in claims.items():
        path.write_text(claim)
    step_c, chain = out / "step.c", out / "Chain.lean"
    step_c.write_bytes((c_text(d) if text is None else text).encode())
    chain.write_bytes(lean_source(items, definitions(d, step_c.read_bytes().decode())).encode())
    return [*claims, step_c, chain]


def run_chain(d: Derived, folder: Path, check: Callable | None = None, out: Path | None = None) -> list[Row]:
    """Lean on the step.c in `out`, then the C compiler on the same bytes. `folder`: for the compiled Lean files. `check`: stands
    in for Lean in the tests. `out`: a folder that `write` has filled; without it, the files go to a temporary one."""
    items = lean_items(d)

    def go(files: Path) -> list[Row]:
        step_c = files / "step.c"
        before = definitions(d, step_c.read_bytes().decode(errors="replace"))
        results = (check or lean_check)(items, before, folder)
        try:
            text = pipeline.same_text(files / "Chain.lean", step_c, lean_source(items, before))
            with tempfile.TemporaryDirectory() as tmp:
                return rows(d, items, results, before, c_test(d, text, Path(tmp)))
        except NotTheText as why:
            return rows(d, items, results, before, (NOT_TESTED, str(why), ""), str(why))
    return pipeline.in_folder(go, lambda files: write(d, items, files), out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m physverify.pipeline_chain", description=__doc__.split("\n\n")[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--compiled", type=Path, help="folder with the compiled Lean files from an earlier run (default: OUT/lean)")
    a = ap.parse_args(argv)
    try:
        d = derive(load(a.file))
    except (Refused, ValueError, OSError) as ex:
        print(f"REFUSED: {ex}")
        return 3
    spec = d.spec
    written = write(d, lean_items(d), a.out)
    print(f'{spec["name"]}: n = {d.n}, V = {spec["potential"]}')
    print(f'input: the rule "{RULE}". It is chosen, not derived from L.')
    print(f"program: {program(d)[1:-1]} (ChainProgram.lean)")
    print(f"wrote {', '.join(p.name for p in written)} in {a.out}\n", flush=True)
    rs = run_chain(d, a.compiled or a.out / "lean", out=a.out)
    print(pipeline.table(rs))
    print("\n" + summary(rs))
    return exit_code(rs)


if __name__ == "__main__":
    sys.exit(main())

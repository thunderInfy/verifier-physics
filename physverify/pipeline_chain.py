"""Links 1 to 6 for n particles between two walls, joined by equal springs V(s) = a1 s^2 + a2 s^4 + a3 s^6.

    uv run python -m physverify.pipeline_chain research/lagrangian-to-code/chain-sextic.json --out DIR

The input has n, the potential of one spring, the coefficients, the step size h and the largest start energy H_max. Python
writes the Lagrangian in n coordinates, and derives from it the equations of motion, the energy and the midpoint discrete
Lagrangian (untrusted). Lean checks them for this n, and applies the theorems of LinksChainS.lean to them. The program is
`chainProg n sexticD J` of ChainProgram.lean.

Links 1 to 3 are symbolic in a1, a2, a3. Links 4 to 6 hold only at the numbers of the certificates in ChainBoundS.lean
(H_max = 1) and ChainBoundS1.lean (H_max = 2), so every other set of numbers is refused. Link 7, the C text,
is not done here. The one-particle chain is in `pipeline.py`, which this module only imports.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from math import isqrt
from pathlib import Path

from . import conserved, derivation, lean_backend, pipeline, pipeline_family, variational
from .expr import diff, parse, substitute, to_lean, to_str
from .pipeline import EVAL, LEAN, VERIFIED, Item, Refused, Row
from .variational import NotPolynomial, p_add, to_poly

HERE = pipeline.ROOT / "research/lagrangian-to-code/lean"
RULE = "energy-keeping chain"
FORM = "a1*s^2 + a2*s^4 + a3*s^6"
COEFFICIENTS = ("a1", "a2", "a3")
KEYS = {"name", "integrator", "n", "potential", "values"}
OPTIONAL = {"masses", "springs"}
# The certificates are all for these numbers and for n up to one of SIZES.
SIZES = (32, 1024)
VALUES = {"a1": Fraction(1, 2), "a2": Fraction(1, 4), "a3": Fraction(1, 8), "h": Fraction(1, 8)}


@dataclass(frozen=True)
class Window:
    """The certificates for one H_max, with the numbers of their theorems in LinksChainS.lean."""
    suffix: str                                   # of the names of the certificates and the theorems
    rounds: int
    top: str                                      # link 4: the largest energy before the step
    bits: int                                     # link 4: |rho_i| <= 2^-bits
    drift: int                                    # link 5: H changes by at most drift 2^-bits √n per step
    rounded: tuple[Fraction, Fraction, Fraction]  # link 6: by at most (A + B √n + C √n √(n+1)) 2^-53 per step
    slack: int                                    # links 5 and 6: up to a sum of 2^-slack, and half of that


WINDOWS = {
    Fraction(1): Window("", 20, "(1 + 1 / 2 ^ 10)", 54, 3, (Fraction(65, 32), Fraction(745, 16), Fraction(425, 32)), 10),
    Fraction(2): Window("E1", 35, "(2 * (1 + 1 / 2 ^ 10))", 52, 5, (Fraction(65, 16), Fraction(1841, 8), Fraction(941, 16)), 9),
}
NOT_DONE = "NOT DONE"
MODULES = "PhysVerify.EulerLagrange\nimport PhysVerify.Conserved\nimport LinksChainS"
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
    """The input with `values` as Fractions. Refused if it is not a chain that a certificate covers."""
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
    if not isinstance(values, dict) or set(values) != {*VALUES, "H_max"}:
        got = sorted(values) if isinstance(values, dict) else type(values).__name__
        raise Refused(f"`values` must have exactly the keys {[*VALUES, 'H_max']}, got {got}")
    values = {k: _number(k, values[k]) for k in (*VALUES, "H_max")}
    _masses(spec.get("masses"), n)
    _springs(spec.get("springs"), n, values)
    if n > max(SIZES):
        raise Refused(f"n = {n} is above the largest n of a certificate, {max(SIZES)}")
    wrong = [f"{k} = {values[k]} (the certificates have {VALUES[k]})" for k in VALUES if values[k] != VALUES[k]]
    if values["H_max"] not in WINDOWS:
        wrong.append(f"H_max = {values['H_max']} (the certificates have {' or '.join(map(str, WINDOWS))})")
    if wrong:
        raise Refused("no certificate is for these numbers: " + ", ".join(wrong))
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
    slope: str                  # the spring's D(q, y) of the program, with the numbers in it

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


def derive(spec: dict) -> Derived:
    n, s = spec["n"], stretches(spec["n"])
    qs = [f"q{i}" for i in range(1, n + 1)]
    V = " + ".join(f"a1*{x}^2 + a2*{x}^4 + a3*{x}^6" for x in s)
    force = [f"2*a1*{x} + 4*a2*{x}^3 + 6*a3*{x}^5" for x in s]          # V' of each spring
    L = " + ".join(f"{q}_dot^2/2" for q in qs) + f" - ({V})"
    eom = tuple(f"{force[i + 1]} - ({force[i]})" for i in range(n))
    Le = parse(L)
    for q, e in zip(qs, eom, strict=True):                              # the mass is 1
        if p_add(to_poly(diff(Le, q), {}), to_poly(parse(e), {}), -1):
            raise AssertionError(f"dL/d{q} is not {e}")
    middle = {q: parse(f"({q}_0 + {q}_1)/2") for q in qs} | {f"{q}_dot": parse(f"({q}_1 - {q}_0)/h") for q in qs}
    v = spec["values"]
    return Derived(spec, L, eom, " + ".join(f"{q}_dot^2/2" for q in qs) + f" + {V}",
                   f"h*({to_str(substitute(Le, middle))})",
                   " + ".join(f"p{i}^2/2" for i in range(1, n + 1)) + f" + {V}",
                   pipeline_family.slope({a: pipeline_family.decimal(v[a]) for a in COEFFICIENTS}))


# ---------------------------------------------------------------- Lean statements and proofs

def lag_index(d: Derived, second: str) -> dict[str, int]:
    """q_i = i, then v_i or p_i = n + i, and the coefficients from 3n: the layout of the claims of links 1 and 2."""
    n = d.n
    return ({q: i for i, q in enumerate(d.coordinates)} | {second.format(i + 1): n + i for i in range(n)}
            | {a: 3 * n + i for i, a in enumerate(COEFFICIENTS)})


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


def window(d: Derived) -> Window:
    return WINDOWS[d.spec["values"]["H_max"]]


def program(d: Derived) -> str:
    return f"(chainProg {d.n} sexticD {window(d).rounds})"


def motion_proof(c: derivation.Claim) -> str:
    """Link 1 for a mass matrix that is 1: each Euler-Lagrange expression is left side minus right side of its equation.
    (The proof search of tools/eulerlagrange.py inverts the mass matrix, and does that for at most two coordinates.)"""
    from .tools.eulerlagrange import NONZERO, UNFOLD
    n, x = c.n, c.index()
    L, sides = to_lean(c.lagrangian, x), [(to_lean(a, x), to_lean(b, x)) for a, b in c.eom]
    ok = f"simp [{UNFOLD}] <;> norm_num [{NONZERO}]"
    equal = "".join(f"have e{k} : (EL {n} {k} {L}).eval env = Expr.eval env {a} - Expr.eval env {b} := by\n"
                    f"  simp [{UNFOLD}]\n  try ring\n" for k, (a, b) in enumerate(sides))
    there = "\n".join(f"  · exact sub_eq_zero.1 (e{k}.symm.trans (hE {k} (by decide)))" for k in range(n))
    back = "\n".join(f"  · exact e{k}.trans (sub_eq_zero.2 (hC (⟨{a}, {b}⟩ : Law) (by simp)))"
                     for k, (a, b) in enumerate(sides))
    return derivation.witness_proof(c, derivation.find_witness(c)) + f"""intro env _
{equal}refine ⟨⟨?_, ?_⟩, ?_, ?_, ?_⟩
· {ok}
· intro k hk
  interval_cases k <;> {ok}
· simp [PhysOK, Expr.physOK, Expr.eval]
· intro hE c hc
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hc
  rcases hc with {' | '.join(['rfl'] * n)}
{there}
· intro hC k hk
  interval_cases k
{back}"""


def lean_items(d: Derived) -> list[Item]:
    from .tools import conserved as TC
    n, v, files = d.n, d.spec["values"], d.claims()
    c1 = derivation.load_claim(files["1-equations-of-motion"])
    c2 = conserved.load_conserved(files["2-energy"])
    velocities = [parse(f"{q}_dot") for q in d.coordinates]             # dH/dt = sum v_i EL_i
    items = [
        Item(1, "link1", VERIFIED, derivation.statement("verified", c1), motion_proof(c1)),
        Item(2, "link2", VERIFIED, conserved.statement("verified", c2), conserved.PREFIX + TC.verified_tactic(c2, velocities)),
    ]

    t = variational.lean_terms(variational.load_variational(files["3-discrete-lagrangian"]))
    run = f"{EVAL}, Finset.sum_range_succ, str"
    items += [
        Item(2, "energy_of_lagrangian", VERIFIED, f"∀ a : ℕ → ℝ, IsHamiltonian {n} (LF a) (HF a)",
             "intro a\n"
             f"have e1 : LF a = lag {n} (a 0) (a 1) (a 2) := by\n  funext q v\n  simp [LF, lagAt, lag, {run}]\n  try ring\n"
             f"have e2 : HF a = energy {n} (a 0) (a 1) (a 2) := by\n  funext q p\n  rw [energy_eq]\n"
             f"  simp [HF, lagAt, {run}]\n  try ring\n"
             "rw [e1, e2]\nexact hamiltonian_chain _ _ _ _"),
        Item(3, "is_the_chain", VERIFIED, f"∀ a : ℕ → ℝ, IsLagrangian {n} (LF a) (a 0) (a 1) (a 2)",
             f"intro a q v\nsimp [LF, lagAt, {run}]\ntry ring"),
        Item(3, "link3", VERIFIED,
             f"(Expr.dimOf {t['ctx']} {t['Ld']}).isSome = true ∧ ∀ (a : ℕ → ℝ) (h : ℝ), Link3 (LF a) (LdF a h) h",
             "refine ⟨by decide, fun a h q0 q1 => ?_⟩\nsimp [LF, LdF, lagAt, stepAt, Expr.eval]"),
        Item(4, "slope_of_program", VERIFIED, f"{to_lean(parse(d.slope), {'q': 0, 'y': 6})} = sexticD", "rfl"),
    ]
    c, h, root = [f"({v[a]})" for a in COEFFICIENTS], f"({v['h']})", f"√(({n} : ℕ) : ℝ)"
    ld, P, E = f"(LdF coef {h})", program(d), f"({v['H_max'] / 2})"
    w = window(d)
    exact, (A, B, C) = f"({w.drift} / 2 ^ {w.bits} * {root})", w.rounded
    rounded = f"(({A} + {B} * {root} + {C} * ({root} * √((({n} : ℕ) : ℝ) + 1))) * MidpointRounding.u)"
    use = (f"have k := {_theorem(d)} (n := {n}) (by norm_num) (by norm_num) (LF coef) (LdF coef {h}) (HF coef)\n"
           "  (by simpa [coef] using is_the_chain coef) (link3.2 coef _) (energy_of_lagrangian coef)\n")
    return items + [
        Item(4, "link4", VERIFIED, f"Link4 {n} {P} {ld} (HF coef) (defect {n} {' '.join(c)} {h}) {h} {w.top} (1 / 2 ^ {w.bits})",
             use + "exact k.1"),
        Item(5, "link5", VERIFIED, f"∀ M : ℕ, M * {exact} ≤ 1 / 2 ^ {w.slack} → "
             f"Link5 {n} {P} (HF coef) {h} {E} {w.top} {exact} M", use + "exact k.2.1"),
        Item(6, "link6", VERIFIED, f"∀ M : ℕ, M * {rounded} ≤ 1 / 2 ^ {w.slack + 1} → Link6 {n} {P} (HF coef) {h} {E} {rounded} M",
             use + "exact k.2.2"),
    ]


def _theorem(d: Derived) -> str:
    return f"sexticLinks{min(N for N in SIZES if d.n <= N)}{window(d).suffix}"


def lean_source(d: Derived, items: list[Item]) -> str:
    """The Lean file, character for character what `lean_backend.check_batch` runs."""
    return (f"import {MODULES}\nopen {OPENS}\n\n{preamble(d)}\n"
            + "".join(lean_backend._theorem(i.name, i.statement, i.proof) + "\n" for i in items))


def lean_check(d: Derived, items: list[Item], folder: Path) -> dict:
    """Lean's answer to each item. The chain's Lean files are compiled into `folder` first, unless they are there already."""
    failed = checker().compile_into(folder)
    if failed:
        return {i.name: lean_backend.LeanResult(False, set(), failed) for i in items}
    old = os.environ.get("LEAN_PATH")
    os.environ["LEAN_PATH"] = str(folder.resolve())            # `lake env` puts its own paths after these
    try:
        return lean_backend.check_batch([(i.name, i.statement, i.proof) for i in items], preamble=preamble(d),
                                        module=MODULES, opens=OPENS)
    finally:
        if old is None:
            del os.environ["LEAN_PATH"]
        else:
            os.environ["LEAN_PATH"] = old


# ---------------------------------------------------------------- the report

SIDE = ["energy_of_lagrangian", "is_the_chain", "link3", "slope_of_program"]
NEED = {1: ["link1"], 2: ["link2", "energy_of_lagrangian"], 3: ["is_the_chain", "link3"],
        4: [*SIDE, "link4"], 5: [*SIDE, "link5"], 6: [*SIDE, "link6"]}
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
       "      by 0. The bound is absolute: for H_0 far below 1 it is weak. Range: h = {h}, H_0 <= {H}, k <= {rounded_steps}",
}
DEFINITIONS = {3: "Link3, IsLagrangian", 4: "Link4, IsLagrangian, IsHamiltonian, defect, chainProg",
               5: "Link5, IsLagrangian, IsHamiltonian, chainProg",
               6: "Link6, IsLagrangian, IsHamiltonian, chainProg, RExec, IsNearest, Check"}
SEVENTH = Row(7, "the C text", NOT_DONE, "nothing", "nothing", "not done for the chain yet")


def root_above(n: int) -> Fraction:
    """A rational that is at least √n, by less than 10^-9."""
    return Fraction(isqrt(n * 10 ** 18) + 1, 10 ** 9)


def step_bounds(n: int, w: Window) -> tuple[Fraction, Fraction]:
    """Rationals at least the bounds per step of links 5 and 6."""
    a, b, (A, B, C) = root_above(n), root_above(n + 1), w.rounded
    return w.drift * a / 2 ** w.bits, (A + B * a + C * a * b) / 2 ** 53


def _up(x: Fraction) -> str:
    """Three digits, rounded up."""
    text = f"{float(x):.2e}"
    if Fraction(text) < x:
        m, e = text.split("e")
        text = f"{float(m) + 0.01:.2f}e{e}"
    if Fraction(text) < x:
        raise AssertionError(f"{text} is below {float(x)}")
    return text


def _what(d: Derived, link: int) -> str:
    v, w = d.spec["values"], window(d)
    exact, rounded = step_bounds(d.n, w)
    return WHAT[link].format(
        n=d.n, springs=d.n + 1, lagrangian=d.lagrangian if d.n <= 4 else f"(in {d.n} coordinates, see 1-equations-of-motion.json)",
        values=", ".join(f"{a} = {v[a]}" for a in COEFFICIENTS), h=v["h"], H=v["H_max"], rounds=w.rounds,
        program=program(d)[1:-1], rho=_up(Fraction(1, 2 ** w.bits)), exact=_up(exact), rounded=_up(rounded),
        exact_steps=f"{Fraction(1, 2 ** w.slack) // exact:,}", rounded_steps=f"{Fraction(1, 2 ** (w.slack + 1)) // rounded:,}")


def _trust(link: int) -> str:
    if link in DEFINITIONS:
        return (f"{LEAN}; the definitions {DEFINITIONS[link]} and the generated expressions in Chain.lean"
                + (". It says nothing about C: that is link 7" if link == 6 else ""))
    return pipeline.TRUST[link]


def rows(d: Derived, items: list[Item], results: dict) -> list[Row]:
    out = []
    for link in range(1, 7):
        mine = [i for i in items if i.name in NEED[link] or (i.link == link and i.name not in SIDE)]
        verdict, backed, note = pipeline.judge(items, mine, NEED[link], results, preamble(d))
        out.append(Row(link, _what(d, link), verdict, backed, _trust(link), note))
    return [*out, SEVENTH]


def exit_code(rs: list[Row]) -> int:
    """0 only if links 1 to 6 are all VERIFIED. Link 7 does not count: the report says that it is not done."""
    v = {r.link: r.verdict for r in rs}
    return 0 if all(v.get(k) == VERIFIED for k in range(1, 7)) else 1


def summary(rs: list[Row]) -> str:
    if exit_code(rs):
        left = [f"link {r.link} is {r.verdict}" for r in rs if r.verdict != VERIFIED]
        return "The chain of links is NOT complete: " + "; ".join(left) + "."
    return ("Links 1 to 6 are proved for this n, at these coefficients and this h, for energies and steps up to the limits in the\n"
            "rows. Link 7 is not done for the chain yet: nothing here is about C. Links 5 and 6 bound the energy only. The\n"
            "program is not shown to be symplectic, and nothing is claimed about phase or position.")


def write(d: Derived, items: list[Item], out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    texts = {f"{k}.json": json.dumps(c, indent=2) + "\n" for k, c in d.claims().items()}
    texts["Chain.lean"] = lean_source(d, items)
    for name, text in texts.items():
        (out / name).write_text(text)
    return [out / name for name in texts]


def run_chain(d: Derived, folder: Path, check: Callable | None = None) -> list[Row]:
    """`folder`: for the compiled Lean files. `check`: stands in for Lean in the tests."""
    items = lean_items(d)
    return rows(d, items, (check or lean_check)(d, items, folder))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m physverify.pipeline_chain", description=__doc__.split("\n\n")[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--compiled", type=Path, help="folder with the compiled Lean files from an earlier run (default: OUT/lean)")
    a = ap.parse_args(argv)
    try:
        spec = load(a.file)
    except (Refused, ValueError, OSError) as ex:
        print(f"REFUSED: {ex}")
        return 3
    d = derive(spec)
    written = write(d, lean_items(d), a.out)
    print(f'{spec["name"]}: n = {d.n}, V = {spec["potential"]}')
    print(f'input: the rule "{RULE}". It is chosen, not derived from L.')
    print(f"program: {program(d)[1:-1]} (ChainProgram.lean)")
    print(f"wrote {', '.join(p.name for p in written)} in {a.out}\n", flush=True)
    rs = run_chain(d, a.compiled or a.out / "lean")
    print(re.sub(r"(?m)^\[7\] ", "\n[7] ", pipeline.table(rs)))
    print("\n" + summary(rs))
    return exit_code(rs)


if __name__ == "__main__":
    sys.exit(main())

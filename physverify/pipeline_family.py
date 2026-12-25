"""The chain of `pipeline.py` for V = a1 q^2 + a2 q^4 + a3 q^6, coefficients >= 0, with the numbers from the input file.

`python -m physverify.pipeline FILE.json --out DIR` comes here for the rule `energy-keeping` if the file has the key
`values`: exact numbers for the coefficients, the step size h and the energy E. The step is that of
`pipeline_quartic.py`, with the coefficients as literals. Links 1 to 3 are symbolic in a1, a2, a3. Links 4 to 6 are
about this one program, at this h, for starts with energy at most 2 E.

Nothing derived here is trusted. Python derives the texts and proposes the numbers of a certificate (StepBoundGen.py).
Lean checks them, and applies theorems that hold for the whole family (StepBound*.lean, LinksFamily.lean). No Lean text
is written by hand for one potential.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
from collections.abc import Callable
from dataclasses import dataclass, fields
from fractions import Fraction
from functools import cache
from pathlib import Path

from . import kernel_c, pipeline, pipeline_quartic, variational
from .expr import parse, to_lean
from .kernel import Kernel, qvalue
from .pipeline import EVAL, LEAN, PIN, TEST_FAILED, VERIFIED, Item, Refused, Row
from .variational import NotPolynomial, Poly, p_add, p_const, p_mul, p_var, to_poly

HERE = pipeline.ROOT / "research/lagrangian-to-code/lean"
FILES = ("StepBoundEval", "StepBoundIterate", "StepBoundFamily", "StepBoundRun", "LinksFamily")
POWERS = {"a1": 2, "a2": 4, "a3": 6}
SYMBOLS = {"q": {"dim": "L"}, "a1": {"dim": "T^-2"}, "a2": {"dim": "L^-2 T^-2"}, "a3": {"dim": "L^-4 T^-2"}}
FORM = "q_dot^2/2 - a1*q^2 - a2*q^4 - a3*q^6"
# (V(y) - V(q))/(y - q) is (q + y) times the sum of these, each times its coefficient
QUOTIENT = {"a1": "", "a2": "*(q*q + y*y)", "a3": "*((q*q)*(q*q) + (q*q)*(y*y) + (y*y)*(y*y))"}
MAX_BITS, MAX_NUMERATOR = 20, 10 ** 6


@cache
def generator():
    """StepBoundGen.py, which proposes certificates and prints them for Lean."""
    spec = importlib.util.spec_from_file_location("step_bound_gen", HERE / "StepBoundGen.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------- input

def load(spec: dict | str | Path) -> dict:
    """The input, with `values` as Fractions and all three coefficients declared; an absent term has the value 0."""
    if not isinstance(spec, dict):
        spec = json.loads(Path(spec).read_text())
    values = spec.get("values")
    spec = pipeline.read({k: v for k, v in spec.items() if k != "values"})
    if spec["integrator"] != "energy-keeping":
        raise Refused(f"integrator {spec['integrator']!r}: `values` is for the rule 'energy-keeping' only")
    if spec["domain"] != []:
        raise Refused("the domain must be the empty list: with `values` the coefficients are numbers")
    present = _terms(spec["lagrangian"])
    want = {s: d for s, d in SYMBOLS.items() if s == "q" or s in present}
    if spec["coordinates"] != ["q"] or spec["symbols"] != want:
        raise Refused(f"this Lagrangian needs the coordinate q and exactly the symbols {want}")
    numbers = _numbers(values, present)
    certificate(numbers)
    return {**spec, "symbols": SYMBOLS, "values": numbers}


def _terms(text: str) -> list[str]:
    """The coefficients that occur in a Lagrangian of the family."""
    try:
        L = to_poly(parse(text), {})
    except NotPolynomial as ex:
        raise Refused(f"the Lagrangian is not a polynomial: {ex}") from ex
    if {m: c for m, c in L.items() if "q_dot" in dict(m)} != {pipeline._mono({"q_dot": 2}): Fraction(1, 2)}:
        raise Refused(f"the kinetic term must be q_dot^2/2, in {FORM}; got {text}")
    known = {pipeline._mono({a: 1, "q": n}): a for a, n in POWERS.items()}
    for m, c in L.items():
        if "q_dot" not in dict(m) and (m not in known or c != -1):
            raise Refused(f"the term {pipeline._show({m: c}, sorted(dict(m)))} is not one of -a1*q^2, -a2*q^4, -a3*q^6: "
                          f"only {FORM} is handled, a term may be absent")
    present = [a for m, a in known.items() if m in L]
    if not present:
        raise Refused("there is no potential")
    return present


def _numbers(values, present: list[str]) -> dict[str, Fraction]:
    need = [*present, "h", "E"]
    if not isinstance(values, dict) or set(values) != set(need):
        got = sorted(values) if isinstance(values, dict) else type(values).__name__
        raise Refused(f"`values` must have exactly the keys {need}, got {got}")
    out = {a: Fraction(0) for a in POWERS} | {k: _number(k, values[k]) for k in need}
    if not any(out[a] for a in POWERS):
        raise Refused("all coefficients are 0: there is no potential")
    return out


def _number(name: str, text) -> Fraction:
    try:
        x = Fraction(text) if isinstance(text, str) else None
    except (ValueError, ZeroDivisionError):
        x = None
    if x is None:
        raise Refused(f"the value of {name} must be a rational number in quotes, like \"1/8\"; got {text!r}")
    if x < 0 or (x == 0 and name in ("h", "E")):
        raise Refused(f"the value of {name} must be {'positive' if name in ('h', 'E') else 'at least 0'}, got {text}")
    if 2 ** MAX_BITS % x.denominator or x.numerator > MAX_NUMERATOR:
        raise Refused(f"the value {text} of {name} is not a short dyadic rational (n/2^k, k <= {MAX_BITS}, "
                      f"n <= {MAX_NUMERATOR}), so it is not exactly the double that the program would use")
    return x


# ---------------------------------------------------------------- derivation (Python, untrusted)

def decimal(x: Fraction) -> str:
    """A dyadic rational as an exact decimal."""
    k = x.denominator.bit_length() - 1
    digits = str(x.numerator * 5 ** k).rjust(k + 1, "0")
    return f"{digits[:-k]}.{digits[-k:]}" if k else digits


def slope(coefficients: dict[str, str]) -> str:
    """D(q, y) with the given text for each coefficient, in the bracketing whose rounding the certificate bounds."""
    text, *rest = [c + QUOTIENT[a] for a, c in reversed(coefficients.items())]
    for n, term in enumerate(rest):
        text = f"{term} + ({text})" if n else f"{term} + {text}"
    return f"(q + y)*({text})"


def numeric(values: dict[str, Fraction]) -> tuple[str, tuple[str, ...]]:
    """D with the numbers in it, and the three coefficients, as StepBoundGen.py wants them."""
    return slope({a: decimal(values[a]) for a in POWERS if values[a]}), tuple(decimal(values[a]) for a in POWERS)


def certificate(values: dict[str, Fraction], **options) -> dict:
    """The proposed numbers of the bound. Refused, with the reason, if there are none."""
    gen = generator()
    try:
        return gen.propose(numeric(values), values["E"], {"h": (values["h"], values["h"])}, **options)
    except gen.Refused as why:
        raise Refused(f"no rounding bound for these values: {why}") from why


@dataclass(frozen=True)
class Derived(pipeline_quartic.Derived):
    """`hamiltonian` and `program` have the numbers of `values` in them; the other texts are symbolic."""
    cert: dict

    @property
    def values(self) -> dict[str, Fraction]:
        return self.spec["values"]

    def claims(self) -> dict[str, dict]:
        files = super().claims()
        # The coefficients are pure numbers there, so no units fit. The kernel loader wants T for h.
        files["4-program"]["symbols"] = {"q": {"dim": "1"}, "p": {"dim": "1"}, "h": {"dim": "T"}}
        return files

    def kernel(self) -> Kernel:
        K = super().kernel()
        return FamilyKernel(**{f.name: getattr(K, f.name) for f in fields(K)})


@dataclass
class FamilyKernel(Kernel):
    """The program with the variable numbers of `StepBound.prog`, where 3 and 4 are free."""

    def index(self) -> dict[str, int]:
        return {s: generator().INDEX[s] for s in (*self.state, *self.params(), *self.temps)}


def _symbolic_slope(L: Poly, present: list[str]) -> str:
    V = {m: -c for m, c in L.items() if "q_dot" not in dict(m)}
    D = pipeline_quartic._divide(p_add(pipeline._rename(V, "q", "y"), V, -1), "y", p_var("q"))
    text = slope({a: a for a in present})
    if to_poly(parse(text), {}) != D:
        raise AssertionError(f"D is not {text}")
    return text


def _defect(Ld: str, D: str) -> str:
    """m + (h/2) D(q_0,q_1) + D1 Ld, which is also D2 Ld - m + (h/2) D(q_0,q_1), with m = (q_1 - q_0)/h.
    Written in s = (q_0 + q_1)/2 and d = q_1 - q_0, where it is short."""
    L, m = to_poly(parse(Ld), {}), to_poly(parse("(q_1 - q_0)/h"), {})
    force = to_poly(parse(f"h/2*({D})"), {"q": p_var("q_0"), "y": p_var("q_1")})
    defect = p_add(p_add(m, force), pipeline._pdiff(L, "q_0"))
    if defect != p_add(p_add(pipeline._pdiff(L, "q_1"), force), m, -1):
        raise AssertionError("the two discrete equations have different defects")
    if not defect:
        return "0"
    half = p_mul(p_const(Fraction(1, 2)), p_var("d"))
    ends = {"q_0": p_add(p_var("s"), half, -1), "q_1": p_add(p_var("s"), half)}
    text = pipeline._show(defect, ["h", "a1", "a2", "a3", "q_0", "q_1"])
    short = pipeline._show(to_poly(parse(text), ends), ["h", "a1", "a2", "a3", "s", "d"])
    return re.sub(r"\bd\b", "(q_1 - q_0)", re.sub(r"\bs\b", "((q_0 + q_1)/2)", short))


def derive(spec: dict) -> Derived:
    Le, values = parse(spec["lagrangian"]), spec["values"]
    L = to_poly(Le, {})
    order = ["h", "a1", "a2", "a3", "q", "q_dot", "p"]
    eom, H = pipeline._motion(L, "q")
    Ld, D = pipeline._midpoint(Le, "q"), _symbolic_slope(L, _terms(spec["lagrangian"]))
    energy_text, cert = pipeline._over_denominator(H, order), certificate(values)
    here = to_poly(parse(energy_text), {"q_dot": p_var("p")} | {a: p_const(values[a]) for a in POWERS})
    return Derived(spec, pipeline._show(eom, order), energy_text, Ld, pipeline_quartic.program(numeric(values)[0], cert["J"]),
                   pipeline._over_denominator(here, ["p", "q"]), _defect(Ld, D), cert)


# ---------------------------------------------------------------- the numbers in the statements

@dataclass(frozen=True)
class Bounds:
    """What links 4 to 6 state. `rho` and `exact_step` are rounded up from the certificate."""
    rho: Fraction                       # link 4
    exact_step: Fraction                # link 5, the change of H in one exact step
    step: Fraction                      # link 6, the same for one rounded step
    N: int


def bounds(d: Derived) -> Bounds:
    gen, c, h = generator(), d.cert, d.values["h"]
    D = gen.fam_d([d.values[a] for a in POWERS], c["Qb"], c["Qb"] + h * c["R"])
    rho = _up(c["L"] ** c["J"] * h / 2 * D)
    return Bounds(rho, _up(2 * c["R"] * rho), c["c"] * gen.U * d.values["E"], c["N"])


def _up(x: Fraction) -> Fraction:
    """x rounded up to three or four digits, over a power of two."""
    k = 2 ** max(0, 10 - math.floor(math.log2(x)))
    return Fraction(math.ceil(x * k), k)


def energy_limit(d: Derived) -> Fraction:
    """Links 4 and 5 (no junk value) are about states up to here: 2 E and room for the drift of N steps."""
    return 2 * d.values["E"] * (1 + Fraction(1, 2 ** 10))


# ---------------------------------------------------------------- Lean statements and proofs

COEFS, ENERGY, VALUES, SAME_L = "program_coefficients", "energy_is_famH", "lagrangian_at_values", "same_lagrangian"
CHECKS = ["D_roundable", "D_no_division", "check_iterate", "check_step", "step_size_in_box"]
SIDE = [PIN, SAME_L, VALUES, COEFS, ENERGY, *CHECKS]     # side conditions of links 4, 5 and 6

ENERGY_PROOF = f"""refine isEnergy_of_symbolic (fun q v a1 a2 a3 => by simp [{EVAL}, lagEnv]) (fun q v a1 a2 a3 => ?_)
simp [{EVAL}, lagEnv]
try ring"""

LINK3_PROOF = """refine ⟨by decide, fun q0 q1 h a1 a2 a3 hh => ?_⟩
have h0 : h ≠ 0 := hh.ne'
simp [discreteLagrangian, lagrangian, Expr.eval, ldEnv, lagEnv]"""

BOX_PROOF = """intro env hh
refine ⟨?_, ?_, ?_⟩
· norm_num [cert, val, hh]
· intro r hr; simp [cert] at hr
· intro r hr; simp [cert] at hr"""

SLOPE_PROOF = f"""· simp [discreteLagrangian, defect, {EVAL}, ldEnv, famD]
  try field_simp
  try ring"""

LINK4_PROOF = f"""rw [{PIN}]
refine program_link4 {COEFS} D_roundable D_no_division check_iterate check_step step_size_in_box
  (by norm_num) (by norm_num [cert]) (by norm_num [exactRho, famD, cert]) {ENERGY} (fun q q' => ?_) (fun q q' => ?_)
  (fun q q' => ?_)
· simp [discreteLagrangian, {EVAL}, ldEnv]
{SLOPE_PROOF}
{SLOPE_PROOF}"""

LINK5_PROOF = f"""rw [{PIN}]
exact program_link5 {COEFS} D_roundable D_no_division check_iterate check_step step_size_in_box (by norm_num [cert])
  (by norm_num [exactRho, famD, cert]) (by norm_num) (by norm_num) {ENERGY} (fun env => by simp [energyH, {EVAL}])"""

HAMILTONIAN_PROOF = f"""refine isHamiltonian_of_symbolic (fun q v => by simp [lagrangian, {EVAL}, lagEnv]) (fun env v hp => ?_)
simp [lagrangian, {EVAL}, lagEnv] at hp
simp [lagrangian, energyH, {EVAL}, lagEnv]
try rw [hp]
try ring"""

LINK6_PROOF = f"""rw [{PIN}]
exact program_link6 {COEFS} D_roundable check_iterate check_step step_size_in_box (by norm_num [cert])
  (by rw [u_eq]; norm_num [cert]) {ENERGY}"""


def _lean_terms(d: Derived) -> dict[str, str]:
    t = variational.lean_terms(variational.load_variational(d.claims()["3-discrete-lagrangian"]))
    ld = {"q_0": 0, "q_1": 1, "a1": 3, "a2": 4, "a3": 5, "h": 6}
    K = d.kernel()
    return {"ctx": t["ctx"], "discreteLagrangian": t["Ld"], "defect": to_lean(parse(d.defect), ld),
            "lagrangian": to_lean(parse(d.spec["lagrangian"]), {"q": 0, "q_dot": 1, "a1": 3, "a2": 4, "a3": 5}),
            "energyH": to_lean(parse(d.hamiltonian), K.index()), "cProgram": K.lean_prog()}


def rat(x: Fraction | int) -> str:
    return f"({x})" if Fraction(x).denominator > 1 else str(x)


def lean_items(d: Derived) -> list[Item]:
    items, L = pipeline.motion_items(d.claims(), ENERGY_PROOF)
    t, v, b, limit = _lean_terms(d), d.values, bounds(d), rat(energy_limit(d))
    at = " ".join(rat(v[a]) for a in POWERS)
    h, E = rat(v["h"]), rat(v["E"])
    items += [Item(3, SAME_L, VERIFIED, f"lagrangian = {L}", "rfl"),
              Item(3, "link3", VERIFIED, f"(Expr.dimOf {t['ctx']} {t['discreteLagrangian']}).isSome = true ∧ "
                   "Link3 lagrangian discreteLagrangian", LINK3_PROOF)]
    side = [
        (PIN, f"cProgram = prog pot.D {d.cert['J']}", "rfl"),
        (VALUES, f"IsLagrangian lagrangian {at}",
         "intro q v\nsimp [lagrangian, Expr.eval, lagEnv, zpow_ofNat]\ntry ring"),
        (COEFS, f"HasCoefs pot {at}", "intro env\nrefine ⟨?_, ?_, ?_⟩ <;> norm_num [pot, Expr.eval]"),
        (ENERGY, f"∀ env : ℕ → ℝ, energyH.eval env = famH {at} (env 0) (env 1)",
         "intro env\nsimp [energyH, Expr.eval, famH, famV, zpow_ofNat]\ntry ring"),
        ("D_roundable", "pot.D.Roundable",
         "repeat' first | exact trivial | exact roundable_lit (by decide +kernel) | refine ⟨?_, ?_⟩"),
        ("D_no_division", "∀ env : ℕ → ℝ, pot.D.physOK env", "intro env\nsimp [pot, Expr.physOK]"),
        ("check_iterate", "cert.checkIter pot = true", "decide +kernel"),
        ("check_step", f"cert.checkStep pot {d.cert['J']} = true", "decide +kernel"),
        ("step_size_in_box", f"∀ env : ℕ → ℝ, env 2 = {h} → cert.InBox env", BOX_PROOF)]
    items += [Item(4, name, VERIFIED, statement, proof) for name, statement, proof in side]
    items += [
        Item(4, "link4", VERIFIED,
             f"Link4 cProgram discreteLagrangian energyH defect {h} {at} {limit} {rat(b.rho)}", LINK4_PROOF),
        Item(5, "energy_of_lagrangian", VERIFIED, f"IsHamiltonian lagrangian energyH {at}", HAMILTONIAN_PROOF),
        Item(5, "link5", VERIFIED, f"Link5 cProgram energyH {h} {E} {limit} {rat(b.exact_step)} {b.N}", LINK5_PROOF),
        Item(6, "link6", VERIFIED, f"Link6 cProgram energyH {h} {E} {rat(b.step)} {b.N}", LINK6_PROOF)]
    return items + pipeline.text_items(d.kernel(), items)


GENERATED = """
/-! ### Generated from the input file -/

open PhysVerify.Expr PhysVerify.MidpointRounding PhysVerify.LagrangianToCode.StepBound
open PhysVerify.LagrangianToCode.Family

/-- The Lagrangian, symbolic in a1, a2, a3. Variables as in `lagEnv`. -/
def lagrangian : Expr := %(lagrangian)s

/-- The discrete Lagrangian of the midpoint rule. Variables as in `ldEnv`. -/
def discreteLagrangian : Expr := %(discreteLagrangian)s

/-- What the midpoint discrete equations miss. Variables as in `ldEnv`. -/
def defect : Expr := %(defect)s

/-- The energy with the numbers of the file. Variable 0 is q, 1 is p. -/
def energyH : Expr := %(energyH)s

/-- The program that the C printer got: 0 is q, 1 is p, 2 is h, 5 is m, 6 is y. -/
def cProgram : Prog := %(cProgram)s

/-! D and the coefficients, and the proposed numbers of the bound, which `check_iterate` and `check_step` check. -/

%(pot)s

%(cert)s
"""


def preamble(d: Derived) -> str:
    gen = generator()
    general = "\n".join((HERE / f"{f}.lean").read_text() for f in FILES)
    return general + GENERATED % {**_lean_terms(d), "pot": gen.lean_pot("pot", numeric(d.values)),
                                  "cert": gen.lean_cert("cert", d.cert)}


def write(d: Derived, items: list[Item], out: Path) -> list[Path]:
    return pipeline.write(d, items, out, preamble(d))


# ---------------------------------------------------------------- the C test and one measured run

RUN_STEPS, RUN_EVERY = pipeline.RUN_STEPS, pipeline.RUN_EVERY


def starts(d: Derived) -> list[tuple[str, str, str]]:
    """(q, p, h). The two numbers in a row are fractions of the largest |q| and |p| in the range of link 6."""
    parts = ((Fraction(15, 16), 0), (0, Fraction(-15, 16)), (Fraction(-1, 2), Fraction(1, 2)), (Fraction(1, 3), Fraction(-1, 7)))
    return [(str(a * d.cert["Qb"]), str(b * d.cert["Pb"]), str(d.values["h"])) for a, b in parts]


def energy(d: Derived) -> Callable:
    """state -> the energy at these doubles, evaluated exactly."""
    H = parse(d.hamiltonian)
    return lambda state: qvalue(H, {s: Fraction(state[s]) for s in ("q", "p")})


def drifts(d: Derived, K: Kernel, exe: Path) -> list[tuple[int, Fraction | float]]:
    """(n, |H_n - H_0|) along one run of the C program; infinite if a state is not finite."""
    env, H = pipeline.doubles(K, starts(d)[0]), energy(d)
    steps = min(RUN_STEPS, d.cert["N"])
    every = min(RUN_EVERY, steps)
    return [(i * every, abs(H(z) - H(env)) if all(map(math.isfinite, z.values())) else math.inf)
            for i, z in enumerate(pipeline.c_states(K, exe, env, steps, every), 1)]


def above_bound(d: Derived, drift: list) -> str:
    step = bounds(d).step
    return next((f"measured energy change {float(x):.2e} after {n} steps is above {float(n * step):.2e}, the bound of link 6"
                 for n, x in drift if x > n * step), "")


def measured(d: Derived, drift: list, link6: str) -> str:
    if not drift:
        return "TEST, one run of the C program: NOT MEASURED (no C compiler, or link 7b failed)"
    q, p, h = (float(Fraction(x)) for x in starts(d)[0])
    n, H0 = drift[-1][0], float(energy(d)({"q": q, "p": p}))
    out = (f"TEST, one run of the C program: h = {h:g}, q = {q:.6g}, p = {p:g}, H_0 = {H0:.4g}, {n} steps; "
           f"largest |H - H_0|:\n      measured (one run, sampled):     {float(max(x for _, x in drift)):.2e}\n")
    if link6 == VERIFIED:
        return out + f"      proved (every run in the range): {float(n * bounds(d).step):.2e}"
    return out + f"      no bound is proved here: link 6 is {link6}"


# ---------------------------------------------------------------- the rows

WHAT = {
    3: "the midpoint discrete Lagrangian is h L((q0+q1)/2, (q1-q0)/h), symbolic in the coefficients. Link 4 compares\n"
       "      the program with it; the program does not come from it",
    4: "at {values}: one program step (q,p) -> (q',p') in exact arithmetic satisfies\n"
       "        p  = -D1 Ld(q,q') + defect - rho,   p' = D2 Ld(q,q') - defect + rho,   |rho| <= {rho}\n"
       "      where, with q_0 = q and q_1 = q', defect = {defect}.\n"
       "      So the program solves the midpoint discrete Euler-Lagrange equations only up to the defect (and rho).\n"
       "      Range: h = {h}, H(q,p) <= {limit}",
    5: "exact arithmetic, at {values}: |H_n - H_0| <= n * {exact_step}\n"
       "      after n program steps, H = {hamiltonian}, which is the energy of L at these values.\n"
       "      This is not exact conservation: the solver stops after {J} iterations, a number that\n"
       "      the untrusted proposer chose and Lean checked with the bound. Range: h = {h}, H_0 <= {start}, n <= {N}",
    6: "doubles, at {values}: with every operation rounded to nearest, |H_n - H_0| <= n * {step}\n"
       "      after n program steps, H = {hamiltonian} evaluated exactly on the computed states; no operation\n"
       "      overflows or divides by 0. The bound is absolute, {c} u E per step with u = 2^-53 and E = {E}: for H_0 far\n"
       "      below E it is weak relative to H_0. Range: h = {h}, H_0 <= {start}, n <= {N}",
}
DEFINITIONS = {3: "Link3", 4: "Link4, IsLagrangian", 5: "Link5, IsHamiltonian, IsLagrangian",
               6: "Link6, IsHamiltonian, IsLagrangian, RExec, IsNearest, Check"}
NEED = {1: ["link1_verified"], 2: ["link2_verified", "link2_energy"], 3: [SAME_L, "link3"],
        4: [*SIDE, "link4"], 5: [*SIDE, "energy_of_lagrangian", "link5"], 6: [*SIDE, "energy_of_lagrangian", "link6"]}


def _what(d: Derived, n: int) -> str:
    v, b = d.values, bounds(d)
    fill = {"q": d.q, "eom": d.eom, "energy": d.energy, "hamiltonian": d.hamiltonian, "defect": d.defect,
            "values": ", ".join(f"{a} = {v[a]}" for a in POWERS), "h": v["h"], "E": v["E"], "start": 2 * v["E"],
            "limit": energy_limit(d), "rho": f"{float(b.rho):.3g}", "exact_step": f"{float(b.exact_step):.3g}",
            "step": f"{float(b.step):.3g}", "c": d.cert["c"], "J": d.cert["J"], "N": b.N}
    return (WHAT.get(n) or pipeline.WHAT[n]).format(**fill)


def _trust(n: int) -> str:
    if n not in DEFINITIONS:
        return pipeline.TRUST[n]
    return (f"{LEAN}; the definitions {DEFINITIONS[n]} and the generated expressions in Chain.lean"
            + (". It says nothing about C: that is link 7" if n == 6 else ""))


def rows(d: Derived, items: list[Item], results: dict, c_result: tuple[str, str], definitions: str | None = None,
         mismatch: str = "") -> list[Row]:
    K, H, out = d.kernel(), energy(d), []
    definitions = definitions or pipeline.with_text(preamble(d), kernel_c.emit(K))
    for n in range(1, 7):
        mine = [i for i in items if i.name in NEED[n] or (i.link == n and i.name not in SIDE)]
        verdict, backed, note = pipeline.judge(items, mine, NEED[n], results, definitions)
        out.append(Row(n, _what(d, n), verdict, backed, _trust(n), note))
    inside = sum(H(pipeline.doubles(K, s)) <= 2 * d.values["E"] for s in starts(d))
    return out + pipeline.link7(K, items, results, c_result, definitions, out[5].verdict, mismatch,
                                f"{inside} of the {len(starts(d))} starts are in the range of link 6")


def summary(rs: list[Row]) -> str:
    text = pipeline.summary(rs)
    if all(r.verdict == VERIFIED for r in rs if r.link in (4, 5, 6)):
        text += ("\nLinks 4 to 6 are about this program only: these coefficients, this h, energies and steps up to the "
                 "limits in the rows.\nLinks 5 and 6 bound the energy only. The program is not shown to be symplectic, and "
                 "nothing is claimed about phase or position.")
    return text


def run_chain(d: Derived, check: Callable | None = None, items: list[Item] | None = None,
              out: Path | None = None) -> tuple[list[Row], str]:
    """The rows, and the text of the measured run. `out`: a folder that `write` has filled."""
    items = lean_items(d) if items is None else items
    K = d.kernel()

    def go(folder: Path) -> tuple[list[Row], str]:
        r = pipeline.run_files(K, items, folder, preamble(d), check, starts(d), lambda exe: drifts(d, K, exe))
        above = above_bound(d, r.drift)
        rs = rows(d, items, r.results, (TEST_FAILED, above) if above else r.c_result, r.definitions, r.mismatch)
        return rs, measured(d, r.drift, rs[5].verdict)
    return pipeline.in_folder(go, lambda folder: write(d, items, folder), out)

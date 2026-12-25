"""The chain of `pipeline.py` for the quartic oscillator L = q_dot^2/2 - w^2*q^2/2 - lam*q^4/4 and one rule.

The rule, `energy-keeping`, is an input: with V = w^2 q^2/2 + lam q^4/4 and D(q,y) = (V(y) - V(q))/(y - q), solve
m = p - (h/2) D(q, q + h m) by 18 fixed iterations from m = p, then q' = q + h m and p' = 2 m - p. This module derives D
from L by exact polynomial division and writes the step as a straight line of assignments. As in `pipeline.py` nothing
derived here is trusted: a row says VERIFIED or REFUTED only when Lean accepted the theorem for it.

The step is not variational. Link 4 therefore says how far the program is from the discrete Euler-Lagrange equations of
the midpoint discrete Lagrangian, and link 5 bounds the energy change instead of excluding it. Link 6 bounds it for the
program with every operation rounded to nearest. Links 5 and 6 are about the energy only: the step is not symplectic, and
nothing is said about the phase. Exactly this Lagrangian and this rule are handled.
"""
from __future__ import annotations

import itertools
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from . import kernel_c, pipeline, variational
from .expr import parse, to_lean
from .kernel import Kernel, load_kernel, qvalue, run
from .pipeline import EVAL, LEAN, PIN, REFUTED, RUN, TEST_FAILED, VERIFIED, Item, Refused, Row
from .variational import NotPolynomial, Poly, p_add, p_const, p_mul, p_var, to_poly

HERE = pipeline.ROOT / "research/lagrangian-to-code"
PINNED = HERE / "quartic-energy-step.json"
ITERATIONS = 18
SYMBOLS = {"q": {"dim": "L"}, "w": {"dim": "T^-1"}, "lam": {"dim": "L^-2 T^-2"}}
LAGRANGIAN = "q_dot^2/2 - w^2*q^2/2 - lam*q^4/4"


def load(spec: dict | str | Path) -> dict:
    spec = pipeline.read(spec)
    if spec["integrator"] != "energy-keeping":
        raise Refused(f"integrator {spec['integrator']!r}: only 'energy-keeping' is handled here")
    if spec["coordinates"] != ["q"] or spec["symbols"] != SYMBOLS:
        raise Refused(f"the rule 'energy-keeping' needs the coordinate q and exactly the symbols {SYMBOLS}")
    if sorted(a.replace(" ", "") for a in spec["domain"]) != ["lam>0", "w>0"]:
        raise Refused("the domain must be exactly `w > 0`, `lam > 0`")
    try:
        same = to_poly(parse(spec["lagrangian"]), {}) == to_poly(parse(LAGRANGIAN), {})
    except NotPolynomial:
        same = False
    if not same:
        raise Refused(f"the rule 'energy-keeping' is handled for {LAGRANGIAN} only, got {spec['lagrangian']}")
    return spec


# ---------------------------------------------------------------- derivation (Python, untrusted)

@dataclass(frozen=True)
class Derived(pipeline.Derived):
    defect: str                         # in q_0, q_1, h: what the midpoint discrete equations miss

    @property
    def program_text(self) -> str:
        first, *body, last_q, last_p = [f"{x} := {e}" for x, e in self.program]
        n = len(body) // 2
        if body != body[:2] * n:
            return super().program_text
        return f"{first}; {n} times: ({'; '.join(body[:2])}); {last_q}; {last_p}"

    def claims(self) -> dict[str, dict]:
        files = super().claims()
        files["4-program"]["claims"] = []           # exact conservation, the only claim there, is false for this step
        return files


def _divide(a: Poly, x: str, root: Poly) -> Poly:
    """a / (x - root), exactly: synthetic division in x. ValueError if there is a remainder."""
    powers: dict[int, Poly] = {}
    for mono, c in a.items():
        rest = tuple(t for t in mono if t[0] != x)
        k = dict(mono).get(x, 0)
        powers[k] = p_add(powers.get(k, {}), {rest: c})
    out, carry = {}, {}
    for k in range(max(powers), 0, -1):
        carry = p_add(powers.get(k, {}), p_mul(root, carry))
        out = p_add(out, p_mul(carry, {pipeline._mono({x: k - 1}) if k > 1 else (): Fraction(1)}))
    if p_add(powers.get(0, {}), p_mul(root, carry)):
        raise ValueError(f"not divisible by {x} minus the root")
    return out


def _slope(L: Poly) -> str:
    """D(q, y) = (V(y) - V(q))/(y - q), written with the operations the rounding proof is about."""
    V = {m: -c for m, c in L.items() if "q_dot" not in dict(m)}
    D = _divide(p_add(pipeline._rename(V, "q", "y"), V, -1), "y", p_var("q"))
    rest = _divide(D, "y", p_mul(p_const(-1), p_var("q")))
    a, b = rest[pipeline._mono({"w": 2})], rest[pipeline._mono({"lam": 1, "q": 2})]
    text = f"(q + y)*({float(a)}*(w*w) + ({float(b)}*lam)*(q*q + y*y))"
    if to_poly(parse(text), {}) != D:
        raise AssertionError(f"D is not {text}")
    return text


def _defect(Ld: str, slope: str) -> str:
    """m + (h/2) D(q_0,q_1) + D1 Ld, which is also D2 Ld - m + (h/2) D(q_0,q_1), with m = (q_1 - q_0)/h."""
    L, m = to_poly(parse(Ld), {}), to_poly(parse("(q_1 - q_0)/h"), {})
    D = to_poly(parse(slope), {"q": p_var("q_0"), "y": p_var("q_1")})
    force = p_mul(p_mul(p_const(Fraction(1, 2)), p_var("h")), D)
    text = "h*lam*(q_0 + q_1)*(q_1 - q_0)^2/16"
    want = to_poly(parse(text), {})
    if (p_add(p_add(m, force), pipeline._pdiff(L, "q_0")) != want
            or p_add(p_add(pipeline._pdiff(L, "q_1"), force), m, -1) != want):
        raise AssertionError(f"the defect is not {text}")
    return text


def program(slope: str, iterations: int = ITERATIONS) -> tuple[tuple[str, str], ...]:
    turn = (("y", "q + h*m"), ("m", f"p - (0.5*h)*({slope})"))
    return (("m", "p"), *turn * iterations, ("q", "q + h*m"), ("p", "2*m - p"))


def derive(spec: dict) -> Derived:
    Le = parse(spec["lagrangian"])
    L = to_poly(Le, {})
    order = ["h", "w", "lam", "q", "q_dot", "p"]
    eom, H = pipeline._motion(L, "q")
    Ld, slope = pipeline._midpoint(Le, "q"), _slope(L)
    return Derived(spec, pipeline._show(eom, order), pipeline._over_denominator(H, order), Ld, program(slope),
                   pipeline._over_denominator(pipeline._rename(H, "q_dot", "p"), order), _defect(Ld, slope))


# ---------------------------------------------------------------- Lean statements and proofs

ENERGY_PROOF = f"""refine isEnergy_of_symbolic (fun q v lam w => by simp [{EVAL}, lagEnv]) (fun q v lam w => ?_)
simp [{EVAL}, lagEnv]
try ring"""

HAMILTONIAN_PROOF = f"""refine isHamiltonian_of_symbolic (fun q v lam w => by simp [{EVAL}, lagEnv]) (fun env v hp => ?_)
simp [{EVAL}, lagEnv] at hp ⊢
try rw [hp]
try ring"""

LINK3_PROOF = """refine ⟨by decide, fun q0 q1 h lam w hh => ?_⟩
have h0 : h ≠ 0 := hh.ne'
simp [Expr.eval, ldEnv, lagEnv]"""

DEFECT_PROOF = """intro q0 q1 h lam w hh
have h0 : h ≠ 0 := hh.ne'
simp [Expr.eval, ldEnv, zpow_ofNat]
field_simp
try ring"""

LINK4_PROOF = f"""refine link4_quarticProg {{energy}} (fun q q' h lam w hh => ?_) (fun q q' h lam w hh => ?_) (fun q q' h lam w hh => ?_)
· have h0 : h ≠ 0 := hh.ne'
  simp [{EVAL}, ldEnv, h0]
· have h0 : h ≠ 0 := hh.ne'
  simp [{EVAL}, ldEnv, quarticD]
  field_simp
  ring
· have h0 : h ≠ 0 := hh.ne'
  simp [{EVAL}, ldEnv, quarticD]
  field_simp
  ring"""

ENERGY = "energy_is_quarticH"           # with PIN, a side condition of links 4, 5 and 6

LINK6_PROOF = f"""refine ⟨fun z tr N hh hlam hw hH hrun hN => ?_, LagrangianToCode.QuarticRounding.quartic_run_exists⟩
simp only [{ENERGY}] at hH ⊢
exact LagrangianToCode.QuarticRounding.quartic_energy_drift z tr N hh hlam hw hH hrun hN"""


def is_pinned(K: Kernel) -> bool:
    return K.lean_prog() == load_kernel(PINNED).lean_prog()


def energy(d: Derived) -> Callable:
    """(K, env) -> the energy at these numbers, evaluated exactly."""
    H = parse(d.hamiltonian)
    return lambda K, env: qvalue(H, {s: Fraction(x) for s, x in env.items()})


def bad_points(d: Derived, K: Kernel) -> tuple[dict | None, dict | None]:
    """Rational starts in the range where one step breaks the bound of link 4, and of link 5, by exact arithmetic.
    Only for short programs: the exact value of 18 iterations has millions of digits."""
    if len(K.program) > 12:
        return None, None
    H, D = energy(d), parse(_slope(to_poly(parse(LAGRANGIAN), {})))
    four = five = None
    F = Fraction
    for q, p, h, lam, w in itertools.product((F(1), F(1, 2), F(0)), (F(1), F(1, 2)), (F(1, 8), F(1, 16)), (F(1),), (F(1),)):
        env = {"q": q, "p": p, "h": h, "lam": lam, "w": w, **{t: F(0) for t in K.temps}}
        after = run(K.program, env)
        h0, h1 = H(K, env), H(K, {**env, "q": after["q"], "p": after["p"]})
        if h0 > 2:
            continue
        rho = (after["q"] - q) / h - p + h / 2 * qvalue(D, {**env, "y": after["q"]})
        if four is None and rho ** 2 > F(1, 2 ** 110) * 2 * h0:
            four = env
        if five is None and abs(h1 - h0) > F(1, 2 ** 52) * h0:
            five = env
    return four, five


def lean_items(d: Derived) -> list[Item]:
    files = d.claims()
    items, L = pipeline.motion_items(files, ENERGY_PROOF)
    t = variational.lean_terms(variational.load_variational(files["3-discrete-lagrangian"]))
    ctx, Ld = t["ctx"], t["Ld"]
    items.append(Item(3, "link3", VERIFIED, f"(Expr.dimOf {ctx} {Ld}).isSome = true ∧ Link3 {L} {Ld}", LINK3_PROOF))

    K = d.kernel()
    prog, J = K.lean_prog(), to_lean(parse(d.hamiltonian), K.index())
    at = {s: i for i, s in enumerate(["q_0", "q_1", "q_2", "h", "lam", "w"])}
    defect = to_lean(parse(d.defect), at)
    if is_pinned(K):
        P = f"(quarticProg {ITERATIONS})"
        items += [Item(4, PIN, VERIFIED, f"{prog} = quarticProg {ITERATIONS}", "rfl"),
                  Item(4, ENERGY, VERIFIED, f"∀ env : ℕ → ℝ, ({J} : Expr).eval env = quarticH (env 3) (env 4) (env 0) (env 1)",
                       "intro env\nsimp [Expr.eval, quarticH, zpow_ofNat]\ntry ring")]
        proof = LINK4_PROOF.replace("{energy}", ENERGY)
        if d.defect == "0":             # the equations without their defect term: the true ones contradict them
            true = to_lean(parse(_defect(d.discrete_lagrangian, _slope(to_poly(parse(LAGRANGIAN), {})))), at)
            items += [Item(4, "true_defect", VERIFIED, f"IsDefect {true}", DEFECT_PROOF),
                      Item(4, "with_true_defect", VERIFIED, f"Link4 {P} {Ld} {J} {true}", proof),
                      Item(4, "link4_refuted", REFUTED, f"¬ Link4 {P} {Ld} {J} (.lit 0)",
                           f"exact not_link4_without_defect true_defect {ENERGY} with_true_defect")]
        else:
            items += [Item(4, "link4_defect", VERIFIED, f"IsDefect {defect}", DEFECT_PROOF),
                      Item(4, "link4", VERIFIED, f"Link4 {P} {Ld} {J} {defect}", proof)]
        items += [Item(5, "link5", VERIFIED, f"Link5 {P} {J}",
                       f"exact link5_quarticProg (fun env => by simp [{EVAL}]) {ENERGY}"),
                  Item(5, "link5_energy", VERIFIED, f"IsHamiltonian {L} {J}", HAMILTONIAN_PROOF),
                  Item(6, "link6", VERIFIED, f"Link6 {P} {J}", LINK6_PROOF)]
        return items + pipeline.text_items(K, items)

    four, five = bad_points(d, K)
    easy = "· simp [StepRange] <;> norm_num\n· simp [Expr.eval] <;> norm_num\n"
    if four is not None:
        items.append(Item(4, "link4_refuted", REFUTED, f"¬ Link4 {prog} {Ld} {J} {defect}",
                          f"refine not_link4_of_residual {pipeline._point(K, four)} ?_ ?_ ?_ ?_\n{easy}"
                          f"· simp [Expr.eval] <;> norm_num\n· simp [{RUN}, Expr.eval, quarticD] <;> norm_num"))
    if five is not None:
        items.append(Item(5, "link5_refuted", REFUTED, f"¬ Link5 {prog} {J}",
                          f"refine not_link5_of_step {pipeline._point(K, five)} ?_ ?_ ?_\n{easy}"
                          f"· simp [{RUN}, Expr.eval] <;> norm_num [abs_of_pos, abs_of_neg]"))
    return items


def preamble(items: list[Item] | None = None) -> str:
    """The Lean files in front of the theorems. QuarticRounding.lean is slow to compile and only link 6 uses it, so it is
    left out for `items` without a theorem of link 6. No `items`: all three files."""
    return "\n".join((HERE / "lean" / f"{f}.lean").read_text() for f in ("QuarticStep", "QuarticRounding", "LinksQuartic")
                     if f != "QuarticRounding" or items is None or any(i.link == 6 for i in items))


def write(d: Derived, items: list[Item], out: Path) -> list[Path]:
    return pipeline.write(d, items, out, preamble(items))


# ---------------------------------------------------------------- the C test and one measured run

# q, p, h, lam, w: near different corners of RANGE
C_STARTS = [("3/4", "1", "1/8", "4", "2"), ("-3/2", "-7/4", "1/1024", "1/4", "1/4"),
            ("1/50", "1/50", "1/10", "1/4", "2"), ("-1", "4/3", "1/9", "4", "1/4")]
RUN_START = ("1", "0", "1/10", "1", "1")
RUN_STEPS, RUN_EVERY = pipeline.RUN_STEPS, pipeline.RUN_EVERY
RANGE = {"h": (0, Fraction(1, 8)), "lam": (0, 4), "w": (Fraction(1, 4), 2)}         # of link 6; link 4 needs h > 0
RANGE_H = (Fraction(1, 2 ** 10), 2)
RANGE_TEXT = "0 < h <= 1/8, 0 <= lam <= 4, 1/4 <= w <= 2, 2^-10 <= H_0 <= 2"


def in_range(d: Derived, K: Kernel, env: dict[str, float]) -> bool:
    """Whether links 4 to 6 all apply to this start, by exact arithmetic."""
    return (env["h"] > 0 and all(lo <= Fraction(env[s]) <= hi for s, (lo, hi) in RANGE.items())
            and RANGE_H[0] <= energy(d)(K, env) <= RANGE_H[1])


# ---------------------------------------------------------------- the rows

WHAT = {
    1: pipeline.WHAT[1],
    2: pipeline.WHAT[2],
    3: "the midpoint discrete Lagrangian is h L((q0+q1)/2, (q1-q0)/h). It is what link 4 compares the program with;\n"
       "      the program does not come from it",
    4: "one program step (q,p) -> (q',p') in exact arithmetic, with m = (q'-q)/h, s = (q+q')/2 and\n"
       "      rho = m - p + (h/2) D(q,q'), where D(q,y) = (V(y) - V(q))/(y - q) = (q+y)(w^2/2 + lam(q^2+y^2)/4):\n"
       "        p  = -D1 Ld(q,q') + h^3 lam s m^2/8 - rho\n"
       "        p' =  D2 Ld(q,q') - h^3 lam s m^2/8 + rho\n"
       "        |rho| <= 2^-55 sqrt(2 H(q,p))\n"
       "      The defect h^3 lam s m^2/8 is not zero in general: the program solves the midpoint discrete Euler-Lagrange\n"
       "      equations only up to it (and rho). With lam = 0 it vanishes. Range: 0 < h <= 1/8, 0 <= lam <= 4, 0 <= w <= 2,\n"
       "      H(q,p) <= 2.02",
    5: "exact arithmetic: |H_N - H_0| <= N 2^-52 H_0 after N program steps, H = {hamiltonian}.\n"
       "      This is not exact conservation: the solver stops after 18 iterations. Range: 0 < h <= 1/8, 0 <= lam <= 4,\n"
       "      0 <= w <= 2, H_0 <= 2, N <= 2^45",
    6: "doubles: with every operation rounded to nearest, |H_N - H_0| <= eps(N) H_0 after N program steps, where\n"
       "      H = {hamiltonian} is evaluated exactly on the computed states,\n"
       "      eps(N) = N * 2^-47, eps(10^6) = 7.2e-9 (rounded up); no operation overflows or divides by 0. It bounds the\n"
       "      energy only, not the phase. Range: 0 <= h <= 1/8, 0 <= lam <= 4, 1/4 <= w <= 2, 2^-10 <= H_0 <= 2, N <= 2^37",
}
TRUST = {
    1: pipeline.TRUST[1],
    2: pipeline.TRUST[2],
    3: f"{LEAN}; the definition Link3 in LinksQuartic.lean",
    4: f"{LEAN}; the definitions Link4, StepRange, IsDefect in LinksQuartic.lean and quarticD in QuarticStep.lean",
    5: f"{LEAN}; the definitions Link5, StepRange, IsHamiltonian in LinksQuartic.lean",
    6: f"{LEAN}; the definitions Link6, RExec, IsNearest, Check. It says nothing about C: that is link 7",
}
NEED = {1: ["link1_verified"], 2: ["link2_verified", "link2_energy"], 3: ["link3"],
        4: [PIN, ENERGY, "link4_defect", "link4"], 5: [PIN, ENERGY, "link5", "link5_energy"],
        6: [PIN, ENERGY, "link5_energy", "link6"]}


def rows(d: Derived, items: list[Item], results: dict, c_result: tuple[str, str], definitions: str | None = None,
         mismatch: str = "") -> list[Row]:
    K = d.kernel()
    definitions = definitions or pipeline.with_text(preamble(items), kernel_c.emit(K))
    fill = {"q": d.q, "eom": d.eom, "energy": d.energy, "hamiltonian": d.hamiltonian}
    out = []
    for n in range(1, 7):
        mine = [i for i in items if i.link == n or i.name in NEED[n]]
        verdict, backed, note = pipeline.judge(items, mine, NEED[n], results, definitions)
        what = WHAT[n] if n == 4 else WHAT[n].format(**fill)
        out.append(Row(n, what, verdict, backed, TRUST[n], note))
    outside = [str(n) for n, s in enumerate(C_STARTS, 1) if not in_range(d, K, pipeline.doubles(K, s))]
    where = f"starts outside it: {', '.join(outside)}" if outside else f"all {len(C_STARTS)} starts are inside"
    return out + pipeline.link7(K, items, results, c_result, definitions, out[5].verdict, mismatch, f"{where} {RANGE_TEXT}")


def summary(rs: list[Row]) -> str:
    text = pipeline.summary(rs)
    if all(r.verdict == VERIFIED for r in rs if r.link in (4, 5, 6)):
        text += (f"\nLinks 4 to 6 all hold for {RANGE_TEXT}, N <= 2^37.\nLinks 5 and 6 bound the energy only. The "
                 "step is not variational and not symplectic, and nothing is claimed about the phase.")
    return text


def run_chain(d: Derived, check: Callable | None = None, items: list[Item] | None = None,
              out: Path | None = None) -> tuple[list[Row], str]:
    """The rows, and the text of the measured run. `out`: a folder that `write` has filled."""
    items = lean_items(d) if items is None else items
    K = d.kernel()

    def measure(exe: Path) -> list:
        start = pipeline.doubles(K, RUN_START)
        return pipeline.drifts(K, exe, start, RUN_STEPS, RUN_EVERY, energy(d)) if is_pinned(K) else []

    def go(folder: Path) -> tuple[list[Row], str]:
        r = pipeline.run_files(K, items, folder, preamble(items), check, C_STARTS, measure)
        above = pipeline.above_bound(r.drift)
        rs = rows(d, items, r.results, (TEST_FAILED, above) if above else r.c_result, r.definitions, r.mismatch)
        return rs, pipeline.worked_number(r.drift, rs[5].verdict, "h = 0.1, w = 1, lam = 1")
    return pipeline.in_folder(go, lambda folder: write(d, items, folder), out)

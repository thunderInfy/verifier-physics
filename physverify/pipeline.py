"""From a Lagrangian to a C program, one checked link at a time (`research/lagrangian-to-code/SPEC.md`).

    uv run python -m physverify.pipeline research/lagrangian-to-code/oscillator.json --out DIR

The input has the coordinate, the symbols, L, the domain and the rule name `midpoint`, and nothing else. Python
derives the equation of motion, the energy H = v dL/dv - L, the discrete Lagrangian and the program (untrusted),
writes them as claim files, and writes one Lean file with a statement per link. Lean decides. A row says VERIFIED
or REFUTED only when Lean accepted the theorem for it; a missing Lean gives UNKNOWN.

Scope: L = q_dot^2/2 - w^2*q^2/2, one coordinate and one parameter (either sign of the potential is derived, only
this one is stable for every step). The rule name `energy-keeping` hands over to `pipeline_quartic.py`, which takes the
quartic oscillator, or, if the file has the key `values`, to `pipeline_family.py`, which takes
V = a1 q^2 + a2 q^4 + a3 q^6 with the numbers of the file. Everything else is refused.

Link 6 (rounding) holds on a stated range of h, w, energy and N, and only for the program that
`lean/PhysVerify/MidpointRounding.lean` is about; for any other program no proof is attempted and it is UNKNOWN.

Link 7 has two rows, the same for all three modules. 7a: Lean reads the bytes of step.c back as the program of link 6,
with the reader `CReader.lean`. 7b: the compiled C does what the reader says, which is a test. Both are about one file:
if step.c, the text in Chain.lean and the file given to the compiler differ in one byte, there is no 7a and no 7b.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from math import lcm
from pathlib import Path

from . import conserved, derivation, kernel_c, lean_backend, variational
from .expr import E, diff, parse, substitute, to_lean, to_str, var
from .kernel import Junk, Kernel, load_kernel, qvalue, run, run_float
from .variational import NotPolynomial, Poly, p_add, p_const, p_mul, p_var, to_poly

ROOT = Path(__file__).resolve().parent.parent
LINKS_LEAN = ROOT / "research/lagrangian-to-code/lean/Links.lean"
READER = tuple(LINKS_LEAN.with_name(f) for f in ("CReader.lean", "CReaderProof.lean"))
PINNED = ROOT / "benchmark/kernels/oscillator-implicit-midpoint.json"
MODULES = "PhysVerify.EulerLagrange\nimport PhysVerify.Conserved\nimport PhysVerify.MidpointRounding"
OPENS = "PhysVerify"
KEYS = {"name", "coordinates", "symbols", "lagrangian", "domain", "integrator"}
VERIFIED, REFUTED, UNKNOWN = "VERIFIED", "REFUTED", "UNKNOWN"
PIN = "generated_program_is_the_pinned_one"      # a side condition of links 4 and 6
TESTED, NOT_TESTED, TEST_FAILED = "TESTED", "NOT TESTED", "TEST FAILED"
CFLAGS = ["-O2", "-std=c99", "-ffp-contract=off"]


class Refused(ValueError):
    """The input is outside what this command handles."""


# ---------------------------------------------------------------- input

def read(spec: dict | str | Path) -> dict:
    if not isinstance(spec, dict):
        spec = json.loads(Path(spec).read_text())
    if not isinstance(spec, dict) or set(spec) != KEYS:
        got = sorted(spec) if isinstance(spec, dict) else type(spec).__name__
        raise Refused(f"the input must have exactly the keys {sorted(KEYS)}, got {got}")
    return spec


def load(spec: dict | str | Path) -> dict:
    spec = read(spec)
    if spec["integrator"] != "midpoint":
        raise Refused(f"integrator {spec['integrator']!r}: only 'midpoint' is handled")
    if len(spec["coordinates"]) != 1:
        raise Refused("only one coordinate is handled")
    q, = spec["coordinates"]
    params = sorted(set(spec["symbols"]) - {q})
    if q not in spec["symbols"] or len(params) != 1:
        raise Refused("only one coordinate and one parameter are handled, both declared in `symbols`")
    w, = params
    if {q, w} & {"h", "p", f"{q}n"} or w < "h":
        raise Refused("h, p and the coordinate's name followed by n are taken, and the parameter's name must sort after h")
    if [a.replace(" ", "") for a in spec["domain"]] != [f"{w}>0"]:
        raise Refused(f"the domain must be exactly `{w} > 0`")
    try:
        L = to_poly(parse(spec["lagrangian"]), {})
    except NotPolynomial as ex:
        raise Refused(f"the Lagrangian is not quadratic: {ex}") from ex
    kin, pot = _mono({f"{q}_dot": 2}), _mono({q: 2, w: 2})
    if set(L) != {kin, pot} or L[kin] != Fraction(1, 2) or abs(L[pot]) != Fraction(1, 2):
        raise Refused(f"only {q}_dot^2/2 - {w}^2*{q}^2/2 (or + for the potential's sign) is handled, "
                      f"got {spec['lagrangian']}")
    derivation.load_claim({**_base(spec), "eom": [{"lhs": "0", "rhs": "0"}]})      # names, dimensions, domain
    return spec


def _base(spec: dict) -> dict:
    return {k: spec[k] for k in ("name", "coordinates", "symbols", "lagrangian", "domain")}


# ---------------------------------------------------------------- derivation (Python, untrusted)

def _mono(powers: dict[str, int]) -> tuple:
    return tuple(sorted(powers.items()))


def _pdiff(a: Poly, x: str) -> Poly:
    out: Poly = {}
    for m, c in a.items():
        d = dict(m)
        k = d.get(x, 0)
        if k:
            d[x] = k - 1
            out = p_add(out, {tuple(sorted((v, e) for v, e in d.items() if e)): c * k})
    return out


def _coeff(a: Poly, x: str) -> tuple[Poly, Poly]:
    """(b, c) with a = b + c x, for a linear in x."""
    c = _pdiff(a, x)
    return p_add(a, p_mul(c, p_var(x)), -1), c


def _show(a: Poly, order: list[str]) -> str:
    """The polynomial as text: low degree first, factors in the given order of names."""
    out = ""
    for m, c in sorted(a.items(), key=lambda t: (sum(e for _, e in t[0]), [order.index(v) for v, _ in t[0]])):
        fs = [v if e == 1 else f"{v}^{e}" for v, e in sorted(m, key=lambda t: order.index(t[0]))]
        if abs(c) != 1 or not fs:
            fs.insert(0, str(abs(c)))
        out += (" - " if c < 0 else " + ") if out else ("-" if c < 0 else "")
        out += "*".join(fs)
    return out or "0"


def _show_linear(a: Poly, first: str, second: str, order: list[str]) -> str:
    """a = A*first + B*second as text, each coefficient collected."""
    out = ""
    for x in (first, second):
        c = _pdiff(a, x)
        if len(c) == 1:
            t = _show(p_mul(c, p_var(x)), order)
        else:
            t = f"({_show(c, order)})*{x}"
        out = t if not out else out + (f" - {t[1:]}" if t.startswith("-") else f" + {t}")
    return out


def _over_denominator(a: Poly, order: list[str]) -> str:
    d = lcm(*(c.denominator for c in a.values()))
    return f"({_show(p_mul(p_const(d), a), order)})/{d}"


@dataclass(frozen=True)
class Derived:
    """Everything the chain is about, as text. The traps of the tests replace one field."""
    spec: dict
    eom: str                            # q_ddot = eom
    energy: str                         # in q, q_dot
    discrete_lagrangian: str            # in q_0, q_1, h
    program: tuple[tuple[str, str], ...]
    hamiltonian: str                    # in q, p

    @property
    def q(self) -> str:
        return self.spec["coordinates"][0]

    @property
    def w(self) -> str:
        return next(s for s in self.spec["symbols"] if s != self.q)

    @property
    def program_text(self) -> str:
        return "; ".join(f"{x} := {e}" for x, e in self.program)

    def claims(self) -> dict[str, dict]:
        """The derived claim files, in the formats the other commands read."""
        s, q = _base(self.spec), self.q
        dims = derivation.load_claim({**s, "eom": [{"lhs": "0", "rhs": "0"}]}).dims
        return {
            "1-equation-of-motion": {**s, "eom": [{"lhs": f"{q}_ddot", "rhs": self.eom}]},
            "2-energy": {**s, "kind": "conserved", "quantity": self.energy},
            "3-discrete-lagrangian": {**s, "kind": "variational",
                                      "discrete_lagrangian": self.discrete_lagrangian,
                                      "claims": [{"claim": "consistent_order_p", "p": 2}]},
            "4-program": {"kind": "kernel", "name": s["name"], "state": [q, "p"],
                          "symbols": {**s["symbols"], "p": {"dim": _dim_text(dims[f"{q}_dot"])}, "h": {"dim": "T"}},
                          "program": [{"set": x, "to": e} for x, e in self.program],
                          "domain": s["domain"],
                          "claims": [{"claim": "update_conserves", "quantity": self.hamiltonian}]},
        }

    def kernel(self) -> Kernel:
        return load_kernel(self.claims()["4-program"])


def _dim_text(d) -> str:
    from .units import fmt_dim, parse_dim
    text = fmt_dim(d)
    if parse_dim(text) != d:
        raise AssertionError(f"dimension {d} does not survive printing as {text!r}")
    return text


def _motion(L: Poly, q: str) -> tuple[Poly, Poly]:
    """(a, H) with q_ddot = a and H = v dL/dv - L. The mass is 1, so p = dL/dv = v."""
    v = f"{q}_dot"
    Lv = _pdiff(L, v)
    return p_add(_pdiff(L, q), p_mul(_pdiff(Lv, q), p_var(v)), -1), p_add(p_mul(p_var(v), Lv), L, -1)


def _midpoint(Le: E, q: str) -> str:
    """The midpoint rule's discrete Lagrangian h L((q0+q1)/2, (q1-q0)/h)."""
    q0, q1 = f"{q}_0", f"{q}_1"
    return f"h*({to_str(substitute(Le, {q: parse(f'({q0} + {q1})/2'), f'{q}_dot': parse(f'({q1} - {q0})/h')}))})"


def derive(spec: dict) -> Derived:
    q, = spec["coordinates"]
    w = next(s for s in spec["symbols"] if s != q)
    v, q0, q1 = f"{q}_dot", f"{q}_0", f"{q}_1"
    order = ["h", w, q, v, "p", q0, q1]
    Le = parse(spec["lagrangian"])
    eom, H = _motion(to_poly(Le, {}), q)
    Ld = _midpoint(Le, q)
    # p = -D1 Ld(q, q') is linear in q'; p' = D2 Ld(q, q')
    ends = to_poly(parse(Ld), {q0: p_var(q)})
    clear = p_mul(p_const(4), p_var("h"))
    a, b = _coeff(p_mul(clear, p_add({}, _pdiff(to_poly(parse(Ld), {}), q0), -1)), q1)
    a = _rename(a, q0, q)                                               # 4 h p = a + b q'
    num, den = p_add(p_mul(clear, p_var("p")), a, -1), b
    c, d = _coeff(_pdiff(ends, q1), q1)                                 # p' = c + d q'
    pnum = p_add(p_mul(c, den), p_mul(d, num))
    program = ((f"{q}n", f"({_show_linear(num, q, 'p', order)})/({_show(den, order)})"),
               ("p", f"({_show_linear(pnum, 'p', q, order)})/({_show(den, order)})"),
               (q, f"{q}n"))
    return Derived(spec, _show(eom, order), _over_denominator(H, [w, v, q]), Ld, program,
                   _over_denominator(_rename(H, v, "p"), [w, "p", q]))


def _rename(a: Poly, x: str, y: str) -> Poly:
    return {tuple(sorted((y if v == x else v, e) for v, e in m)): c for m, c in a.items()}


# ---------------------------------------------------------------- Lean statements and proofs

EVAL = "Expr.eval, Expr.deriv, Expr.dir, Expr.basis, Expr.diffOK, Expr.physOK, zpow_ofNat"
RUN = "exec, ExecOK, Function.update_apply"

ENERGY_PROOF = f"""refine isEnergy_of_symbolic (fun q v w => by simp [{EVAL}, lagEnv]) (fun q v w => ?_)
simp [{EVAL}, lagEnv]
try ring"""

HAMILTONIAN_PROOF = f"""refine isHamiltonian_of_symbolic (fun q v w => by simp [{EVAL}, lagEnv]) (fun env v hp => ?_)
simp [{EVAL}, lagEnv] at hp ⊢
try rw [hp]
try ring"""

LINK3_PROOF = f"""refine ⟨by decide, fun q0 q1 h w hh => ?_⟩
have h0 : h ≠ 0 := hh.ne'
simp [Expr.eval, ldEnv, lagEnv]"""

LINK4_PROOF = f"""refine link4_of_symbolic (fun q q' h w hh hw => ?_) (fun env hh hw => ?_)
· have h0 : h ≠ 0 := hh.ne'
  simp [{EVAL}, ldEnv, h0]
have h0 : env 2 ≠ 0 := hh.ne'
have hd : (4 : ℝ) + env 2 ^ 2 * env 3 ^ 2 ≠ 0 := by positivity
refine ⟨by simp [midpointProg, {RUN}, {EVAL}, hd], fun q' p' => ?_⟩
have e1 : ∀ y : ℝ, y = -(D1) ↔ 4 * env 2 * y = (4 + env 2 ^ 2 * env 3 ^ 2) * q' - (4 - env 2 ^ 2 * env 3 ^ 2) * env 0 := by
  intro y
  constructor
  · intro e
    rw [e]
    simp [{EVAL}, ldEnv]
    field_simp
    ring
  · intro e
    apply mul_left_cancel₀ (mul_ne_zero four_ne_zero h0)
    rw [e]
    simp [{EVAL}, ldEnv]
    field_simp
    ring
have e2 : ∀ y : ℝ, y = D2 ↔ 4 * env 2 * y = (4 - env 2 ^ 2 * env 3 ^ 2) * q' - (4 + env 2 ^ 2 * env 3 ^ 2) * env 0 := by
  intro y
  constructor
  · intro e
    rw [e]
    simp [{EVAL}, ldEnv]
    field_simp
    ring
  · intro e
    apply mul_left_cancel₀ (mul_ne_zero four_ne_zero h0)
    rw [e]
    simp [{EVAL}, ldEnv]
    field_simp
    ring
rw [e1, e2]
have r0 : exec midpointProg env 0 = ((4 - env 2 ^ 2 * env 3 ^ 2) * env 0 + 4 * env 2 * env 1) / (4 + env 2 ^ 2 * env 3 ^ 2) := by
  simp [midpointProg, {RUN}, {EVAL}]
have r1 : exec midpointProg env 1 = ((4 - env 2 ^ 2 * env 3 ^ 2) * env 1 - 4 * env 2 * env 3 ^ 2 * env 0) / (4 + env 2 ^ 2 * env 3 ^ 2) := by
  simp [midpointProg, {RUN}, {EVAL}]
rw [r0, r1]
constructor
· rintro ⟨rfl, rfl⟩
  constructor <;> field_simp <;> ring
· rintro ⟨h1, h2⟩
  constructor
  · rw [div_eq_iff hd]
    linear_combination h1
  · rw [div_eq_iff hd]
    apply mul_left_cancel₀ (mul_ne_zero four_ne_zero h0)
    linear_combination (4 - env 2 ^ 2 * env 3 ^ 2) * h1 - (4 + env 2 ^ 2 * env 3 ^ 2) * h2"""

LINK5_PROOF = """exact link5_of_kernelVerified (by decide) (by decide)
  (fun env hh hw => by simpa [Expr.eval] using And.intro hw hh) link5_step.2.2"""


LINK6_PROOF = """refine ⟨fun z tr N hhF hwF hh hw hH hrun hN => ?_, midpoint_run_exists⟩
simp only [link6_energy] at hH ⊢
exact midpoint_energy_drift z tr N hhF hwF hh hw hH hrun hN"""


def _point(K: Kernel, env: dict) -> str:
    from .tools.eulerlagrange import _env_lean
    return _env_lean(K, env)


def link4_point(d: Derived, K: Kernel) -> dict | None:
    """A rational start where one step of the program breaks p = -D1 Ld or p' = D2 Ld, by exact arithmetic."""
    q0, q1 = f"{d.q}_0", f"{d.q}_1"
    Ld = parse(d.discrete_lagrangian)
    D1, D2 = diff(Ld, q0), diff(Ld, q1)
    for env in _starts(K):
        try:
            after = run(K.program, env)
            at = {**env, q0: env[d.q], q1: after[d.q]}
            if env["p"] != -qvalue(D1, at) or after["p"] != qvalue(D2, at):
                return env
        except Junk:
            continue
    return None


def _starts(K: Kernel, n: int = 60):
    rng = random.Random(0)
    small = [Fraction(1), Fraction(2), Fraction(1, 2), Fraction(3)]
    for _ in range(n):
        env = {s: rng.choice(small) * rng.choice([1, -1]) for s in K.state}
        env.update({s: rng.choice(small) for s in K.params()})
        env.update({t: Fraction(0) for t in K.temps})
        yield env


@dataclass(frozen=True)
class Item:
    link: int | str
    name: str
    verdict: str                # what the row says if Lean accepts it
    statement: str
    proof: str


def is_pinned(K: Kernel) -> bool:
    return K.lean_prog() == load_kernel(PINNED).lean_prog()


def motion_items(files: dict[str, dict], energy_proof: str) -> tuple[list[Item], str]:
    """Links 1 and 2, and L as a Lean term."""
    from .tools import conserved as TC
    from .tools import eulerlagrange as TE
    items = []
    c1 = derivation.load_claim(files["1-equation-of-motion"])
    for i, (kind, proof) in enumerate(TE.propose(c1)):
        if kind == "verified":
            proof = derivation.witness_proof(c1, derivation.find_witness(c1)) + proof
        items.append(Item(1, f"link1_{kind}_{i}", kind.upper(), derivation.statement(kind, c1), proof))

    c2 = conserved.load_conserved(files["2-energy"])
    L, idx = to_lean(c2.lagrangian, c2.index()), c2.index()
    for i, (kind, proof) in enumerate(TC.propose(c2)):
        proof = conserved.PREFIX + proof if kind == "verified" else proof
        items.append(Item(2, f"link2_{kind}_{i}", kind.upper(), conserved.statement(kind, c2), proof))
    items.append(Item(2, "link2_energy", VERIFIED, f"IsEnergy {L} {to_lean(c2.quantity, idx)}", energy_proof))
    return items, L


def lean_items(d: Derived) -> list[Item]:
    from .tools import kernel as TK
    files = d.claims()
    items, L = motion_items(files, ENERGY_PROOF)

    I = variational.load_variational(files["3-discrete-lagrangian"])
    t = variational.lean_terms(I)
    Ld = t["Ld"]
    items.append(Item(3, "link3", VERIFIED,
                      f"(Expr.dimOf {t['ctx']} {Ld}).isSome = true ∧ Link3 {L} {Ld}", LINK3_PROOF))

    K = d.kernel()
    claim, prog, pinned = K.claims[0], K.lean_prog(), is_pinned(K)
    J = to_lean(claim.quantity, K.index())
    P = "midpointProg" if pinned else prog
    if pinned:
        items.append(Item(4, PIN, VERIFIED, f"{prog} = midpointProg", "rfl"))
    bad = link4_point(d, K)
    simp = f"simp [{RUN}, {EVAL}, ldEnv] <;> norm_num"
    if bad is not None:
        items.append(Item(4, "link4_refuted", REFUTED, f"¬ Link4 {P} {Ld}",
                          f"refine not_link4_of_step {_point(K, bad)} ?_ ?_ ?_ ?_\n· norm_num\n· norm_num\n· {simp}\n· {simp}"))
    elif pinned:
        ld_at = f"(({Ld} : Expr).deriv %d).eval (ldEnv (env 0) q' (env 2) (env 3))"
        proof = LINK4_PROOF.replace("D1", ld_at % 0).replace("D2", ld_at % 1)
        items.append(Item(4, "link4", VERIFIED, f"Link4 midpointProg {Ld}", proof))

    bad = TK.kernel_refutation_point(K, claim)
    if bad is not None:
        items.append(Item(5, "link5_refuted", REFUTED, f"¬ Link5 {P} {J}",
                          f"refine not_link5_of_step {_point(K, bad)} ?_ ?_ ?_\n· norm_num\n· norm_num\n"
                          f"· simp [{'midpointProg, ' if pinned else ''}{RUN}, Expr.eval] <;> norm_num"))
    else:
        point = derivation.lean_point(K, {**{s: 1 for s in K.params()}})
        items.append(Item(5, "link5_step", VERIFIED, K.lean_statement("verified", claim),
                          K.verified_prefix(point) + TK.kernel_verified_tactic(K, claim)))
        items.append(Item(5, "link5", VERIFIED, f"Link5 {P} {J}", LINK5_PROOF))
        items.append(Item(5, "link5_energy", VERIFIED, f"IsHamiltonian {L} {J}", HAMILTONIAN_PROOF))

    if pinned:                          # with PIN: the rounding theorem is about midpointProg and oscEnergy only
        items.append(Item(6, "link6_energy", VERIFIED, f"∀ env : ℕ → ℝ, ({J} : Expr).eval env = oscEnergy env",
                          "intro env\nsimp [Expr.eval, oscEnergy, zpow_ofNat]\ntry ring"))
        items.append(Item(6, "link6", VERIFIED, f"Link6 midpointProg {J}", LINK6_PROOF))
    return items + text_items(K, items)


def preamble() -> str:
    return LINKS_LEAN.read_text()


def lean_source(items: list[Item], definitions: str, modules: str = MODULES) -> str:
    """The Lean file, character for character what `lean_backend.check_batch` runs."""
    return (f"import {modules}\nopen {OPENS}\n\n{definitions}\n"
            + "".join(lean_backend._theorem(i.name, i.statement, i.proof) + "\n" for i in items))


# ---------------------------------------------------------------- link 7a: the text of step.c

SOURCE = "def source : String := "


class NotTheText(ValueError):
    """The files are not about one and the same text."""


def link6_parts(items: list[Item]) -> tuple[str, str] | None:
    """(the program P, the other arguments) of the statement `Link6 P ...` among the items; None without link 6."""
    text = next((i.statement for i in items if i.name == "link6"), None)
    if text is None:
        return None
    head, rest = text.split(" ", 1)
    depth = k = 0
    while depth or rest[k] != " ":
        depth += {"(": 1, ")": -1}.get(rest[k], 0)
        k += 1
    if head != "Link6":
        raise AssertionError(f"link 6 is not a statement about Link6: {head}")
    return rest[:k], rest[k + 1:]


def reader_arguments(K: Kernel) -> tuple[int, int, int]:
    """n, m and base of `readStep`: the state variables, the parameters, the number of the first temporary."""
    n, m = K.n, len(K.params())
    return n, m, K.index()[K.temps[0]] if K.temps else n + m


def text_items(K: Kernel, items: list[Item]) -> list[Item]:
    """Link 7a: `source` reads back as the program of link 6, and link 6 holds for whatever it reads back as. The
    statement is the one of the item link6. Without that item there is nothing to say about the text."""
    parts = link6_parts(items)
    if parts is None:
        return []
    prog, rest = parts
    read = "readStep {} {} {} source".format(*reader_arguments(K))
    return [Item("7a", "reads_back", VERIFIED, f"{read} = some {prog}", "read_text source"),
            Item("7a", "text_to_bound", VERIFIED,
                 f"(∃ P, {read} = some P) ∧ ∀ P, {read} = some P → Link6 P {rest}",
                 f"exact LagrangianToCode.CReader.compose (C := fun P => Link6 P {rest}) reads_back link6")]


def literal(text: str) -> str:
    """A Lean string literal: newlines and printable ASCII as they are, the rest as escapes."""
    def one(c: str) -> str:
        if c in '\\"':
            return "\\" + c
        return c if c == "\n" or " " <= c <= "~" else f"\\u{ord(c):04x}"
    return '"' + "".join(map(one, text)) + '"'


def decode(lean: str) -> str:
    """The text of the one `source` in a Lean file. Written apart from `literal`; ValueError for what it does not know."""
    if lean.count(SOURCE + '"') != 1:
        raise ValueError("not exactly one source in the Lean file")
    s, out = lean.split(SOURCE + '"')[1], []
    k = 0
    while s[k] != '"':
        if s[k] != "\\":
            out.append(s[k])
            k += 1
        elif s[k + 1] in '\\"':
            out.append(s[k + 1])
            k += 2
        elif s[k + 1] == "u" and re.fullmatch("[0-9a-f]{4}", s[k + 2:k + 6]):
            out.append(chr(int(s[k + 2:k + 6], 16)))
            k += 6
        else:
            raise ValueError(f"escape {s[k:k + 2]!r}")
    if s[k + 1] != "\n":
        raise ValueError("more than a literal after source")
    return "".join(out)


def with_text(definitions: str, text: str) -> str:
    """The definitions with the reader in front of them and the text of step.c, as `source`, after them."""
    reader = "\n".join(f.read_text() for f in READER)
    return (f"{reader}\n{definitions}\n/-! The text of step.c, byte for byte. -/\n\n"
            f"open PhysVerify.LagrangianToCode.CReader (readStep)\n\n{SOURCE}{literal(text)}\n")


def same_text(chain: Path, step_c: Path, checked: str) -> str:
    """The text in Chain.lean, if it is the bytes of step.c and Chain.lean is what Lean checked; else NotTheText."""
    lean = chain.read_bytes().decode(errors="replace")          # read_text would turn CR LF into LF
    try:
        text = decode(lean)
    except (ValueError, IndexError) as ex:
        raise NotTheText(f"{chain.name}: {ex}") from ex
    if text.encode() != step_c.read_bytes():
        raise NotTheText(f"the text in {chain.name} is not the text of {step_c.name}")
    if lean != checked:
        raise NotTheText(f"{chain.name} is not the file that Lean checked")
    return text


# ---------------------------------------------------------------- the C file and its test

C_MAIN = """#include <stdio.h>
#include <stdlib.h>
#include "step.c"

int main(int argc, char **argv) {
    double z[STATE], par[PARAMS];
    int a = 3;
    if (argc != STATE + PARAMS + 3) return 2;
    long steps = atol(argv[1]), every = atol(argv[2]);
    for (int i = 0; i < STATE; i++) z[i] = strtod(argv[a++], 0);
    for (int i = 0; i < PARAMS; i++) par[i] = strtod(argv[a++], 0);
    for (long k = 1; k <= steps; k++) {
        step(z, par);
        if (k % every) continue;
        for (int i = 0; i < STATE; i++) printf("%a ", z[i]);
        printf("\\n");
    }
    return 0;
}
"""


def c_compile(K: Kernel, source: str, workdir: Path) -> Path:
    """The program that runs `step` in a loop. CalledProcessError if it does not compile."""
    (workdir / "step.c").write_bytes(source.encode())
    (workdir / "main.c").write_text(C_MAIN.replace("STATE", str(K.n)).replace("PARAMS", str(len(K.params()))))
    exe = workdir / "main"
    subprocess.run(["cc", *CFLAGS, "-o", str(exe), str(workdir / "main.c"), "-lm"],
                   capture_output=True, text=True, check=True)
    if (workdir / "step.c").read_bytes() != source.encode():
        raise NotTheText("the file given to the C compiler is not the text of step.c")
    return exe


def compiler() -> str:
    """The C compiler's name for itself, and the flags."""
    said = subprocess.run(["cc", "--version"], capture_output=True, text=True).stdout.split("\n")[0]
    return " ".join([said or "cc", *CFLAGS])


def c_states(K: Kernel, exe: Path, env: dict[str, float], steps: int, every: int = 1) -> list[dict[str, float]]:
    """The compiled C's state after every `every`-th step."""
    args = [env[s].hex() for s in [*K.state, *K.params()]]
    out = subprocess.run([str(exe), str(steps), str(every), *args], capture_output=True, text=True, check=True).stdout
    states = [dict(zip(K.state, map(float.fromhex, line.split()), strict=True)) for line in out.splitlines()]
    if len(states) != steps // every:
        raise AssertionError(f"{len(states)} states printed, not {steps // every}")
    return states


def doubles(K: Kernel, start: tuple[str, ...]) -> dict[str, float]:
    return {s: float(Fraction(x)) for s, x in zip([*K.state, *K.params()], start, strict=True)}


C_STARTS = [("1", "0", "1/10", "1"), ("1/2", "-3/4", "1/16", "3/2"), ("-7/3", "11/7", "5/3", "9/4"),
            ("1/1000", "1000", "1/3", "1/7")]
C_STEPS = 1000


def c_test(K: Kernel, source: str, workdir: Path, starts: list = C_STARTS) -> tuple[str, str]:
    """Compile the C file and compare every step, bit for bit, with the same double operations in Python."""
    if shutil.which("cc") is None:
        return NOT_TESTED, "no C compiler here"
    try:
        exe = c_compile(K, source, workdir)
    except subprocess.CalledProcessError as ex:
        return TEST_FAILED, "the C file does not compile: " + " ".join(ex.stderr.split())[:200]
    for start in starts:
        env = doubles(K, start)
        for k, state in enumerate(c_states(K, exe, env, C_STEPS), 1):
            env = run_float(K.program, env)
            c, py = ([e[s].hex() for s in K.state] for e in (state, env))
            if c != py:
                return TEST_FAILED, f"start {start}, step {k}: C {c}, Python {py}"
    return TESTED, f"{len(starts)} starts x {C_STEPS} steps, every bit equal to the Python doubles"


# ---------------------------------------------------------------- link 6 beside one run

def eps(n: int) -> Fraction:
    """The bound of link 6 on the relative energy error after n steps (`Link6`, `driftBound` in Lean)."""
    return Fraction(n, 2 ** 47)


def energy(K: Kernel, env: dict[str, float]) -> Fraction:
    """The program's energy at these doubles, evaluated exactly."""
    return qvalue(K.claims[0].quantity, {s: Fraction(x) for s, x in env.items()})


def in_range(K: Kernel, env: dict[str, float]) -> bool:
    """The hypotheses of link 6 on the start (h and w are doubles already)."""
    h, w = (Fraction(env[s]) for s in K.params())
    return (Fraction(1, 2 ** 10) <= h <= 1 and Fraction(1, 4) <= w <= 4
            and Fraction(1, 2 ** 20) <= energy(K, env) <= 2 ** 20)


def drifts(K: Kernel, exe: Path, env: dict[str, float], steps: int, every: int,
           energy: Callable = energy) -> list[tuple[int, Fraction | float]]:
    """(k, |H - H0| / H0 after k steps of the C program) for every `every`-th k; infinite if a state is not finite."""
    h0, out = energy(K, env), []
    for i, state in enumerate(c_states(K, exe, env, steps, every), 1):
        finite = all(math.isfinite(x) for x in state.values())
        out.append((i * every, abs(energy(K, {**env, **state}) - h0) / h0 if finite else math.inf))
    return out


RUN_START = ("1", "0", "1/10", "1")
RUN_STEPS, RUN_EVERY = 10 ** 6, 5000


def above_bound(drift: list[tuple[int, Fraction | float]]) -> str:
    """Where a measured drift is above the bound of link 6, else empty."""
    return next((f"measured energy drift {float(x):.2e} after {k} steps is above eps = {float(eps(k)):.2e}"
                 for k, x in drift if x > eps(k)), "")


def worked_number(drift: list[tuple[int, Fraction | float]], link6: str, start: str = "h = 0.1, w = 1") -> str:
    """One measured run beside the bound. The bound is called proved only if link 6 is VERIFIED."""
    out = f"one run of the C program: {start}, q = 1, p = 0, 10^6 steps; largest |H - H0| / H0:\n"
    if drift:
        out += (f"      measured (one run, sampled):     {float(max(x for _, x in drift)):.2e}"
                f"   (exact energy at every {RUN_EVERY}th step and at the end)\n")
    else:
        out += "      NOT MEASURED (no C compiler, link 7b failed, or the program is not the pinned one)\n"
    if link6 == VERIFIED:
        return out + "      proved (every run in the range): 7.2e-9    (eps(10^6) = 10^6 * 2^-47, rounded up)"
    return out + f"      no bound is proved here: link 6 is {link6}"


# ---------------------------------------------------------------- the rows

@dataclass(frozen=True)
class Row:
    link: int | str
    what: str
    verdict: str
    backed: str
    trusted: str
    note: str = ""


STATEMENT = "that the Lean statement says this"
LEAN = "Lean and Mathlib"
WHAT = {
    1: "L gives the equation of motion {q}_ddot = {eom}",
    2: "along the motion the energy {energy} never changes, and it is v dL/dv - L",
    3: "with the midpoint rule, an input and not derived from L, the discrete Lagrangian is h L((q0+q1)/2, (q1-q0)/h)",
    4: "one program step holds iff p = -D1 Ld(q,q') and p' = D2 Ld(q,q'), for h > 0, {w} > 0",
    5: "exact arithmetic: {hamiltonian} is the same after N program steps, every N, h > 0, {w} > 0",
    6: "doubles: with every operation rounded to nearest, |H_N - H_0| <= eps(N) H_0 after N program steps, where\n"
       "      H = {hamiltonian} is evaluated exactly, eps(N) = N * 2^-47, eps(10^6) = 7.2e-9 (rounded up);\n"
       "      no operation overflows or divides by 0. Range: h and {w} doubles, h in [2^-10, 1], {w} in [1/4, 4],\n"
       "      H_0 in [2^-20, 2^20], N <= 2^45",
    "7a": "the text of step.c reads back as the program of link 6 ({program}): theorem reads_back.\n"
          "      So our reader gives step.c a meaning, and link 6 holds for the program that it reads: theorem text_to_bound",
    "7b": "the compiler and the hardware do what the reader says",
}
TRUST = {
    1: f"{LEAN}; the reading of L; {STATEMENT}",
    2: f"{LEAN}; {STATEMENT}",
    3: f"{LEAN}; the definition Link3 in Links.lean",
    4: f"{LEAN}; the definition Link4 in Links.lean",
    5: f"{LEAN}; the definition Link5 in Links.lean",
    6: f"{LEAN}; the definitions Link6, RExec, IsNearest, Check. It says nothing about C: that is link 7",
    "7a": f"{LEAN}; our reader, the definitions in CReader.lean (what this small part of C means); REval and\n"
          "                 RExec (what a rounded run of a program is); the comparison of the bytes of step.c with the text in\n"
          "                 Chain.lean, in Python",
    "7b": "the compiler with these flags (no fused or reordered operations); the hardware (rounds to nearest, keeps\n"
          "                 subnormal numbers); <math.h>; the caller main.c; a test is not a proof",
}


NEED = {1: ["link1_verified"], 2: ["link2_verified"], 3: ["link3"], 4: ["link4"], 5: ["link5"],
        6: [PIN, "link6_energy", "link6"], "7a": ["reads_back", "text_to_bound"]}


def judge(items: list[Item], mine: list[Item], need: list[str], results: dict, definitions: str) -> tuple[str, str, str]:
    """(verdict, what backs it, note) of the row that rests on the items `mine`, from Lean's answers."""
    no = [i for i in mine if i.verdict == REFUTED and results[i.name].ok]
    yes = [i for i in mine if i.verdict == VERIFIED]
    if no:
        return REFUTED, f"Lean theorem {no[0].name}", ""
    if yes and len(yes) == len(mine) and _complete(need, yes) and all(results[i.name].ok for i in yes):
        return VERIFIED, "Lean theorem" + ("s " if len(yes) > 1 else " ") + ", ".join(i.name for i in yes), ""
    failed = [i for i in mine if not results[i.name].ok]
    note = (f"{failed[0].name}: {_reason(results[failed[0].name].log, _lines(items, failed[0], definitions))}" if failed
            else "no proof was attempted: the program is not the pinned one")
    return UNKNOWN, "nothing", note


def link7(K: Kernel, items: list[Item], results: dict, c_result: tuple[str, str], definitions: str, link6: str,
          mismatch: str, starts: str) -> list[Row]:
    """The rows 7a and 7b. Neither stands in for the other. `link6`: the verdict of link 6. `mismatch`: why the files are
    not about one text, else empty. `starts`: how the starts of the test lie in the range of link 6."""
    parts = link6_parts(items)
    if mismatch:
        a = UNKNOWN, "nothing", mismatch
        c_result = NOT_TESTED, mismatch
    elif parts is None:
        a = UNKNOWN, "nothing", "no proof was attempted: there is no theorem of link 6 about this program"
    else:
        a = judge(items, [i for i in items if i.link == "7a"], NEED["7a"], results, definitions)
        if a[0] == VERIFIED and link6 != VERIFIED:
            a = UNKNOWN, "nothing", f"text_to_bound rests on link 6, which is {link6}"
    verdict, backed = c_result
    if verdict == TESTED:
        backed += f"; {compiler()}"
        if a[0] != VERIFIED:
            starts += ". Tested against the derived program only: 7a does not show that the reader reads that program"
    what = WHAT["7a"].format(program=parts[0].strip("()") if parts else "none")
    return [Row("7a", what, *a[:2], TRUST["7a"], a[2]), Row("7b", WHAT["7b"], verdict, backed, TRUST["7b"], starts)]


def rows(d: Derived, items: list[Item], results: dict, c_result: tuple[str, str], definitions: str | None = None,
         mismatch: str = "") -> list[Row]:
    K = d.kernel()
    definitions = definitions or with_text(preamble(), kernel_c.emit(K))
    fill = {"q": d.q, "w": d.w, "eom": d.eom, "energy": d.energy, "hamiltonian": d.hamiltonian}
    out = []
    for n in range(1, 7):
        mine = [i for i in items if i.link == n or (n == 6 and i.name == PIN)]
        verdict, backed, note = judge(items, mine, NEED[n], results, definitions)
        out.append(Row(n, WHAT[n].format(**fill), verdict, backed, TRUST[n], note))
    where = [f"{n} {'inside' if in_range(K, doubles(K, s)) else 'outside'}" for n, s in enumerate(C_STARTS, 1)]
    return out + link7(K, items, results, c_result, definitions, out[5].verdict, mismatch,
                       "starts and the range of link 6: " + ", ".join(where))


def _lines(items: list[Item], item: Item, definitions: str) -> range:
    """The lines of the Lean file that hold this item."""
    k = items.index(item)
    first = lean_source(items[:k], definitions).count("\n") + 1
    return range(first, lean_source(items[:k + 1], definitions).count("\n") + 1)


def _reason(log: str, lines: range = range(0)) -> str:
    """The first Lean error in these lines, else the first one, else the message; one line, no local paths."""
    errors = [m for m in re.finditer(r"\S+\.lean:(\d+):\d+: error", log) if int(m[1]) in lines]
    text = " ".join(log[errors[0].start() if errors else 0:].split())
    return text[max(text.find("error"), 0):].replace(str(ROOT) + "/", "")[:160]


def _complete(need: list[str], yes: list[Item]) -> bool:
    """The theorems that carry the row's claim are among the accepted ones, not only its side conditions."""
    return all(any(re.fullmatch(rf"{n}(_\d+)?", i.name) for i in yes) for n in need)


def exit_code(rs: list[Row]) -> int:
    """0 only if links 1 to 6 and 7a, and row 8 if there is one, are all VERIFIED and the C test, 7b, passed. 1 otherwise."""
    v = {8: VERIFIED} | {r.link: r.verdict for r in rs}
    return 0 if all(v.get(n) == VERIFIED for n in (*range(1, 7), "7a", 8)) and v.get("7b") == TESTED else 1


def table(rs: list[Row]) -> str:
    out = []
    for r in rs:
        out += [f"[{r.link}] {r.verdict}: {r.what}", f"      backed by: {r.backed}", f"      trusted:   {r.trusted}"]
        if r.note:
            out.append(f"      note:      {r.note}")
    return "\n".join(out)


def summary(rs: list[Row]) -> str:
    left = [f"link {r.link} is {r.verdict}" for r in rs if r.verdict not in (VERIFIED, TESTED)]
    if exit_code(rs) == 0:
        return ("Links 1 to 6 are proved, link 6 on the range it states. Link 7a is proved, given our reader of C. Link 7b is "
                "tested, not proved.\nTogether (reads_back, text_to_bound): the bytes of step.c that the compiler got mean one "
                "program to our reader, and\nthe bound of link 6 holds for every rounded run of that program on the range of "
                "link 6. That the compiled code\nruns that program is 7b.")
    return "The chain is NOT complete: " + "; ".join(left) + "."


@dataclass(frozen=True)
class Outcome:
    """What one run gives to the rows."""
    results: dict               # Lean's answers
    c_result: tuple[str, str]
    drift: list                 # the measured run; empty if there is none
    definitions: str            # what stood in front of the theorems, with the text of step.c
    mismatch: str               # why the files are not about one text, else empty


def run_files(K: Kernel, items: list[Item], out: Path, definitions: str, check: Callable | None, starts: list,
              measure: Callable[[Path], list], modules: str = MODULES) -> Outcome:
    """Lean on the step.c in `out`, then the C compiler on the same bytes: the text is taken out of the Chain.lean in
    `out`, which must be what Lean checked. `measure`: the program -> the measured run, after a test that passed."""
    step_c, chain = out / "step.c", out / "Chain.lean"
    definitions = with_text(definitions, step_c.read_bytes().decode(errors="replace"))
    results = (check or lean_backend.check_batch)([(i.name, i.statement, i.proof) for i in items], preamble=definitions,
                                                  module=modules, opens=OPENS)
    drift = []
    with tempfile.TemporaryDirectory() as tmp:
        try:
            c_result = c_test(K, same_text(chain, step_c, lean_source(items, definitions, modules)), Path(tmp), starts)
        except NotTheText as why:
            return Outcome(results, (NOT_TESTED, str(why)), [], definitions, str(why))
        if c_result[0] == TESTED:
            drift = measure(Path(tmp) / "main")
    return Outcome(results, c_result, drift, definitions, "")


def in_folder(run: Callable[[Path], tuple], write: Callable[[Path], object], out: Path | None) -> tuple:
    """`run` on the files in `out`; without `out`, on files written for it in a temporary folder."""
    if out is not None:
        return run(out)
    with tempfile.TemporaryDirectory() as tmp:
        write(Path(tmp))
        return run(Path(tmp))


def run_chain(d: Derived, check: Callable | None = None, items: list[Item] | None = None,
              out: Path | None = None) -> tuple[list[Row], str]:
    """The rows, and the text of the worked number. `out`: a folder that `write` has filled."""
    items = lean_items(d) if items is None else items
    K = d.kernel()

    def measure(exe: Path) -> list:
        return drifts(K, exe, doubles(K, RUN_START), RUN_STEPS, RUN_EVERY) if is_pinned(K) else []

    def go(folder: Path) -> tuple[list[Row], str]:
        r = run_files(K, items, folder, preamble(), check, C_STARTS, measure)
        above = above_bound(r.drift)
        rs = rows(d, items, r.results, (TEST_FAILED, above) if above else r.c_result, r.definitions, r.mismatch)
        return rs, worked_number(r.drift, rs[5].verdict)
    return in_folder(go, lambda folder: write(d, items, folder), out)


def write(d: Derived, items: list[Item], out: Path, definitions: str | None = None, modules: str = MODULES) -> list[Path]:
    """The claim files, step.c, and Chain.lean with the bytes of step.c as they are on the disk."""
    out.mkdir(parents=True, exist_ok=True)
    files = {f"{k}.json": json.dumps(v, indent=2) + "\n" for k, v in d.claims().items()}
    for name, text in files.items():
        (out / name).write_text(text)
    step_c, chain = out / "step.c", out / "Chain.lean"
    step_c.write_bytes(kernel_c.emit(d.kernel()).encode())
    text = step_c.read_bytes().decode()
    chain.write_bytes(lean_source(items, with_text(preamble() if definitions is None else definitions, text), modules).encode())
    return [*(out / name for name in files), step_c, chain]


def system(file: Path):
    """The module that handles this input. The rule `energy-keeping` goes to `pipeline_family` if the file has `values`,
    else to `pipeline_quartic`; `midpoint` with `accuracy` goes to `pipeline_accuracy`; the rest is handled here."""
    spec = json.loads(file.read_text())
    if isinstance(spec, dict) and spec.get("integrator") == "energy-keeping":
        if "values" in spec:
            from . import pipeline_family
            return pipeline_family
        from . import pipeline_quartic
        return pipeline_quartic
    if isinstance(spec, dict) and spec.get("integrator") == "midpoint" and "accuracy" in spec:
        from . import pipeline_accuracy
        return pipeline_accuracy
    return sys.modules[__name__]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m physverify.pipeline", description=__doc__.split("\n\n")[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    try:
        chain = system(a.file)
        spec = chain.load(a.file)
    except (Refused, ValueError, OSError) as ex:
        print(f"REFUSED: {ex}")
        return 3
    d = chain.derive(spec)
    items = chain.lean_items(d)
    written = chain.write(d, items, a.out)
    print(f"{spec['name']}: L = {spec['lagrangian']}")
    print(f'input: the rule "{spec["integrator"]}". It is chosen, not derived from L.')
    print("derived program: " + d.program_text)
    print(f"wrote {', '.join(p.name for p in written)} in {a.out}\n")
    rs, worked = chain.run_chain(d, items=items, out=a.out)
    print(table(rs) + "\n\n" + worked)
    print("\n" + chain.summary(rs))
    return exit_code(rs)


if __name__ == "__main__":
    sys.exit(main())

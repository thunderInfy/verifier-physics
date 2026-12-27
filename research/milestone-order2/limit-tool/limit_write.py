"""From the exact limit found by limit_search.py to a Lean file with the limiter, the theorems and their certificates.

Nothing here is trusted: a wrong certificate makes a file Lean rejects. The definition of `phi` is compared with the
input by check_definition.py, which shares no code with this file.
"""
import re
from dataclasses import dataclass
from fractions import Fraction as Fr
from math import lcm

from limit_certs import NoCertificate, cert, common_denominator, parts, plan, scaled, show
from limit_poly import add, deriv, ev, exact_quo, mul, power, primitive, scale, simplest_between, sub
from limit_search import candidates, class_polys, limit_interval, poly_a, poly_d, show_poly

HALVINGS = 80


def lean_name(name, taken=()):
    """A Lean identifier for a limiter."""
    out = "".join(w[:1].upper() + w[1:] for w in re.findall(r"[A-Za-z0-9]+", name)) or "Limiter"
    out = out if out[0].isalpha() else "L" + out
    k, new = 1, out
    while new.lower() in taken:
        k += 1
        new = f"{out}_{k}"
    return new


def in_comment(name):
    """The name of a limiter for the comment at the top: nothing in it can open or close a Lean comment."""
    return re.sub(r"-/|/-", "??", re.sub(r"[^\w .,()^*/+-]", "?", name))


def number(x):
    x = Fr(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator} / {x.denominator}"


def expression(p, x="r"):
    """A polynomial with rational coefficients as Lean text, lowest power first."""
    out = ""
    for i, c in enumerate(p):
        if c:
            size = number(abs(c)) if i == 0 else ("" if abs(c) == 1 else
                                                  (f"({number(abs(c))})" if Fr(c).denominator > 1 else
                                                   number(abs(c))) + " * ") + (x if i == 1 else f"{x} ^ {i}")
            out += (" - " if c < 0 else " + ") + size if out else ("-" if c < 0 else "") + size
    return out or "0"


def poly_n(n, d, L):
    A = poly_a(n, d)
    return sub(scale(L.numerator, poly_d(n, d)), scale(L.denominator, mul(A, A)))


def near(x, width, a, b):
    """Simple rational ends s < x < t at a distance of at most about `width`, strictly inside (a, b)."""
    x.refine(width / 8)
    s = simplest_between(max(a, x.lo - width), x.lo)
    return s, simplest_between(x.hi, x.hi + width if b is None else min(b, x.hi + width))


@dataclass
class Peak:
    """An irrational place of the supremum."""
    piece: int
    s: Fr
    t: Fr
    K: list
    M: list
    plans: list  # A, D, K', M on [s, t]
    where: object


def find_peak(c, p):
    A, D, x = poly_a(p.n, p.d), poly_d(p.n, p.d), c.where.copy()
    K = x.poly if x.sign_of(deriv(x.poly)) > 0 else scale(-1, x.poly)
    slope = sub(scale(2, mul(deriv(A), D)), mul(A, deriv(D)))
    M, width = exact_quo(scale(-1, slope), K), Fr(1, 2)
    for _ in range(HALVINGS):
        s, t = near(x, width, p.a, p.b)
        try:
            return Peak(c.piece, s, t, K, M, [plan(A, s, t, True, False), plan(D, s, t, True, False),
                                              plan(deriv(K), s, t, True, False), plan(M, s, t)], x)
        except NoCertificate:
            width /= 2
    raise NoCertificate("no interval around the maximum")


def lower_value(found, peaks):
    """A rational number below L and above the loss outside the intervals of the peaks."""
    L, low = found.L.copy(), Fr(0)
    for k, p in enumerate(found.pieces):
        for c in candidates(k, p):
            v = c.value.copy()
            if v == L:
                continue
            while v.hi >= L.lo:
                v.refine()
                L.refine()
            low = max(low, v.hi)
    for q in peaks:
        p = found.pieces[q.piece]
        for x in (q.s, q.t):
            low = max(low, Fr(ev(poly_a(p.n, p.d), x)) ** 2 / ev(poly_d(p.n, p.d), x))
    while L.lo <= low:
        L.refine()
    return simplest_between(low, L.lo)


def root_plans(q, p, low, a, b):
    """For the root in the peak q: a/v < 1 - A^2/D < b/v and A^2/D > low on a short interval."""
    A, D = poly_a(p.n, p.d), poly_d(p.n, p.d)
    A2, v = mul(A, A), lcm(a.denominator, b.denominator)
    polys = [sub(scale(v - scaled(a, v), D), scale(v, A2)), add(scale(scaled(b, v) - v, D), scale(v, A2)),
             sub(scale(low.denominator, A2), scale(low.numerator, D))]
    x, width = q.where.copy(), q.t - q.s
    for _ in range(HALVINGS):
        s, t = near(x, width, q.s, q.t)
        try:
            return s, t, [plan(f, s, t, True, False) for f in polys]
        except NoCertificate:
            width /= 2
    raise NoCertificate("no interval around the maximum for the limit")


def hom(X, W, p):
    """`hom` in LimitCert.lean: W^len(p) p(X/W)."""
    out = []
    for k, c in enumerate(p):
        out = add(out, scale(c, mul(power(X, k), power(W, len(p) - k))))
    return out


HEAD = """import LimitCert

/-! Written by limit_tool.py: the limiter `{name}`, its exact step limit and the proof. Do not edit.

{about}
-/

set_option linter.all false

namespace LimitTool.{ident}

open OrderTwoLimit PhysVerify.Harten PhysVerify.BurgersOrder2

/-- The limiter, as in the input. -/
def phi {{α : Type*}} [Field α] [LinearOrder α] (r : α) : α :=
  {definition}
"""
VARIABLES = "\nvariable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]\n"
STEP = "(∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →\n      "
KERNEL = "by decide +kernel"
CAST = "(by push_cast <;> linarith)"


class Writer:
    """The Lean file for one limiter. `shift` is only for the tests of the proof: it claims C* + shift in place of C*
    and keeps the old certificate wherever there is none for the new claim, so that Lean must reject the file."""

    def __init__(self, name, ident, found, shift=Fr(0)):
        self.name, self.ident, self.found, self.shift = name, ident, found, shift
        self.pieces, self.out = found.pieces, []
        self.irrational = not found.L.rational
        self.best = found.best[0] if found.best else None
        self.real = self.irrational or (self.best is not None and not self.best.where.rational)
        self.T = "ℝ" if self.real else "α"
        self.theorems = []
        self.peaks = []
        if self.irrational:
            for c in found.best:
                q = find_peak(c, found.pieces[c.piece])
                self.peaks.append(q)
            self.low = lower_value(found, self.peaks)
            self.a, self.b = limit_interval(found.C)
            self.m = found.C.poly
        else:
            self.low = found.L.lo
            self.C = 1 - self.low + shift
            self.claimed = 1 - self.C

    # -- pieces of text

    def say(self, text=""):
        self.out.append(text)

    def check(self, name, statement):
        self.say(f"theorem {name} : {statement} = true := {KERNEL}\n")

    def cast(self, x):
        return f"(({x} : ℤ) : {self.T})"

    def quotient(self, x):
        return f"{self.cast(x.numerator)} / {self.cast(x.denominator)}"

    def bounds(self, k, x="r"):
        """The hypotheses that x is in piece k."""
        p = self.pieces[k]
        out = f"(h1 : {number(p.a)} {'≤' if p.a_closed else '<'} {x})"
        return out if p.b is None else out + f" (h2 : {x} {'≤' if p.b_closed else '<'} {number(p.b)})"

    def args(self, k):
        return "h1" if self.pieces[k].b is None else "h1 h2"

    def upper(self, b):
        return "(fun h => absurd h (by decide))" if b is None else f"(fun _ => {CAST[1:-1]})"

    def definition(self):
        lines = ["if r ≤ 0 then 0"]
        for p in self.pieces:
            top = expression(p.num)
            value = top if p.den == [1] else f"({top}) / ({expression(p.den)})"
            if p.b is None:
                lines.append(f"else {value}")
            else:
                lines.append(f"else if r {'≤' if p.b_closed else '<'} {number(p.b)} then {value}")
        return "\n  ".join(lines)

    # -- one piece

    def polynomials(self, k):
        p = self.pieces[k]
        return f"def n{k + 1} : List ℤ := {show(p.n)}\ndef d{k + 1} : List ℤ := {show(p.d)}\n"

    def write_piece(self, k):
        p, T = self.pieces[k], self.T
        n, d = f"n{k + 1}", f"d{k + 1}"
        self.say(f"/-! ### Piece {k + 1}: {p} -/\n")
        self.say(self.polynomials(k))
        # phi = n/d
        inside = plan(p.common, p.a, p.b, True)
        w = common_denominator(inside)
        factor = Fr(p.bottom[-1]) / p.den[-1]
        steps = ["if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith))"]
        for q in self.pieces[:k]:
            sign, lemma = ("≤", "not_le") if q.b_closed else ("<", "not_lt")
            steps.append(f"if_neg (show ¬ r {sign} {number(q.b)} from {lemma}.mpr (by linarith))")
        if p.b is not None:
            steps.append("if_pos h2")
        lo, hi = scaled(p.a, w), 0 if p.b is None else scaled(p.b, w)
        left = ".inl rfl" if inside.i == 0 else f".inr (show {self.cast(lo)} < {self.cast(w)} * r by push_cast <;> linarith)"
        right = ".inl rfl" if inside.j == 0 else f".inr (show {self.cast(w)} * r < {self.cast(hi)} by push_cast <;> linarith)"
        one = "(div_one _).symm.trans " if p.den == [1] else ""
        self.check(f"common_{k + 1}", f"Cert.checkPos {show(p.common)} {cert(inside, w)}")
        self.say(f"theorem phi_{k + 1} {{r : {T}}} {self.bounds(k)} : phi r = pe {n} r / pe {d} r := by\n"
                 f"  unfold phi\n  rw [{(',' + chr(10) + '    ').join(steps)}]\n"
                 f"  exact {one}(quot_eq (k := ({number(factor)} : {T})) (top := {show(p.top)}) (bottom := {show(p.bottom)})\n"
                 f"    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)\n"
                 f"    ({KERNEL}) (Cert.pos common_{k + 1} (r := r)\n"
                 f"      ⟨show {self.cast(lo)} ≤ {self.cast(w)} * r by push_cast <;> linarith, "
                 + ("fun h => absurd h (by decide)" if p.b is None else
                    f"fun _ => show {self.cast(w)} * r ≤ {self.cast(hi)} by push_cast <;> linarith")
                 + f"⟩\n      ({left}) ({right})))\n")
        # the class
        P, polys = self.found.P, class_polys(p.n, p.d, self.found.P)
        plans = [plan(p.d, p.a, p.b, True, False), *(plan(f, p.a, p.b) for f in
                                                    (polys["phi >= 0"], polys["phi <= 2"], polys[f"phi <= {P} r"]))]
        w = common_denominator(*plans)
        lo, hi, ray = scaled(p.a, w), 0 if p.b is None else scaled(p.b, w), show(p.b is None)
        self.check(f"class_{k + 1}", f"classCheck {n} {d} {P} {w} {lo} {hi} {ray}\n    "
                   + "\n    ".join(cert(q, w) for q in plans))
        self.write_loss(k)

    def loss_check(self, name, k, a, b):
        """The loss on [a, b] in piece k is at most the claimed value."""
        p = self.pieces[k]
        A, claimed = poly_a(p.n, p.d), self.low if self.irrational else self.claimed
        try:
            cover = parts(A, poly_n(p.n, p.d, claimed), a, b)
        except NoCertificate:
            if not self.shift:
                raise
            cover = parts(A, poly_n(p.n, p.d, self.low), a, b)
        w = common_denominator(a, *([] if b is None else [b]), *(q for _, q in cover))
        self.check(name, f"lossCheck n{k + 1} d{k + 1} {show(claimed.numerator)} {claimed.denominator} {w} {scaled(a, w)} "
                   f"{0 if b is None else scaled(b, w)} {show(b is None)}\n    ["
                   + ",\n     ".join(f"({show(kind)}, {cert(q, w)})" for kind, q in cover) + "]")

    def write_loss(self, k):
        p, i = self.pieces[k], k + 1
        good = (f"theorem good_{i} {'{C : ℝ} (hC : Pinned C) ' if self.irrational else ''}{{r : {self.T}}} {self.bounds(k)} :\n"
                f"    Good phi {self.found.P} ({'1 - C' if self.irrational else self.quotient(self.claimed)}) r := by\n"
                f"  have hc := classAt_of_check class_{i} (r := r) {CAST} {self.upper(p.b)}\n"
                f"  refine ⟨_, _, phi_{i} {self.args(k)}, hc, ?_⟩\n")
        if not self.irrational:
            self.loss_check(f"loss_{i}", k, p.a, p.b)
            self.say(good + f"  exact loss_of_check loss_{i} {CAST} {self.upper(p.b)}\n")
            return
        good += "  have hD := hc.D_nonneg (by linarith)\n"
        peaks = sorted((q.s, q.t, j) for j, q in enumerate(self.peaks) if q.piece == k)
        a = p.a
        for m, (s, t, j) in enumerate(peaks):
            self.loss_check(f"loss_{i}_{m}", k, a, s)
            good += (f"  rcases le_total r ({number(s)}) with x | x\n"
                     f"  · exact (loss_of_check loss_{i}_{m} {CAST} {self.upper(s)}).mono (low_le hC) hD\n"
                     f"  rcases le_total r ({number(t)}) with y | y\n"
                     f"  · obtain ⟨θ, -, -, -, -, -, h⟩ := peak_{j + 1}\n"
                     f"    exact (h C hC).2.2 r {CAST} {CAST}\n")
            a = t
        self.loss_check(f"loss_{i}_{len(peaks)}", k, a, p.b)
        self.say(good + f"  exact (loss_of_check loss_{i}_{len(peaks)} {CAST} {self.upper(p.b)}).mono (low_le hC) hD\n")

    # -- the supremum

    def write_pinned(self):
        """An irrational limit: which number it is, and the maxima."""
        m, a, b = self.m, self.a + self.shift, self.b + self.shift
        if self.shift:
            m, x = [], [1]
            for c in self.m:
                m, x = add(m, scale(c, x)), mul(x, [-self.shift, 1])
            m = primitive(m)
        v = lcm(a.denominator, b.denominator)
        va, vb = scaled(a, v), scaled(b, v)
        middle = (a + b) / 2
        sigma = 1 if ev(deriv(m), middle) > 0 else -1
        unique = plan(scale(sigma, deriv(m)), a, b, True, False)
        vv = common_denominator(unique, a, b)
        self.claimed_m, self.claimed_ab = m, (a, b)
        self.say(f"/-! ### The number\n\nThe limit `C` is the only root of `{show_poly(m)}` in `({a}, {b})`. -/\n\n"
                 f"def m : List ℤ := {show(m)}\n\n"
                 f"def Pinned (C : ℝ) : Prop := pe m C = 0 ∧ {self.quotient_over(va * (vv // v), vv)} < C ∧ "
                 f"C < {self.quotient_over(vb * (vv // v), vv)}\n")
        self.v, self.va, self.vb = vv, va * (vv // v), vb * (vv // v)
        self.check("unique", f"uniqueCheck m {show(sigma)} {vv} {show(self.va)} {show(self.vb)}\n    {cert(unique, vv)}")
        self.say(f"theorem pinned_iff {{C : ℝ}} : Pinned C ↔ {self.number_text()} := by\n"
                 "  simp only [Pinned, m, pe]\n  push_cast\n"
                 "  constructor <;> rintro ⟨h1, h2, h3⟩ <;>\n"
                 "    exact ⟨by linear_combination h1, by linarith, by linarith⟩\n")
        for j, q in enumerate(self.peaks):
            self.write_peak(j, q, a, b)
        self.say(f"theorem low_le {{C : ℝ}} (hC : Pinned C) : {self.quotient(self.low)} ≤ 1 - C := by\n"
                 "  obtain ⟨θ, -, -, -, -, -, h⟩ := peak_1\n  exact (h C hC).2.1\n")

    def quotient_over(self, x, v):
        return f"{self.cast(x)} / {self.cast(v)}"

    def number_text(self):
        a, b = self.claimed_ab
        return f"({expression(self.claimed_m, 'C')} = 0 ∧ {number(a)} < C ∧ C < {number(b)})"

    def write_peak(self, j, q, a, b):
        p, k, i = self.pieces[q.piece], q.piece + 1, j + 1
        A, D = poly_a(p.n, p.d), poly_d(p.n, p.d)
        try:
            s, t, plans = root_plans(q, p, self.low, a, b)
        except NoCertificate:
            if not self.shift:
                raise
            s, t, plans = root_plans(q, p, self.low, self.a, self.b)
        try:
            cof = exact_quo(hom(sub(D, mul(A, A)), D, self.claimed_m), q.K)
        except ArithmeticError:
            if not self.shift:
                raise
            cof = exact_quo(hom(sub(D, mul(A, A)), D, self.m), q.K)
        w = common_denominator(q.s, q.t, s, t, *q.plans, *plans)
        ends = f"{scaled(q.s, w)} {scaled(q.t, w)}"
        inner = f"{scaled(s, w)} {scaled(t, w)}"
        self.say(f"/-! A maximum of the loss, at the root of `{show_poly(q.where.poly, 'r')}` in `({q.s}, {q.t})`. -/\n\n"
                 f"def K{i} : List ℤ := {show(q.K)}\n")
        self.check(f"peak_{i}_shape", f"peakCheck n{k} d{k} K{i}\n    {show(q.M)}\n    {w} {ends}\n    "
                   + "\n    ".join(cert(x, w) for x in q.plans))
        self.check(f"peak_{i}_root", f"(rootCheck K{i} {w} {inner} && decide (({scaled(q.s, w)} : ℤ) ≤ {scaled(s, w)}) && "
                   f"decide (({scaled(t, w)} : ℤ) ≤ {scaled(q.t, w)}))")
        self.check(f"peak_{i}_value", f"limitRootCheck n{k} d{k} K{i} m\n    {show(cof)}\n    {w} {inner} {self.v} "
                   f"{show(self.va)} {show(self.vb)} {self.low.numerator} {self.low.denominator}\n    "
                   + "\n    ".join(cert(x, w) for x in plans))
        self.say(f"theorem peak_{i} : ∃ θ : ℝ, {self.cast(scaled(q.s, w))} ≤ {self.cast(w)} * θ ∧ "
                 f"{self.cast(w)} * θ ≤ {self.cast(scaled(q.t, w))} ∧\n    0 < pe (polyA n{k} d{k}) θ ∧ 0 < pe (polyD n{k} d{k}) θ "
                 f"∧ (∃ C, Pinned C) ∧ ∀ C, Pinned C →\n      (1 - C) * pe (polyD n{k} d{k}) θ = pe (polyA n{k} d{k}) θ ^ 2 ∧ "
                 f"{self.quotient(self.low)} ≤ 1 - C ∧\n      ∀ r : ℝ, {self.cast(scaled(q.s, w))} ≤ {self.cast(w)} * r → "
                 f"{self.cast(w)} * r ≤ {self.cast(scaled(q.t, w))} → Loss n{k} d{k} r (1 - C) :=\n"
                 f"  peak_limit peak_{i}_shape peak_{i}_root peak_{i}_value unique\n")

    def write_near(self):
        """The loss comes as close to L as we like."""
        L = self.low if self.irrational else self.claimed
        if self.irrational:
            q = self.peaks[0]
            p, k = self.pieces[q.piece], q.piece + 1
            self.say(f"theorem near {{C : ℝ}} (hC : Pinned C) : Near phi (1 - C) := by\n"
                     "  obtain ⟨θ, h3, h4, hA, hD, -, h⟩ := peak_1\n  push_cast at h3 h4\n"
                     f"  have h1 : {number(p.a)} {'≤' if p.a_closed else '<'} θ := by linarith\n"
                     + ("" if p.b is None else f"  have h2 : θ {'≤' if p.b_closed else '<'} {number(p.b)} := by linarith\n")
                     + f"  exact near_of_eq (by linarith) (phi_{k} {self.args(q.piece)})\n"
                     f"    (classAt_of_check class_{k} {CAST} {self.upper(p.b)}).1 hA hD (h C hC).1\n")
            return
        c = self.best
        p, k = self.pieces[c.piece], c.piece + 1
        head = f"n{k} d{k} {show(L.numerator)} {L.denominator}"
        statement = f"theorem near : Near (phi : {self.T} → {self.T}) ({self.quotient(L)}) :=\n"
        A, D = poly_a(p.n, p.d), poly_d(p.n, p.d)
        if c.attained and c.where.rational:
            x = c.where.lo
            self.check("sup", f"attainedCheck {head} {x.denominator} {x.numerator}")
            ends = "(by norm_num)" if p.b is None else "(by norm_num) (by norm_num)"
            self.say(statement + f"  near_of_attained sup (r := {number(x)}) (by norm_num) (phi_{k} {ends})\n")
        elif c.attained:
            x, width = c.where.copy(), Fr(1, 2)
            K = x.poly if x.sign_of(deriv(x.poly)) > 0 else scale(-1, x.poly)
            for _ in range(HALVINGS):
                s, t = near(x, width, p.a, p.b)
                try:
                    plans = [plan(A, s, t, True, False), plan(D, s, t, True, False)]
                    break
                except NoCertificate:
                    width /= 2
            else:
                raise NoCertificate("no interval around the maximum")
            w, cof = common_denominator(s, t, *plans), exact_quo(poly_n(p.n, p.d, self.low), K)
            self.say(f"/-! The maximum is at the root of `{show_poly(x.poly, 'r')}` in `({s}, {t})`. -/\n")
            self.check("sup", f"rootAttainedCheck n{k} d{k} {show(K)} {show(cof)} {show(L.numerator)} {L.denominator} {w} "
                       f"{scaled(s, w)} {scaled(t, w)}\n    " + "\n    ".join(cert(q, w) for q in plans))
            self.say(statement + "  near_of_root sup fun r x y => by\n    push_cast at x y\n"
                     f"    have h1 : {number(p.a)} {'≤' if p.a_closed else '<'} r := by linarith\n"
                     + ("" if p.b is None else f"    have h2 : r {'≤' if p.b_closed else '<'} {number(p.b)} := by linarith\n")
                     + f"    exact ⟨phi_{k} {self.args(c.piece)}, (classAt_of_check class_{k} {CAST} {self.upper(p.b)}).1⟩\n")
        else:
            self.write_limit(c, p, k, head, statement, A, D)

    def write_limit(self, c, p, k, head, statement, A, D):
        right = c.kind != "limit from the left"  # the interval is to the right of the point
        x, width = c.where.lo, Fr(1)
        for _ in range(HALVINGS):
            if right:
                a, b = x, x + width if p.b is None else min(x + width, (x + p.b) / 2)
            else:
                a, b = max(x - width, (x + p.a) / 2), x
            try:
                plans = [plan(p.d, a, b, True), plan(A, a, b, True), plan(D, a, b)]
                break
            except NoCertificate:
                width /= 2
        else:
            raise NoCertificate("no interval next to the supremum")
        for claimed in dict.fromkeys((self.claimed, self.low)):
            N, last = poly_n(p.n, p.d, claimed), None
            for e in range(HALVINGS):
                # with w = the denominators so far, B |w r - x w| D - N >= 0
                w0 = common_denominator(*plans)
                line = [-a * w0, w0] if right else [b * w0, -w0]
                try:
                    last = plan(sub(mul(scale(2 ** e, line), D), N), a, b), Fr(2 ** e), w0
                    break
                except NoCertificate:
                    pass
            if last:
                break
        else:
            raise NoCertificate("no bound for the distance to the supremum")
        slope, B, w0 = last
        # a larger denominator w only makes B |w r - b| larger, so the bound stays true
        w = common_denominator(slope, *plans)
        if w != w0:
            line = [-a * w, w] if right else [b * w, -w]
            for _ in range(HALVINGS):
                slope = plan(sub(mul(scale(B, line), D), N), a, b)
                new = common_denominator(slope, *plans)
                if new == w:
                    break
                w, line = new, ([-a * new, new] if right else [b * new, -new])
            else:
                raise NoCertificate("the denominators do not settle")
        lo, hi = scaled(a, w), scaled(b, w)
        self.check("sup", f"limitCheck {head} {w} {lo} {hi} {int(B)} {show(right)}\n    "
                   + "\n    ".join(cert(q, w) for q in (*plans, slope)))
        ends = "(by linarith)" if p.b is None else "(by linarith) (by linarith)"
        self.say(statement + f"  near_of_limit sup fun r x y => by\n    push_cast at x y\n    exact phi_{k} {ends}\n")

    # -- the whole file

    def write_theorems(self):
        P, T, irrational = self.found.P, self.T, self.irrational
        C = "C" if irrational else number(self.C)
        given = "{C : ℝ} (hC : " + self.number_text() + ")\n    " if irrational else ""
        step = STEP.replace("α", T)
        arg = "{C : ℝ} (hC : Pinned C) " if irrational else ""
        h = "hC " if irrational else ""
        cases = []
        for k, p in enumerate(self.pieces[:-1]):
            sign = "le_or_gt" if p.b_closed else "lt_or_ge"
            lower = "hr" if k == 0 else "h"
            cases.append(f"  rcases {sign} r ({number(p.b)}) with g | g\n  · exact good_{k + 1} {h}{lower} g\n"
                         + ("  replace h := g\n" if k else "  have h := g\n"))
        last = len(self.pieces)
        self.say("/-! ### The theorems -/\n")
        self.say(f"theorem good {arg}{{r : {T}}} (hr : 0 < r) : Good phi {P} "
                 f"({'1 - C' if irrational else self.quotient(self.claimed)}) r := by\n" + "".join(cases)
                 + f"  exact good_{last} {h}{'hr' if last == 1 else 'h'}\n")
        def theorem(name, text):
            self.theorems.append(f"LimitTool.{self.ident}.{name}")
            self.say(f"theorem {name} {text}\n")
        if irrational:
            theorem("limit_exists_unique", f": ∃! C : ℝ, {self.number_text()[1:-1]} := by\n"
                    "  obtain ⟨θ, -, -, -, -, ⟨C, hC⟩, -⟩ := peak_1\n"
                    "  exact ⟨C, pinned_iff.mp hC, fun D hD => root_unique unique (pinned_iff.mpr hD) hC⟩")
            theorem("phi_inClass", f": LimiterClass (phi : ℝ → ℝ) {P} := by\n"
                    "  obtain ⟨C, hC, -⟩ := limit_exists_unique\n"
                    f"  exact_mod_cast inClass_of_good (P := {P}) (by norm_num) (by norm_num) (fun r hr => if_pos hr)\n"
                    "    (fun r hr => good (pinned_iff.mpr hC) hr)")
            theorem("phi_condition_iff", f"{given}(lam : ℝ) : StepCondition (phi : ℝ → ℝ) lam ↔ lam ≤ C := by\n"
                    "  have hC' := pinned_iff.mpr hC\n"
                    f"  have h := condition_iff (P := {P}) (L := 1 - C) (by exact_mod_cast phi_inClass)\n"
                    "    (le_trans (by norm_num) (low_le hC')) (fun r hr => good hC' hr) (.inr (near hC')) lam\n"
                    "  rwa [sub_sub_cancel] at h")
        else:
            theorem("phi_inClass", f": LimiterClass (phi : {T} → {T}) {P} := by\n"
                    f"  exact_mod_cast inClass_of_good (P := {P}) (by norm_num) (by norm_num) (fun r hr => if_pos hr)\n"
                    "    (fun r hr => good hr)")
            theorem("phi_condition_iff", f"(lam : {T}) : StepCondition (phi : {T} → {T}) lam ↔ lam ≤ {C} := by\n"
                    f"  have h := condition_iff (P := {P}) (L := {self.quotient(self.claimed)}) (by exact_mod_cast phi_inClass)\n"
                    f"    (by norm_num) (fun r hr => good hr) ({'.inr near' if self.best else '.inl (by norm_num)'}) lam\n"
                    f"  rwa [show (1 - {self.quotient(self.claimed)} : {T}) = {C} by norm_num] at h")
        c = "hC " if irrational else ""
        cond = f"(phi_condition_iff {c.strip()})" if irrational else "phi_condition_iff"
        theorem("phi_range_iff", f"{given}(efix : Bool) (lam : {T}) :\n    {step}"
                f"InRange u (classStep phi efix nu u)) ↔ lam ≤ {C} :=\n  range_iff phi_inClass {cond} efix lam")
        self.small = (self.claimed_ab[1] if irrational else self.C) <= Fr(7, 8)
        bound = "(by linarith [hC.2.1, hC.2.2])" if irrational else "(by norm_num)"
        tv = "TV (classStep phi efix nu u) ≤ TV u"
        if self.small:
            theorem("phi_tv_iff", f"{given}(efix : Bool) (lam : {T}) :\n    {step}"
                    f"{tv}) ↔ lam ≤ {C} :=\n  tv_iff phi_inClass {cond} {bound} efix lam")
        else:
            theorem("phi_tv_kept", f"(efix : Bool) {{lam : {T}}} (hl : lam ≤ 7 / 8) :\n    {step[1:]}{tv} := by\n"
                    + ("  obtain ⟨C, hC, -⟩ := limit_exists_unique\n" if irrational else "")
                    + f"  exact tv_kept phi_inClass {cond} {bound} efix hl")
            theorem("phi_tv_fails", f"{given}(efix : Bool) {{lam : {T}}} (hl : {C} < lam) :\n    ∃ (nu : {T}) (u : ZMod 6 → {T}), "
                    f"0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧ ¬ {tv} :=\n  tv_fails phi_inClass {cond} efix hl")

    def text(self):
        if not self.real:
            self.say(VARIABLES)
        for k in range(len(self.pieces)):
            self.write_piece(k)
        if self.irrational:  # the pieces use the maxima, which use the polynomials of the pieces
            body, self.out = self.out, []
            self.say()
            for k in range(len(self.pieces)):
                self.say(self.polynomials(k))
            self.write_pinned()
            self.out += [t for t in body if not t.startswith("def n")]
        if self.best or self.irrational:
            self.write_near()
        self.write_theorems()
        self.say(f"end LimitTool.{self.ident}\n")
        for t in self.theorems:
            self.say(f"#print axioms {t}")
        about = (f"The limit is the root of {show_poly(self.claimed_m)} in ({self.claimed_ab[0]}, {self.claimed_ab[1]})."
                 if self.irrational else f"The limit is {self.C}.")
        head = HEAD.format(name=in_comment(self.name), ident=self.ident, about=about,
                           definition=self.definition())
        return re.sub(r"\n{3,}", "\n\n", head + "\n".join(self.out) + "\n")

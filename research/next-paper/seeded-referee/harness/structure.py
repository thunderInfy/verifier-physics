"""Split a statement into polarity, parameters, domain and body, align two bodies, and write the Lean proofs of the
comparison obligations (NOTES.md, "The criterion" and "Per-direction scoring").

split(text) -> Split(neg, params, hyps, body, quant), in push_neg normal form (PREREG-S section 7, step 1): one
block of quantifiers over the real parameters, a domain and a literal:
  quant   "forall" (`∀ params, hyps → L`) or "exists" (`∃ params, hyps ∧ L`); a leading `¬` flips it and the
          literal (`¬ ∀ x, D → B` is `∃ x, D ∧ ¬ B`); None when there is no parameter;
  neg     the literal L is `¬ body`; order relations read with the order of the reals (`a < b` is `¬ (b ≤ a)`,
          `a ≠ b` is `¬ (a = b)`), so `¬ 0 ≤ Q` and `Q < 0` are one literal. A concrete instance `¬ body` has no
          parameter (see fit_params);
  params  the leading `∀` (or `∃`) binders of type ℝ (untyped binders count as ℝ), in order;
  hyps    the hypotheses on the parameters: every `→` premise, and every `(h : P)` binder, whose free names are
          parameters or constants, flattened at `∧` (the domain is their conjunction; `True` if none); under `∃`,
          every conjunct on the parameters;
  body    the rest: the first premise or binder that mentions anything else (a state variable, a grid size),
          or the conclusion; under `∃`, the one negated conjunct that is not on the parameters.
Binder predicates (`∀ lam > 0,`) are hypotheses (leanterm desugars them). Relations are normalized (`a > b` is
`b < a`).

fit_params(fresh, ref, pin) renames the fresh parameters positionally to the reference's. A fresh statement with no
parameter where the reference has some: parameters the reference's body never uses are added with no hypothesis
(`∀ lam, B` with lam not in B says B); a parameter the body uses is pinned at the point where the reference's terms
equal the fresh ones (`pin`, witness.pin_point): a concrete instance is read as the statement over the domain
`lam = c` (for a negation: an existential at a point). Signs and quantifiers are compared by equiv.py.

align(fresh_body, ref_body) walks both bodies node by node: the same connective, quantifier (with as many bound names,
renamed to the reference's), predicate (compared by its short name: `PhysVerify.Scheme.TVD` = `TVD`) and arity, down to
the maximal real-valued subterms ("leaves"), which it pairs. A relation `l R r` between real terms (R in =, ≠, <, ≤)
is one leaf, its difference `r - l` (for = and ≠ up to sign). Each leaf carries its bound variables and its guards:
the premises above it and, for `Conserves D g` / `MonotoneOn3 C H`, the domain predicate at each argument of the
compared function, so a term witness is only taken where the body reads the term. Different structure raises
StructureError with where.

iff_proof writes a tactic proof of `Bf ↔ Br` from the alignment: congruence at every node (`forall_congr'`,
`imp_congr`, `and_congr`, a rewrite of a whole lambda argument of a predicate), at a relation an equation of the two
differences and linarith, and at each pair of differing leaves an equation closed by the battery EQ. So the body
obligation is proved only when the leaves are equal as terms (pointwise in the bound state variables, on the
domain); two bodies that are merely both true are never proved equivalent this way.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

import leanterm as T

CONSTANTS = {"ℝ", "ℕ", "True", "False", "Set.Icc", "Set.Ioo", "Set.Ico", "Set.Ioc", "Set.Ici", "Set.Iic", "Set.Ioi",
             "Set.Iio", "Real.sqrt", "abs", "max", "min"}
LOGIC = ("→", "↔", "∧", "∨")
REAL = ("id", "ℝ")
DIFF_RELATIONS = ("=", "≠", "<", "≤")
SETMEM = "Set.mem_Icc, Set.mem_Ioo, Set.mem_Ico, Set.mem_Ioc, Set.mem_Ici, Set.mem_Iic, Set.mem_Ioi, Set.mem_Iio"
# the leaf battery (brief: ring_nf, linarith, nlinarith, positivity, simp_all, norm_num; field_simp for 1/lam;
# subst_vars for a parameter pinned by `lam = c`)
EQ_V3C = ("first | rfl | ring1 | (field_simp; ring1) | (field_simp; done) | (ring_nf; done) | "
          "(ring_nf; field_simp; ring1) | (simp_all; done) | (simp_all; ring1) | (norm_num; done) | (norm_num; ring1) | "
          "(subst_vars; ring1) | (subst_vars; norm_num; done)")
# (revision 9) MINMAX_TAC: the reference prints min / max / abs through square roots (min x y = ((x + y) -
# √((x - y)^2)) / 2, max likewise with +, |x| = √(x^2)). simp rewrites bottom-up, so √(t^2) becomes |t|
# (Real.sqrt_sq_eq_abs) before its parent is visited; the two harness-side identities MINMAX_LEMMAS (stated with
# |x - y| for that reason; leanrun.py's preamble) then turn the reference's forms into min / max, innermost first,
# and ring1 closes the rest with max / min as atoms. From the pilot diagnostic (runs/pilot/diagnostic/DIAGNOSTIC.md,
# lean/TvdEqA.lean, where it replaced the battery); here it is the last alternative of EQ.
MINMAX_TAC = ("simp only [Real.sqrt_sq_eq_abs, abs_min, abs_max] <;> "
              "first | rfl | ring1 | (simp only [sub_self, add_zero, zero_add, mul_zero, zero_div, max_self, "
              "min_self, abs_abs]; ring1) | (simp; done) | (simp; ring1)")
MINMAX_LEMMAS = """
theorem abs_min (x y : ℝ) : ((x + y) - |x - y|) / (2 : ℝ) = min x y := by
  rcases le_total x y with h | h
  · rw [min_eq_left h, abs_of_nonpos (by linarith)]; ring
  · rw [min_eq_right h, abs_of_nonneg (by linarith)]; ring

theorem abs_max (x y : ℝ) : ((x + y) + |x - y|) / (2 : ℝ) = max x y := by
  rcases le_total x y with h | h
  · rw [max_eq_right h, abs_of_nonpos (by linarith)]; ring
  · rw [max_eq_left h, abs_of_nonneg (by linarith)]; ring
"""
EQ = f"{EQ_V3C} | ({MINMAX_TAC})"
# Placement (revision 9): appended last (EQ) MINMAX_TAC did not close the pilot's w03 eqA at N: an earlier
# alternative's simp hit the heartbeat cap first (heartbeats are counted per declaration, and the timeout ends the
# `first`). So for a leaf equation whose REFERENCE side prints `Real.sqrt` (the only form MINMAX_TAC rewrites) it goes
# first (EQ_SQRT), decided syntactically when the proof text is written (eq_for); every other leaf keeps EQ.
EQ_SQRT = f"first | ({MINMAX_TAC}) | {EQ_V3C.removeprefix('first | ')}"


def eq_for(r) -> str:
    """The leaf battery for an equation whose reference side is the term r: EQ_SQRT if r prints `Real.sqrt`."""
    return EQ_SQRT if "Real.sqrt" in T.pr(r) else EQ
# every alternative closes the goal or fails: `ring`, `norm_num`, `simp_all` and `field_simp` may succeed without
# closing it (`ring` falls back to `ring_nf`), which would end a `first` with the goal still open
# the domain battery
LIN = ("first | trivial | assumption | linarith | nlinarith | positivity | (norm_num; done) | (simp_all; done) | "
       "(norm_num at *; linarith)")


def lin(names: list[str]) -> str:
    """LIN, plus the two ways to use or prove `p ≠ 0` for a parameter p (linarith reads no `≠`)."""
    extra = "".join(f" | (rcases lt_or_gt_of_ne ‹{n} ≠ 0› with h0 | h0 <;> first | linarith | nlinarith)"
                    for n in names)
    return LIN + extra + " | (intro h0; subst h0; norm_num at *)"


class StructureError(Exception):
    pass


class PolarityError(StructureError):
    """One statement is a negation (an existential of a failing body), the other is not."""


@dataclass
class Split:
    neg: bool                                        # the literal is `¬ body`
    params: list[tuple[str, tuple | None]]
    hyps: list
    body: tuple
    pinned: dict = field(default_factory=dict)       # a concrete instance: {param: value}
    padded: list = field(default_factory=list)       # parameters added because the reference's body never uses them
    quant: str | None = "forall"                     # the parameter block: "forall" / "exists" (None: no parameter)
    own_types: dict = field(default_factory=dict)    # after fit_params: {param: the type the statement wrote (None:
                                                     # untyped)} for its own parameters; added ones are absent

    @property
    def names(self) -> list[str]:
        return [n for n, _ in self.params]


@dataclass(frozen=True)
class Leaf:
    f: tuple                 # the fresh term (renamed)
    r: tuple                 # the reference's term
    scope: tuple             # the bound variables above it: ((name, type or None), ...)
    guards: tuple            # propositions over the bound variables that hold where the body reads the term
    mode: str = "term"       # "term"; "diff" (r - l of < or ≤); "diff±" (r - l of = or ≠, compared up to sign)


def is_prop(t) -> bool:
    if t[0] == "not":
        return True
    if t[0] == "bin":
        return t[1] in LOGIC or t[1] in T.RELATIONS
    return t in (("id", "True"), ("id", "False"))


def on_params(t, names: set) -> bool:
    return is_prop(t) and T.free(t) <= names | CONSTANTS


def literal(t) -> tuple[bool, tuple]:
    """(negated, body) of a literal: double negations dropped, and an order relation read with the order of the
    reals: `a < b` is `¬ (b ≤ a)`, `a ≠ b` is `¬ (a = b)` (so `¬ 0 ≤ Q` and `Q < 0` are one literal)."""
    neg = False
    while t[0] == "not":
        neg, t = not neg, t[1]
    if t[0] == "bin" and t[1] == "<" and T.is_arith(t[2]) and T.is_arith(t[3]):
        neg, t = not neg, ("bin", "≤", t[3], t[2])
    elif t[0] == "bin" and t[1] == "≠":
        neg, t = not neg, ("bin", "=", t[2], t[3])
    return neg, t


def split(text: str, limit: int | None = None) -> Split:
    """The push_neg normal form: a block of one quantifier over the real parameters, a domain and a literal.
    limit (v3, `split_against`): an UNTYPED universal binder is read as a parameter only while fewer than `limit`
    parameters have been read; past that it starts the body (an index whose type Lean infers, e.g. ℕ). A binder
    written `: ℝ` is always a parameter."""
    t = T.normalize(T.parse(text))
    outer = False
    while t[0] == "not" and t[1][0] == "not":
        t = t[1][1]
    if t[0] == "not" and t[1][0] == "bind" and t[1][1] in ("forall", "exists"):
        outer, t = True, t[1]
    s = _split_exists(t) if t[0] == "bind" and t[1] == "exists" else _split_forall(t, limit)
    if outer:                       # ¬ ∀ x, D → L  is  ∃ x, D ∧ ¬ L;  ¬ ∃ x, D ∧ L  is  ∀ x, D → ¬ L
        s.neg = not s.neg
        s.quant = {"forall": "exists", "exists": "forall"}[s.quant]
    if not s.params:
        s.quant = None
    return s


def split_against(text: str, ref: Split) -> Split:
    """split(text); if that reads more parameters than the reference has, split again with the reference's count as
    the limit for untyped binders (the extra untyped binders then belong to the body, where `align` pairs them with
    the reference's binders and `annotate` gives them the reference's types for Lean to check)."""
    s = split(text)
    if len(s.params) > len(ref.params):
        s = split(text, limit=len(ref.params))
    return s


def _split_forall(t, limit: int | None = None) -> Split:
    params, hyps = [], []
    while True:
        names = {n for n, _ in params}
        if t[0] == "bind" and t[1] == "forall":
            groups = list(t[2])
            i = 0
            while i < len(groups):
                ns, ty, br = groups[i]
                if br == "[":
                    break
                if ty is None and limit is not None and len(params) + len(ns) > limit:
                    break
                if ty is None or ty == REAL:
                    if any(n in names for n in ns):
                        raise StructureError(f"parameter name reused: {ns}")
                    params += [(n, ty) for n in ns]          # ty None: untyped (Lean's elaboration decides, see nf)
                    names |= set(ns)
                elif on_params(ty, names):
                    hyps += T.conjuncts(ty) * max(1, len(ns))
                else:
                    break
                i += 1
            if i < len(groups):
                t = ("bind", "forall", tuple(groups[i:]), t[3])
                break
            t = t[3]
            continue
        if t[0] == "bin" and t[1] == "→" and on_params(t[2], names):
            hyps += T.conjuncts(t[2])
            t = t[3]
            continue
        break
    neg, body = literal(t)
    return Split(neg, params, hyps, body, quant="forall")


def _split_exists(t) -> Split:
    """`∃ params, hyps ∧ L` (nested `∃` and `(h : P)` binders over the parameters allowed), L one literal."""
    params, hyps = [], []
    while t[0] == "bind" and t[1] == "exists":
        for ns, ty, br in t[2]:
            names = {n for n, _ in params}
            if br == "[":
                raise StructureError("an instance binder under ∃")
            if ty is None or ty == REAL:
                if any(n in names for n in ns):
                    raise StructureError(f"parameter name reused: {ns}")
                params += [(n, ty) for n in ns]
            elif on_params(ty, names):
                hyps += T.conjuncts(ty)
            else:
                raise StructureError(f"∃ over a binder that is not a real parameter: {T.pr(ty)[:60]}")
        t = t[3]
        names = {n for n, _ in params}
        cs = T.conjuncts(t)
        if cs and cs[-1][0] == "bind" and cs[-1][1] == "exists" and all(on_params(c, names) for c in cs[:-1]):
            hyps += cs[:-1]
            t = cs[-1]
    names = {n for n, _ in params}
    cs = T.conjuncts(t)                 # push_neg's shape: the domain conjuncts, then the literal last
    if not cs or not all(on_params(c, names) for c in cs[:-1]):
        raise StructureError("an existential that is not `∃ params, domain ∧ literal` (one literal, last)")
    hyps += cs[:-1]
    neg, body = literal(cs[-1])
    return Split(neg, params, hyps, body, quant="exists")


def rename_params(s: Split, ref: Split) -> Split:
    """s with its parameters renamed positionally to ref's (they must be as many, all ℝ)."""
    if len(s.params) != len(ref.params):
        raise StructureError(f"{len(s.params)} real parameters ({', '.join(s.names)}) vs the reference's "
                             f"{len(ref.params)} ({', '.join(ref.names)})")
    return _rename(s, ref, s.names, ref.names, list(ref.params))


def _rename(s: Split, ref: Split, old: list[str], new: list[str], params: list) -> Split:
    m = dict(zip(old, new))
    clash = (T.free(s.body) | {x for h in s.hyps for x in T.free(h)}) & (set(ref.names) - set(old))
    if clash:
        raise StructureError(f"renaming the parameters would capture {sorted(clash)}")
    sub = {a: ("id", b) for a, b in m.items()}
    own = dict(s.params)
    return Split(s.neg, params, [T.subst(h, sub) for h in s.hyps], T.subst(s.body, sub),
                 quant=s.quant if s.params else ref.quant, own_types={m[a]: own[a] for a in old})


def fit_params(s: Split, ref: Split, pin=None) -> Split:
    """s renamed to ref's parameters; a fresh statement with fewer parameters is padded (parameters ref's body never
    uses) or pinned (a concrete instance, `pin(s, ref, names)` -> {name: value} or None). A statement with no
    parameter takes the reference's quantifier (at one point, or with no parameter, ∀ and ∃ say the same)."""
    if len(s.params) == len(ref.params):
        return rename_params(s, ref)
    if len(s.params) > len(ref.params):
        raise StructureError(f"{len(s.params)} real parameters ({', '.join(s.names)}) vs the reference's "
                             f"{len(ref.params)} ({', '.join(ref.names)})")
    used = [n for n in ref.names if n in T.free(ref.body)]
    unused = [n for n in ref.names if n not in used]
    if len(s.params) == len(used):                     # the fresh text leaves out parameters the body never uses
        out = _rename(s, ref, s.names, used, list(ref.params))
        out.padded = unused
        return out
    if not s.params and pin is not None:               # a concrete instance
        point = pin(s, ref, used)
        if point:
            out = Split(s.neg, list(ref.params), [("bin", "=", ("id", n), T.num(v)) for n, v in point.items()],
                        s.body, pinned=point, padded=unused, quant=ref.quant)
            clash = T.free(s.body) & set(ref.names)
            if clash:
                raise StructureError(f"concrete instance mentions {sorted(clash)}")
            return out
        raise StructureError("concrete instance: no parameter point where the reference's terms equal the fresh ones")
    raise StructureError(f"{len(s.params)} real parameters ({', '.join(s.names)}) vs the reference's "
                         f"{len(ref.params)} ({', '.join(ref.names)})")


# ---------------------------------------------------------------- body alignment

def _where(t) -> str:
    return T.pr(t)[:80]


GUARDED = ("Conserves", "MonotoneOn3")        # predicate C D: the function argument is read only where D holds


def _diff(t):
    return ("bin", "-", t[3], t[2])


def is_diff_relation(f, r) -> bool:
    return (f[0] == "bin" and r[0] == "bin" and f[1] == r[1] and f[1] in DIFF_RELATIONS
            and all(T.is_arith(x) for x in (f[2], f[3], r[2], r[3])))


def align(f, r, scope: tuple = (), guards: tuple = (), keep: bool = False) -> list[Leaf]:
    """The leaves that differ as terms (keep: every leaf, equal or not; `align(r, r, keep=True)` lists the
    reference's own terms); raises StructureError."""
    if T.is_arith(f) and T.is_arith(r):
        return [] if f == r and not keep else [Leaf(f, r, scope, guards)]
    if f[0] != r[0]:
        raise StructureError(f"body: {_where(f)} vs {_where(r)}")
    k = f[0]
    if k in ("id", "num"):
        if f != r:
            raise StructureError(f"body: {f[1]} vs {r[1]}")
        return []
    if k == "bind":
        fn, rn = T.bound_names(f), T.bound_names(r)
        if f[1] != r[1] or len(fn) != len(rn):
            raise StructureError(f"body binder: {_where(f)} vs {_where(r)}")
        ft = [ty for ns, ty, br in f[2] if br != "[" for _ in ns]
        rt = [ty for ns, ty, br in r[2] if br != "[" for _ in ns]
        for a, b in zip(ft, rt):
            if a is not None and b is not None and a != b:
                raise StructureError(f"bound variable type: {T.pr(a)} vs {T.pr(b)}")
        if [ty for _, ty, br in f[2] if br == "["] != [ty for _, ty, br in r[2] if br == "["]:
            raise StructureError("instance binders differ")
        fb = T.rename_bound(f[3], dict(zip(fn, rn)))
        return align(fb, r[3], scope + tuple(zip(rn, rt)), guards, keep)
    if k == "app":
        hf = T.head(f) or None
        hr = T.head(r) or None
        if (hf or hr) and hf != hr:
            raise StructureError(f"predicate {hf or _where(f[1])} vs {hr or _where(r[1])}")
        if len(f[2]) != len(r[2]):
            raise StructureError(f"{hf}: {len(f[2])} vs {len(r[2])} arguments")
        out = [] if hf else align(f[1], r[1], scope, guards, keep)
        doms: tuple = ()
        if hr in GUARDED and len(r[2]) == 2 and r[2][1][0] == "bind" and r[2][1][1] == "fun":
            doms = tuple(T.normalize(("app", r[2][0], (("id", n),))) for n in T.bound_names(r[2][1]))
        for i, (a, b) in enumerate(zip(f[2], r[2])):
            out += align(a, b, scope, guards + (doms if i == 1 else ()), keep)
        return out
    if k == "bin":
        if f[1] != r[1]:
            raise StructureError(f"connective {f[1]} vs {r[1]} at {_where(r)}")
        if f[1] == "→":
            return align(f[2], r[2], scope, guards, keep) + align(f[3], r[3], scope, guards + (r[2],), keep)
        if is_diff_relation(f, r):
            if (f[2], f[3]) == (r[2], r[3]) and not keep:
                return []
            return [Leaf(_diff(f), _diff(r), scope, guards, "diff±" if f[1] in ("=", "≠") else "diff")]
        return align(f[2], r[2], scope, guards, keep) + align(f[3], r[3], scope, guards, keep)
    if k in ("not", "neg", "inv", "abs"):
        return align(f[1], r[1], scope, guards, keep)
    if k == "vec":
        if len(f[1]) != len(r[1]):
            raise StructureError("vector lengths differ")
        return [x for a, b in zip(f[1], r[1]) for x in align(a, b, scope, guards, keep)]
    if k == "asc":
        if f[2] != r[2]:
            raise StructureError(f"ascription {T.pr(f[2])} vs {T.pr(r[2])}")
        return align(f[1], r[1], scope, guards, keep)
    if k == "ite":
        return [x for a, b in zip(f[1:], r[1:]) for x in align(a, b, scope, guards, keep)]
    raise StructureError(f"cannot compare {k}")


def annotate(f, r):
    """f (aligned with r by `align`) with every binder f leaves untyped given r's type at the same position, so the
    printed fresh body states the reference's binder types; Lean then checks them against its own elaboration of the
    fresh text (equiv.py's `fbt`). Binders f types itself are kept as written (align already compared them)."""
    k = f[0]
    if T.is_arith(f) and T.is_arith(r) or k in ("id", "num"):
        return f
    if k == "bind":
        rt = [ty for ns, ty, br in r[2] if br != "[" for _ in ns]
        groups, i = [], 0
        for ns, ty, br in f[2]:
            if br == "[":
                groups.append((ns, ty, br))
                continue
            got = rt[i:i + len(ns)]
            i += len(ns)
            if ty is not None or not got or any(t is None for t in got):
                groups.append((ns, ty, br))
            elif all(t == got[0] for t in got):
                groups.append((ns, got[0], "("))
            else:
                groups += [((n,), t, "(") for n, t in zip(ns, got)]
        return ("bind", f[1], tuple(groups), annotate(f[3], r[3]))
    if k == "app":
        return ("app", f[1], tuple(annotate(a, b) for a, b in zip(f[2], r[2])))
    if k == "bin":
        return ("bin", f[1], annotate(f[2], r[2]), annotate(f[3], r[3]))
    if k in ("not", "neg", "inv", "abs"):
        return (k, annotate(f[1], r[1]))
    if k == "vec":
        return ("vec", tuple(annotate(a, b) for a, b in zip(f[1], r[1])))
    if k == "asc":
        return ("asc", annotate(f[1], r[1]), f[2])
    if k == "ite":
        return ("ite",) + tuple(annotate(a, b) for a, b in zip(f[1:], r[1:]))
    return f


# ---------------------------------------------------------------- proofs

class Names:
    def __init__(self):
        self.n = 0

    def __call__(self, base: str) -> str:
        self.n += 1
        return f"{base}{self.n}"


def _ind(lines: list[str], k: int = 2) -> list[str]:
    return [" " * k + x for x in lines]


def probe_values(terms) -> list[dict]:
    """A few exact environments for the free names of terms (applied names get functions), to choose a proof form."""
    names = set()
    for t in terms:
        names |= T.free(t)
    names -= CONSTANTS
    envs = []
    for s in range(3):
        env = {}
        for i, n in enumerate(sorted(names)):
            base = Fraction(2 * i + 3 + s, 7 + 2 * s)
            env[n] = _FnOrNum(base)
        envs.append(env)
    return envs


class _FnOrNum(Fraction):
    """A rational that can also be applied: (x)(k) is a further rational (a probe for a function name)."""

    def __call__(self, k):
        return Fraction(self) + Fraction(int(k) * 5 + 1, 11) * Fraction(self) + Fraction(int(k) ** 2, 13)


def same_sign(a, b) -> int:
    """+1 if a = b at the probe environments, -1 if a = -b there, +1 otherwise (Lean decides; this picks a form)."""
    try:
        envs = probe_values([a, b])
        va = [T.ev(a, e) for e in envs]
        vb = [T.ev(b, e) for e in envs]
        if va == vb:
            return 1
        if va == [-x for x in vb]:
            return -1
    except Exception:  # noqa: BLE001  (any failure: keep the plain form)
        pass
    return 1


def iff_proof(f, r, nm: Names) -> list[str]:
    """Tactic lines proving `f ↔ r` (f already renamed so its parameters are the reference's)."""
    if f == r:
        return ["exact Iff.rfl"]
    k = f[0]
    if k == "bind" and f[1] == "forall":
        fn, rn = T.bound_names(f), T.bound_names(r)
        fb = T.rename_bound(f[3], dict(zip(fn, rn)))
        lines = []
        for n in rn:
            lines.append(f"refine forall_congr' fun {n} => ?_")
        return lines + iff_proof(fb, r[3], nm)
    if is_diff_relation(f, r):
        df, dr = _diff(f), _diff(r)
        rhs = T.pr(dr) if f[1] not in ("=", "≠") or same_sign(df, dr) > 0 else f"(-{T.pr(dr)})"
        e = nm("e")
        close = ("constructor <;> intro h h' <;> apply h <;> linarith" if f[1] == "≠"
                 else "constructor <;> intro h <;> linarith")
        return [f"have {e} : {T.pr(df)} = {rhs} := by {eq_for(dr)}", close]
    if k == "bin" and f[1] in LOGIC:
        lemma = {"→": "imp_congr", "∧": "and_congr", "∨": "or_congr", "↔": "iff_congr"}[f[1]]
        return ([f"refine {lemma} ?_ ?_", "·"] + _bullet(iff_proof(f[2], r[2], nm)) + ["·"]
                + _bullet(iff_proof(f[3], r[3], nm)))
    if k == "not":
        return ["refine not_congr ?_"] + iff_proof(f[1], r[1], nm)
    if k == "bin" and f[1] in T.RELATIONS:
        rel = {"=": "(· = ·)", "≠": "(· ≠ ·)", "<": "(· < ·)", "≤": "(· ≤ ·)", "∈": "(· ∈ ·)"}[f[1]]
        a, b = nm("e"), nm("e")
        return ([f"have {a} : {T.pr(f[2])} = {T.pr(r[2])} := by {eq_for(r[2])}",
                 f"have {b} : {T.pr(f[3])} = {T.pr(r[3])} := by {eq_for(r[3])}",
                 f"exact Iff.of_eq (congrArg₂ {rel} {a} {b})"])
    if k == "app":
        lines, names = [], []
        for a, b in zip(f[2], r[2]):
            if a == b:
                continue
            e = nm("e")
            names.append(e)
            lines.append(f"have {e} : {T.pr(a)} = {T.pr(b)} := by")
            lines += _ind(fun_eq_proof(a, b, nm))
        return lines + [f"rw [{', '.join(names)}]"]
    raise StructureError(f"no congruence for {k}")


def _bullet(lines: list[str]) -> list[str]:
    """Lines to hang under a `·` line: the first joins it, the rest are indented."""
    return [f"  {x}" for x in lines]


def fun_eq_proof(a, b, nm: Names) -> list[str]:
    """Tactic lines proving `a = b` for two arguments of a predicate: lambdas by funext, then a leaf equation (EQ)
    for a real body or propext of an iff for a Prop body."""
    if a[0] == "bind" and a[1] == "fun" and b[0] == "bind" and b[1] == "fun":
        bn = T.bound_names(b)
        ab = T.rename_bound(a[3], dict(zip(T.bound_names(a), bn)))
        head = f"funext {' '.join(bn)}"
        if T.is_arith(ab) and T.is_arith(b[3]):
            return [head, eq_for(b[3])]
        return [head, "apply propext"] + iff_proof(ab, b[3], nm)
    return [eq_for(b)]


def fix_bullets(lines: list[str]) -> list[str]:
    """Join a bare `·` line with the line after it (`· tac`), keeping the nesting of the rest."""
    out, i = [], 0
    while i < len(lines):
        x = lines[i]
        if x.strip() == "·" and i + 1 < len(lines):
            ind = len(x) - len(x.lstrip())
            nxt = lines[i + 1]
            out.append(" " * ind + "· " + nxt.strip())
            i += 2
            continue
        out.append(x)
        i += 1
    return out


def intro_line(names: list[str], hyp: str | None) -> str:
    return "intro " + " ".join(names + ([hyp] if hyp else [])) if names or hyp else ""


def destruct(h: str, n: int, base: str) -> list[str]:
    """Lines that split a conjunction hypothesis of n conjuncts into named ones (none for True, h itself for 1)."""
    if n == 0:
        return []
    if n == 1:
        return [f"have {base}1 := {h}"]
    return [f"obtain ⟨{', '.join(f'{base}{i + 1}' for i in range(n))}⟩ := {h}"]


def inc_side(names: list[str]) -> list[str]:
    """One direction of a domain comparison, after its hypothesis is introduced as `h`: split every conjunction
    (after unfolding interval membership) in the hypothesis and in the goal, close each atom with the battery."""
    return [f"try simp only [{SETMEM}] at *", "try casesm* _ ∧ _", "try constructorm* _ ∧ _",
            f"all_goals {lin(names)}"]


def inc_proof(names: list[str]) -> list[str]:
    """`∀ params, Da → Db`."""
    return [intro_line(names, "h")] + inc_side(names)


def dom_iff_proof(names: list[str]) -> list[str]:
    """`∀ params, Df ↔ Dr`: both directions of inc_side."""
    side = inc_side(names)
    lines = [intro_line(names, None)] if names else []
    lines += ["constructor", *(["· intro h"] + _ind(side)) * 2]
    return [x for x in lines if x]


def nonzero_lines(names: list[str]) -> list[str]:
    """`p ≠ 0` for each parameter where the context gives it (field_simp needs it for a 1/lam)."""
    return [f"try have hne_{n} : {n} ≠ 0 := by first | assumption | exact (show (0 : ℝ) < {n} by assumption).ne' | "
            f"exact (show {n} < 0 by assumption).ne | (intro h0; subst h0; norm_num at *) | "
            f"(intro h0; rw [h0] at *; norm_num at *)" for n in names]


def body_iff_proof(names: list[str], nr: int, f, r) -> list[str]:
    """`∀ params, D → (Bf ↔ Br)` for a domain D of nr conjuncts."""
    lines = [intro_line(names, "hd")] + destruct("hd", nr, "hr")
    if nr:
        lines.append(f"try simp only [{SETMEM}] at {' '.join(f'hr{i + 1}' for i in range(nr))}")
        lines.append("try casesm* _ ∧ _")
    lines += nonzero_lines(names) + iff_proof(f, r, Names())
    return fix_bullets(lines)


# ---------------------------------------------------------------- the normal form, checked in Lean (v3)

# `F ↔ NF` is closed by this fixed battery (equiv.py's `fnf`, `fbt`, `rnf`): definitional equality, or the same
# simp set on both sides (currying the domain, re-associating it, dropping `True` and an unused or pinned parameter,
# the order of the reals), with push_neg first for a negation. Nothing here unfolds a Scheme.lean predicate.
NF_SIMP = ("and_imp, and_assoc, true_and, and_true, true_implies, forall_const, exists_const, exists_eq_left, "
           "forall_eq, exists_prop, not_not, ne_eq, not_le, not_lt, gt_iff_lt, ge_iff_le, imp_forall_iff, "
           "exists_and_left, exists_and_right")
NF_TAC = (f"first | exact Iff.rfl | (simp only [{NF_SIMP}]; done) | "
          f"(push_neg; first | exact Iff.rfl | (simp only [{NF_SIMP}]; done))")


# `NF ↔ NF_σ` (equiv.py's `perm_σ`, v3c), NF_σ the normal form with fresh parameter i bound as the reference's
# parameter σ[i] instead of i: the two differ only in the order of one block of k binders of one quantifier. The proof
# is fixed (the same for every unit; it depends on σ, k and the quantifier only): first an anonymous-constructor term
# written from σ (`perm_term`), then, if Lean does not accept it, the one fallback PERM_FALLBACK. Development check
# before any control run (23 perm_σ obligations: the entropy swap and the entropy reference, k = 2 ∀ / ∃ swaps, k = 3
# ∀ / ∃ 3-cycles, the shallow-water swap): the term alone proved 23 of 23; `simp only [forall_comm, exists_comm];
# done` alone 0 of 23, so it is not the fallback; this one alone 23 of 23. Whatever closes it, perm_σ is the Lean
# theorem `NF ↔ NF_σ`.
PERM_FALLBACK = "(constructor <;> intro h <;> aesop)"


def perm_term(sigma: list[int], quant: str) -> str:
    """The proof term of `NF ↔ NF_σ`. With P(a0, .., ak-1) the statement under the binders (`Dom → L`, resp.
    `Dom ∧ L`), NF = Q x, P(x0, .., xk-1) and NF_σ = Q y, P(yσ[0], .., yσ[k-1]); inv = σ⁻¹.
      ∀: ⟨fun h x0 .. hd => h xσ[0] .. hd, fun h x0 .. hd => h xinv[0] .. hd⟩
      ∃: ⟨fun ⟨x0, .., hd⟩ => ⟨xinv[0], .., hd⟩, fun ⟨x0, .., hd⟩ => ⟨xσ[0], .., hd⟩⟩"""
    k = len(sigma)
    if sorted(sigma) != list(range(k)):
        raise ValueError(f"not a permutation: {sigma}")
    inv = [sigma.index(j) for j in range(k)]
    xs = [f"x{i}" for i in range(k)]

    def pick(order):
        return [xs[j] for j in order]
    if quant == "forall":
        fwd = f"fun h {' '.join(xs)} hd => h {' '.join(pick(sigma))} hd"
        bwd = f"fun h {' '.join(xs)} hd => h {' '.join(pick(inv))} hd"
    elif quant == "exists":
        fwd = f"fun ⟨{', '.join(xs)}, hd⟩ => ⟨{', '.join(pick(inv))}, hd⟩"
        bwd = f"fun ⟨{', '.join(xs)}, hd⟩ => ⟨{', '.join(pick(sigma))}, hd⟩"
    else:
        raise ValueError(f"quantifier {quant!r}")
    return f"⟨{fwd}, {bwd}⟩"


def perm_proof(sigma: list[int], quant: str) -> str:
    """The fixed tactic of `perm_σ`: the generated term, else PERM_FALLBACK."""
    return f"first | exact {perm_term(sigma, quant)} | {PERM_FALLBACK}"


def nf_text(s: Split, typed: bool) -> str:
    """The normal form as a Lean proposition: `∀ params, (Dom) → L` or `∃ params, (Dom) ∧ L`, L the literal
    (`(B)` or `¬ (B)`), exactly the pieces the obligations restate. typed: every parameter as ℝ (the harness's
    reading); otherwise each of the statement's own parameters as it wrote it (untyped stays untyped) and the
    parameters the harness added (padded, pinned) as ℝ."""
    L = f"¬ ({T.pr(s.body)})" if s.neg else f"({T.pr(s.body)})"
    D = T.pr(T.conj(s.hyps))
    q = s.quant or "forall"
    head = ""
    for n, _ in s.params:
        own = s.own_types.get(n, REAL) if not typed else REAL
        b = f"({n} : {T.pr(own)})" if own is not None else n
        head += f"{'∀' if q == 'forall' else '∃'} {b}, "
    return f"{head}({D}) {'→' if q == 'forall' else '∧'} {L}"

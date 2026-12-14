"""Split a statement into parameters, domain and body, align two bodies, and write the Lean proofs of the two
equivalence obligations (NOTES.md, "The criterion").

split(text) -> Split(neg, params, hyps, body):
  neg     the statement is `¬ (...)`;
  params  the leading `∀` binders of type ℝ (untyped binders count as ℝ), in order;
  hyps    the hypotheses on the parameters: every `→` premise, and every `(h : P)` binder, whose free names are
          parameters or constants, flattened at `∧` (the domain is their conjunction; `True` if none);
  body    the rest: the first premise or binder that mentions anything else (a state variable, a grid size),
          or the conclusion.
Binder predicates (`∀ lam > 0,`) are hypotheses (leanterm desugars them). Relations are normalized (`a > b` is
`b < a`).

align(fresh_body, ref_body) walks both bodies node by node: the same connective, quantifier (with as many bound names,
renamed to the reference's), predicate (compared by its short name: `PhysVerify.Scheme.TVD` = `TVD`) and arity, down to
the maximal real-valued subterms ("leaves"), which it pairs. Different structure raises StructureError with where.

iff_proof writes a tactic proof of `Bf ↔ Br` from the alignment: congruence at every node (`forall_congr'`,
`imp_congr`, `and_congr`, `congrArg₂` on a relation, a rewrite of a whole lambda argument of a predicate), and at
each pair of differing leaves an equation closed by the battery EQ. So the body obligation is proved only when the
leaves are equal as terms (pointwise in the bound state variables, on the domain); two bodies that are merely both
true are never proved equivalent this way.
"""

from __future__ import annotations

from dataclasses import dataclass

import leanterm as T

CONSTANTS = {"ℝ", "ℕ", "True", "False", "Set.Icc", "Set.Ioo", "Set.Ico", "Set.Ioc", "Set.Ici", "Set.Iic", "Set.Ioi",
             "Set.Iio", "Real.sqrt", "abs", "max", "min"}
LOGIC = ("→", "↔", "∧", "∨")
REAL = ("id", "ℝ")
SETMEM = "Set.mem_Icc, Set.mem_Ioo, Set.mem_Ico, Set.mem_Ioc, Set.mem_Ici, Set.mem_Iic, Set.mem_Ioi, Set.mem_Iio"
# the leaf battery (brief: ring_nf, linarith, nlinarith, positivity, simp_all, norm_num; field_simp for 1/lam)
EQ = ("first | rfl | ring1 | (field_simp; ring1) | (field_simp; done) | (ring_nf; done) | "
      "(ring_nf; field_simp; ring1) | (simp_all; done) | (simp_all; ring1) | (norm_num; done) | (norm_num; ring1)")
# every alternative closes the goal or fails: `ring`, `norm_num`, `simp_all` and `field_simp` may succeed without
# closing it (`ring` falls back to `ring_nf`), which would end a `first` with the goal still open
# the domain battery
LIN = ("first | trivial | assumption | linarith | nlinarith | positivity | (norm_num; done) | (simp_all; done) | "
       "(norm_num at *; linarith)")


class StructureError(Exception):
    pass


@dataclass
class Split:
    neg: bool
    params: list[tuple[str, tuple | None]]
    hyps: list
    body: tuple

    @property
    def names(self) -> list[str]:
        return [n for n, _ in self.params]


def is_prop(t) -> bool:
    if t[0] == "not":
        return True
    if t[0] == "bin":
        return t[1] in LOGIC or t[1] in T.RELATIONS
    return t in (("id", "True"), ("id", "False"))


def on_params(t, names: set) -> bool:
    return is_prop(t) and T.free(t) <= names | CONSTANTS


def split(text: str) -> Split:
    t = T.normalize(T.parse(text))
    neg = t[0] == "not"
    if neg:
        t = t[1]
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
                if ty is None or ty == REAL:
                    if any(n in names for n in ns):
                        raise StructureError(f"parameter name reused: {ns}")
                    params += [(n, REAL) for n in ns]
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
    return Split(neg, params, hyps, t)


def rename_params(s: Split, ref: Split) -> Split:
    """s with its parameters renamed positionally to ref's (they must be as many, all ℝ)."""
    if len(s.params) != len(ref.params):
        raise StructureError(f"{len(s.params)} real parameters ({', '.join(s.names)}) vs the reference's "
                             f"{len(ref.params)} ({', '.join(ref.names)})")
    if s.neg != ref.neg:
        raise StructureError("polarity: one statement is a negation, the other is not")
    m = dict(zip(s.names, ref.names))
    clash = (T.free(s.body) | {x for h in s.hyps for x in T.free(h)}) & (set(ref.names) - set(s.names))
    if clash:
        raise StructureError(f"renaming the parameters would capture {sorted(clash)}")
    sub = {a: ("id", b) for a, b in m.items()}
    return Split(s.neg, list(ref.params), [T.subst(h, sub) for h in s.hyps], T.subst(s.body, sub))


# ---------------------------------------------------------------- body alignment

def _where(t) -> str:
    return T.pr(t)[:80]


def align(f, r, scope: tuple = ()) -> list[tuple]:
    """[(leaf_f, leaf_r, scope)] for the leaves that differ as terms; raises StructureError."""
    if T.is_arith(f) and T.is_arith(r):
        return [] if f == r else [(f, r, scope)]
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
        return align(fb, r[3], scope + tuple(zip(rn, rt)))
    if k == "app":
        hf = T.head(f) or None
        hr = T.head(r) or None
        if (hf or hr) and hf != hr:
            raise StructureError(f"predicate {hf or _where(f[1])} vs {hr or _where(r[1])}")
        if len(f[2]) != len(r[2]):
            raise StructureError(f"{hf}: {len(f[2])} vs {len(r[2])} arguments")
        out = [] if hf else align(f[1], r[1], scope)
        for a, b in zip(f[2], r[2]):
            out += align(a, b, scope)
        return out
    if k == "bin":
        if f[1] != r[1]:
            raise StructureError(f"connective {f[1]} vs {r[1]} at {_where(r)}")
        return align(f[2], r[2], scope) + align(f[3], r[3], scope)
    if k in ("not", "neg", "inv", "abs"):
        return align(f[1], r[1], scope)
    if k == "vec":
        if len(f[1]) != len(r[1]):
            raise StructureError("vector lengths differ")
        return [x for a, b in zip(f[1], r[1]) for x in align(a, b, scope)]
    if k == "asc":
        if f[2] != r[2]:
            raise StructureError(f"ascription {T.pr(f[2])} vs {T.pr(r[2])}")
        return align(f[1], r[1], scope)
    if k == "ite":
        return [x for a, b in zip(f[1:], r[1:]) for x in align(a, b, scope)]
    raise StructureError(f"cannot compare {k}")


def prepare_body(fs: Split, rs: Split):
    """The fresh body with the fresh state binders renamed to the reference's (align does it again per binder;
    this is only to print Bf the same way)."""
    return fs.body


# ---------------------------------------------------------------- proofs

class Names:
    def __init__(self):
        self.n = 0

    def __call__(self, base: str) -> str:
        self.n += 1
        return f"{base}{self.n}"


def _ind(lines: list[str], k: int = 2) -> list[str]:
    return [" " * k + x for x in lines]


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
    if k == "bin" and f[1] in LOGIC:
        lemma = {"→": "imp_congr", "∧": "and_congr", "∨": "or_congr", "↔": "iff_congr"}[f[1]]
        return ([f"refine {lemma} ?_ ?_", "·"] + _bullet(iff_proof(f[2], r[2], nm)) + ["·"]
                + _bullet(iff_proof(f[3], r[3], nm)))
    if k == "not":
        return ["refine not_congr ?_"] + iff_proof(f[1], r[1], nm)
    if k == "bin" and f[1] in T.RELATIONS:
        rel = {"=": "(· = ·)", "≠": "(· ≠ ·)", "<": "(· < ·)", "≤": "(· ≤ ·)", "∈": "(· ∈ ·)"}[f[1]]
        a, b = nm("e"), nm("e")
        return ([f"have {a} : {T.pr(f[2])} = {T.pr(r[2])} := by {EQ}",
                 f"have {b} : {T.pr(f[3])} = {T.pr(r[3])} := by {EQ}",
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
            return [head, EQ]
        return [head, "apply propext"] + iff_proof(ab, b[3], nm)
    return [EQ]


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


def dom_iff_proof(names: list[str]) -> list[str]:
    """`∀ params, Df ↔ Dr`: each direction splits every conjunction (after unfolding interval membership) in the
    hypothesis and in the goal, then closes each atom with the battery LIN."""
    side = ["intro h", f"try simp only [{SETMEM}] at *", "try casesm* _ ∧ _", "try constructorm* _ ∧ _",
            f"all_goals {LIN}"]
    lines = [intro_line(names, None)] if names else []
    lines += ["constructor", *(["· " + side[0]] + _ind(side[1:])) * 2]
    return [x for x in lines if x]


def nonzero_lines(names: list[str]) -> list[str]:
    """`p ≠ 0` for each parameter where the context gives it (field_simp needs it for a 1/lam)."""
    return [f"try have hne_{n} : {n} ≠ 0 := by first | exact (show (0 : ℝ) < {n} by assumption).ne' | "
            f"exact (show {n} < 0 by assumption).ne | (intro h0; subst h0; norm_num at *) | "
            f"(intro h0; rw [h0] at *; norm_num at *)" for n in names]


def body_iff_proof(names: list[str], nr: int, f, r) -> list[str]:
    """`∀ params, Dr → (Bf ↔ Br)`."""
    lines = [intro_line(names, "hd")] + destruct("hd", nr, "hr")
    if nr:
        lines.append(f"try simp only [{SETMEM}] at {' '.join(f'hr{i + 1}' for i in range(nr))}")
        lines.append("try casesm* _ ∧ _")
    lines += nonzero_lines(names) + iff_proof(f, r, Names())
    return fix_bullets(lines)

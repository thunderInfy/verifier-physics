"""Implication rule v2 (v2/RULES.md; PREREG.md, Amendment 5): the printing pass, and one target's v2 plan.

The printing pass runs on both statements after the harness normaliser (abstract.prepare, v1's, unchanged) and
before v1's matcher (abstract.abstract_reference / abstract_plant, unchanged). Its steps, in the order applied:

  P3  a leading `∃ nu` (under at most one ¬) becomes `∃ (lam : ℝ)` with nu := a * lam: the harness's N2 step for
      `∀ nu`, applied the same way to `∃ nu` (a from the unit's spec; no a, or lam already used: no change);
  P4  plant only: an untyped binder of a plant scheme site gets the reference's binder type at the same site and
      position (the sites' predicates must be the reference's, in order, with as many binders);
  P2  `((1 : ℝ) * x)` and `(x * (1 : ℝ))` become `x`;
  P1  numeral ascriptions go to one printed form, the bare one: `(n : ℝ)` and `(n : ℕ)` become `n`, and
      `((p / q) : ℝ)` and `((p : ℝ) / q)` both become `(p / q)`.

(P3 before P2, so that `(1 : ℝ) * lam` from P3 with a = 1 goes; P2 before P1, so that P2 sees `(1 : ℝ)`.)

The pass is not trusted: for each statement it changes, Lean must prove `original ↔ printed` (original = the
harness-normalised statement, as v1 reads it) with the one fixed tactic EQUIV_TACTIC, and when P4 typed a binder the
plant with only P4 applied must elaborate (ELAB_TACTIC). Otherwise the target keeps v1's class.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE.parent
SR = V1.parent
sys.path.insert(0, str(SR / "harness"))
sys.path.insert(0, str(V1))
import abstract as A  # noqa: E402  (v1, unchanged)
import normalize as NZ  # noqa: E402

T = A.T
REAL = A.REAL
NAT = ("id", "ℕ")
ONE_R = ("asc", ("num", "1"), REAL)

STEPS = ("P3", "P4", "P2", "P1")

# The one fixed tactic for `original ↔ printed` (v2/RULES.md section 4), chosen on the synthetic pairs of test_v2.py.
EQUIV_TACTIC = "first | exact Iff.rfl | (simp only [one_mul, mul_one]; done)"
# The P4 elaboration check: the plant with only P4 applied, as `S → S`.
ELAB_TACTIC = "intro h; exact h"

# reasons a target keeps v1's class (v2/RULES.md section 5)
NOT_NEEDED = "no printing step changes either statement"
UNPROVED = "printing step unproved"
NO_ELAB = "binder does not elaborate"
PREPARE_FAILED = "the harness normaliser fails (v1's reason)"


# ---------------------------------------------------------------- generic bottom-up rewrite

def _map(t, f):
    """t with f applied bottom-up to every term node (binder types included)."""
    k = t[0]
    if k in ("num", "id"):
        return f(t)
    if k == "bind":
        groups = tuple((ns, None if ty is None else _map(ty, f), br) for ns, ty, br in t[2])
        return f(("bind", t[1], groups, _map(t[3], f)))
    if k == "app":
        return f(("app", _map(t[1], f), tuple(_map(a, f) for a in t[2])))
    if k == "vec":
        return f(("vec", tuple(_map(a, f) for a in t[1])))
    if k == "bin":
        return f(("bin", t[1], _map(t[2], f), _map(t[3], f)))
    return f((k,) + tuple(_map(x, f) if isinstance(x, tuple) else x for x in t[1:]))


# ---------------------------------------------------------------- P1, P2

def _numeral(t) -> bool:
    return t[0] == "num" or (t[0] == "bin" and t[1] == "/" and t[2][0] == "num" and t[3][0] == "num")


def _p1_node(t):
    if t[0] == "asc" and t[2] in (REAL, NAT) and _numeral(t[1]):
        return t[1]
    return t


def p1(t):
    """Numeral ascriptions erased: `(n : ℝ)`, `(n : ℕ)`, `((p / q) : ℝ)` -> bare; so `((p : ℝ) / q)` -> `(p / q)`."""
    return _map(t, _p1_node)


def _p2_node(t):
    if t[0] == "bin" and t[1] == "*":
        if t[2] == ONE_R:
            return t[3]
        if t[3] == ONE_R:
            return t[2]
    return t


def p2(t):
    """`((1 : ℝ) * x)` and `(x * (1 : ℝ))` -> `x`."""
    return _map(t, _p2_node)


# ---------------------------------------------------------------- P3

def p3(t, a: Fraction | None):
    """N2's step for a leading `∃ nu` (first binder, under at most one leading ¬): `∃ (lam : ℝ)` with nu := a * lam.
    No a, or the name lam already used: no change."""
    if a is None:
        return t
    if t[0] == "not":
        return ("not", p3(t[1], a))
    if t[0] != "bind" or t[1] != "exists":
        return t
    flat = A._flat(t[2])
    if not flat or flat[0][0] != NZ.NU or flat[0][1] not in (REAL, None) or flat[0][2] == "[":
        return t
    if NZ.LAM in T.free(t[3]) or any(name == NZ.LAM for name, _, _ in flat):
        return t
    rest = flat[1:]
    body = t[3] if not rest else ("bind", "exists", NZ._regroup(rest), t[3])
    body = T.subst(body, {NZ.NU: ("bin", "*", T.num(a), ("id", NZ.LAM))})
    return ("bind", "exists", (((NZ.LAM,), REAL, "("),), body)


# ---------------------------------------------------------------- P4

def p4(plant_t, ref_t):
    """Each untyped binder of a plant scheme site typed as the reference's binder at the same site and position, when
    the plant's site predicates are the reference's, in order, and the site binds as many names."""
    ps, rs = A.sites(plant_t), A.sites(ref_t)
    if not ps or [T.head(s) for s, _ in ps] != [T.head(s) for s, _ in rs]:
        return plant_t
    new = []
    for (psite, _), (rsite, _) in zip(ps, rs):
        plam, idx, _shape = A._site_lambda(psite)
        rlam = A._site_lambda(rsite)[0]
        pf, rf = A._flat(plam[2]), A._flat(rlam[2])
        args = list(psite[2])
        if (len(pf) == len(rf) and any(ty is None for _, ty, _ in pf)
                and all(br != "[" for _, _, br in pf + rf) and all(ty is not None for _, ty, _ in rf)):
            flat = [(n, rty, "(") if ty is None else (n, ty, br) for (n, ty, br), (_, rty, _) in zip(pf, rf)]
            args[idx] = ("bind", "fun", NZ._regroup(flat), plam[3])
        new.append(("app", psite[1], tuple(args)))
    return A.replace_sites(plant_t, new)


# ---------------------------------------------------------------- the pass

def printing(t, a: Fraction | None, ref_t=None) -> tuple:
    """(printed term, steps that changed it, term after P4 alone or None). ref_t given: t is the plant (P4 runs)."""
    steps, p4_only = [], None
    u = p3(t, a)
    if u != t:
        steps.append("P3")
    if ref_t is not None:
        v = p4(u, ref_t)
        if v != u:
            steps.append("P4")
            p4_only = p4(t, ref_t)
        u = v
    for name, f in (("P2", p2), ("P1", p1)):
        v = f(u)
        if v != u:
            steps.append(name)
        u = v
    return u, steps, p4_only


def equivalence(orig, printed) -> str:
    return T.pr(("bin", "↔", orig, printed))


def elaboration(t) -> str:
    return T.pr(("bin", "→", t, t))


def v2_obligations(plant_p, ref_p) -> dict:
    """v1's obligations (abstract.obligations, lines after prepare), on the printed terms: {"obligations": {...}} or a
    class decided before Lean, by v1's abstraction and matcher."""
    try:
        ref_h, specs = A.abstract_reference(ref_p)
        taken = {sp["H"] for sp in specs}
        if taken & (T.free(plant_p) | set(A._all_bound(plant_p))):
            raise A.AbstractionFailed(f"the plant already uses the name(s) {sorted(taken & T.free(plant_p))}")
        plant_h, _ = A.abstract_plant(plant_p, specs)
    except A.AbstractionFailed as ex:
        return {"class": A.ABSTRACTION_FAILED, "reason": str(ex)}
    except A.NoMatch as ex:
        return {"class": A.EDIT_INSIDE, "reason": str(ex)}
    return {"obligations": {"main": T.pr(A._forall_h(specs, ("bin", "→", plant_h, ref_h))),
                            "vacuity": T.pr(A._forall_h(specs, ("not", plant_h))),
                            "converse": T.pr(A._forall_h(specs, ("bin", "→", ref_h, plant_h)))}}


def plan(plant_text: str, ref_text: str, ref: dict, a: Fraction | None) -> dict:
    """One target's v2 plan, before Lean:
      {"v1": abstract.build(...) (v1, as v1 decides it),
       "printing": {"plant"/"reference": {"original", "printed", "steps"}} or None,
       "checks": {"reference" / "plant": equivalence text, "binder": elaboration text} (only those needed),
       "v2": v2_obligations on the printed terms (used only if every check is proved),
       "reason": None, or why the printing pass is not applied whatever Lean says (NOT_NEEDED / PREPARE_FAILED)}."""
    out = {"v1": A.build(plant_text, ref_text, ref, a), "printing": None, "checks": {}, "v2": None, "reason": None}
    try:
        ref_t = A.prepare(ref_text, ref, a)
        plant_t = A.prepare(plant_text, ref, a)
    except A.AbstractionFailed:
        out["reason"] = PREPARE_FAILED
        return out
    ref_p, ref_steps, _ = printing(ref_t, a)
    plant_p, plant_steps, p4_only = printing(plant_t, a, ref_t)
    out["printing"] = {"reference": {"original": T.pr(ref_t), "printed": T.pr(ref_p), "steps": ref_steps},
                       "plant": {"original": T.pr(plant_t), "printed": T.pr(plant_p), "steps": plant_steps}}
    if not ref_steps and not plant_steps:
        out["reason"] = NOT_NEEDED
        return out
    if ref_steps:
        out["checks"]["reference"] = equivalence(ref_t, ref_p)
    if plant_steps:
        out["checks"]["plant"] = equivalence(plant_t, plant_p)
    if p4_only is not None:
        out["checks"]["binder"] = elaboration(p4_only)
    out["v2"] = v2_obligations(plant_p, ref_p)
    return out


def tactic_of(check: str) -> str:
    return ELAB_TACTIC if check == "binder" else EQUIV_TACTIC


def decide(p: dict, check_reasons: dict) -> tuple[bool, str | None]:
    """(printing applied, reason if not) from the plan and the prover reasons of its checks."""
    if p["reason"] is not None:
        return False, p["reason"]
    if "binder" in p["checks"] and not A.proved(check_reasons["binder"]):
        return False, NO_ELAB
    if any(not A.proved(check_reasons[k]) for k in p["checks"] if k != "binder"):
        return False, UNPROVED
    return True, None

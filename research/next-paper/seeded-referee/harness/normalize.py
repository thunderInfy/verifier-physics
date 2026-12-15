"""Two normalizations of a fresh statement before it is compared (revision 9), each certified per unit in Lean.

Ported from the pilot diagnostic's `runs/pilot/diagnostic/normalize.py` (that copy stays as it is, a frozen record);
the rewrite rules and the printer are the same. What changed: the state clause of N1 is told WHICH binder to lift
(`state_binder`, keyed on the unit's claim kind, the reference template and the form of the fresh statement, never
on the writer's binder name), and N2 takes its `a` from the unit's spec (`spec_a`), refusing a = 0, an absent `a`
and anything that is not a literal rational.

N1, scalar state -> one-component vector state (the reference's encoding of a scalar PDE state).
  The reference statements of a scalar spec write a state as `q : Fin 1 → ℝ` and its value as `q 0`, in two places:
  the arguments of `Scheme.Conserves` (the domain predicate D and the 5-point increment g) and the state binder of a
  consistency identity. A writer that uses scalars there is lifted as follows (the index map, by position):
    - in `Conserves D g`, D = `fun (x : ℝ) => P`            ->  `fun (q : Fin 1 → ℝ) => P[x := q 0]`;
    - in `Conserves D g`, g = `fun (x0 x1 x2 x3 x4 : ℝ) => E` ->  `fun (qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ) => E[x0 := qm2 0,
      x1 := qm1 0, x2 := q0 0, x3 := qp1 0, x4 := qp2 0]` (by position, whatever the writer called them); keyed on
      form only (a Conserves whose D is 1-ary over ℝ, whose g is 5-ary over ℝ);
    - the state clause: a `∀` binder `s : ℝ` -> `∀ (q : Fin 1 → ℝ), (fun q : Fin 1 → ℝ => True) q → ...[s := q 0]`,
      split out of its binder group (binders before it stay outside, binders after it inside). Which binder s is
      lifted is decided by `state_binder` (below), not by its name.
  The inverse map is q ↦ q 0 (ℝ ≃ Fin 1 → ℝ).

N2, Courant number -> time step ratio (docs/spec-format.md, the CFL keys: "the checks put lam = nu/a into the
  update"). A leading `∀` parameter named `nu` (the spec format's fixed name; the one rule keyed on a name) is
  replaced by `a * lam`, a the spec's `params.a`, with a new binder `lam : ℝ`. Since a ≠ 0 the map lam ↦ a * lam is
  a bijection of ℝ.

Neither rule is trusted: for every unit where one rewrites the text, equiv.py adds `F ↔ N1(F)` and `N1(F) ↔ N2(N1(F))`
to the unit's Lean batch (proofs `N1_TAC`, `n2_tac`, through the harness-side lemmas `LEMMAS`, which leanrun.py puts
in the preamble), and uses the rewritten text only if every one of them is proved; otherwise the unit is decided on
the raw text.
"""

from __future__ import annotations

from fractions import Fraction

import leanterm as T

REAL = ("id", "ℝ")
VEC1 = ("bin", "→", ("app", ("id", "Fin"), (("num", "1"),)), REAL)
STENCIL = ("qm2", "qm1", "q0", "qp1", "qp2")
CONSERVES = ("Conserves", "Scheme.Conserves", "PhysVerify.Scheme.Conserves")
NU = "nu"
LAM = "lam"
STATE_CHECKS = ("consistency",)          # claim kinds whose reference binds one `q : Fin 1 → ℝ` state in its body

# Harness-side Lean lemmas (leanrun.py's preamble). conserves_lift: N1 is sound for Conserves in general (the
# diagnostic's `lean/Normalize.lean`); fin1_state_unlift: the state clause read backwards, with the guard the
# reference writes; courant_rescale: N2 (a ≠ 0).
LEMMAS = """
theorem conserves_lift (D : ℝ → Prop) (g : ℝ → ℝ → ℝ → ℝ → ℝ → ℝ) :
    Scheme.Conserves D g ↔
      Scheme.Conserves (fun q : Fin 1 → ℝ => D (q 0))
        (fun qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ => g (qm2 0) (qm1 0) (q0 0) (qp1 0) (qp2 0)) := by
  constructor
  · intro h n u hu
    exact h n (fun i => u i 0) hu
  · intro h n u hu
    exact h n (fun i _ => u i) hu

theorem fin1_state_unlift (P : (Fin 1 → ℝ) → Prop) :
    (∀ q : Fin 1 → ℝ, (fun _ : Fin 1 → ℝ => True) q → P q) ↔ ∀ u : ℝ, P (fun _ => u) := by
  constructor
  · intro h u
    exact h _ trivial
  · intro h q _
    have hq : (fun _ : Fin 1 => q 0) = q := funext fun i => by rw [Subsingleton.elim i 0]
    exact hq ▸ h (q 0)

theorem courant_rescale (a : ℝ) (ha : a ≠ 0) (P : ℝ → Prop) : (∀ nu : ℝ, P nu) ↔ ∀ lam : ℝ, P (a * lam) := by
  constructor
  · intro h lam
    exact h _
  · intro h nu
    have e : a * (nu / a) = nu := by field_simp
    have := h (nu / a)
    rw [e] at this
    exact this
"""
# `F ↔ N1(F)`: rewrite F's scalar Conserves forward (conserves_lift) and N1(F)'s lifted state back
# (fin1_state_unlift); both sides are then the same term (simp closes `X ↔ X`).
N1_TAC = "first | exact Iff.rfl | (simp only [conserves_lift, fin1_state_unlift]; done)"


def n2_tac(a: Fraction) -> str:
    """`F ↔ N2(F)`: courant_rescale at the root, or under the one leading ¬."""
    at = T.pr(T.num(a))
    return (f"first | exact courant_rescale {at} (by norm_num) _ | "
            f"exact not_congr (courant_rescale {at} (by norm_num) _)")


class NormalizeError(Exception):
    pass


def _at0(name: str):
    return ("app", ("id", name), (("num", "0"),))


def _real_names(groups) -> list[str] | None:
    """The names of a binder whose every group is typed ℝ (None otherwise)."""
    names = []
    for ns, ty, br in groups:
        if br == "[" or ty != REAL:
            return None
        names += list(ns)
    return names


def _lift_fun(t, new: tuple[str, ...]):
    """`fun (x1 .. xk : ℝ) => E` -> `fun (new1 .. newk : Fin 1 → ℝ) => E[xi := newi 0]`; other terms unchanged."""
    if t[0] != "bind" or t[1] != "fun":
        return t, False
    names = _real_names(t[2])
    if names is None or len(names) != len(new):
        return t, False
    clash = (set(new) - set(names)) & T.free(t[3])
    if clash:
        raise NormalizeError(f"new names {sorted(clash)} already occur free in {T.pr(t)}")
    body = T.subst(t[3], {x: _at0(q) for x, q in zip(names, new) if x != "_"})
    return ("bind", "fun", ((tuple(new), VEC1, "("),), body), True


def n1(t, state: str | None = None):
    """N1 on a parsed term: returns (term, number of rewrites). state: the name of the ∀ binder the state clause
    lifts (state_binder), or None for no state clause."""
    k = t[0]
    if k in ("num", "id"):
        return t, 0
    if k == "app":
        fn, fc = n1(t[1], state)
        args, n = [], fc
        for a in t[2]:
            a2, c = n1(a, state)
            args.append(a2)
            n += c
        if fn[0] == "id" and fn[1] in CONSERVES and len(args) == 2:
            d, cd = _lift_fun(args[0], ("q",))
            g, cg = _lift_fun(args[1], STENCIL)
            args, n = [d, g], n + cd + cg
        return ("app", fn, tuple(args)), n
    if k == "bind":
        body, n = n1(t[3], state)
        if t[1] != "forall" or state is None:
            return ("bind", t[1], t[2], body), n
        return _lift_state(t[2], body, n, state)
    if k == "bin":
        l, a = n1(t[2], state)
        r, b = n1(t[3], state)
        return ("bin", t[1], l, r), a + b
    if k == "vec":
        items = [n1(x, state) for x in t[1]]
        return ("vec", tuple(x for x, _ in items)), sum(c for _, c in items)
    out, n = [k], 0
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            x, c = n1(x, state)
            n += c
        out.append(x)
    return tuple(out), n


def _lift_state(groups, body, n, state: str):
    """Split a ∀ binder list at the binder `state : ℝ` and lift it to `q : Fin 1 → ℝ`."""
    if any(br == "[" for _, _, br in groups):
        return ("bind", "forall", groups, body), n
    flat = [(name, ty, br) for ns, ty, br in groups for name in ns]
    idx = next((i for i, (name, ty, _) in enumerate(flat) if name == state and ty == REAL), None)
    if idx is None:
        return ("bind", "forall", groups, body), n
    if "q" in T.free(body) or any(name == "q" for name, _, _ in flat):
        raise NormalizeError(f"the name q is already used; cannot lift the state {state}")
    after = flat[idx + 1:]
    inner = body if not after else ("bind", "forall", _regroup(after), body)
    inner = T.subst(inner, {state: _at0("q")})
    guard = ("app", ("bind", "fun", ((("q",), VEC1, "("),), ("id", "True")), (("id", "q"),))
    t = ("bind", "forall", ((("q",), VEC1, "("),), ("bin", "→", guard, inner))
    before = flat[:idx]
    if before:
        t = ("bind", "forall", _regroup(before), t)
    return t, n + 1


def _regroup(flat):
    """Adjacent binders with the same type and bracket back into one group."""
    out = []
    for name, ty, br in flat:
        if out and out[-1][1] == ty and out[-1][2] == br:
            out[-1] = (out[-1][0] + (name,), ty, br)
        else:
            out.append(((name,), ty, br))
    return tuple(out)


def leading_nu(t) -> bool:
    """The statement's first binder (under at most one leading ¬) is `∀ nu` (typed ℝ or untyped)."""
    if t[0] == "not":
        t = t[1]
    if t[0] != "bind" or t[1] != "forall":
        return False
    flat = [(name, ty) for ns, ty, _ in t[2] for name in ns]
    return bool(flat) and flat[0][0] == NU and flat[0][1] in (REAL, None)


def n2(t, a: Fraction):
    """N2: a leading `∀ nu` (first binder of the statement, under at most one leading ¬) becomes `∀ lam` with
    nu := a * lam. Returns (term, number of rewrites)."""
    if t[0] == "not":
        inner, c = n2(t[1], a)
        return ("not", inner), c
    if t[0] != "bind" or t[1] != "forall":
        return t, 0
    flat = [(name, ty, br) for ns, ty, br in t[2] for name in ns]
    if not flat or flat[0][0] != NU or flat[0][1] not in (REAL, None):
        return t, 0
    if LAM in T.free(t[3]) or any(name == LAM for name, _, _ in flat):
        raise NormalizeError("the name lam is already used; cannot reparametrize nu")
    a_t = T.num(a)
    rest = flat[1:]
    body = t[3] if not rest else ("bind", "forall", _regroup(rest), t[3])
    body = T.subst(body, {NU: ("bin", "*", a_t, ("id", LAM))})
    return ("bind", "forall", (((LAM,), REAL, "("),), body), 1


def normalize(text: str, a: Fraction = Fraction(1), rules: tuple[str, ...] = ("N1", "N2"),
              state: str | None = None) -> tuple[str, dict]:
    """The chosen normalizations (N1 then N2) on a statement text. Returns (text, {"N1": rewrites, "N2":
    rewrites}); the text is returned unchanged (byte for byte) when none applies."""
    t = T.parse(text)
    t1, c1 = n1(t, state) if "N1" in rules else (t, 0)
    t2, c2 = n2(t1, a) if "N2" in rules else (t1, 0)
    if c1 == 0 and c2 == 0:
        return text, {"N1": 0, "N2": 0}
    return T.pr(t2), {"N1": c1, "N2": c2}


# ---------------------------------------------------------------- what the harness keys the rules on

def spec_a(spec: dict) -> tuple[Fraction | None, str | None]:
    """(a, None) from the spec's `params.a`, or (None, why not) if it is absent, not a literal rational, or 0."""
    raw = (spec.get("params") or {}).get("a")
    if raw is None:
        return None, "the spec has no params.a"
    if isinstance(raw, bool) or not isinstance(raw, (str, int)):
        return None, f"params.a {raw!r} is not a literal rational"
    try:
        a = Fraction(raw)
    except (ValueError, ZeroDivisionError):
        return None, f"params.a {raw!r} is not a literal rational"
    if a == 0:
        return None, "params.a is 0"
    return a, None


def _forall_state_template(body) -> bool:
    """The reference body is `∀ q : Fin 1 → ℝ, ...` (one state binder of the one-component vector type)."""
    return (body[0] == "bind" and body[1] == "forall" and len(body[2]) == 1 and len(body[2][0][0]) == 1
            and body[2][0][1] == VEC1)


def state_binder(fresh: str, ref: dict) -> tuple[str | None, str | None]:
    """(name, None) of the fresh statement's real ∀ binder that N1's state clause lifts, or (None, why not).

    Keyed on the unit's claim kind (STATE_CHECKS), the reference template (its body binds one `q : Fin 1 → ℝ`
    state) and the form of the fresh statement: after its parameters are matched there is exactly one real binder
    left over. The fresh parameters are told apart from the state by the reference's own parameter names (and `nu`,
    the name N2 maps to `lam`), never by the writer's name for the state: the reference body uses some of its
    parameters (fit_params pads the others), the fresh statement must name exactly those, and the one remaining real
    binder, typed `: ℝ`, is the state."""
    import structure as S
    if ref.get("lean_check") not in STATE_CHECKS:
        return None, None
    try:
        rs = S.split(ref["statement"])
        fs = S.split(fresh)
    except (T.ParseError, S.StructureError) as ex:
        return None, f"state clause: {type(ex).__name__}: {ex}"
    if not _forall_state_template(rs.body):
        return None, "state clause: the reference does not bind a `q : Fin 1 → ℝ` state"
    used = [n for n in rs.names if n in T.free(rs.body)]
    named = set(rs.names) | ({NU} if LAM in rs.names else set())
    params = [n for n in fs.names if n in named]
    rest = [(n, ty) for n, ty in fs.params if n not in named]
    if not rest:
        return None, None
    if len(params) != len(used) or len(rest) != 1:
        return None, (f"state clause: {len(rest)} fresh binders besides the parameters ({', '.join(n for n, _ in rest)})"
                      f" and {len(params)} parameters against the reference's {len(used)}; nothing lifted")
    name, ty = rest[0]
    if ty != REAL:
        return None, f"state clause: the binder {name} is not typed ℝ; nothing lifted"
    return name, None

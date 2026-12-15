"""EXPLORATORY (not part of the preregistered analysis): two stated normalizations of a fresh writer statement, for
the pilot diagnostic (DIAGNOSTIC.md). They are applied to every writer statement alike, never per unit.

N1, scalar state -> one-component vector state (the pinned writer's encoding of a scalar PDE state).
  The reference statements of a scalar spec write a state as `q : Fin 1 → ℝ` and its value as `q 0`, in two places:
  the arguments of `Scheme.Conserves` (the domain predicate D and the 5-point increment g) and the state binder of a
  consistency identity. A writer that uses scalars there is lifted as follows (the index map, by position):
    - in `Conserves D g`, D = `fun (x : ℝ) => P`            ->  `fun (q : Fin 1 → ℝ) => P[x := q 0]`;
    - in `Conserves D g`, g = `fun (x0 x1 x2 x3 x4 : ℝ) => E` ->  `fun (qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ) => E[x0 := qm2 0,
      x1 := qm1 0, x2 := q0 0, x3 := qp1 0, x4 := qp2 0]` (so um2 ↦ qm2 0, um1 ↦ qm1 0, u0 ↦ q0 0, up1 ↦ qp1 0,
      up2 ↦ qp2 0 for the spec-format names, whatever the writer called them);
    - a `∀` binder named `u` (the spec format's name for "the state", docs/spec-format.md:271-294) of type ℝ
      -> `∀ (q : Fin 1 → ℝ), (fun q : Fin 1 → ℝ => True) q → ...[u := q 0]`, split out of its binder group
      (binders before it stay outside, binders after it inside), so a state written among the parameters moves into
      the body. The guard is the state domain D of the pinned writer's form; a scalar spec declares none, so D is
      `True` (the writer's own `fun _ => True` in Conserves). It is logically empty (`true_implies`).
  The inverse map is q ↦ q 0 (ℝ ≃ Fin 1 → ℝ); `lean/Normalize.lean` proves the lift sound for Conserves in general
  (`conserves_lift`), and DIAGNOSTIC.md lists the per-unit `F ↔ N1(F)` checks.

N2, Courant number -> time step ratio (spec format, docs/spec-format.md:313-327: "the checks put lam = nu/a into the
  update"). A leading `∀` parameter named `nu` is replaced by `a * lam`, a the spec's `params.a` (1 when absent),
  with a new binder `lam : ℝ`. Since a ≠ 0 the map lam ↦ a * lam is a bijection of ℝ, so `F ↔ N2(F)` holds by
  logic (proved per unit in `lean/W06Reparam.lean`).

Built on the harness's parser and printer (`harness/leanterm.py`, imported read-only).

Usage:
  uv run python research/next-paper/fresh-writer/runs/pilot/diagnostic/normalize.py STATEMENTS.json SPEC_DIR OUT.json
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS = HERE.parents[2] / "harness"
sys.path.insert(0, str(HARNESS))
import leanterm as T  # noqa: E402

REAL = ("id", "ℝ")
VEC1 = ("bin", "→", ("app", ("id", "Fin"), (("num", "1"),)), REAL)
STENCIL = ("qm2", "qm1", "q0", "qp1", "qp2")
CONSERVES = ("Conserves", "Scheme.Conserves", "PhysVerify.Scheme.Conserves")
STATE = "u"
NU = "nu"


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


def n1(t):
    """N1 on a parsed term: returns (term, number of rewrites)."""
    k = t[0]
    if k in ("num", "id"):
        return t, 0
    if k == "app":
        fn, fc = n1(t[1])
        args, n = [], fc
        for a in t[2]:
            a2, c = n1(a)
            args.append(a2)
            n += c
        if fn[0] == "id" and fn[1] in CONSERVES and len(args) == 2:
            d, cd = _lift_fun(args[0], ("q",))
            g, cg = _lift_fun(args[1], STENCIL)
            args, n = [d, g], n + cd + cg
        return ("app", fn, tuple(args)), n
    if k == "bind":
        body, n = n1(t[3])
        if t[1] != "forall":
            return ("bind", t[1], t[2], body), n
        return _lift_state(t[2], body, n)
    if k == "bin":
        l, a = n1(t[2])
        r, b = n1(t[3])
        return ("bin", t[1], l, r), a + b
    if k == "vec":
        items = [n1(x) for x in t[1]]
        return ("vec", tuple(x for x, _ in items)), sum(c for _, c in items)
    out, n = [k], 0
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            x, c = n1(x)
            n += c
        out.append(x)
    return tuple(out), n


def _lift_state(groups, body, n):
    """Split a ∀ binder list at a binder `u : ℝ` and lift it to `q : Fin 1 → ℝ`."""
    if any(br == "[" for _, _, br in groups):
        return ("bind", "forall", groups, body), n
    flat = [(name, ty, br) for ns, ty, br in groups for name in ns]
    idx = next((i for i, (name, ty, _) in enumerate(flat) if name == STATE and ty == REAL), None)
    if idx is None:
        return ("bind", "forall", groups, body), n
    if "q" in T.free(body) or any(name == "q" for name, _, _ in flat):
        raise NormalizeError("the name q is already used; cannot lift the state u")
    after = flat[idx + 1:]
    inner = body if not after else ("bind", "forall", _regroup(after), body)
    inner = T.subst(inner, {STATE: _at0("q")})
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
    if "lam" in T.free(t[3]) or any(name == "lam" for name, _, _ in flat):
        raise NormalizeError("the name lam is already used; cannot reparametrize nu")
    a_t = T.num(a)
    rest = flat[1:]
    body = t[3] if not rest else ("bind", "forall", _regroup(rest), t[3])
    body = T.subst(body, {NU: ("bin", "*", a_t, ("id", "lam"))})
    return ("bind", "forall", ((("lam",), REAL, "("),), body), 1


def normalize(text: str, a: Fraction = Fraction(1), rules: tuple[str, ...] = ("N1", "N2")) -> tuple[str, dict]:
    """The chosen normalizations (N1 then N2) on a statement text. Returns (text, {"N1": rewrites, "N2":
    rewrites}); the text is returned unchanged (byte for byte) when none applies."""
    t = T.parse(text)
    t1, c1 = n1(t) if "N1" in rules else (t, 0)
    t2, c2 = n2(t1, a) if "N2" in rules else (t1, 0)
    if c1 == 0 and c2 == 0:
        return text, {"N1": 0, "N2": 0}
    return T.pr(t2), {"N1": c1, "N2": c2}


def spec_a(spec: dict) -> Fraction:
    return Fraction((spec.get("params") or {}).get("a", "1"))


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3:
        print(__doc__)
        return 2
    statements, spec_dir, out = json.loads(Path(argv[0]).read_text()), Path(argv[1]), Path(argv[2])
    res = {}
    for wid, v in sorted(statements.items()):
        a = spec_a(json.loads((spec_dir / f"{wid}.json").read_text()))
        t1, c1 = normalize(v["statement"], a, ("N1",))
        t12, c12 = normalize(v["statement"], a, ("N1", "N2"))
        res[wid] = {"a": str(a), "N1": {"statement": t1, "rewrites": c1},
                    "N1+N2": {"statement": t12, "rewrites": c12}}
        print(wid, "N1:", c1["N1"], "N2:", c12["N2"])
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

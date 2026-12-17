"""The closed-implication sensitivity check (RULES.md): abstraction, matcher, obligations, classes.

The abstraction. In the normalized reference, each scheme site (the update argument of NonnegComb, TVD,
LocalMaxPrinciple, MonotoneVec, MonotoneOn3 or Conserves) is a lambda over the stencil. Its body is replaced by one
opaque, universally quantified function H applied to the outer parameters the body reads (lam, ...) and to the
stencil values (`w 0 .. w 4`, `qm2 0 .. qp2 0`, or `um1 u0 up1`). Everything outside the sites (the PDE flux where
it occurs outside, the range, c, params, the CFL parameter, literals, arithmetic, the library predicates) stays
concrete. Since the numerical flux occurs only inside the update lambda, replacing the lambda's body replaces both H
and F.

The matcher. The plant is normalized identically (harness N1, N2 with the spec's a, then leanterm.normalize). Each
reference site body is matched against the plant's site body of the same predicate, in order, by first-order
syntactic matching: the pattern variables are the inputs of H (the stencil values and the outer parameters the body
reads); every other node must be equal. The substitution sigma found gives plant[H]: the plant with each site body
replaced by `H sigma(inputs)`. No algebraic rewriting, no search over forms, no per-item choice: a failure is
`not shown: edit inside the scheme`.

The obligations: main `∀ H, plant[H] → ref[H]`, vacuity guard `∀ H, ¬ plant[H]`, converse `∀ H, ref[H] → plant[H]`.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
sys.path.insert(0, str(SR / "harness"))
import leanterm as T  # noqa: E402
import normalize as NZ  # noqa: E402

# ---------------------------------------------------------------- classes (RULES.md section 6), worded exactly
PROVED = "match-rule-ambiguous: proved"
VACUOUS = "vacuous: plant fails for every scheme"
EDIT_INSIDE = "not shown: edit inside the scheme"
NOT_SHOWN = {"rejected": "not shown: rejected", "heartbeat": "not shown: heartbeat", "timeout": "not shown: timeout"}
ABSTRACTION_FAILED = "not shown: abstraction failed"
CLASSES = (PROVED, VACUOUS, EDIT_INSIDE, *NOT_SHOWN.values(), ABSTRACTION_FAILED)
FLAG = "closed-equivalent"
OBLIGATIONS = ("main", "vacuity", "converse")

# ---------------------------------------------------------------- the fixed tactic battery (RULES.md section 5)
# Chosen on the synthetic pairs of test_implication.py only, and committed before any target obligation ran.
UNFOLD = "LocalMaxPrinciple, MonotoneVec, MonotoneOn3, NonnegComb, TVD, Conserves"
BATTERY = ("first"
           " | (intro H h; exact h)"
           " | (intro H h; simpa using h)"
           " | (intro H h; grind)"
           f" | (intro H h; simp only [{UNFOLD}] at *; aesop)"
           " | (intro H h; apply h; intros; linarith)"
           " | (intro H h; apply h; intros; exfalso; linarith)"
           " | (intro H; push_neg; grind)")

# ---------------------------------------------------------------- scheme sites
REAL = ("id", "ℝ")
VEC5 = T.parse("Fin 5 → ℝ")
VEC1 = T.parse("Fin 1 → ℝ")
VECTOR_HEADS = ("NonnegComb", "TVD", "LocalMaxPrinciple", "MonotoneVec")
# head -> (number of arguments, index of the update argument, binder shape)
SITE_HEADS = {h: (1, 0, "vec5") for h in VECTOR_HEADS} | {"MonotoneOn3": (2, 1, "real3"),
                                                          "Conserves": (2, 1, "state5")}


class AbstractionFailed(Exception):
    """The reference (or plant) has no form the abstraction handles; the message is the recorded reason."""


class NoMatch(Exception):
    """The plant's site body is not the reference's under any substitution of H's inputs."""


def _flat(groups):
    return [(n, ty, br) for ns, ty, br in groups for n in ns]


def _is_site(t) -> bool:
    if t[0] != "app" or T.head(t) not in SITE_HEADS:
        return False
    n, idx, _ = SITE_HEADS[T.head(t)]
    return len(t[2]) == n and t[2][idx][0] == "bind" and t[2][idx][1] == "fun"


def sites(t, scope=()) -> list[tuple]:
    """Every scheme site of t in preorder, as (application, enclosing binders [(name, type)], outermost first).
    A site's own arguments are not searched further."""
    if _is_site(t):
        return [(t, tuple(scope))]
    k = t[0]
    if k in ("num", "id"):
        return []
    if k == "bind":
        out, inner = [], list(scope)
        for name, ty, br in _flat(t[2]):
            if ty is not None:
                out += sites(ty, inner)
            if br != "[":
                inner.append((name, ty))
        return out + sites(t[3], inner)
    out = []
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            out += sites(x, scope)
        elif isinstance(x, tuple):
            for y in x:
                out += sites(y, scope)
    return out


def replace_sites(t, new: list):
    """t with its i-th site (preorder, as `sites`) replaced by new[i]."""
    it = iter(new)

    def go(u):
        if _is_site(u):
            return next(it)
        k = u[0]
        if k in ("num", "id"):
            return u
        if k == "bind":
            groups = tuple((ns, None if ty is None else go(ty), br) for ns, ty, br in u[2])
            return ("bind", u[1], groups, go(u[3]))
        if k == "app":
            return ("app", go(u[1]), tuple(go(a) for a in u[2]))
        if k == "vec":
            return ("vec", tuple(go(a) for a in u[1]))
        if k == "bin":
            return ("bin", u[1], go(u[2]), go(u[3]))
        return (k,) + tuple(go(x) for x in u[1:])

    out = go(t)
    if next(it, None) is not None:
        raise ValueError("more replacements than sites")
    return out


def _site_lambda(site):
    _, idx, shape = SITE_HEADS[T.head(site)]
    return site[2][idx], idx, shape


def _binders(lam, shape: str, who: str) -> list[str]:
    """The lambda's binder names, checked against the site's shape."""
    flat = _flat(lam[2])
    want = {"vec5": (1, VEC5), "state5": (5, VEC1), "real3": (3, REAL)}[shape]
    if len(flat) != want[0] or any(br == "[" or ty != want[1] for _, ty, br in flat):
        raise AbstractionFailed(f"{who}: the {shape} site binds {T.pr(lam)[:80]}..., not {want[0]} binder(s) "
                                f"of type {T.pr(want[1])}")
    return [n for n, _, _ in flat]


def _atoms(names: list[str], shape: str) -> list:
    """The stencil values H reads, in stencil order."""
    if shape == "vec5":
        return [("app", ("id", names[0]), (("num", str(k)),)) for k in range(5)]
    if shape == "state5":
        return [("app", ("id", n), (("num", "0"),)) for n in names]
    return [("id", n) for n in names]


def _occurs_outside_atoms(t, names: set[str], atoms: set) -> bool:
    """A binder name of the site occurs in t other than inside one of its atoms (e.g. `w (k + 1)`, `∑ k, w k`)."""
    if t in atoms:
        return False
    k = t[0]
    if k == "id":
        return t[1] in names
    if k == "num":
        return False
    if k == "bind":
        bound = set(T.bound_names(t))
        inner = names - bound
        return (any(ty is not None and _occurs_outside_atoms(ty, names, atoms) for _, ty, _ in t[2])
                or _occurs_outside_atoms(t[3], inner, {a for a in atoms if not (T.free(a) & bound)}))
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            if _occurs_outside_atoms(x, names, atoms):
                return True
        elif isinstance(x, tuple):
            if any(_occurs_outside_atoms(y, names, atoms) for y in x):
                return True
    return False


def _fn_type(n_params: int, n_args: int):
    t = REAL
    for _ in range(n_params + n_args):
        t = ("bin", "→", REAL, t)
    return t


def _apply(h: str, args: list):
    return ("app", ("id", h), tuple(args))


# ---------------------------------------------------------------- normalization (the harness, identically)

def prepare(text: str, ref: dict, a: Fraction | None):
    """Parse, then the harness normaliser exactly as equiv.normalization calls it: N1 (with the state binder
    normalize.state_binder picks), N2 when the statement leads with `∀ nu` (a from the unit's spec), then
    leanterm.normalize."""
    try:
        t = T.parse(text)
    except T.ParseError as ex:
        raise AbstractionFailed(f"parse: {ex}") from ex
    state, _why = NZ.state_binder(text, ref)
    try:
        t, _ = NZ.n1(t, state)
        if NZ.leading_nu(t):
            if a is None:
                raise AbstractionFailed("N2: the statement leads with ∀ nu and the spec gives no a")
            t, _ = NZ.n2(t, a)
    except NZ.NormalizeError as ex:
        raise AbstractionFailed(f"normalize: {ex}") from ex
    return T.normalize(t)


# ---------------------------------------------------------------- the reference side

def abstract_reference(ref_t) -> tuple:
    """(ref[H], specs): ref_t with each site body replaced by `H_i params atoms`. specs[i] = (head, H name, binder
    names, atoms, params, body) for the matcher."""
    found = sites(ref_t)
    if not found:
        raise AbstractionFailed("the reference has no scheme site (no update lambda of NonnegComb, TVD, "
                                "LocalMaxPrinciple, MonotoneVec, MonotoneOn3 or Conserves; e.g. a consistency or "
                                "entropy reference, whose flux is inlined at its arguments)")
    taken = T.free(ref_t) | set(_all_bound(ref_t))
    specs, new = [], []
    for i, (site, scope) in enumerate(found, 1):
        lam, idx, shape = _site_lambda(site)
        names = _binders(lam, shape, "reference")
        atoms = _atoms(names, shape)
        body = lam[3]
        if _occurs_outside_atoms(body, set(names), set(atoms)):
            raise AbstractionFailed(f"reference site {i} ({T.head(site)}) reads its stencil other than as "
                                    f"{', '.join(T.pr(x) for x in atoms)}")
        fv = T.free(body) - set(names)
        params, seen = [], set()
        for name, ty in reversed(scope):            # the innermost binder of a name is the one the body reads
            if name in fv and name not in seen:
                seen.add(name)
                if ty != REAL:
                    raise AbstractionFailed(f"reference site {i} reads the outer binder {name}, typed "
                                            f"{'(none)' if ty is None else T.pr(ty)}, not ℝ")
                params.append(name)
        params.reverse()
        h = _fresh(f"H{i}", taken)
        taken.add(h)
        new_body = _apply(h, [("id", p) for p in params] + atoms)
        args = list(site[2])
        args[idx] = ("bind", "fun", lam[2], new_body)
        new.append(("app", site[1], tuple(args)))
        specs.append({"head": T.head(site), "H": h, "shape": shape, "names": names, "atoms": atoms,
                      "params": params, "body": body, "type": _fn_type(len(params), len(atoms))})
    return replace_sites(ref_t, new), specs


def _all_bound(t) -> list[str]:
    k = t[0]
    if k in ("num", "id"):
        return []
    out = []
    if k == "bind":
        out += T.bound_names(t)
        for _, ty, _ in t[2]:
            if ty is not None:
                out += _all_bound(ty)
        return out + _all_bound(t[3])
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            out += _all_bound(x)
        elif isinstance(x, tuple):
            for y in x:
                out += _all_bound(y)
    return out


def _fresh(base: str, taken: set[str]) -> str:
    name = base
    while name in taken:
        name += "'"
    return name


# ---------------------------------------------------------------- the matcher

def match(pat, s, pvars: frozenset, sigma: dict, local: frozenset = frozenset()) -> None:
    """First-order syntactic matching of the pattern `pat` against `s`, extending sigma in place. Pattern variables
    are the atoms / parameter ids in pvars (a parameter id rebound inside the pattern is not one there); a variable
    already bound must meet an equal term; a value may not mention a name bound inside the body (`local`). Binder
    names of `s` are renamed to the pattern's, positionally, where both bind the same arity and types. NoMatch on
    the first difference."""
    if pat in pvars and not (T.free(pat) & local):
        if T.free(s) & local:
            raise NoMatch(f"{T.pr(pat)} would capture a bound name in {T.pr(s)}")
        if pat in sigma:
            if sigma[pat] != s:
                raise NoMatch(f"{T.pr(pat)} meets {T.pr(sigma[pat])} and {T.pr(s)}")
        else:
            sigma[pat] = s
        return
    if pat[0] != s[0]:
        raise NoMatch(f"{T.pr(pat)} vs {T.pr(s)}")
    k = pat[0]
    if k in ("num", "id"):
        if pat != s:
            raise NoMatch(f"{T.pr(pat)} vs {T.pr(s)}")
        return
    if k == "bind":
        fp, fs = _flat(pat[2]), _flat(s[2])
        if pat[1] != s[1] or len(fp) != len(fs) or any(a[1] != b[1] or a[2] != b[2] for a, b in zip(fp, fs)):
            raise NoMatch(f"binders {T.pr(pat)[:60]} vs {T.pr(s)[:60]}")
        ren = {b[0]: ("id", a[0]) for a, b in zip(fp, fs) if a[0] != b[0]}
        clash = {v[1] for v in ren.values()} & (T.free(s[3]) - set(ren))
        if clash:
            raise NoMatch(f"renaming binders would capture {sorted(clash)}")
        match(pat[3], T.subst(s[3], ren), pvars, sigma, local | set(T.bound_names(pat)))
        return
    if len(pat) != len(s):
        raise NoMatch(f"{T.pr(pat)} vs {T.pr(s)}")
    for a, b in zip(pat[1:], s[1:]):
        if isinstance(a, str) or a is None:
            if a != b:
                raise NoMatch(f"{a!r} vs {b!r}")
        elif isinstance(a, tuple) and a and isinstance(a[0], str):
            match(a, b, pvars, sigma, local)
        else:
            if len(a) != len(b):
                raise NoMatch(f"{len(a)} vs {len(b)} arguments")
            for x, y in zip(a, b):
                match(x, y, pvars, sigma, local)


def abstract_plant(plant_t, specs: list) -> tuple:
    """(plant[H], sigmas): the plant with each site body replaced by `H_i sigma(params) sigma(atoms)`. NoMatch if a
    site body is not the reference's under a substitution; AbstractionFailed if the plant's sites are not the
    reference's (count, predicates, binder shape)."""
    found = sites(plant_t)
    heads = [T.head(s) for s, _ in found]
    if heads != [sp["head"] for sp in specs]:
        raise AbstractionFailed(f"the plant's scheme sites {heads} are not the reference's "
                                f"{[sp['head'] for sp in specs]}")
    new, sigmas = [], []
    for (site, _scope), sp in zip(found, specs):
        lam, idx, shape = _site_lambda(site)
        names = _binders(lam, shape, "plant")
        ren = {b: ("id", a) for a, b in zip(sp["names"], names) if a != b}
        clash = {v[1] for v in ren.values()} & (T.free(lam[3]) - set(ren))
        if clash:
            raise AbstractionFailed(f"plant: renaming the site binders would capture {sorted(clash)}")
        body = T.subst(lam[3], ren)
        groups = _rename_groups(lam[2], sp["names"])
        pvars = frozenset(sp["atoms"]) | frozenset(("id", p) for p in sp["params"])
        sigma: dict = {}
        match(sp["body"], body, pvars, sigma)
        args_h = [sigma.get(("id", p), ("id", p)) for p in sp["params"]] + [sigma.get(x, x) for x in sp["atoms"]]
        args = list(site[2])
        args[idx] = ("bind", "fun", groups, _apply(sp["H"], args_h))
        new.append(("app", site[1], tuple(args)))
        sigmas.append(sigma)
    return replace_sites(plant_t, new), sigmas


def _rename_groups(groups, names: list[str]):
    out, i = [], 0
    for ns, ty, br in groups:
        out.append((tuple(names[i:i + len(ns)]), ty, br))
        i += len(ns)
    return tuple(out)


# ---------------------------------------------------------------- obligations

def _forall_h(specs: list, body):
    groups = tuple(((sp["H"],), sp["type"], "(") for sp in specs)
    return ("bind", "forall", groups, body)


def obligations(plant_text: str, ref_text: str, ref: dict, a: Fraction | None) -> dict:
    """{"main", "vacuity", "converse": statement text}; raises AbstractionFailed or NoMatch."""
    ref_t = prepare(ref_text, ref, a)
    plant_t = prepare(plant_text, ref, a)
    ref_h, specs = abstract_reference(ref_t)
    taken = {sp["H"] for sp in specs}
    if taken & (T.free(plant_t) | set(_all_bound(plant_t))):
        raise AbstractionFailed(f"the plant already uses the name(s) {sorted(taken & T.free(plant_t))}")
    plant_h, _ = abstract_plant(plant_t, specs)
    return {"main": T.pr(_forall_h(specs, ("bin", "→", plant_h, ref_h))),
            "vacuity": T.pr(_forall_h(specs, ("not", plant_h))),
            "converse": T.pr(_forall_h(specs, ("bin", "→", ref_h, plant_h)))}


def build(plant_text: str, ref_text: str, ref: dict, a: Fraction | None) -> dict:
    """One target: {"obligations": {...}} to send to Lean, or {"class": ..., "reason": ...} decided before Lean."""
    try:
        return {"obligations": obligations(plant_text, ref_text, ref, a)}
    except AbstractionFailed as ex:
        return {"class": ABSTRACTION_FAILED, "reason": str(ex)}
    except NoMatch as ex:
        return {"class": EDIT_INSIDE, "reason": str(ex)}


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def lean_name(item: str, kind: str) -> str:
    """Theorem name for an obligation (lean_backend wants a plain identifier)."""
    return re.sub(r"[^A-Za-z0-9_]", "_", f"impl_{item}_{kind}")


def proved(reason: str | None) -> bool:
    return bool(reason) and reason.startswith("proved")


def classify(reasons: dict) -> tuple[str, bool]:
    """(class, closed-equivalent) from the prover reasons of the three obligations (faithful/prover.py REASONS)."""
    if proved(reasons["vacuity"]):
        return VACUOUS, False
    if proved(reasons["main"]):
        return PROVED, proved(reasons["converse"])
    return NOT_SHOWN[reasons["main"]], False


# ---------------------------------------------------------------- the collector's hook

def drop_ambiguous(item_ids, path: Path | None = None) -> set:
    """The SENSITIVITY rows' item set: `item_ids` without the targets whose class is `match-rule-ambiguous:
    proved` in implication.json. Fails closed: a missing file, or a target id in `item_ids` with no record, is an
    error, never a silent keep. Ids that are not targets (controls) pass through unchanged."""
    path = Path(path) if path is not None else HERE / "implication.json"
    data = json.loads(path.read_text())
    recs = {r["item_id"]: r for r in data["targets"]}
    ids = set(item_ids)
    targets = set(data["target_ids"])
    missing = sorted((ids & targets) - set(recs))
    if missing:
        raise KeyError(f"targets with no implication record: {missing[:5]}")
    return {i for i in ids if not (i in recs and recs[i]["class"] == PROVED)}

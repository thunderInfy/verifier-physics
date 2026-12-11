"""Judge side of the Lean certificates for the exact scheme checks (trusted).

Four families of exact verdicts are stated:
- `conservation`, `consistency`, `positivity` (VERIFIED or REFUTED): the claim itself, or its
  negation, from the spec alone. The update, the numerical flux and the PDE flux are serialized node
  for node as real expressions (`real`); the meaning lives in `lean/PhysVerify/Scheme.lean`
  (`Conserves`, `NonnegComb`). Guarantee "proven (Lean)".
- the cell-based checks `monotonicity`, `tvd_harten`, `depth_positivity_exact` (VERIFIED): every
  per-cell fact the check certifies, p >= 0 on {a_j >= 0}, with p and the a_j re-derived from the spec
  by the check's own (trusted, exact) cell decomposition. The cells and their cover stay in Python, so
  the guarantee is "proven (Lean, per cell; cover in exact Python)".
- exact rational refutations of `tv_increase`, `max_principle_violation`, `monotonicity`,
  `entropy_stability` (a point with Q < 0) and the steady-step identities: the negated claim (`TVD`, `LocalMaxPrinciple`, `MonotoneOn3`) or the step
  identities, checked at the witness's point by norm_num. Guarantee "proven (Lean)".
- the class checks `monotone_class` and `max_principle_class` (VERIFIED): the class claim itself, TVD
  (or the local maximum principle) of every three-point conservative scheme whose flux meets the stated
  bounds, for all parameters meeting the spec's conditions (`class_statement`); proven through
  `Harten.tvd_monotone_class_meaning` (or `Harten.local_max_principle_monotone_class_meaning`) with the
  check's Farkas multipliers written out. Guarantee "proven (Lean)".
- the parametric claim `monotonicity_sharp` (VERIFIED; parametric/*.json, schemes.check_parametric): for every
  real c > c0, the negation of `monotone_under_cfl` at bound c, the statement of a `monotonicity` refutation
  with c bound instead of a literal (`sharp_statement`). The planner proves it from the row's family for all
  c at once. Guarantee "proven (Lean)".
The untrusted planner (`lean_planner.py`) supplies only tactic text, from the check's witness. All
statements of a run go into one file checked by `lean_backend.check_batch`; a verdict's guarantee is
upgraded only if every theorem behind it is accepted, and otherwise stays the exact-Python label.
Lean never changes a status, only the guarantee.

Read-back. The printed claim takes its numbers from the spec; the statement is built here, separately. For
the positivity family the statement text handed to Lean is parsed again by `lean_readback.py` (its own parser,
no code shared with `positivity_statement`) and its range, nu = a*lam, lam > 0 and negation are compared
exactly with the spec's claim. If they differ the guarantee is not upgraded and the detail says
"statement read-back disagrees (a bug in lean_cert.py)"; if they agree and Lean accepts, the printed claim
shows the range as read back. The other families have no read-back yet.

Junk values: Lean has x/0 = 0 and sqrt(x) = 0 for x < 0. A statement is written only if every
denominator is a monomial in variables that the statement assumes > 0 (lam = dt/dx, the spec's
positive parameters and positive state components), so no division in it can be by 0; every sqrt
gets a separate theorem `<name>_sqrt` that its argument is >= 0 on the statement's domain.
"""

from __future__ import annotations

from fractions import Fraction

from .. import lean_backend
from ..expr import E, diff, substitute, var, variables
from . import checks, lean_readback, poly as P, systems

LEAN = "proven (Lean)"
PREAMBLE = "set_option linter.all false\nset_option maxHeartbeats 4000000"
SCOPE =("conservation", "consistency", "positivity")
SLOTS = {"m2": "qm2", "m1": "qm1", "0": "q0", "p1": "qp1", "p2": "qp2"}
IFACE = ("LL", "L", "R", "RR")


class Unsupported(Exception):
    """The statement cannot be written faithfully (e.g. a division by a sign-indefinite term)."""


def rat(q) -> str:
    q = Fraction(q)
    return f"({q.numerator} : ℝ)" if q.denominator == 1 else f"(({q.numerator} : ℝ) / {q.denominator})"


def real(e: E, names: dict, positive: set, roots: list) -> str:
    """e as a fully parenthesized real expression; `names` maps variables to Lean terms. Square-root
    arguments are appended to `roots` (as Lean text)."""
    k, a = e.kind, e.args
    r = lambda x: real(x, names, positive, roots)
    if k == "var":
        if e.name not in names:
            raise Unsupported(f"free variable {e.name}")
        return names[e.name]
    if k == "lit":
        return rat(e.q)
    if k == "neg":
        return f"(-{r(a[0])})"
    if k in ("add", "sub", "mul"):
        return f"({r(a[0])} {dict(add='+', sub='-', mul='*')[k]} {r(a[1])})"
    if k == "div":
        _nonzero(a[1], positive)
        return f"({r(a[0])} / {r(a[1])})"
    if k == "powi":
        if e.q < 0:
            _nonzero(a[0], positive)
            return f"(({r(a[0])})⁻¹ ^ ({-e.q} : ℕ))"
        return f"({r(a[0])} ^ ({e.q} : ℕ))"
    if k == "sqrt":
        roots.append(r(a[0]))
        return f"(Real.sqrt {roots[-1]})"
    raise Unsupported(f"{k} is not in the scheme fragment")


def _nonzero(d: E, positive: set) -> None:
    """A denominator must be a non-zero literal or a monomial in variables assumed > 0."""
    if d.kind == "lit" and d.q != 0:
        return
    if d.kind == "var" and d.name in positive:
        return
    if d.kind == "mul":
        return _nonzero(d.args[0], positive) or _nonzero(d.args[1], positive)
    if d.kind == "powi":
        return _nonzero(d.args[0], positive)
    raise Unsupported("a denominator is not a monomial in positive variables")


def layout(spec: dict) -> dict:
    """Components, positive variables, binders and the domain predicate shared by the statements."""
    if systems.is_system(spec):
        sys = systems.read(spec)
        state, params, dom = sys["state"], sorted(sys["params"]), sys["domain"]
        update, nf, flux = sys["update"], sys["nf"], sys["flux"]
    else:
        state, params, dom = ["u"], [], set()
        F = checks.numerical_flux(spec)
        update, nf, flux = [checks.update(spec)], (None if F is None else [F]), [checks.pde_flux(spec)]
    binders = ["lam"] + params
    pos_names = set(binders) | {f"{c}{s}" for c in dom for s in [*SLOTS, *IFACE, ""]}
    d = " ∧ ".join(f"0 < q {state.index(c)}" for c in state if c in dom) or "True"
    return {"state": state, "m": len(state), "binders": binders, "positive": pos_names,
            "update": update, "nf": nf, "flux": flux, "domain": f"(fun q : Fin {len(state)} → ℝ => {d})",
            "dom": dom}


def _head(L: dict) -> str:
    """`∀ (lam g : ℝ), 0 < lam → 0 < g →`: lam = dt/dx and the positive parameters."""
    return f"∀ ({' '.join(L['binders'])} : ℝ), " + "".join(f"0 < {b} → " for b in L["binders"])


def _stencil_names(L: dict) -> dict:
    out = {b: b for b in L["binders"]}
    for j, c in enumerate(L["state"]):
        out.update({f"{c}{s}": f"({q} {j})" for s, q in SLOTS.items()})
    return out


def _with_roots(name: str, stmt: str, roots: list, prefix: str) -> list:
    """The statement and, if it has square roots, the theorem that their arguments are >= 0."""
    out = [(name, stmt)]
    if roots:
        out.append((f"{name}_sqrt", prefix + " ∧ ".join(f"0 ≤ {x}" for x in dict.fromkeys(roots))))
    return out


def conservation_statement(L: dict, k: int) -> tuple[str, str, list]:
    """(statement, binder prefix for the sqrt theorem, sqrt arguments) for component k."""
    roots: list = []
    H = real(L["update"][k], _stencil_names(L), L["positive"], roots)
    g = f"(fun qm2 qm1 q0 qp1 qp2 : Fin {L['m']} → ℝ => {H} - q0 {k})"
    qs = f"∀ qm2 qm1 q0 qp1 qp2 : Fin {L['m']} → ℝ, " + "".join(f"{L['domain']} {q} → " for q in SLOTS.values())
    return f"{_head(L)}PhysVerify.Scheme.Conserves {L['domain']} {g}", _head(L) + qs, roots


def consistency_statement(L: dict, k: int) -> tuple[str, str, list]:
    roots: list = []
    names = {b: b for b in L["binders"]}
    for j, c in enumerate(L["state"]):
        names.update({f"{c}{s}": f"(q {j})" for s in [*IFACE, ""]})
    F = real(L["nf"][k], names, L["positive"], roots)
    f = real(L["flux"][k], names, L["positive"], roots)
    q = f"∀ q : Fin {L['m']} → ℝ, {L['domain']} q → "
    return f"{_head(L)}{q}{F} = {f}", _head(L) + q, roots


def positivity_statement(spec: dict, L: dict) -> tuple[str, str, list]:
    if L["m"] != 1:
        raise Unsupported("positivity is a scalar check")
    lo, hi = (Fraction(x) for x in spec["claims"]["positive_cfl"])
    a, _ = checks.linear_coefficients(spec)
    roots: list = []
    names = {"lam": "lam", **{x: f"(w {i})" for i, x in enumerate(checks.STENCIL5)}}
    H = real(L["update"][0], names, {"lam"}, roots)
    if roots:
        raise Unsupported("square root in a linear update")
    nu = f"({rat(a)} * lam)"
    return (f"∀ lam : ℝ, 0 < lam → {rat(lo)} ≤ {nu} → {nu} ≤ {rat(hi)} → "
            f"PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => {H})"), "", []


def obligations(spec: dict, r: dict, tag: str, planner=None) -> list[tuple[str, str, str]]:
    """(name, statement, proof) for one exact check result. The planner (default `lean_planner`)
    supplies only the proofs. Raises Unsupported if the verdict cannot be stated faithfully."""
    if planner is None:
        from . import lean_planner as planner
    L = layout(spec)
    check, refuted = r["check"], r["status"] == checks.REFUTED
    w = r["witness"]
    if check == "conservation":
        ks = [L["state"].index(c) for c, x in w["sum_change"].items() if x != "0"][:1] \
            if refuted and isinstance(w.get("sum_change"), dict) else [0] if refuted else range(L["m"])
        made = [(k, *conservation_statement(L, k)) for k in ks]
    elif check == "consistency":
        if L["nf"] is None:
            raise Unsupported("the flux recovered from an update is not certified yet")
        ks = [L["state"].index(w.get("component", L["state"][0]))] if refuted else range(L["m"])
        made = [(k, *consistency_statement(L, k)) for k in ks]
    else:
        made = [(0, *positivity_statement(spec, L))]
    out = []
    for k, stmt, prefix, roots in made:
        prop = f"¬ ({stmt})" if refuted else stmt
        for n, s in _with_roots(f"{tag}_{check}_{k}", prop, roots, prefix):
            proof = (planner.sqrt_proof(L, len(dict.fromkeys(roots))) if n.endswith("_sqrt")
                     else planner.proof(spec, L, r, k))
            out.append((n, s, proof))
    return out


# ---------------------------------------------------------------- per-cell certificates (Farkas class)

LEAN_CELLS = "proven (Lean, per cell; cover in exact Python)"
CELL_SCOPE = ("monotonicity", "tvd_harten", "depth_positivity_exact")


def poly_lean(p: P.Poly, names: dict) -> str:
    """A normal-form polynomial (plain variables, exponents >= 0) as a Lean real expression."""
    terms = []
    for m, c in sorted(p.items(), key=lambda mc: P._key(mc[0])):
        if any(a[0] != "v" or k < 0 for a, k in m):
            raise Unsupported("a cell polynomial has a square root or a negative power")
        factors = [names[a[1]] if k == 1 else f"{names[a[1]]} ^ ({k} : ℕ)" for a, k in m]
        terms.append(" * ".join(([] if c == 1 and factors else [rat(c)]) + factors))
    return "(" + (" + ".join(terms) or "0") + ")"


def cell_statement(p: P.Poly, atoms: list) -> str:
    """`∀ x..., 0 ≤ a_1 → ... → 0 ≤ p`: p >= 0 on the closed cell {a_j >= 0}."""
    vs = sorted(P.variables(p).union(*(P.variables(a) for a in atoms)))
    names = {v: "v_" + v.lstrip("_") for v in vs}
    hyps = "".join(f"0 ≤ {poly_lean(a, names)} → " for a in atoms)
    return (f"∀ {' '.join(names[v] for v in vs)} : ℝ, " if vs else "") + f"{hyps}0 ≤ {poly_lean(p, names)}"


def _monotone_goals(spec: dict, r: dict) -> list:
    """The facts `checks.monotonicity` certifies, re-derived from the spec as it derives them: on each
    sign cell (intersected with the scaled CFL region) every scaled partial of H is >= 0, or the cell is
    empty (-1 >= 0 on it). Each goal is (p, atoms, the check's certificate as a hint for the planner)."""
    e = checks.update(spec)
    if checks.stencil_of(variables(e)) != checks.STENCIL:
        raise Unsupported("the cells of limiters.monotonicity_wide are not stated yet")
    region = [checks._scaled(a)[0] for a in checks._monotone_cfl_atoms(spec, Fraction(spec["claims"]["monotone_cfl"]))]
    region.append(P.var("lam"))
    out = []
    for (Hc, atoms), row in zip(checks.sign_cells(e), r["witness"]["cells"], strict=True):
        reg = [checks._scaled(a)[0] for a in atoms] + region
        if "empty" in row:
            out.append((P.const(-1), reg, row["empty"]))
            continue
        out += [(checks._scaled(P.derivative(Hc, x))[0], reg, row["partials"][x]["certificate"]) for x in checks.STENCIL]
    return out


def _depth_goals(spec: dict, r: dict) -> list:
    """The facts `systems.depth_positivity_exact` certifies, re-derived as it derives them: on each cell
    every scaled depth coefficient c_j >= 0, and one c_j (or their sum) minus eps*t is >= 0 (t = 1 or
    z_j). The variables are the relaxed ones of the check (z_j = lam*sqrt(g h_j) only known >= 0)."""
    S = systems
    c = Fraction(spec["claims"]["riemann"]["cfl"])
    e = S.read(spec)["update"][0]
    cells, roots = S._depth_cells(substitute(e, {f"m{j}": E("mul", (var(f"h{j}"), var(f"u{j}"))) for j in S.SLOTS}))
    zs, ws = [f"z_{j}" for j in S.SLOTS], [f"w_{j}" for j in S.SLOTS]
    region = ([P.add(P.const(c), P.add(P.scale(P.var(w), s), P.var(z)), -1) for w, z in zip(ws, zs) for s in (1, -1)]
              + [P.var(z) for z in zs] + [P.var("lam")] + [P.var(t) for t in roots])
    out = []
    for (Hc, atoms), row in zip(cells, r["witness"]["cells"], strict=True):
        reg = [S._depth_scaled(a) for a in atoms] + region
        if "empty" in row:
            out.append((P.const(-1), reg, row["empty"]))
            continue
        scaled = {h: S._depth_scaled(S._depth_coefficients(Hc).get(h, {})) for h in S.DEPTH}
        out += [(p, reg, row["certificates"][h]) for h, p in scaled.items()]
        total = P.add(P.add(scaled["hm1"], scaled["h0"]), scaled["hp1"])
        cands = sorted(((h, p) for h, p in scaled.items() if p), key=lambda x: len(P.variables(x[1])))
        strict = None
        for _, p in cands + [("sum", total)]:
            cellvars = {v[2:] for v in P.variables(p) if v.startswith(("w_", "z_"))}
            for t in [P.var(z) for z in zs if z[2:] in cellvars] + [P.const(1)]:
                q = P.add(p, P.scale(t, S.DEPTH_EPS), -1)
                if strict is None and (cert := S._depth_certify(q, reg)):
                    strict = (q, reg, cert)
        if strict is None:
            raise Unsupported("strict positivity certificate not re-derived")
        out.append(strict)
    return out


def _tvd_goals(spec: dict, r: dict) -> list:
    """The facts `limiters.tvd_harten` certifies, re-derived as it derives them: on each retained half-cell,
    Harten's two conditions as polynomials >= 0 for every nu in [lo, hi] (nu is a variable with the
    atoms nu - lo >= 0, hi - nu >= 0)."""
    from . import limiters as Lm
    lo, hi = Lm._tvd_range(spec)
    a = Lm._advection(spec)
    delta = P.add(P.var("u0"), P.var("um1"), -1) if a > 0 else P.add(P.var("up1"), P.var("u0"), -1)
    nu_atoms = [P.add(Lm.NU, P.const(lo), -1), P.add(P.const(hi), Lm.NU, -1)]
    out = []
    for c in Lm.cells(checks.update(spec))["cells"]:
        N = Lm._in_nu(P.add(c["poly"], P.var("u0"), -1), a)
        for s in (1, -1):
            sd = P.scale(delta, s)
            atoms = c["atoms"] + [sd]
            if Lm.lower_dimensional(atoms):
                continue
            goals = ([P.scale(N, -s), P.scale(P.add(N, delta), s)] if a > 0
                     else [P.scale(N, s), P.scale(P.add(delta, N, -1), s)])
            out += [(g, atoms + nu_atoms, {"nu_interval": (lo, hi), "cell_atoms": atoms}) for g in goals]
    return out


CELL_GOALS = {"monotonicity": _monotone_goals, "depth_positivity_exact": _depth_goals, "tvd_harten": _tvd_goals}


# ---------------------------------------------------------------- TVD itself, through Harten's lemma

def _tvd_head(spec: dict) -> str:
    """`∀ lam, 0 < lam → lo ≤ a lam → a lam ≤ hi →`, the claimed range, as in the tv_increase refutation."""
    from . import limiters
    lo, hi = limiters._tvd_range(spec)
    nu = f"({rat(limiters._advection(spec))} * lam)"
    return f"∀ lam : ℝ, 0 < lam → {rat(lo)} ≤ {nu} → {nu} ≤ {rat(hi)} → "


def harten_obligations(spec: dict, r: dict, tag: str, planner=None) -> list[tuple[str, str, str]]:
    """For a tvd_harten VERIFIED by Harten's form with general C, D (`harten.certify`): the TVD claim
    itself, `TVD H` on every periodic grid for every lam with nu in the claimed range (the statement
    whose negation the tv_increase refutation proves). The planner proves it through
    `tvd_of_incremental` (so `Harten.harten_tvd_of_form`), supplying C, D and their bounds; the cells
    are not part of the statement, so the label is the whole-statement one."""
    if planner is None:
        from . import lean_planner as planner
    roots: list = []
    H = real(checks.update(spec), {"lam": "lam", **{x: f"(w {i})" for i, x in enumerate(checks.STENCIL5)}}, {"lam"}, roots)
    head = _tvd_head(spec)
    stmt = f"{head}PhysVerify.Scheme.TVD (fun w : Fin 5 → ℝ => {H})"
    return [(n, s, planner.sqrt_proof(None, len(dict.fromkeys(roots))) if n.endswith("_sqrt")
             else planner.harten_proof(spec, r))
            for n, s in _with_roots(f"{tag}_tvd_harten", stmt, roots, f"{head}∀ w : Fin 5 → ℝ, ")]


def _harten_form(r: dict) -> bool:
    return r["check"] == "tvd_harten" and bool(r["witness"].get("incremental_form", {}).get("verified"))


# The claims whose tvd_harten row uses only TVD of the update, which is what `harten_obligations` states.
# The maximum-principle row rests on the convex combination, which that theorem does not state: there
# the check keeps its cell label (if the cell certificate also holds and replays) or exact Python.
HARTEN_FORM_CLAIMS = ("tvd_under_cfl", "correct_shock_speed")


def check_guarantee(r: dict, claim: str) -> str:
    """The guarantee check result r gives the verdict on `claim` ("" if it did not run)."""
    if "lean_claims" in r and claim not in r["lean_claims"]:
        return r.get("cells_guarantee") or checks.EXACT
    return r.get("guarantee") or ""


def cell_obligations(spec: dict, r: dict, tag: str, planner=None) -> list[tuple[str, str, str]]:
    if planner is None:
        from . import lean_planner as planner
    return [(f"{tag}_{r['check']}_{j}", cell_statement(p, atoms), planner.cell_proof(p, atoms, hint))
            for j, (p, atoms, hint) in enumerate(CELL_GOALS[r["check"]](spec, r))]


# ---------------------------------------------------------------- TVD (or the local maximum principle) for a class of fluxes

CLASS_SCOPE = ("monotone_class", "max_principle_class")
# check -> (the spec's claim key, the Lean theorem the planner proves it through, the conclusion of the statement
# with {H} the namespace, {lam} the name of lam; the statement quantifies over u, or over u and i, before it)
CLASS_FORMS = {
    "monotone_class": ("tvd_monotone_class", "tvd_monotone_class_meaning", "∀ u : ZMod N → ℝ, ",
                       "{H}.TV ({H}.consStep F {lam} u) ≤ {H}.TV u"),
    "max_principle_class": ("local_max_principle_monotone_class", "local_max_principle_monotone_class_meaning",
                            "∀ (u : ZMod N → ℝ) (i : ZMod N), ",
                            "min (u (i - 1)) (min (u i) (u (i + 1))) ≤ {H}.consStep F {lam} u i ∧ "
                            "{H}.consStep F {lam} u i ≤ max (u (i - 1)) (max (u i) (u (i + 1)))"),
}


def class_layout(spec: dict, check: str = "monotone_class") -> dict:
    """The class conditions of the claim of `check` (claims.tvd_monotone_class, or
    claims.local_max_principle_monotone_class) as `harten_class` reads them (`parse_condition`: each a
    polynomial p with p >= 0, p > 0 or p = 0), their variables (the other named parameters first, then lam and
    the four bounds) and the Lean text of each condition. A strict condition is stated strict."""
    from . import harten_class as HC
    conds = [HC.parse_condition(t) for t in spec["claims"][CLASS_FORMS[check][0]].get("conditions", [])]
    if not conds:
        raise Unsupported("no conditions")
    extra = sorted(set().union(*(P.variables(p) for p, _ in conds)) - set(HC.BOUNDS))
    if not all(v.isidentifier() and v.isascii() for v in extra):
        raise Unsupported("a parameter name is not an identifier")
    names = {v: "v_" + v for v in [*extra, *HC.BOUNDS]}
    form = {">=": "0 ≤ {}", ">": "0 < {}", "=": "{} = 0"}
    return {"conds": conds, "extra": extra, "names": names,
            "lean": [form[rel].format(poly_lean(p, names)) for p, rel in conds]}


def class_statement(spec: dict, check: str = "monotone_class") -> str:
    """The class claim itself: for all parameters meeting every condition, every grid size N, every flux F
    whose difference quotients lie in the bounds (`Harten.FluxBounds`) and all periodic data u, one step of
    the three-point conservative scheme does not raise the total variation (`monotone_class`), or keeps every
    new value between the smallest and the largest value of its stencil (`max_principle_class`). The four
    inequalities that the class theorem needs are not part of the statement: the proof has to derive them."""
    from . import harten_class as HC
    C = class_layout(spec, check)
    n = C["names"]
    lam, *bounds = (n[b] for b in HC.BOUNDS)
    H = "PhysVerify.Harten"
    _, _, over, concl = CLASS_FORMS[check]
    return (f"∀ ({' '.join(n.values())} : ℝ), " + "".join(f"{c} → " for c in C["lean"])
            + f"∀ (N : ℕ) [NeZero N] (F : ℝ → ℝ → ℝ), {H}.FluxBounds F {' '.join(bounds)} → "
            + over + concl.format(H=H, lam=lam))


def class_obligations(spec: dict, r: dict, tag: str, planner=None) -> list[tuple[str, str, str]]:
    """For a monotone_class or max_principle_class VERIFIED: the class claim (`class_statement`). The planner
    proves it through the class theorem (`Harten.tvd_monotone_class_meaning`, or
    `Harten.local_max_principle_monotone_class_meaning`), deriving that theorem's four hypotheses from the
    conditions with the check's Farkas multipliers written out."""
    if planner is None:
        from . import lean_planner as planner
    check = r["check"]
    return [(f"{tag}_{check}", class_statement(spec, check), planner.class_proof(spec, r))]


# ---------------------------------------------------------------- exact rational refutations

REF_SCOPE = ("tv_increase", "max_principle_violation", "monotonicity", "steady_nonentropy_step",
             "steady_nonentropy_step_semidiscrete", "entropy_stability")


def _at(e: E, vals: dict, extra: dict, roots: list) -> str:
    """e with stencil (or flux) variables replaced by exact rationals."""
    return real(e, {**extra, **{x: rat(v) for x, v in vals.items()}}, {"lam"}, roots)


def refutation_obligations(spec: dict, r: dict, tag: str, planner=None) -> list[tuple[str, str, str]]:
    """The negated claim (or, for a steady step, the step identities) for an exact refutation; the
    planner proves it at the witness's rational point with norm_num."""
    if planner is None:
        from . import lean_planner as planner
    check, w = r["check"], r["witness"]
    e, roots = checks.update(spec), []
    if check in ("tv_increase", "max_principle_violation"):
        from . import limiters
        lo, hi = limiters._tvd_range(spec)
        nu = f"({rat(limiters._advection(spec))} * lam)"
        H = real(e, {"lam": "lam", **{x: f"(w {i})" for i, x in enumerate(checks.STENCIL5)}}, {"lam"}, roots)
        pred = "TVD" if check == "tv_increase" else "LocalMaxPrinciple"
        head = f"∀ lam : ℝ, 0 < lam → {rat(lo)} ≤ {nu} → {nu} ≤ {rat(hi)} → "
        stmt, prefix = f"¬ ({head}PhysVerify.Scheme.{pred} (fun w : Fin 5 → ℝ => {H}))", f"{head}∀ w : Fin 5 → ℝ, "
    elif check == "monotonicity" and checks.stencil_of(variables(e)) != checks.STENCIL:
        # limiters.monotonicity_wide: linear advection, the CFL bound |a*lam| <= c is on lam only
        from . import limiters
        a, c = limiters._advection(spec), Fraction(spec["claims"]["monotone_cfl"])
        H = real(e, {"lam": "lam", **{x: f"(w {i})" for i, x in enumerate(checks.STENCIL5)}}, {"lam"}, roots)
        head = f"∀ lam : ℝ, 0 < lam → {rat(-c)} ≤ {rat(a)} * lam → {rat(a)} * lam ≤ {rat(c)} → "
        stmt, prefix = f"¬ ({head}PhysVerify.Scheme.MonotoneVec (fun w : Fin 5 → ℝ => {H}))", f"{head}∀ w : Fin 5 → ℝ, "
    elif check == "monotonicity":
        cfl = checks._monotone_cfl_atoms(spec, Fraction(spec["claims"]["monotone_cfl"]))[:2]   # the um1 pair
        C = " ∧ ".join(f"0 ≤ {poly_lean(a, {'lam': 'lam', 'um1': 'x'})}" for a in cfl)
        H = real(e, {x: x for x in ("um1", "u0", "up1", "lam")}, {"lam"}, roots)
        stmt = (f"¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 (fun x : ℝ => {C}) "
                f"(fun um1 u0 up1 : ℝ => {H}))")
        prefix = "∀ lam : ℝ, 0 < lam → ∀ um1 u0 up1 : ℝ, "
    elif check == "entropy_stability":
        # Q = -[v](F - F*) = [psi] - [v] F, as [v] F* = [psi]: no division by uR - uL. The defaults are
        # those schemes.check runs the check with when the spec claims nothing about entropy
        spec = {**spec, "claims": {"entropy_stability": {}, **spec.get("claims", {})}}
        eta, q, _ = checks.entropy_pair(spec)
        v = diff(eta, "u")
        psi = E("sub", (E("mul", (v, checks.pde_flux(spec))), q))
        jump = lambda x: E("sub", (substitute(x, {"u": var("uR")}), substitute(x, {"u": var("uL")})))
        Q = E("sub", (jump(psi), E("mul", (jump(v), checks.numerical_flux(spec)))))
        names = {x: x for x in ("uL", "uR", "lam")}
        cfl = "".join(f"0 ≤ {poly_lean(a, names)} → " for a in checks._cfl_atoms(spec))
        prefix = "∀ lam : ℝ, 0 < lam → ∀ uL uR : ℝ, " + cfl
        stmt = f"¬ ({prefix}0 ≤ {real(Q, names, {'lam'}, roots)})"
    else:
        uL, uR = Fraction(w["uL"]), Fraction(w["uR"])
        fp = P.derivative(P.from_expr(checks.pde_flux(spec)), "u")
        facts = f"({rat(uL)} < {rat(uR)} ∧ {poly_lean(fp, {'u': rat(uL)})} < {poly_lean(fp, {'u': rat(uR)})})"
        v = {"L": uL, "R": uR}
        if check == "steady_nonentropy_step":
            wide = checks.stencil_of(variables(e)) != checks.STENCIL
            names, table = (checks.STENCIL5, checks.STEADY_STENCILS5) if wide else (checks.STENCIL, checks.STEADY_STENCILS)
            eqs = [f"{_at(e, {x: v[c] for x, c in zip(names, s)}, {'lam': 'lam'}, roots)} = {rat(v[t])}"
                   for _, s, t in table]
        else:
            F = checks.numerical_flux(spec)
            wide = bool(variables(F) & {"uLL", "uRR"})
            names, table = ((list(checks.FLUX_ARGS), checks.STEADY_INTERFACES4) if wide
                            else (["uL", "uR"], checks.STEADY_INTERFACES))
            at = lambda s: _at(F, {x: v[c] for x, c in zip(names, s)}, {"lam": "lam"}, roots)
            eqs = [f"{at(a)} = {at(b)}" for _, a, b in table]
        stmt, prefix = f"{facts} ∧ ∀ lam : ℝ, 0 < lam → " + " ∧ ".join(eqs), "∀ lam : ℝ, 0 < lam → "
    name = f"{tag}_{check}_ref"
    return [(n, s, planner.sqrt_proof(None, len(dict.fromkeys(roots))) if n.endswith("_sqrt")
             else planner.refutation_proof(spec, r))
            for n, s in _with_roots(name, stmt, roots, prefix)]


# ---------------------------------------------------------------- sharpness of a monotone CFL bound (parametric)

def sharp_statement(spec: dict, above) -> tuple[str, str, list]:
    """(statement, sqrt prefix, sqrt arguments) of `checks.monotonicity_sharp`: for every real c > above, the
    negation of the statement a `monotonicity` refutation at bound c gets (`refutation_obligations`), with c a
    bound variable instead of a literal. The region's atoms are those of `checks._monotone_cfl_atoms`, c added."""
    e, roots = checks.update(spec), []
    atoms = checks._monotone_cfl_atoms(spec, Fraction(0))[:2]                  # -lam*f'(um1), +lam*f'(um1)
    C = " ∧ ".join(f"0 ≤ c + {poly_lean(a, {'lam': 'lam', 'um1': 'x'})}" for a in atoms)
    H = real(e, {x: x for x in ("um1", "u0", "up1", "lam")}, {"lam"}, roots)
    stmt = (f"∀ c : ℝ, {rat(above)} < c → ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 "
            f"(fun x : ℝ => {C}) (fun um1 u0 up1 : ℝ => {H}))")
    return stmt, "∀ lam : ℝ, 0 < lam → ∀ um1 u0 up1 : ℝ, ", roots


def sharp_obligations(spec: dict, r: dict, tag: str, planner=None) -> list[tuple[str, str, str]]:
    """The statement of a VERIFIED `monotonicity_sharp` row (and its sqrt side theorem); the planner proves it
    from the row's family, for every c at once."""
    if planner is None:
        from . import lean_planner as planner
    stmt, prefix, roots = sharp_statement(spec, Fraction(r["witness"]["above"]))
    name = f"{tag}_monotonicity_sharp"
    return [(n, s, planner.sqrt_proof(None, len(dict.fromkeys(roots))) if n.endswith("_sqrt")
             else planner.sharp_proof(spec, r))
            for n, s in _with_roots(name, stmt, roots, prefix)]


# ---------------------------------------------------------------- one run

def certify(pairs: list[tuple[dict, dict]], timeout: int | None = None, planner=None) -> dict:
    """Kernel-check the exact verdicts in scope of every (spec, report) pair with one Lean run and
    upgrade the guarantee of those whose theorems are all accepted. Returns {theorem: LeanResult}. Each spec's
    numbers are read as `check` reads them (schemes.exact_numbers)."""
    from . import exact_numbers
    items, owner = [], []
    pairs = [(exact_numbers(spec), report) for spec, report in pairs]
    for i, (spec, report) in enumerate(pairs):
        for r in report["checks"]:
            cell = r["check"] in CELL_SCOPE and r["status"] == checks.VERIFIED
            if cell and _harten_form(r):
                # TVD itself; and the cells too where that certificate also holds, since only they give
                # the maximum-principle row a Lean label (HARTEN_FORM_CLAIMS)
                jobs = [(harten_obligations, LEAN)] + ([(cell_obligations, LEAN_CELLS)] if "cells" in r["witness"] else [])
            elif cell:
                jobs = [(cell_obligations, LEAN_CELLS)]
            elif r["check"] in SCOPE and r["status"] in (checks.VERIFIED, checks.REFUTED):
                jobs = [(obligations, LEAN)]
            elif r["check"] in REF_SCOPE and r["status"] == checks.REFUTED:
                jobs = [(refutation_obligations, LEAN)]
            elif r["check"] in CLASS_SCOPE and r["status"] == checks.VERIFIED:
                jobs = [(class_obligations, LEAN)]
            elif r["check"] == "monotonicity_sharp" and r["status"] == checks.VERIFIED:
                jobs = [(sharp_obligations, LEAN)]
            else:
                continue
            r.pop("lean", None)
            for make, label in jobs:
                try:
                    obs = make(spec, r, f"s{i}", planner)
                except (Unsupported, checks.NotLinear, P.Undecided, KeyError, ValueError) as ex:
                    r["lean"] = f"{r['lean']}; not stated: {ex}" if r.get("lean") else f"not stated: {ex}"
                    continue
                items += obs
                owner.append((spec, r, [n for n, _, _ in obs], label, make is harten_obligations))
    # one file for the whole run; the limit grows with it (about 1 s per theorem when warm, 1.4 s on the first run
    # after a build, more under load: README, costs of a full pass)
    timeout = timeout or 600 + 10 * len(items)
    # heartbeats count per declaration; a TVD proof through Harten's lemma splits every limiter fact into
    # its sign cases (superbee: ten facts of nine square roots each), so the cap is 4M rather than 1M
    results = lean_backend.check_batch(items, preamble=PREAMBLE, timeout=timeout,
                                       module="PhysVerify.Scheme", opens="PhysVerify PhysVerify.Scheme") if items else {}
    stated = {n: s for n, s, _ in items}
    for spec, r, names, label, tvd_only in owner:
        ok = names and all(results[n].ok for n in names)
        what = ("TVD through Harten's lemma: " if tvd_only else "cells: ") if _harten_form(r) else ""
        msg = what + (f"{len(names)} theorems accepted" if ok else "not proven: " + ", ".join(n for n in names if not results[n].ok))
        r["lean"] = f"{r['lean']}; {msg}" if what and r.get("lean") else msg
        if r["check"] == "positivity" and names:
            # the statement Lean was given, read back by a parser that shares nothing with positivity_statement,
            # must say what the spec claims (range, nu = a*lam, lam > 0, negated or not); else no upgrade
            said, differs = lean_readback.positivity_disagreement(spec, r["status"] == checks.REFUTED, stated[names[0]])
            if differs:
                note = f"{lean_readback.DISAGREES}: {differs}; the guarantee is not upgraded"
                r["lean"] = f"{r['lean']}; {note}"
                r["detail"] = f"{r['detail']}; {note}" if r.get("detail") else note
                continue
            if ok:
                r["claim"] = checks.positivity_claim(said["lo"], said["hi"])      # the bounds Lean was given
                r["read_back"] = lean_readback.positivity_line(said, names[0])
        if not ok:
            continue
        if not tvd_only and _harten_form(r):
            r["cells_guarantee"] = label                 # used where the TVD theorem does not reach
        if tvd_only:
            r["lean_claims"] = HARTEN_FORM_CLAIMS
        if tvd_only or not r["guarantee"].startswith("proven (Lean"):
            # keep a check's own caveat (the entropy check's "semi-discrete inequality only")
            r["guarantee"] = label + r["guarantee"][len(checks.EXACT):] if r["guarantee"].startswith(checks.EXACT) else label
    for _, report in pairs:
        relabel_claims(report)
    return results


def verdict_label(labels: list[str]) -> str | None:
    """The Lean guarantee of a verdict whose checks carry `labels`, or None unless every one is a Lean
    label: the weaker label if any of them is per cell, then the caveats of all of them."""
    from . import claims as C
    if not labels or not all(x.startswith("proven (Lean") for x in labels):
        return None
    return C.with_caveats(LEAN_CELLS if any(x.startswith(LEAN_CELLS) for x in labels) else LEAN, labels)


def lean_carrier(claim: str, decided_by: list, guarantee_of) -> tuple[str, str] | None:
    """(Lean guarantee, deciding check) for a verdict decided exactly, or None. Each deciding row,
    together with the exact checks it requires, entails the verdict on its own (`claims.judge_one`
    gives VERIFIED or REFUTED as soon as one such row holds), so one deciding check d whose
    `rests_on(claim, [d])` all carry Lean labels earns the verdict a Lean label; the others may stay
    exact Python. Of several such d: the whole-statement label before the per-cell one, then the first
    in `decided_by`. `guarantee_of(check)` is the check's guarantee ("" if it did not run)."""
    from . import claims as C
    best = None
    for d in decided_by:
        label = verdict_label([guarantee_of(c) for c in C.rests_on(claim, [d])])
        if label and (best is None or best[0].startswith(LEAN_CELLS) and not label.startswith(LEAN_CELLS)):
            best = (label, d)
    return best


def relabel_claims(report: dict) -> None:
    """A claim decided exactly gets a Lean guarantee when, for one of its deciding checks, that check
    and the exact checks its row requires all have one (`lean_carrier`); `lean_check` names it. A check
    whose Lean theorem reaches only some claims (`lean_claims`) counts as Lean only for those."""
    from . import claims as C
    by = {r["check"]: r for r in report["checks"]}
    for v in report["claims"]:
        if not v["guarantee"].startswith(C.EXACT):
            continue
        got = lean_carrier(v["claim"], v["decided_by"], lambda c: check_guarantee(by.get(c, {}), v["claim"]))
        if got:
            v["guarantee"], v["lean_check"] = got

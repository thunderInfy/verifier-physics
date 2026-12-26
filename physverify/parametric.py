"""Parametric claims: a claim about every member of a family of specs, which no single spec states.

Usage: python -m physverify.parametric parametric/NAME.json [--json] [--lean]

A claim file (parametric/*.json) names a spec file ("spec", relative to the repository), a claim ("claim", a key
of CHECKS) with its parameter, and a witness family ("witness"). There is one claim so far:

  monotone_cfl_sharp, parameter "above" = c0: no CFL bound c > c0 keeps the update monotone, i.e. for every real
  c > c0 the claim `monotone_under_cfl` with bound c is false. Check `monotonicity_sharp`.

The answer is one row in the format of schemes/checks.py (check, status, guarantee, claim, detail, witness,
assumptions), so it prints and labels like the rows of a scheme's report. With --lean the row's theorems go to
Lean in one file (lean_backend.check_batch, the module and preamble of lean_cert.certify), and a VERIFIED row whose
theorems are all accepted gets the guarantee "proven (Lean)". Lean never changes a status.

Why a module of its own, beside physverify/schemes and not in it. A parametric claim is no claim kind of
physverify/claimkinds.py (the registry is pinned by the reading-policy preregistration), and no spec under
schemes/ states it, so `schemes.check` never runs it and claims.judge gives no named-claim verdict for it.
The statement is written with lean_cert's serializers (`real`, `poly_lean`, `rat`) from the spec's own update,
and the region is checks._monotone_cfl_atoms, so it is the statement a `monotonicity` refutation at a literal
bound gets, with c bound instead. Keeping physverify/schemes unchanged also keeps the Lean key of the measured
store (papers/scheme-claims/measure_lean.KEY_PATHS) unchanged: that store measures the theorems of the spec
reports, and this row is in none of them. Its Lean answer is in its own record (tools/parametric_record.py).
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

from . import lean_backend
from .expr import E, diff, lit, parse, substitute, to_str, var, variables
from .schemes import checks, load, poly as P, render, step_keys
from .schemes.lean_cert import LEAN, PREAMBLE, _with_roots, poly_lean, rat, real
from .schemes.lean_planner import sqrt_proof

ROOT = Path(__file__).resolve().parent.parent
T = "t"        # the family's parameter shifted: c = above + t, and the claim is for every t > 0


# ---------------------------------------------------------------- the check (exact)

def sharp_claim(above) -> str:
    return (f"no CFL bound above {above} keeps H monotone: for every c > {above} there are lam > 0 and stencil states "
            f"s <= s' (each argument), both with lam*|f'(u)| <= c, with H(s') < H(s)")


def monotonicity_sharp(spec: dict, above, family: dict) -> dict:
    """The row of "every bound c > above fails". The witness is a family given as expressions in c (`family`:
    "lam", "before" and "after", the states (um1, u0, up1)); the check trusts nothing in it and decides, exactly,
    for every real t > 0 with c = above + t:
      lam(c) > 0; before <= after in each argument; lam*|f'(u)| <= c at all six values; H(after) < H(before).
    Each of these is a polynomial in t once every |x| = sqrt(x^2) of H (and of the box) is resolved, and |x| is
    resolved by the sign of x on t > 0. The sign test is sufficient, not complete: a polynomial in t whose
    coefficients are all >= 0 is >= 0 on t > 0 (> 0 if one is non-zero), and all <= 0 likewise. Anything else
    (a sign this test cannot fix, a sqrt of no syntactic square, a division by a non-constant) is UNKNOWN, never
    REFUTED: a family that fails says nothing about the claim. That the bound `above` itself keeps H monotone is
    the separate `monotonicity` row of the spec at monotone_cfl = above."""
    claim = sharp_claim(above)
    assumptions = [f"c ranges over all reals > {above} (no upper end)", "lam = dt/dx > 0",
                   "the region of each c is that of `monotonicity`: lam*|f'(u)| <= c at each stencil value"]
    try:
        c0 = Fraction(above)
        if c0 < 0:
            return checks.negative_bound("monotonicity_sharp", claim, "above", c0)
        e = checks.update(spec)
        if checks.stencil_of(variables(e)) != checks.STENCIL:
            raise P.Undecided("only the three-point update (um1, u0, up1) is stated")
        c = E("add", (lit(c0), var(T)))
        at = lambda s: substitute(parse(str(s)), {"c": c})
        lam = at(family["lam"])
        sides = {k: [at(x) for x in family[k]] for k in ("before", "after")}
        if any(len(v) != 3 for v in sides.values()):
            raise P.Undecided("a state of the family is not three values (um1, u0, up1)")
        H = lambda s: _in_t(substitute(e, {**dict(zip(checks.STENCIL, s)), "lam": lam}))
        fp = diff(checks.pde_flux(spec), "u")
        facts = {"lam > 0": _sign_in_t(_in_t(lam), want=1, strict=True)}
        for k, x in enumerate(checks.STENCIL):
            facts[f"{x} before <= {x} after"] = _sign_in_t(_in_t(E("sub", (sides["after"][k], sides["before"][k]))), want=1)
        for side, s in sides.items():
            for x, v in zip(checks.STENCIL, s):
                speed = _in_t(E("mul", (lam, E("sqrt", (E("powi", (substitute(fp, {"u": v}),), q=2),)))))
                facts[f"lam*|f'({x} {side})| <= c"] = _sign_in_t(P.add(_in_t(c), speed, -1), want=1)
        D = P.add(H(sides["after"]), H(sides["before"]), -1)
        facts["H(after) - H(before) < 0"] = _sign_in_t(D, want=-1, strict=True)
    except (P.Undecided, KeyError, TypeError, ValueError, ZeroDivisionError) as ex:
        return checks.result("monotonicity_sharp", checks.UNKNOWN, claim, f"the family is not certified: {ex}",
                             assumptions=assumptions)
    bad = [k for k, ok in facts.items() if not ok]
    wit = {"above": str(c0), "family (in c)": {k: family[k] for k in ("lam", "before", "after")},
           "parameter": f"c = {c0} + {T}, {T} > 0",
           "H(after) - H(before) in t": P.show(D),
           "facts (each a polynomial in t of one sign on t > 0)": sorted(facts)}
    if bad:
        return checks.result("monotonicity_sharp", checks.UNKNOWN, claim,
                             f"the sign test does not certify {bad} on t > 0", wit, assumptions)
    return checks.result("monotonicity_sharp", checks.VERIFIED, claim,
                         f"for every c > {c0} the family gives lam > 0 and states before <= after in the CFL box of c "
                         f"with H(after) - H(before) = {P.show(D)} < 0, t = c - {c0} (exact, as polynomials in t)",
                         wit, assumptions)


def _in_t(e: E) -> P.Poly:
    """e as a polynomial in t alone; each sqrt(x^2) is |x|, resolved by the sign of x on t > 0."""
    def hook(node, rec):
        arg = node.args[0]
        if arg.kind != "powi" or arg.q != 2:
            raise P.Undecided(f"sqrt of {to_str(arg)}, which is not written as a square")
        x = rec(arg.args[0])
        if _sign_in_t(x, want=1):
            return x
        if _sign_in_t(x, want=-1):
            return P.scale(x, -1)
        raise P.Undecided(f"the sign of {P.show(x)} on t > 0 is not fixed by its coefficients")
    p = P.from_expr(e, sqrt_hook=hook)
    if P.variables(p) - {T} or any(a[0] != "v" or k < 0 for m in p for a, k in m):
        raise P.Undecided(f"{P.show(p)} is not a polynomial in {T}")
    return p


def _sign_in_t(p: P.Poly, want: int, strict: bool = False) -> bool:
    """want * p >= 0 (> 0 if strict) for every t > 0, by the signs of the coefficients of p in t."""
    return all(want * q >= 0 for q in p.values()) and (not strict or any(q != 0 for q in p.values()))


CHECKS = {"monotone_cfl_sharp": monotonicity_sharp}      # parametric claim -> its check


def check(record: dict) -> tuple[dict, dict]:
    """(spec, report) of a claim file: the report has the one row and no named claims."""
    if record.get("claim") not in CHECKS:
        raise ValueError(f"unknown parametric claim {record.get('claim')!r}; known: {sorted(CHECKS)}")
    spec = load(ROOT / record["spec"])
    if unread := step_keys.unread_step(spec):
        return spec, {"checks": [checks.result(record["claim"], checks.UNKNOWN, record["claim"], step_keys.why(unread))],
                      "claims": []}
    return spec, {"checks": [CHECKS[record["claim"]](spec, record["above"], record["witness"])], "claims": []}


# ---------------------------------------------------------------- the Lean statement (trusted) and its proof (planner)

def sharp_statement(spec: dict, above) -> tuple[str, str, list]:
    """(statement, sqrt prefix, sqrt arguments): for every real c > above, the negation of the statement a
    `monotonicity` refutation at bound c gets (lean_cert.refutation_obligations), with c a bound variable instead
    of a literal. The region's atoms are checks._monotone_cfl_atoms at c = 0, c added."""
    e, roots = checks.update(spec), []
    atoms = checks._monotone_cfl_atoms(spec, Fraction(0))[:2]                  # -lam*f'(um1), +lam*f'(um1)
    C = " ∧ ".join(f"0 ≤ c + {poly_lean(a, {'lam': 'lam', 'um1': 'x'})}" for a in atoms)
    H = real(e, {x: x for x in ("um1", "u0", "up1", "lam")}, {"lam"}, roots)
    stmt = (f"∀ c : ℝ, {rat(above)} < c → ¬ (∀ lam : ℝ, 0 < lam → PhysVerify.Scheme.MonotoneOn3 "
            f"(fun x : ℝ => {C}) (fun um1 u0 up1 : ℝ => {H}))")
    return stmt, "∀ lam : ℝ, 0 < lam → ∀ um1 u0 up1 : ℝ, ", roots


def obligations(spec: dict, r: dict, tag: str = "s0") -> list[tuple[str, str, str]]:
    """(name, statement, proof) of a VERIFIED `monotonicity_sharp` row, and its sqrt side theorem (every sqrt
    argument of H is >= 0, so Lean's sqrt of a negative number plays no part)."""
    stmt, prefix, roots = sharp_statement(spec, Fraction(r["witness"]["above"]))
    return [(n, s, sqrt_proof(None, len(dict.fromkeys(roots))) if n.endswith("_sqrt") else sharp_proof(r))
            for n, s in _with_roots(f"{tag}_monotonicity_sharp", stmt, roots, prefix)]


def certify(spec: dict, report: dict, timeout: int = 1200) -> dict:
    """Kernel-check the row's theorems in one Lean file; upgrade a VERIFIED row to "proven (Lean)" only if every
    one is accepted. Returns {theorem: LeanResult}."""
    r = report["checks"][0]
    if r["status"] != checks.VERIFIED:
        return {}
    items = obligations(spec, r)
    results = lean_backend.check_batch(items, preamble=PREAMBLE, timeout=timeout,
                                       module="PhysVerify.Scheme", opens="PhysVerify PhysVerify.Scheme")
    names = [n for n, _, _ in items]
    ok = all(results[n].ok for n in names)
    r["lean"] = f"{len(names)} theorems accepted" if ok else "not proven: " + ", ".join(n for n in names if not results[n].ok)
    if ok:
        r["guarantee"] = LEAN
    return results


def sharp_proof(r: dict) -> str:
    """Planner (untrusted; a wrong proof only makes Lean reject the theorem). Put the row's family (Lean terms in
    c) into the hypothesis, prove the region and order facts by nlinarith from c > above, turn each sqrt(x^2)
    into |x| = max x (-x) and split every case (split_ifs; the branches whose conditions contradict c > above
    close by linarith), and close the others with the powers of c - above that H(after) - H(before) has in t
    (all its coefficients are <= 0, so their positivity contradicts H(before) <= H(after)). Not syntax-directed:
    the case split needs no sign of any term from Python. `simp` with nlinarith as discharger made no progress on
    lean-build (2026-12-11), hence the split (about 90 s for the Rusanov family there)."""
    w = r["witness"]
    fam, c0 = w["family (in c)"], Fraction(w["above"])
    term = lambda s: real(parse(str(s)), {"c": "c"}, set(), [])
    vals = " ".join(term(x) for x in fam["before"] + fam["after"])
    degrees = sorted({dict(m).get(("v", T), 0) for m in P.from_expr(parse(w["H(after) - H(before) in t"]))})
    hints = ", ".join(["hc"] + [f"pow_pos ht {k}" for k in degrees])
    fact = "(by nlinarith [hc])"
    box = "(by refine ⟨?_, ?_⟩ <;> nlinarith [hc])"
    return (f"intro c hc h\nhave ht : 0 < c - {rat(c0)} := sub_pos.mpr hc\n"
            f"have := h {term(fam['lam'])} {fact} {vals} " + " ".join([box] * 6 + [fact] * 3) + "\n"
            "beta_reduce at this\nsimp only [Real.sqrt_sq_eq_abs] at this\n"
            "simp only [abs_eq_max_neg, max_def] at this\n"
            f"split_ifs at this <;> first | linarith | nlinarith [{hints}]")


def main(argv: list[str]) -> int:
    paths = [a for a in argv if not a.startswith("--")]
    if not paths:
        print(__doc__)
        return 2
    for path in paths:
        spec, report = check(json.loads(Path(path).read_text()))
        if "--lean" in argv:
            certify(spec, report)
        print(json.dumps({"scheme": spec["name"], **report}, indent=1) if "--json" in argv else render(spec, report))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

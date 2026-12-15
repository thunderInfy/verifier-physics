"""The reference statement of every unit, and the Lean sanity run that checks them.

Usage:
  uv run python research/next-paper/seeded-referee/harness/reference.py              # write data/references.json
  uv run python research/next-paper/seeded-referee/harness/reference.py --check      # exit 1 if it would differ
  uv run python research/next-paper/seeded-referee/harness/reference.py --sanity [--heartbeats N]
                                                                                   # one Lean batch -> data/sanity.json

The reference of a unit is the statement the store holds for it (`store_units.py`: what lean_cert.py, or
tools/sign_cover.py for the local-maximum-principle and monotone units, writes), with one change: where the claim is
read on a closed range of nu (RANGE: positivity, TVD and the two limiter refutations, `positive_cfl` / `tvd_cfl`),
the hypothesis `0 < lam` is dropped (the spec format: "every real nu with lo <= nu <= hi; lam > 0 is not assumed";
"nu = 0 belongs to a range that contains it"). The remaining hypotheses must be exactly lo <= a*lam <= hi for the
spec's lo, hi and a: `range_check` tests it at the endpoints, at nu = 0 and just outside.

Pole reference = literal R2 (v3). Nothing else is changed: where the update divides by lam (lam_pole), the
reference keeps H exactly as the store writes it, so at lam = 0 it states the predicate of Lean's junk value of H
(x/0 = 0; for these units H(0) = w 2). Such units carry the flag `pole` (the update divides by lam and the range
contains nu = 0); the flag changes no text. (Up to v2 the reference wrote H in its cancelled normal form H' here; that
rewrite is gone: PREREG-S R2 says "delete `0 < lam →` and add nothing", and R5's pole rule is what handles lam = 0.)

Sanity (one batch): for each unit, `S → R` where S is the statement Lean accepted for it (the store record, checked
by sha when store_units.py recovered the text) and R the reference. Proofs: R = S by `id`; a positivity reference
directly (non-negative weights of the update, so S is not needed); a TVD reference of a linear three-point update
directly (Harten's form with constant-in-w C, D); for a pole unit both by cases lam = 0 (H(0) = w 2: weights 0 0 1 0
0, or C = D = 0) and lam ≠ 0 (the same weights, the identity by field_simp); a nonlinear TVD reference by cases on the
sign of lam (lam > 0 from S, lam = 0 because H(0) = u0 identically); a negated reference by weakening S. A unit whose
proof fails is reported, not patched.
"""

from __future__ import annotations

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import leanrun  # noqa: E402
import leanterm as T  # noqa: E402
import store_units as SU  # noqa: E402
import structure as S  # noqa: E402

ROOT = SU.ROOT
DATA = SU.FW_HARNESS / "data"           # the frozen fresh-writer/ tree's data, read only (--check, or --out elsewhere)
REFS = DATA / "references.json"
SANITY = DATA / "sanity.json"
RANGE = {"positivity": "positive_cfl", "tvd_harten": "tvd_cfl", "tv_increase": "tvd_cfl",
         "max_principle_violation": "tvd_cfl"}
ZERO_LT_LAM = ("bin", "<", ("num", "0"), ("id", "lam"))
STENCIL = ("um2", "um1", "u0", "up1", "up2")
FUN_W = "(fun w : Fin 5 → ℝ => "


def units() -> list[dict]:
    return json.loads(SU.OUT.read_text())["units"]


def specs(us: list[dict]) -> dict:
    from physverify.schemes import exact_numbers
    got = SU.B.sign_cover().unit_specs({u["uid"] for u in us})
    return {k: exact_numbers(v) for k, v in got.items()}


def range_of(spec: dict, check: str) -> tuple[Fraction, Fraction, Fraction]:
    from physverify.schemes import checks, limiters
    lo, hi = (Fraction(x) for x in spec["claims"][RANGE[check]])
    a = checks.linear_coefficients(spec)[0] if check == "positivity" else limiters._advection(spec)
    return lo, hi, Fraction(a)


def range_check(hyps: list, lo: Fraction, hi: Fraction, a: Fraction) -> list[str]:
    """The hypotheses must hold exactly when lo <= a*lam <= hi: tested at lam for nu at the endpoints, 0, and
    nu just outside."""
    bad = []
    for nu in (lo, hi, Fraction(0), lo - Fraction(1, 1000), hi + Fraction(1, 1000), (lo + hi) / 2):
        lam = nu / a
        want = lo <= nu <= hi
        got = all(T.ev(h, {"lam": lam}) for h in hyps)
        if got != want:
            bad.append(f"at nu = {nu}: hypotheses {got}, claimed range {want}")
    return bad


def span(text: str, start: int) -> int:
    """The index just past the parenthesised group that opens at text[start]."""
    depth = 0
    for i in range(start, len(text)):
        depth += text[i] == "("
        depth -= text[i] == ")"
        if depth == 0:
            return i + 1
    raise ValueError("unbalanced")


def update_poly(spec: dict):
    from physverify.schemes import checks, poly as P
    return P.from_expr(checks.update(spec))


def cancelled_h(spec: dict) -> str:
    """H' as Lean text: the normal form of the update, poles cancelled (raises if a negative power of lam stays).
    Not used by the reference since v3; c3.py's pole rows use it to plant the "cancel the pole" mutant."""
    from physverify.schemes import lean_cert
    p = update_poly(spec)
    if any(k < 0 for m in p for _, k in m):
        raise ValueError("the update keeps a negative power after normalization")
    return lean_cert.poly_lean(p, {"lam": "lam", **{x: f"(w {i})" for i, x in enumerate(STENCIL)}})


def weights(spec: dict) -> list[dict] | None:
    """The weight of each stencil value as a polynomial in lam ({monomial: coeff}), or None if the update is not
    linear in the stencil (a constant term, a product of stencil values or a square root)."""
    p = update_poly(spec)
    out = [dict() for _ in STENCIL]
    for m, c in p.items():
        us = [(x, k) for x, k in m if x[0] == "v" and x[1] in STENCIL]
        if len(us) != 1 or us[0][1] != 1 or any(x[0] != "v" for x, _ in m) or any(k < 0 for _, k in m):
            return None
        rest = tuple((x, k) for x, k in m if x != us[0][0])
        out[STENCIL.index(us[0][0][1])][rest] = c
    return out


def poly_text(p: dict) -> str:
    from physverify.schemes import lean_cert
    return lean_cert.poly_lean(p, {"lam": "lam"})


def at_zero(p: dict) -> Fraction:
    return sum((c for m, c in p.items() if not m), Fraction(0))


# ---------------------------------------------------------------- the reference

def reference(u: dict, spec: dict | None) -> dict:
    stmt, check = u["statement"], u["lean_check"]
    sp = S.split(stmt)
    out = {"key": u["key"], "lean_check": check, "claim": u["claim"], "verdict": u["verdict"],
           "source_statement": stmt, "statement": stmt, "changes": [], "flags": [], "problems": []}
    if check not in RANGE or (u["claim"] == "local_max_principle_under_cfl" and check == "tvd_harten"):
        # the local-maximum-principle claim theorems (tools/sign_cover.py): the text at this commit already states
        # the closed range (the fix); their refutations (max_principle_violation, lean_cert) are in RANGE
        return out
    lo, hi, a = range_of(spec, check)
    out["range"], out["a"] = [str(lo), str(hi)], str(a)
    if ZERO_LT_LAM in sp.hyps:
        head = "0 < lam → "
        if stmt.count(head) != 1:
            out["problems"].append(f"`{head}` occurs {stmt.count(head)} times")
            return out
        stmt = stmt.replace(head, "", 1)
        out["changes"].append("dropped the hypothesis 0 < lam (closed range read on nu)")
    rs = S.split(stmt)
    out["problems"] += range_check(rs.hyps, lo, hi, a)
    if SU.B.divides_by_lam(stmt) and lo <= 0 <= hi:
        # literal R2 (v3): H is kept as written; at lam = 0 the reference speaks of Lean's junk value of H
        out["flags"].append("pole")
    out["statement"] = stmt
    return out


def pre_fix_refs(refs: dict) -> None:
    """A pre-fix variant's reference is its unit's reference at this commit (the fixed text)."""
    for k, r in refs.items():
        if k.endswith(" pre-fix"):
            base = refs[k.removesuffix(" pre-fix")]
            r["statement"] = base["statement"]
            r["changes"] = ["the unit's text at this commit (the fix), not the pre-fix text"]


def build() -> dict:
    us = units()
    sp = specs([u for u in us if u["lean_check"] in RANGE])
    refs = {u["key"]: reference(u, sp.get(u["uid"])) for u in us}
    pre_fix_refs(refs)
    return {"store": SU.STORE, "references": refs}


# ---------------------------------------------------------------- sanity: S → R

BOX = "mul_nonneg (sub_nonneg.2 h1) (sub_nonneg.2 h2)"


def _hints(p: dict) -> list[str]:
    """nlinarith hints for one weight on the box: the box product and, for a quadratic, its vertex square."""
    hints = [BOX]
    deg2 = {m: c for m, c in p.items() if m and m[0][1] == 2}
    deg1 = sum((c for m, c in p.items() if m and m[0][1] == 1), Fraction(0))
    if deg2:
        c2 = next(iter(deg2.values()))
        v = -deg1 / (2 * c2)
        hints.append(f"sq_nonneg (lam - {T.pr(T.num(v))})")
    return hints


ID_EQ = "first | ring1 | (simp; done) | (norm_num; done)"
# a pole unit at lam = 0: H is Lean's junk value w 2 (h_at_zero_is_u0 checks it before this is used)
ZERO_NONNEG = ("exact nonnegComb_of 0 0 1 0 0 (le_refl 0) (le_refl 0) zero_le_one (le_refl 0) (le_refl 0) "
               f"(fun w => by beta_reduce; {ID_EQ})")
ZERO_TVD = ("exact tvd_of_incremental _ (fun _ _ _ _ _ => 0) (fun _ _ _ _ _ => 0) "
            f"(fun w => by beta_reduce; {ID_EQ}) (fun _ _ _ _ _ => le_refl 0) (fun _ _ _ _ _ => le_refl 0) "
            "(fun _ _ _ _ _ _ => by norm_num)")


def _pole_cases(zero: str, nonzero: list[str]) -> list[str]:
    """Tactic lines after `intro _ lam h1 h2`: lam = 0 by `zero`, lam ≠ 0 (named hne) by `nonzero`."""
    return (["rcases eq_or_ne lam 0 with h0 | hne", "· subst h0", f"  {zero}", "· " + nonzero[0]]
            + ["  " + x for x in nonzero[1:]])


def positivity_proof(spec: dict, pole: bool = False) -> str | None:
    ws = weights(spec)
    if ws is None:
        return None
    lines = [f"refine nonnegComb_of {' '.join(poly_text(w) for w in ws)} ?_ ?_ ?_ ?_ ?_ ?_"]
    for w in ws:
        lines.append(f"· first | (norm_num; done) | linarith | nlinarith [{', '.join(_hints(w))}]")
    lines.append("· intro w; beta_reduce; " + ("field_simp; ring" if pole else "ring"))
    return "\n".join(["intro _ lam h1 h2"] + (_pole_cases(ZERO_NONNEG, lines) if pole else lines))


def tvd_linear_proof(spec: dict, pole: bool = False) -> str | None:
    """TVD of a linear three-point update whose weights sum to 1: Harten's form with C = weight of up1 and D =
    weight of um1 (each constant in w)."""
    ws = weights(spec)
    if ws is None or ws[0] or ws[4]:
        return None
    from physverify.schemes import poly as P
    total = P.add(P.add(ws[1], ws[2]), ws[3])
    if total != P.const(1):
        return None
    C, D = poly_text(ws[3]), poly_text(ws[1])
    hint = ", ".join(_hints(ws[3]) + _hints(ws[1])[1:])
    main = (f"exact tvd_of_incremental _ (fun _ _ _ _ _ => {C}) (fun _ _ _ _ _ => {D}) "
            f"(fun w => by beta_reduce; {'field_simp; ring' if pole else 'ring'}) "
            f"(fun _ _ _ _ _ => by nlinarith [{hint}]) (fun _ _ _ _ _ => by nlinarith [{hint}]) "
            f"(fun _ _ _ _ _ _ => by nlinarith [{hint}])")
    return "\n".join(["intro _ lam h1 h2"] + (_pole_cases(ZERO_TVD, [main]) if pole else [main]))


def h_at_zero_is_u0(ref_stmt: str) -> bool:
    """Whether H(lam = 0) = w 2 at sample stencils (exact; the square roots of the limiters are of squares)."""
    sp = S.split(ref_stmt)
    lam = T.subst(sp.body, {"lam": T.num(0)})
    fn = lam[2][0]
    f = T.ev(fn, {})
    for w in ([0, 1, 3, 2, 5], [1, 0, 2, 7, 4], [3, 3, 1, 0, 2], [Fraction(1, 2), 2, -1, 4, Fraction(-3, 2)]):
        vals = [Fraction(x) for x in w]
        if f(lambda i, v=vals: v[int(i)]) != vals[2]:
            return False
    return True


def tvd_nonlinear_proof() -> str:
    return ("intro hS lam h1 h2\n"
            "rcases lt_trichotomy lam 0 with hn | h0 | hp\n"
            "· exfalso; nlinarith\n"
            "· subst h0\n"
            "  exact tvd_of_incremental _ (fun _ _ _ _ _ => 0) (fun _ _ _ _ _ => 0) "
            "(fun w => by beta_reduce; ring) (fun _ _ _ _ _ => le_refl 0) (fun _ _ _ _ _ => le_refl 0) "
            "(fun _ _ _ _ _ _ => by norm_num)\n"
            "· exact hS lam hp h1 h2")


def negated_proof(ref: dict) -> str:
    """¬(∀ lam, 0 < lam → A → B → P H) → ¬(∀ lam, A → B → P H): S's failing lam is positive (literal R2: the same
    H on both sides, pole or not)."""
    return "intro hS hR\napply hS\nintro lam _ h1 h2\nexact hR lam h1 h2"


def sanity_item(i: int, u: dict, ref: dict, spec: dict | None) -> tuple[tuple | None, str]:
    """((name, statement, proof), how) or (None, why not stated)."""
    s, r = ref["source_statement"], ref["statement"]
    if u.get("variant"):
        return None, "a pre-fix variant: not a reference (its unit's reference is checked)"
    if ref["problems"]:
        return None, "reference has problems: " + "; ".join(ref["problems"])
    name, stmt = f"sanity_{i:03d}", f"({s}) → ({r})"
    if r == s:
        return (name, stmt, "intro h\nexact h"), "R = S"
    neg = S.split(r).neg
    if neg:
        return (name, stmt, negated_proof(ref)), "weakening S (its failing lam is positive)"
    pole = "pole" in ref["flags"]
    if pole and not h_at_zero_is_u0(r):
        return None, "pole unit whose H at lam = 0 (Lean's value) is not u0: no proof written"
    cases = "; cases lam = 0 (H = w 2) and lam ≠ 0" if pole else ""
    if u["lean_check"] == "positivity":
        p = positivity_proof(spec, pole)
        return ((name, stmt, p), "non-negative weights of the update" + cases) if p else (None, "update not linear")
    if u["lean_check"] == "tvd_harten":
        p = tvd_linear_proof(spec, pole)
        if p:
            return (name, stmt, p), "Harten's form of a linear three-point update" + cases
        if pole:
            return None, "nonlinear update with a 1/lam pole: no proof written"
        if not h_at_zero_is_u0(r):
            return None, "H at lam = 0 is not u0: no proof written"
        return (name, stmt, tvd_nonlinear_proof()), "cases on lam: S for lam > 0, H(0) = u0"
    return None, f"no sanity proof for {u['lean_check']}"


def sanity(heartbeats: int, errors: Path) -> dict:
    us = units()
    refs = json.loads(REFS.read_text())["references"]
    sp = specs([u for u in us if u["lean_check"] in RANGE])
    items, how = [], {}
    for i, u in enumerate(us):
        item, why = sanity_item(i, u, refs[u["key"]], sp.get(u["uid"]))
        how[u["key"]] = {"how": why, "theorem": item[0] if item else None}
        if item:
            items.append(item)
    stats: dict = {}
    res = leanrun.run(items, heartbeats=heartbeats, log=errors, stats=stats)
    for k, h in how.items():
        h["accepted"] = res.get(h["theorem"]) if h["theorem"] else None
    return {"store": SU.STORE, "heartbeats": heartbeats, "lean_files": stats["lean_files"], "units": how,
            "summary": {"stated": len(items), "accepted": sum(res.values()),
                        "rejected": sorted(k for k, h in how.items() if h["accepted"] is False),
                        "not_stated": sorted(k for k, h in how.items() if h["theorem"] is None)}}


def dump(o) -> bytes:
    return (json.dumps(o, indent=1, ensure_ascii=False, sort_keys=True) + "\n").encode()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--sanity", action="store_true")
    ap.add_argument("--heartbeats", type=int, default=leanrun.HEARTBEATS)
    ap.add_argument("--out", type=Path, default=SANITY)
    a = ap.parse_args(argv)
    if a.sanity:
        if SU.refuse_frozen(a.out):
            return 1
        out = sanity(a.heartbeats, a.out.with_name(a.out.stem + "-errors.json"))
        a.out.write_bytes(dump(out))
        s = out["summary"]
        print(f"sanity: {s['accepted']} of {s['stated']} accepted; rejected {s['rejected']}; not stated "
              f"{len(s['not_stated'])}")
        return 0 if not s["rejected"] else 1
    data = dump(build())
    if a.check:
        same = REFS.is_file() and REFS.read_bytes() == data
        print("ok" if same else f"differs: {REFS.relative_to(ROOT)}")
        return 0 if same else 1
    if SU.refuse_frozen(REFS):
        return 1
    REFS.write_bytes(data)
    refs = json.loads(data)["references"]
    changed = sorted(k for k, r in refs.items() if r["changes"])
    print(f"wrote {REFS.relative_to(ROOT)}: {len(refs)} units, {len(changed)} changed, "
          f"{sum('pole' in r['flags'] for r in refs.values())} pole, "
          f"{sum(bool(r['problems']) for r in refs.values())} with problems")
    for k in changed:
        print("  changed:", k, refs[k]["flags"])
    for k, r in refs.items():
        for p in r["problems"]:
            print("  PROBLEM:", k, p)
    return 0


if __name__ == "__main__":
    sys.exit(main())

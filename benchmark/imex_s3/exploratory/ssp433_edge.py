"""Exploratory, written after ladder run 1; not a rung, not a verdict. Reading (a) for SSP433 (#41, #77) stays UNKNOWN.
Checks in exact rational arithmetic where the root of SSP433's kept system lies relative to the L2 box.

    uv run python benchmark/imex_s3/exploratory/ssp433_edge.py            # writes ssp433_edge_out.md
    uv run python benchmark/imex_s3/exploratory/ssp433_edge.py --check    # exit 1 if the committed output differs

What it reads (no number is typed here): from benchmark/imex_s3/out/LADDER_run1.json (RUN1), the L2 certificate of
each SSP433 key: the fixed α, X, K, mid, f_mid, the kept and dependent conditions, and the tied input. The residual
polynomials are built by the ladder's own code: benchmark/imex_s3/ladder.py `_system` on the key's entry of
benchmark/imex_s3/out/LADDER_PLAN.json (PLAN), which calls ladder_plan.problem -> physverify.imex_box.LitProblem and
checks the sha256 of the canonical residual polynomials against the plan. physverify is not changed.

What it asserts, all with Fractions and `==` (no float anywhere in a check):
  - the certificate's tied input equals the plan's view, and the kept residuals at mid equal f_mid;
  - at the fixed α each kept residual is affine in (β, η): every monomial has degree <= 1 in (β, η) jointly, and
    the mixed second difference over {0, 1}^2 is 0;
  - det of the 2x2 Jacobian != 0, so the kept system has exactly one root (β_root, η_root);
  - η_root == lower end of X_η, η_root == (1 - 2α)/4, β_root == α/4 strictly inside X_β;
  - K_η lower end < X_η lower end (the exact undershoot is recorded);
  - every order condition of the key (all conditions the ladder lists, kept and dependent, on the tied system) is
    exactly 0 at (α, β_root, η_root), and that point is in the closed box: α at its printed value and (β, η) in X.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S3 = HERE.parent
RUN1 = S3 / "out" / "LADDER_run1.json"
PLAN = S3 / "out" / "LADDER_PLAN.json"
OUT_MD = HERE / "ssp433_edge_out.md"
SCHEME = "SSP433"
LABEL = "EXPLORATORY (after ladder run 1): not a rung, not a verdict; reading (a) for SSP433 stays UNKNOWN"


def _load_ladder():
    """benchmark/imex_s3/ladder.py by path, under a unique name (benchmark/ikraw/ladder.py is also 'ladder')."""
    name = "imex_s3_ladder"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, S3 / "ladder.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _iv(pair) -> tuple[Fraction, Fraction]:
    return Fraction(pair[0]), Fraction(pair[1])


def check_key(cert: dict, pk: dict) -> dict:
    """All exact assertions for one key; returns the facts as exact strings."""
    ladder = _load_ladder()
    rk_box = sys.modules["physverify.rk_box"]
    assert cert["input"] == pk["view"], "certificate input is not the plan's tied view"
    prob, labels, polys = ladder._system(pk)          # the ladder's own system builder (plan sha checked inside)
    assert labels == cert["conditions"]
    names = list(prob.names)
    assert sorted(cert["fixed"]) == ["α"] and cert["free"] == ["β", "η"]
    ia, ib, ih = names.index("α"), names.index("β"), names.index("η")
    alpha = Fraction(cert["fixed"]["α"])
    X = {v: _iv(cert["X"][v]) for v in ("β", "η")}
    K = {v: _iv(cert["K"][v]) for v in ("β", "η")}
    mid = {v: Fraction(cert["mid"][v]) for v in ("β", "η")}
    kept = [polys[labels.index(lab)] for lab in cert["kept"]]
    assert len(kept) == 2

    def at(b, h):
        x = [Fraction(0)] * len(names)
        x[ia], x[ib], x[ih] = alpha, b, h
        return x

    # kept residuals at the certificate midpoint equal f_mid
    f_mid = [rk_box._peval(P, at(mid["β"], mid["η"])) for P in kept]
    assert f_mid == [Fraction(s) for s in cert["f_mid"]]

    # affine in (β, η) at fixed α: structurally, and by the mixed second difference
    for P in kept:
        for mono in P:
            assert sum(e for i, e in mono if i in (ib, ih)) <= 1, "kept residual not affine in (β, η)"
    r = {(b, h): [rk_box._peval(P, at(Fraction(b), Fraction(h))) for P in kept] for b in (0, 1) for h in (0, 1)}
    mixed = [r[1, 1][k] - r[1, 0][k] - r[0, 1][k] + r[0, 0][k] for k in range(2)]
    assert mixed == [0, 0]
    J = [[r[1, 0][k] - r[0, 0][k], r[0, 1][k] - r[0, 0][k]] for k in range(2)]
    det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
    assert det != 0
    rhs = [-r[0, 0][0], -r[0, 0][1]]
    b_root = (rhs[0] * J[1][1] - J[0][1] * rhs[1]) / det
    h_root = (J[0][0] * rhs[1] - J[1][0] * rhs[0]) / det
    assert [rk_box._peval(P, at(b_root, h_root)) for P in kept] == [0, 0]

    # position against the L2 box
    assert h_root == X["η"][0]
    assert h_root == (1 - 2 * alpha) / 4
    assert b_root == alpha / 4
    assert X["β"][0] < b_root < X["β"][1]
    assert K["η"][0] < X["η"][0]
    undershoot = X["η"][0] - K["η"][0]

    # every order condition of the key (kept and dependent, tied system) vanishes at the point
    point = at(b_root, h_root)
    res = {lab: rk_box._peval(P, point) for lab, P in zip(labels, polys)}
    assert all(v == 0 for v in res.values()), {k: str(v) for k, v in res.items() if v != 0}
    dep = [d["condition"] for d in cert["dependent"]]
    assert sorted(cert["kept"] + dep) == sorted(labels)

    # the point is in the closed printed box: α at its printed value (its box centre), (β, η) in the closed X
    var = {v["name"]: v for v in pk["variables"]}
    a_half = Fraction(var["α"]["half_width"])
    assert alpha == prob.center[ia]
    assert prob.center[ia] - a_half <= alpha <= prob.center[ia] + a_half
    assert X["β"][0] <= b_root <= X["β"][1] and X["η"][0] <= h_root <= X["η"][1]

    s = str
    return {"key": cert["key"], "alpha": s(alpha), "kept": cert["kept"],
            "jacobian": [[s(v) for v in row] for row in J], "det": s(det), "mixed_second_difference": [s(v) for v in mixed],
            "f_mid": [s(v) for v in f_mid], "beta_root": s(b_root), "eta_root": s(h_root),
            "one_minus_2alpha_over_4": s((1 - 2 * alpha) / 4),
            "X_beta": [s(v) for v in X["β"]], "X_eta": [s(v) for v in X["η"]],
            "beta_root_minus_mid": s(b_root - mid["β"]), "eta_root_minus_X_eta_lower": s(h_root - X["η"][0]),
            "K_eta_lower": s(K["η"][0]), "K_eta_undershoot_below_X_eta_lower": s(undershoot),
            "conditions_checked": len(labels), "kept_count": len(cert["kept"]), "dependent_count": len(dep),
            "all_conditions_zero_at_point": True, "point_in_closed_box": True}


def compute() -> dict:
    run = json.loads(RUN1.read_text(encoding="utf-8"))
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    pks = {k["key"]: k for k in plan["keys"]}
    keys = [k for k in run["keys"] if k["scheme"] == SCHEME]
    assert len(keys) == 2
    facts = [check_key(k["rungs"]["L2"]["certificate"], pks[k["key"]]) for k in keys]
    return {"label": LABEL,
            "sha256": {str(RUN1.relative_to(ROOT)): _sha(RUN1), str(PLAN.relative_to(ROOT)): _sha(PLAN),
                       str(Path(__file__).resolve().relative_to(ROOT)): _sha(Path(__file__).resolve())},
            "keys": facts}


def render(out: dict) -> str:
    L = [f"# SSP433 boundary root ({out['label']})", "",
         "Generated by `benchmark/imex_s3/exploratory/ssp433_edge.py` (exact rational arithmetic, Python `fractions`; "
         "every statement below is an `==` / `<` assertion that passed). Residuals from the ladder's own code "
         "(`ladder.py` `_system` on the PLAN entry of the key).", "", "sha256 of the inputs and the script:", ""]
    L += [f"- `{p}`: `{h}`" for p, h in out["sha256"].items()]
    for f in out["keys"]:
        L += ["", f"## {f['key']}", "",
              f"- fixed α = {f['alpha']}; kept conditions {', '.join(f['kept'])}",
              f"- kept residuals at the certificate midpoint = f_mid = [{', '.join(f['f_mid'])}]",
              f"- affine in (β, η) at fixed α; mixed second difference = [{', '.join(f['mixed_second_difference'])}]",
              f"- Jacobian [[{', '.join(f['jacobian'][0])}], [{', '.join(f['jacobian'][1])}]], det = {f['det']} (!= 0)",
              f"- unique root: β = {f['beta_root']}, η = {f['eta_root']}",
              f"- β_root == α/4; η_root == (1 - 2α)/4 = {f['one_minus_2alpha_over_4']}",
              f"- X_η = [{', '.join(f['X_eta'])}]; η_root - lower end = {f['eta_root_minus_X_eta_lower']} "
              "(the root is the lower edge)",
              f"- X_β = [{', '.join(f['X_beta'])}]; β_root strictly inside, β_root - mid = {f['beta_root_minus_mid']}",
              f"- K_η lower end = {f['K_eta_lower']}; below the lower end of X_η by "
              f"{f['K_eta_undershoot_below_X_eta_lower']}",
              f"- all {f['conditions_checked']} order conditions of the key ({f['kept_count']} kept, "
              f"{f['dependent_count']} dependent) are exactly 0 at (α, β_root, η_root); the point is in the closed "
              "printed box (α at its printed value, (β, η) in the closed X)"]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    text = render(compute())
    if a.check:
        ok = OUT_MD.read_text(encoding="utf-8") == text
        print("ok" if ok else "differs")
        return 0 if ok else 1
    OUT_MD.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())

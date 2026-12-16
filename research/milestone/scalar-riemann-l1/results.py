"""Regenerate the tables of RESULTS.md (between the tables markers) from the twin specs in specs/.

    uv run python research/milestone/scalar-riemann-l1/results.py          # rewrite the tables in RESULTS.md
    uv run python research/milestone/scalar-riemann-l1/results.py --check  # exit 1 if they would change

Bands and thresholds are the ones committed in PREREG.md before any run; they are typed here once, as written there.
The verdicts are the ones `physverify.schemes.check` gives on the standard grids (100, 200, 400, 800); the extra
grids 1600 and 3200 are information only and are not used for any band.
"""

from __future__ import annotations

import math
import sys
from fractions import Fraction
from pathlib import Path

from physverify import schemes
from physverify.schemes import checks, scalar_riemann as sr

HERE = Path(__file__).resolve().parent
OUT = HERE / "RESULTS.md"
BEGIN, END = "<!-- tables:begin -->", "<!-- tables:end -->"
GOD, ROE = "burgers-godunov-riemann", "broken-burgers-roe-no-entropy-fix-riemann"
BANDS = {"shock": (0.85, 1.15), "one-sided rarefaction": (0.70, 1.10), "transonic rarefaction": (0.70, 1.10)}
FLOOR, SETTLE = 0.05, 0.10                    # negative case: L1 above FLOOR, |e800 - e400| < SETTLE*e800
EXTRA = (1600, 3200)


def runs(spec: dict, case: dict, lam: Fraction, grids) -> list[dict]:
    H = checks.update(spec)
    x0 = Fraction(spec["claims"]["riemann"]["x0"])
    uL, uR, T = (Fraction(case[k]) for k in ("uL", "uR", "T"))
    out = []
    for n in grids:
        cert = sr.certificate(n, x0, T, lam, sr.radius(H))
        assert cert["ok"], cert["why"]
        r = sr.run(H, uL, uR, x0, T, cert)
        assert r["ends_exact"] and r["finite"], n
        out.append(r)
    return out


def order(a: dict, b: dict) -> float:
    return math.log(a["L1"] / b["L1"]) / math.log(b["N"] / a["N"])


def table(rows: list[dict]) -> list[str]:
    out = ["| N | steps | dt/dx used | L1 error | observed order | max CFL |", "|---|---|---|---|---|---|"]
    prev = None
    for r in rows:
        o = "" if prev is None else f"{order(prev, r):.3f}"
        extra = " (information)" if r["N"] in EXTRA else ""
        out.append(f"| {r['N']}{extra} | {r['steps']} | {r['lam_used']} = {float(r['lam_used']):.6f} | "
                   f"{r['L1']:.6e} | {o} | {r['cfl']:.4f} |")
        prev = r
    return out


def tables() -> str:
    lines = []
    reports = {}
    for name in (GOD, ROE):
        spec = schemes.load(HERE / "specs" / f"{name}.json")
        reports[name] = rep = schemes.check(spec)
        (row,) = [r for r in rep["checks"] if r["check"] == "riemann_l1"]
        (claim,) = [v for v in rep["claims"] if v["claim"] == "converges_to_riemann_solution"]
        lines += [f"### `specs/{name}.json`", "",
                  f"riemann_l1: **{row['status']}**; claim `converges_to_riemann_solution`: **{claim['verdict']}** "
                  f"(guarantee: {row['guarantee']}).", ""]
        c = spec["claims"]["riemann"]
        for case in c["cases"]:
            for lam in (Fraction(v) for v in c["lams"]):
                rows = runs(spec, case, lam, sr.GRIDS + EXTRA)
                p = order(rows[2], rows[3])                       # N = 400 -> 800, the preregistered pair
                lines += [f"#### {case['name']} (uL, uR) = ({case['uL']}, {case['uR']}), T = {case['T']}, "
                          f"dt/dx = {lam}", ""] + table(rows) + [""]
                if name == GOD:
                    lo, hi = BANDS[case["name"]]
                    hit = lo <= p <= hi
                    lines += [f"Order 400 -> 800: {p:.3f}; preregistered band [{lo:.2f}, {hi:.2f}]: "
                              f"**{'in band' if hit else 'MISS'}**.", ""]
                else:
                    e1, e2 = rows[2]["L1"], rows[3]["L1"]
                    settled, above = abs(e2 - e1) < SETTLE * e2, min(e1, e2) > FLOOR
                    lines += [f"L1(400) = {e1:.4f}, L1(800) = {e2:.4f}: |difference| / L1(800) = "
                              f"{abs(e2 - e1) / e2:.3f} (threshold < {SETTLE}): **{'met' if settled else 'NOT met'}**; "
                              f"both above the floor {FLOOR}: **{'met' if above else 'NOT met'}**. "
                              f"Expected level T = {case['T']} = {float(Fraction(case['T'])):.4f}.", ""]
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    text = OUT.read_text() if OUT.exists() else f"{BEGIN}\n{END}\n"
    head, rest = text.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{BEGIN}\n{tables()}{END}{tail}"
    if "--check" in sys.argv:
        return 0 if new == text else 1
    OUT.write_text(new)
    return 0


if __name__ == "__main__":
    sys.exit(main())

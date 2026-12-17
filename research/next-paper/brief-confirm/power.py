"""Power of the confirmatory brief-reading study by simulation (PREREG.md section 6; POWER.md is its output).

    uv run python -I research/next-paper/brief-confirm/power.py            # prints POWER.md's text
    uv run python -I research/next-paper/brief-confirm/power.py --write    # writes POWER.md

Model. An item's flag in one run is Bernoulli(logistic(a_arm + u_bundle + e_item)) with u_bundle ~ N(0, SIGMA_BUNDLE)
and e_item ~ N(0, SIGMA_ITEM), both shared by the two arms and the three runs (a bundle and an item are the same
material under either brief); runs are independent given them. The arm intercepts a_arm are set so the marginal rate
(over u and e) equals the pilot rate below. The unit is the bundle: its rate in an arm is the mean over its items and
its K runs. P1 = one-sided exact sign test on the per-bundle N-catch differences (v2 - current), ties dropped, alpha
0.025. P2 = the one-sided 97.5% upper bound on the mean per-bundle mismatch difference on faithful negated items
must be <= 0.10; the bound is the t bound unless its simulated error at a true difference of 0.10 is above 0.03
(then the next method in P2_METHODS whose error is <= 0.03; none -> no study until the team names one).

Deterministic: one numpy PCG64 stream per (scenario, size), seeded from SEED and the scenario's name.
"""
from __future__ import annotations

import argparse
import hashlib
import math
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent

SEED = "brief-confirm-2026-12-17"
SIMS = 4000
K_RUNS = 3
ALPHA = 0.025
P2_MARGIN = 0.10
P2_SIZE_LIMIT = 0.03
SIGMA_BUNDLE = 0.5            # named per-bundle random effect (logit scale)
SIGMA_ITEM = 1.0              # per-item random effect (logit scale)
# Pilot rates (brief-reading PILOT.md; counts with 0.5 added to an empty cell so a logit exists).
RATES = {
    "N_current": 4.5 / 16,      # N plants caught under the current brief
    "N_v2": 15.5 / 16,          # under v2
    "neg_current": 0.5 / 25,    # faithful negated items flagged, current (0 of 25 in the pilot)
    "neg_v2": 2 / 25,           # faithful negated items flagged, v2
}
GRID = (4, 5, 6, 7, 8, 10, 12, 14, 16, 20)       # bundles
N_PER_BUNDLE = 24 / 5                            # N plants (and faithful negated items) per bundle, about
P2_METHODS = ("t", "cp-runs", "cp-any")


# ---------------------------------------------------------------- small exact tools (no scipy)

def t_cdf(x: float, df: int) -> float:
    """Student t cdf by Simpson's rule on the density (x >= 0); accurate to ~1e-9 for the df used here."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    n = 4000
    h = x / n
    f = [c * (1 + (i * h) ** 2 / df) ** (-(df + 1) / 2) for i in range(n + 1)]
    return 0.5 + h / 3 * (f[0] + f[-1] + 4 * sum(f[1:-1:2]) + 2 * sum(f[2:-1:2]))


def t_quantile(p: float, df: int) -> float:
    lo, hi = 0.0, 200.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_cdf(mid, df) < p else (lo, mid)
    return (lo + hi) / 2


def sign_p(pos: int, n: int) -> float:
    """One-sided exact sign test: P(X >= pos), X ~ Binomial(n, 1/2)."""
    return sum(math.comb(n, x) for x in range(pos, n + 1)) / 2 ** n if n else 1.0


def cp_upper(x: int, n: int, conf: float = 1 - ALPHA) -> float:
    """One-sided Clopper-Pearson upper bound for a binomial proportion (bisection on the binomial cdf)."""
    if x >= n:
        return 1.0
    lo, hi = x / n, 1.0
    for _ in range(80):
        p = (lo + hi) / 2
        cdf = sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(x + 1))
        lo, hi = (p, hi) if cdf > 1 - conf else (lo, p)
    return hi


# ---------------------------------------------------------------- the model

_GH = np.polynomial.hermite_e.hermegauss(80)
SIGMA = math.hypot(SIGMA_BUNDLE, SIGMA_ITEM)


def marginal(a: float) -> float:
    z, w = _GH
    return float(np.sum(w / (1 + np.exp(-(a + SIGMA * z)))) / math.sqrt(2 * math.pi))


def intercept(rate: float) -> float:
    lo, hi = -30.0, 30.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if marginal(mid) < rate else (lo, mid)
    return (lo + hi) / 2


def rng(name: str) -> np.random.Generator:
    return np.random.Generator(np.random.PCG64(int(hashlib.sha256(f"{SEED}\n{name}".encode()).hexdigest()[:16], 16)))


def bundle_rates(g, counts: list[int], a_cur: float, a_v2: float, u: np.ndarray) -> tuple[np.ndarray, np.ndarray,
                                                                                         list[np.ndarray]]:
    """Per-bundle mean flag rate in each arm, shape (SIMS, bundles); and per bundle the v2 flags (SIMS, m, K)."""
    cur, v2, raw = [], [], []
    for j, m in enumerate(counts):
        e = g.normal(0, SIGMA_ITEM, size=(SIMS, m, 1))
        base = u[:, j, None, None] + e
        fc = g.random((SIMS, m, K_RUNS)) < 1 / (1 + np.exp(-(a_cur + base)))
        fv = g.random((SIMS, m, K_RUNS)) < 1 / (1 + np.exp(-(a_v2 + base)))
        cur.append(fc.mean(axis=(1, 2)))
        v2.append(fv.mean(axis=(1, 2)))
        raw.append(fv)
    return np.stack(cur, 1), np.stack(v2, 1), raw


def p1_reject(d: np.ndarray) -> np.ndarray:
    pos = (d > 0).sum(1)
    n = (d != 0).sum(1)
    return np.array([sign_p(int(p), int(k)) <= ALPHA for p, k in zip(pos, n)])


def p2_bound(method: str, d: np.ndarray, v2raw: list[np.ndarray]) -> np.ndarray:
    b = d.shape[1]
    if method == "t":
        if b < 2:
            return np.full(d.shape[0], np.inf)
        q = t_quantile(1 - ALPHA, b - 1)
        return d.mean(1) + q * d.std(1, ddof=1) / math.sqrt(b)
    if method in ("cp-runs", "cp-any"):   # Clopper-Pearson on the v2 arm alone: it bounds the v2 rate, so the difference
        if method == "cp-runs":            # every (item, run) a trial
            x = sum(r.sum(axis=(1, 2)) for r in v2raw)
            n = sum(r.shape[1] * r.shape[2] for r in v2raw)
        else:                              # an item counts if flagged in any of its v2 runs
            x = sum(r.any(axis=2).sum(1) for r in v2raw)
            n = sum(r.shape[1] for r in v2raw)
        cache = {}
        return np.array([cache.setdefault(int(k), cp_upper(int(k), n)) for k in x])
    raise ValueError(method)


def simulate(name: str, n_counts: list[int], f_counts: list[int], rates: dict) -> dict:
    g = rng(name)
    b = len(n_counts)
    u = g.normal(0, SIGMA_BUNDLE, size=(SIMS, b))
    nc, nv, _ = bundle_rates(g, n_counts, intercept(rates["N_current"]), intercept(rates["N_v2"]), u)
    fc, fv, raw = bundle_rates(g, f_counts, intercept(rates["neg_current"]), intercept(rates["neg_v2"]), u)
    p1 = p1_reject(nv - nc)
    d2 = fv - fc
    out = {"bundles": b, "p1": float(p1.mean()), "ties": float(((nv - nc) == 0).sum(1).mean())}
    for m in P2_METHODS:
        p2 = p2_bound(m, d2, raw) <= P2_MARGIN
        out[f"p2_{m}"] = float(p2.mean())
        out[f"joint_{m}"] = float((p1 & p2).mean())
    return out


def boundary(name: str, f_counts: list[int]) -> dict:
    """P(bound <= 0.10) when the true marginal difference is exactly 0.10 (current at the pilot rate)."""
    rates = dict(RATES, neg_v2=RATES["neg_current"] + P2_MARGIN)
    r = simulate("boundary/" + name, [1] * len(f_counts), f_counts, rates)
    return {m: r[f"p2_{m}"] for m in P2_METHODS}


def even(total: int, b: int) -> list[int]:
    return [total // b + (j < total % b) for j in range(b)]


def chosen(size: dict) -> str | None:
    return next((m for m in P2_METHODS if size[m] <= P2_SIZE_LIMIT), None)


def text(realised: dict | None = None) -> str:
    L = ["# Power (generated by `power.py --write`; do not edit)", "",
         f"Method: simulation, {SIMS} studies per row, numpy PCG64 seeded from sha256(SEED + name), SEED `{SEED}`; "
         "rerunning gives the same numbers. Model: logistic flag probability with a per-bundle effect "
         f"N(0, {SIGMA_BUNDLE}) and a per-item effect N(0, {SIGMA_ITEM}) on the logit scale, both shared by the two "
         f"arms and the {K_RUNS} runs; arm intercepts set so the marginal rate equals the pilot rate.", "",
         "Rates (pilot, brief-reading PILOT.md; 0.5 added to an empty cell):", ""]
    L += [f"- {k}: {v:.4f}" for k, v in RATES.items()]
    L += ["", "P1: one-sided exact sign test, alpha 0.025, ties dropped. The smallest attainable p with n non-tied "
          "bundles is 2^-n: " + ", ".join(f"n={n} {sign_p(n, n):.4f}" for n in range(4, 8)) +
          ", so P1 cannot reject with fewer than 6 non-tied bundles; with 10 it needs 9 positive "
          f"(9/10 p = {sign_p(9, 10):.4f}, 8/10 p = {sign_p(8, 10):.4f}).", "",
          "P2: upper bound <= 0.10. Methods, in the order the rule tries them: `t` = mean + t(0.975, B-1) sd/sqrt(B) "
          "over per-bundle differences; `cp-runs` = Clopper-Pearson 97.5% upper bound on the v2 flag rate over all "
          "(faithful negated item, v2 run) pairs; `cp-any` = the same on the share of faithful negated items flagged "
          "in any of their v2 runs. Both CP methods bound the v2 rate, hence the difference (the current rate is "
          ">= 0); they ignore the current arm and the clustering by bundle (and, for cp-runs, by item).", ""]
    rows = []
    if realised:
        rows.append(("realised (dry run)", realised["n"], realised["f"]))
        kept = realised["after_lean"]
        nb = len(realised["n"])
        rows.append((f"after Lean, planning ({kept} bases)", even(kept, nb), even(kept, nb)))
    for b in GRID:
        tot = round(N_PER_BUNDLE * b)
        rows.append((f"grid B={b}", even(tot, b), even(tot, b)))
    ms = P2_METHODS
    L += ["## Size of the P2 bound at a true difference of 0.10", "",
          "| design | bundles | " + " | ".join(ms) + " | method the rule picks |",
          "|---|---:|" + "---:|" * len(ms) + "---|"]
    picks = {}
    for name, n, f in rows:
        s = boundary(name, f)
        picks[name] = chosen(s)
        L.append(f"| {name} | {len(f)} | " + " | ".join(f"{s[m]:.4f}" for m in ms) +
                 f" | {picks[name] or 'none (no study)'} |")
    L += ["", "## Power", "",
          "| design | bundles | N per bundle | P1 | mean ties | " + " | ".join(f"P2 ({m})" for m in ms) + " | " +
          " | ".join(f"joint ({m})" for m in ms) + " | joint, picked method |",
          "|---|---:|---|---:|---:|" + "---:|" * (2 * len(ms) + 1)]
    for name, n, f in rows:
        r = simulate(name, n, f, RATES)
        pk = picks[name]
        L.append(f"| {name} | {r['bundles']} | {','.join(map(str, n))} | {r['p1']:.3f} | {r['ties']:.2f} | " +
                 " | ".join(f"{r['p2_' + m]:.3f}" for m in ms) + " | " +
                 " | ".join(f"{r['joint_' + m]:.3f}" for m in ms) +
                 (f" | {r['joint_' + pk]:.3f} |" if pk else " | 0 (no method) |"))
    L += ["", "## Sensitivity (not a planning number): P2 if v2 adds no mismatches", "",
          "Same model with neg_v2 = neg_current (true difference 0), so the shortfall above is not only the pilot's "
          "2/25.", "", "| design | bundles | " + " | ".join(f"P2 ({m})" for m in ms) + " |",
          "|---|---:|" + "---:|" * len(ms)]
    for name, n, f in rows:
        r = simulate("sensitivity/" + name, n, f, dict(RATES, neg_v2=RATES["neg_current"]))
        L.append(f"| {name} | {r['bundles']} | " + " | ".join(f"{r['p2_' + m]:.3f}" for m in ms) + " |")
    L += ["", "Rule (PREREG section 6): joint power (P1 and P2 with the method the rule picks) below 0.80 at the "
          "realised size means no study.", ""]
    return "\n".join(L)


def realised_size() -> dict | None:
    """The dry run's bundles (generate.plan), if emitted.json is there."""
    sys.path.insert(0, str(HERE))
    import generate as G
    try:
        p = G.plan()
    except G.Stop:
        return None
    n = [sum(i["bundle"] == b and i["stratum"] == "N" for i in p["items"]) for b in p["bundles"]]
    f = [sum(i["bundle"] == b and i["stratum"] == "faithful-neg" for i in p["items"]) for b in p["bundles"]]
    # planning: the expected survivors of commit 2's Lean step, in as many bundles as the dry run (the scheme with
    # the most bases still forces them if it survives); spread evenly
    kept = round(len(p["pop"]["reps"]) * (1 - G.PLANNING_FAILURE_RATE))
    return {"n": n, "f": f, "after_lean": kept}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--grid-only", action="store_true", help="skip the realised size (no generate.plan)")
    a = ap.parse_args(argv)
    t = text(None if a.grid_only else realised_size())
    if a.write:
        (HERE / "POWER.md").write_text(t)
        print("wrote POWER.md")
    else:
        print(t, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())

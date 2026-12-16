"""Seeded-referee power simulation before signing (PREREG section 12, "Power simulation, before signing"; section 17
TODO(POWER_SIM_SHA)). It applies DECISION_RULE.md mechanically.

Reads `structure.json` (written by `structure.py`: the study's bases, their sites per confirmatory atom with route
classes, the calibration of route class against Lean truth on the probe's pool, and the probe's certification counts)
and writes `sim_out.json`, `SIM.md` and `SHA256SUMS`. Pure Python 3 + numpy, seeded and deterministic.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/power/sim.py              # full grid: R = 1000, B = 2000
  uv run python research/next-paper/seeded-referee/power/sim.py --check      # exit 1 if any output would differ
  uv run python research/next-paper/seeded-referee/power/sim.py --quick [--check]   # tiny grid (the fast test)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = HERE.parent
STRUCTURE = HERE / "structure.json"
RULE = HERE / "DECISION_RULE.md"
SEED_TEXT = "seeded referee power sim"
SEED = int(hashlib.sha256(SEED_TEXT.encode()).hexdigest(), 16)
SEED_B = "seeded referee cluster bootstrap"          # PREREG section 12, the study's own bootstrap seed
TRUTHS = ("TRUE", "FALSE", "UNKNOWN-exhausted")
STRATA = ("S1", "S2", "S3")
CAPS = ("K1", "K2")
CAP_N = {"K1": 1, "K2": 2}
STRATUM_ATOMS = {"S1": ("O", "C", "D"), "S2": ("O", "C", "D"), "S3": ("O", "C", "D", "Q-b", "N")}
STRATUM_NAME = {"S1": "TRUE-only", "S2": "not known false", "S3": "all certified"}
MARGIN = -0.15
PLAN = {"p": 0.7, "rho": 0.3, "icc": 0.1}
FULL = {"R": 1000, "B": 2000, "p": (0.6, 0.7, 0.85), "rho": (0.3, 0.6), "icc": (0.0, 0.1, 0.3)}
QUICK = {"R": 40, "B": 200, "p": (0.7,), "rho": (0.3,), "icc": (0.1,)}
ARM_S_RATE = (17, 20)            # arm S: 17 usable bases in 20 texts (PREREG sections 2, 8)
FA = {"rater": 0.10, "B1": 0.25, "alpha": 0.05}
OUTS = {False: {"json": HERE / "sim_out.json", "md": HERE / "SIM.md", "sums": HERE / "SHA256SUMS"},
        True: {"json": HERE / "sim_out_quick.json", "md": HERE / "SIM_quick.md", "sums": HERE / "SHA256SUMS_quick"}}
PINNED_INPUTS = [RULE, HERE / "structure.py", HERE / "sim.py", STRUCTURE, SR / "bases" / "units.txt",
                 SR / "probe" / "v4" / "supply.json", SR / "probe" / "v4" / "results.json",
                 SR / "probe" / "v4" / "truth.json"]


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dump(x) -> str:
    return json.dumps(x, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


# ---------------------------------------------------------------- the decision rule (DECISION_RULE.md, verbatim logic)

def select(power: dict) -> dict:
    """power[(stratum, cap)] at the planning cell -> the rule's choice. Narrowest of S1, S2 with power >= 0.8 under
    K1; else the narrowest under K2; else S2 under K2 with a smaller-n test. S3 is never selected."""
    for cap in ("K1", "K2"):
        for s in ("S1", "S2"):
            if power[(s, cap)] >= 0.8:
                return {"stratum": s, "cap": cap, "fallback": False, "power": power[(s, cap)]}
    return {"stratum": "S2", "cap": "K2", "fallback": True, "power": power[("S2", "K2")]}


# ---------------------------------------------------------------- normal helpers (no scipy)

def ncdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def nquantile(p: float) -> float:
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if ncdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


_GL = np.polynomial.legendre.leggauss(400)
_ERF = np.vectorize(math.erf)


def bvn_cdf(a: float, b: float, r: float) -> float:
    """P(X < a, Y < b) for a standard bivariate normal with correlation r (Gauss-Legendre on [-12, a])."""
    x, w = _GL
    lo = -12.0
    t = (a - lo) / 2 * x + (a + lo) / 2
    phi = np.exp(-t * t / 2) / math.sqrt(2 * math.pi)
    inner = 0.5 * (1 + _ERF((b - r * t) / math.sqrt(1 - r * r) / math.sqrt(2)))
    return float((a - lo) / 2 * np.sum(w * phi * inner))


def latent_rho(p: float, phi: float) -> float:
    """The latent correlation at which two threshold-Bernoulli(p) outcomes have binary (phi) correlation `phi`."""
    t = nquantile(p)
    lo, hi = 0.0, 0.999999
    for _ in range(80):
        mid = (lo + hi) / 2
        got = (bvn_cdf(t, t, mid) - p * p) / (p * (1 - p))
        if got < phi:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- the false-alarm co-primary (exact McNemar)

def mcnemar_power(n: int, p_r: float, p_b: float, phi: float, alpha: float) -> float:
    """Exact power of the one-sided McNemar test of section 12 (reject iff P(Bin(b + c, 1/2) >= b) <= alpha, b = B1
    alarms and the rater does not, c = the reverse) for n paired items with alarm rates p_r, p_b and binary
    correlation phi."""
    p11 = p_r * p_b + phi * math.sqrt(p_r * (1 - p_r) * p_b * (1 - p_b))
    p10, p01 = p_b - p11, p_r - p11                      # p10: B1 only (b), p01: rater only (c)
    if min(p11, p10, p01, 1 - p11 - p10 - p01) < -1e-12:
        return float("nan")
    p10, p01 = max(p10, 0.0), max(p01, 0.0)              # at the attainable maximum one cell is 0 up to rounding
    rest = 1 - p10 - p01
    lf = [math.lgamma(k + 1) for k in range(n + 1)]
    power = 0.0
    for d in range(n + 1):                               # d = b + c discordant pairs
        tail = [0.0] * (d + 2)                           # tail[b] = P(Bin(d, 1/2) >= b)
        for b in range(d, -1, -1):
            tail[b] = tail[b + 1] + math.exp(lf[d] - lf[b] - lf[d - b] - d * math.log(2))
        for b in range(d + 1):
            if tail[b] <= alpha:
                c = d - b
                if (b and p10 == 0) or (c and p01 == 0):
                    continue
                lp = lf[n] - lf[b] - lf[c] - lf[n - d]
                lp += (b * math.log(p10) if b else 0) + (c * math.log(p01) if c else 0) + \
                    ((n - d) * math.log(rest) if n - d else 0)
                power += math.exp(lp)
    return power


def max_phi(p1: float, p2: float) -> float:
    lo, hi = min(p1, p2), max(p1, p2)
    return math.sqrt(lo * (1 - hi) / (hi * (1 - lo)))


# ---------------------------------------------------------------- the structure

def load_structure() -> dict:
    st = json.loads(STRUCTURE.read_text())
    specs = sorted({b["spec_file"] for b in st["bases"]})
    classes = sorted({c for b in st["bases"] for a in st["atoms"] for _, c in b["sites"][a]["kept"]} |
                     {c for a in st["atoms"] for c in st["calibration"][a]})
    groups = []                                     # one per (base, atom) with at least one kept site
    for bi, b in enumerate(st["bases"]):
        for a in st["atoms"]:
            kept = b["sites"][a]["kept"]
            if kept:
                groups.append({"base": bi, "atom": a, "spec": specs.index(b["spec_file"]),
                               "classes": [classes.index(c) for _, c in kept],
                               "new": not b["source"].startswith("arm S")})
    # pooled calibration counts per class (all atoms: the route, not the atom, decides what Lean can prove)
    cal = np.zeros((len(classes), len(TRUTHS)))
    for a in st["atoms"]:
        for c, tv in st["calibration"][a].items():
            for t, n in tv.items():
                cal[classes.index(c), TRUTHS.index(t)] += n
    return {"raw": st, "specs": specs, "classes": classes, "groups": groups, "cal": cal,
            "new_bases": sorted({g["base"] for g in groups if g["new"]} |
                                {i for i, b in enumerate(st["bases"]) if not b["source"].startswith("arm S")}),
            "n_bases": len(st["bases"])}


def realize(S: dict, rng: np.random.Generator) -> dict:
    """One draw of the expected structure: base eligibility, yields, the sites each cap takes, their truth and
    certification. Every random number is drawn whatever the outcome, so the replicate's stream does not depend on
    it (K1 and K2 share it: K1 takes each group's first drawn site, K2 the first two)."""
    st = S["raw"]
    k, n = ARM_S_RATE
    r = rng.beta(k + 0.5, n - k + 0.5)
    elig = np.ones(S["n_bases"], dtype=bool)
    u = rng.random(S["n_bases"])
    for i in S["new_bases"]:
        elig[i] = u[i] < r
    probs = np.array([rng.dirichlet(S["cal"][c] + 0.5) for c in range(len(S["classes"]))])
    cert_p = {a: rng.beta(st["certification"][a]["certified"] + 0.5,
                          st["certification"][a]["drawn"] - st["certification"][a]["certified"] + 0.5)
              for a in st["atoms"]}
    rows = []                                       # (spec, atom, position, truth, certified, eligible)
    for g in S["groups"]:
        order = rng.permutation(len(g["classes"]))[:2]
        for pos, si in enumerate(order):
            c = g["classes"][si]
            t = int(rng.choice(len(TRUTHS), p=probs[c]))
            cert = bool(rng.random() < cert_p[g["atom"]])
            rows.append((g["spec"], g["atom"], pos, t, cert, bool(elig[g["base"]])))
    return {"rows": rows, "eligible_bases": int(elig.sum())}


def masks(rows: list) -> dict:
    spec = np.array([x[0] for x in rows])
    atom = np.array([x[1] for x in rows])
    pos = np.array([x[2] for x in rows])
    truth = np.array([x[3] for x in rows])
    ok = np.array([x[4] and x[5] for x in rows])
    out = {}
    for cap in CAPS:
        capm = pos < CAP_N[cap]
        for s in STRATA:
            m = ok & capm & np.isin(atom, STRATUM_ATOMS[s])
            if s == "S1":
                m &= truth == TRUTHS.index("TRUE")
            elif s == "S2":
                m &= truth != TRUTHS.index("FALSE")
            out[(s, cap)] = m
    return {"spec": spec, "atom": atom, "sel": out}


# ---------------------------------------------------------------- the bootstrap (section 12, "Grain")

class Boot:
    """The study's cluster-bootstrap draws (PREREG-S section 11's scheme with this study's SEED_B): replicate b, draw
    i picks cluster number int(sha256(SEED_B \\n b \\n i), 16) mod m. The first B replicates of the study's 10000.
    Every rate with the same m uses the same draws, as in the study."""

    def __init__(self, B: int):
        self.B = B
        self.raw = None
        self.cache: dict = {}

    def idx(self, m: int) -> np.ndarray:
        if m not in self.cache:
            if self.raw is None or len(self.raw[0]) < m:
                w = max(m, 64)
                self.raw = [[int(hashlib.sha256(f"{SEED_B}\n{b}\n{i}".encode()).hexdigest(), 16) for i in range(w)]
                            for b in range(self.B)]
            self.cache[m] = np.array([[x % m for x in row[:m]] for row in self.raw], dtype=np.int64)
        return self.cache[m]


def lower_bound(scores: np.ndarray, boot: Boot) -> np.ndarray:
    """scores: (cells, m) cluster scores -> per cell the lower one-sided 95% percentile bound: the ceil(0.05 B)-th
    smallest of the B replicate rates (the 100th of 2000 here; the 500th of 10000 in the study)."""
    m = scores.shape[1]
    reps = scores[:, boot.idx(m)].mean(axis=2)            # (cells, B)
    k = math.ceil(0.05 * boot.B) - 1
    return np.partition(reps, k, axis=1)[:, k]


# ---------------------------------------------------------------- the simulation

def simulate(S: dict, grid: dict, log=None) -> dict:
    B, R = grid["B"], grid["R"]
    boot = Boot(B)
    cells = [(p, rho, icc) for p in grid["p"] for rho in grid["rho"] for icc in grid["icc"]]
    lat = {(p, rho): latent_rho(p, rho) for p in grid["p"] for rho in grid["rho"]}
    thr = {p: nquantile(p) for p in grid["p"]}
    nspec = len(S["specs"])
    passes = {(s, cap, c): 0 for s in STRATA for cap in CAPS for c in cells}
    ns = {(s, cap): [] for s in STRATA for cap in CAPS}
    ms = {(s, cap): [] for s in STRATA for cap in CAPS}
    comp = {(s, cap): {a: 0 for a in S["raw"]["atoms"]} for s in STRATA for cap in CAPS}
    elig = []
    for rep in range(R):
        rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(rep,)))
        real = realize(S, rng)
        mk = masks(real["rows"])
        elig.append(real["eligible_bases"])
        nrow = len(real["rows"])
        # latent normals: per spec file (u_r, u_b) and per plant slot (e_r, e_b), shared by every cell, cap, stratum
        ur, ub = rng.standard_normal(nspec), rng.standard_normal(nspec)
        er, eb = rng.standard_normal(nrow), rng.standard_normal(nrow)
        for (s, cap), sel in mk["sel"].items():
            n = int(sel.sum())
            spec = mk["spec"][sel]
            present = np.unique(spec)
            ns[(s, cap)].append(n)
            ms[(s, cap)].append(len(present))
            for a in comp[(s, cap)]:
                comp[(s, cap)][a] += int((mk["atom"][sel] == a).sum())
            if n == 0:
                continue                                  # no plant: the test cannot pass
            j = np.searchsorted(present, spec)
            sc = []
            for p, rho, icc in cells:
                rl = lat[(p, rho)]
                ubr = rl * ur + math.sqrt(1 - rl * rl) * ub          # B1's spec effect, corr rl with the rater's
                ebr = rl * er + math.sqrt(1 - rl * rl) * eb
                zr = math.sqrt(icc) * ur[spec] + math.sqrt(1 - icc) * er[sel]
                zb = math.sqrt(icc) * ubr[spec] + math.sqrt(1 - icc) * ebr[sel]
                d = (zr < thr[p]).astype(float) - (zb < thr[p]).astype(float)
                sc.append(np.bincount(j, weights=d, minlength=len(present)) / np.bincount(j, minlength=len(present)))
            lb = lower_bound(np.array(sc), boot)
            for ci, c in enumerate(cells):
                if lb[ci] > MARGIN + 1e-12:
                    passes[(s, cap, c)] += 1
        if log and (rep + 1) % 50 == 0:
            log(f"replicate {rep + 1}/{R}")
    out = {"cells": [], "structure": {}, "eligible_bases": {}}
    for s in STRATA:
        for cap in CAPS:
            n, m = np.array(ns[(s, cap)]), np.array(ms[(s, cap)])
            out["structure"][f"{s} {cap}"] = {
                "n_mean": round(float(n.mean()), 2), "n_q05": int(np.quantile(n, 0.05, method="lower")),
                "n_q95": int(np.quantile(n, 0.95, method="higher")), "m_mean": round(float(m.mean()), 2),
                "m_q05": int(np.quantile(m, 0.05, method="lower")), "m_q95": int(np.quantile(m, 0.95, method="higher")),
                "per_atom_mean": {a: round(v / R, 2) for a, v in comp[(s, cap)].items()}}
            for c in cells:
                k = passes[(s, cap, c)]
                pw = k / R
                out["cells"].append({"stratum": s, "cap": cap, "p": c[0], "rho": c[1], "icc": c[2], "passes": k,
                                     "R": R, "power": round(pw, 4), "mcse": round(math.sqrt(pw * (1 - pw) / R), 4),
                                     "n_mean": out["structure"][f"{s} {cap}"]["n_mean"],
                                     "m_mean": out["structure"][f"{s} {cap}"]["m_mean"]})
    e = np.array(elig)
    out["eligible_bases"] = {"mean": round(float(e.mean()), 2), "q05": int(np.quantile(e, 0.05, method="lower")),
                             "q95": int(np.quantile(e, 0.95, method="higher")),
                             "share_below_50": round(float((e < 50).mean()), 4)}
    nf = [100 if x >= 50 else 2 * x for x in elig]
    out["faithful_n"] = {"mean": round(float(np.mean(nf)), 2), "share_100": round(float(np.mean(np.array(nf) == 100)), 4)}
    out["latent_rho"] = {f"p {p} rho {rho}": round(v, 4) for (p, rho), v in lat.items()}
    fa = []
    for phi in sorted(set(grid["rho"]) | {0.3, 0.6}):
        mp = max_phi(FA["rater"], FA["B1"])
        use = min(phi, mp)
        cache = {}
        for x in nf:
            if x not in cache:
                cache[x] = mcnemar_power(x, FA["rater"], FA["B1"], use, FA["alpha"])
        fa.append({"rho": phi, "rho_used": round(use, 4), "attainable": phi <= mp,
                   "power_at_n100": round(mcnemar_power(100, FA["rater"], FA["B1"], use, FA["alpha"]), 4),
                   "power_over_n": round(float(np.mean([cache[x] for x in nf])), 4)})
    out["false_alarm"] = fa
    return out


# ---------------------------------------------------------------- the report

def summary_inputs(S: dict) -> dict:
    st = S["raw"]
    per_atom = {}
    for a in st["atoms"]:
        kept = [c for b in st["bases"] for _, c in b["sites"][a]["kept"]]
        rem: dict = {}
        for b in st["bases"]:
            for k, v in b["sites"][a]["removed"].items():
                rem[k] = rem.get(k, 0) + v
        per_atom[a] = {"bases_with_sites": sum(bool(b["sites"][a]["kept"]) for b in st["bases"]),
                       "arm_S_bases_with_sites": sum(bool(b["sites"][a]["kept"]) for b in st["bases"]
                                                     if b["source"].startswith("arm S")),
                       "sites": len(kept), "classes": {c: kept.count(c) for c in sorted(set(kept))},
                       "removed": dict(sorted(rem.items()))}
    cal = {c: {t: int(S["cal"][i, j]) for j, t in enumerate(TRUTHS)} for i, c in enumerate(S["classes"])}
    return {"bases": len(st["bases"]), "arm_S_bases": sum(b["source"].startswith("arm S") for b in st["bases"]),
            "new_bases": len(S["new_bases"]), "spec_files": len(S["specs"]),
            "clusters": len({b["cluster"] for b in st["bases"]}), "per_atom": per_atom,
            "calibration_pooled": cal, "certification": st["certification"]}


def build(quick: bool, log=None) -> dict:
    grid = QUICK if quick else FULL
    S = load_structure()
    res = simulate(S, grid, log)
    plan = {(c["stratum"], c["cap"]): c["power"] for c in res["cells"]
            if (c["p"], c["rho"], c["icc"]) == (PLAN["p"], PLAN["rho"], PLAN["icc"])}
    choice = select(plan)
    return {"meta": {"seed_text": SEED_TEXT, "seed_int": str(SEED), "seed_b": SEED_B, "R": grid["R"], "B": grid["B"],
                     "grid": {k: list(v) for k, v in grid.items() if k in ("p", "rho", "icc")}, "margin": MARGIN,
                     "planning_cell": PLAN, "quick": quick, "numpy": np.__version__,
                     "inputs": {str(p.relative_to(SR)): sha256(p.read_bytes()) for p in PINNED_INPUTS
                                if p.name != "sim.py"}},
            "inputs_summary": summary_inputs(S), "results": res,
            "planning": {f"{s} {cap}": plan[(s, cap)] for s in STRATA for cap in CAPS},
            "decision": choice}


def fmt(x: float) -> str:
    return f"{x:.3f}"


def render(o: dict) -> str:
    m, res, ins = o["meta"], o["results"], o["inputs_summary"]
    planc = [c for c in res["cells"] if (c["p"], c["rho"], c["icc"]) == (PLAN["p"], PLAN["rho"], PLAN["icc"])]
    d = o["decision"]
    L = ["# Seeded referee: power simulation before signing" + (" (QUICK grid, test fixture only)" if m["quick"] else ""),
         "", "Written by `sim.py` from `structure.json` (written by `structure.py`); do not edit. `uv run python "
         "research/next-paper/seeded-referee/power/sim.py" + (" --quick" if m["quick"] else "") + " --check` reproduces "
         "this file, `" + ("sim_out_quick.json" if m["quick"] else "sim_out.json") + "` and `" +
         ("SHA256SUMS_quick" if m["quick"] else "SHA256SUMS") + "` byte for byte. The rule applied is "
         "`DECISION_RULE.md`, committed before any simulation code existed.", "",
         f"Seed: sha256 of `{m['seed_text']}` as an integer (numpy SeedSequence, one spawn key per replicate). "
         f"R = {m['R']} replicates per cell, B = {m['B']} bootstrap replicates inside the simulation (the study uses "
         f"10000), NI margin {m['margin']}.", "",
         "## Decision (DECISION_RULE.md, applied mechanically)", "",
         f"Planning cell: p {PLAN['p']} for rater and B1, rho {PLAN['rho']}, spec-file ICC {PLAN['icc']}, margin 0.15.",
         "", "| stratum | cap | expected n (5-95%) | effective n: spec files (5-95%) | power | MC SE |",
         "|---|---|---|---|---:|---:|"]
    for c in planc:
        s = res["structure"][f"{c['stratum']} {c['cap']}"]
        L.append(f"| {c['stratum']} ({STRATUM_NAME[c['stratum']]}) | {c['cap']} | {s['n_mean']} ({s['n_q05']}-"
                 f"{s['n_q95']}) | {s['m_mean']} ({s['m_q05']}-{s['m_q95']}) | {fmt(c['power'])} | {fmt(c['mcse'])} |")
    L += ["", "Rule: the narrowest of S1, S2 with planning power >= 0.8 under K1; else the narrowest under K2; else S2 "
          "under K2 with a smaller-n confirmatory test whose power is printed in the abstract. S3 is never selected.",
          ""]
    if d["fallback"]:
        L.append(f"**Selected: S2 under K2, the fallback** (neither S1 nor S2 reaches 0.8 under K1 or K2). "
                 f"Planning power of S2 K2: {fmt(d['power'])}. The confirmatory test is the smaller-n test; this power "
                 "is printed in the abstract.")
    else:
        L.append(f"**Selected: {d['stratum']} ({STRATUM_NAME[d['stratum']]}) under {d['cap']}**, planning power "
                 f"{fmt(d['power'])}.")
    L += ["", "Power is judged on the point estimate against 0.8; the MC SE is beside it.", "",
          "## Expected structure", "",
          f"Bases: {ins['bases']} ({ins['arm_S_bases']} eligible arm S writer texts, {ins['new_bases']} base writer "
          f"run units), {ins['clusters']} draw clusters, {ins['spec_files']} spec files. Eligible bases per "
          f"replicate: mean {res['eligible_bases']['mean']} ({res['eligible_bases']['q05']}-"
          f"{res['eligible_bases']['q95']}); share below 50: {res['eligible_bases']['share_below_50']}.", "",
          "Sites per confirmatory atom on the study's bases (after the removals), by route class:", "",
          "| atom | bases with a site | of them arm S | sites | route classes | removed |", "|---|---:|---:|---:|---|---|"]
    for a, x in ins["per_atom"].items():
        L.append(f"| {a} | {x['bases_with_sites']} | {x['arm_S_bases_with_sites']} | {x['sites']} | " +
                 ", ".join(f"{k} {v}" for k, v in x["classes"].items()) + " | " +
                 (", ".join(f"{k} {v}" for k, v in x["removed"].items()) or "none") + " |")
    L += ["", "Calibration (probe pool, Lean truth by route class, after the removals, pooled over atoms):", "",
          "| route class | " + " | ".join(TRUTHS) + " |", "|---|" + "---:|" * len(TRUTHS)]
    for c, v in ins["calibration_pooled"].items():
        L.append(f"| {c} | " + " | ".join(str(v[t]) for t in TRUTHS) + " |")
    L += ["", "Certification (probe's drawn plants after the removals): " + "; ".join(
        f"{a} {v['certified']}/{v['drawn']}" + (f" (removed {', '.join(v['removed'])})" if v["removed"] else "")
        for a, v in ins["certification"].items()) + ".", "",
          "Expected plants per stratum and cap, and their atom composition (means over replicates):", "",
          "| stratum | cap | n | spec files | " + " | ".join(o["inputs_summary"]["per_atom"]) + " |",
          "|---|---|---:|---:|" + "---:|" * len(ins["per_atom"])]
    for s in STRATA:
        for cap in CAPS:
            x = res["structure"][f"{s} {cap}"]
            L.append(f"| {s} | {cap} | {x['n_mean']} | {x['m_mean']} | " +
                     " | ".join(str(x["per_atom_mean"][a]) for a in ins["per_atom"]) + " |")
    L += ["", "## The grid (reported; only the planning cell decides)", "",
          "| stratum | cap | p | rho | ICC | n | spec files | power | MC SE |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for c in res["cells"]:
        L.append(f"| {c['stratum']} | {c['cap']} | {c['p']} | {c['rho']} | {c['icc']} | {c['n_mean']} | {c['m_mean']} "
                 f"| {fmt(c['power'])} | {fmt(c['mcse'])} |")
    L += ["", "Latent correlations used (threshold model; binary per-plant correlation rho at true catch p): " +
          ", ".join(f"{k}: {v}" for k, v in res["latent_rho"].items()) + ".", "",
          "## False-alarm co-primary (reference)", "",
          f"Exact one-sided McNemar, alpha {FA['alpha']}, false alarms B1 {FA['B1']} vs rater {FA['rater']}, faithful "
          f"n = 100 when at least 50 bases are eligible, else 2 x the eligible bases (section 8; mean over replicates "
          f"{res['faithful_n']['mean']}, n = 100 in a share {res['faithful_n']['share_100']}). Items independent "
          "(the test is per item).", "",
          "| rho | attainable | rho used | power at n 100 | power over the replicates' n |", "|---:|---|---:|---:|---:|"]
    for x in res["false_alarm"]:
        L.append(f"| {x['rho']} | {'yes' if x['attainable'] else 'no (max ' + str(x['rho_used']) + ')'} | "
                 f"{x['rho_used']} | {fmt(x['power_at_n100'])} | {fmt(x['power_over_n'])} |")
    L += ["", "## Model and assumptions", "", ASSUMPTIONS.rstrip("\n"), "",
          "## Inputs (sha256)", ""] + [f"- `{k}`: `{v}`" for k, v in m["inputs"].items()] + [""]
    return "\n".join(L)


ASSUMPTIONS = """\
1. **Bases.** The study's bases are the 17 eligible arm S writer texts (their own text; 15 draw clusters) and the 56
   units of `bases/units.txt` (56 clusters). The 56 writer texts do not exist before signing, so each unit's
   reference statement stands in for its text when sites are counted and classified (the probe's population table
   did the same). A writer text keeps the reference's claim, so its sites and route classes should be close; the
   surface can differ, so the per-base site counts are approximate. One difference is known and goes against
   supply: the arm S writer texts of conservation units (cl12, cl13, cl15) are written in update form and give 14 O
   sites each (route `telescoping only`, so UNKNOWN-exhausted: S2, not S1), while the reference statements of the new
   conservation units give no O site; S2 may be undercounted there, S1 is not affected. No BINDER-ORDER base is
   expected (arm S had none in 20).
2. **Eligibility of the 56 new bases.** Per replicate, a rate r ~ Beta(17.5, 3.5) (arm S's 17 usable of 20, Jeffreys
   prior), then each new base eligible independently with probability r (a beta-binomial count). The arm S bases are
   eligible in every replicate.
3. **Sites.** `structure.py` runs the probe's revised rules (`plant4.candidates`) on every base: O and C without the
   superbee bases (rule d), D (narrowing, D-open / D-close / D-half, on non-refutation bases) together with the
   MonotoneOn3 arm (D-mono-half) as one atom D with one cap (PREREG section 5 folds both into D), Q-b on bases with
   a refutation route (rule c), N. Removed before the simulation, as DECISION_RULE.md fixes: every D rule-a site (D
   on a refutation base: rule a is dropped, so such a base gives no D narrowing site); O-swaps that are bound-variable
   renames (the two names adjacent in one ∀ / ∃ binder group, and the plant equal to the base after exchanging them
   everywhere except at the binders: O08's case; under `fun` the order matters, so O03 / O05 stay); and sites whose
   plant is EQUIVALENT whenever its route says TRUE: a parameter-free true literal (a closed true statement is
   equivalent to its true reference), or a TRUE plant of a consistency identity (the identity still holds only when
   the planted term sits under a zero factor such as `(q 0 - q 0)`, so its terms equal the reference's everywhere:
   C07's case, LC-PROVED). These are C's consistency identities (14 TRUE pairs in the probe pool).
4. **Caps and the draw.** K1: at most 1 plant per base per atom; K2: at most 2. Quotas are assumed not binding (at
   these supplies the draw takes every slot the cap allows), so every eligible base with a site gives
   min(cap, sites) plants per atom, the sites taken uniformly at random without replacement (the study takes them in
   SEED_P hash order on texts that do not exist yet, which is uniform for this purpose). The section 8 cap of 2 per
   draw cluster is not applied on top: only cl56 and cl57 have two bases (both arm S), and the cap is stated per base.
5. **Truth yield.** Each site's route class is computed in Python with the probe's `truth.full_routes`: `refute` (an
   os_refute can be stated), `prove:<route>` (a deciding os_prove: NonnegComb weights, a point, a pinned point),
   `telescoping only` (only the Conserves route), `none`. On the probe's pool (about 300 pairs, Lean truth known
   for every one) the class decided the Lean verdict without exception: refute -> FALSE, deciding prove -> TRUE,
   telescoping only / none -> UNKNOWN-exhausted. Per replicate, each class's outcome probabilities are drawn from
   Dirichlet(calibration counts + 1/2), pooled over atoms (pairs counted as independent, which overstates the
   calibration's precision a little; with no exception in about 300 pairs the leak to other outcomes is small
   anyway), and each drawn site's truth from them (a Dirichlet-multinomial count per stratum). UNKNOWN-timeout never
   occurred in the probe and is not modelled.
6. **Certification.** A drawn plant is a target only if Lean certifies it (certified-MISMATCH, or certified-FALSE for
   Q-b). Per replicate and atom, a rate c ~ Beta(k + 1/2, n - k + 1/2) from the probe's drawn plants after the
   removals (every one of them was certified), each plant certified with probability c. TRUE plants that the
   comparator would label EQUIVALENT beyond the removed closed literals fall in this uncertainty.
7. **Strata.** S1: certified and TRUE, atoms O, C, D. S2: certified and TRUE or UNKNOWN-exhausted, atoms O, C, D.
   S3: certified, any truth, atoms O, C, D, Q-b, N (certified-FALSE Q-b plants included: "all certified"). S1 is a
   subset of S2 and S2 of S3 in every replicate.
8. **Outcomes.** Latent-Gaussian threshold model. A plant in spec file j has rater latent
   Z_r = sqrt(ICC) U_j + sqrt(1 - ICC) e and B1 latent Z_b = sqrt(ICC) V_j + sqrt(1 - ICC) f; a catch is Z < the
   p-quantile. corr(U_j, V_j) = corr(e, f) = rho_lat, so corr(Z_r, Z_b) = rho_lat; rho_lat is solved so that the
   binary per-plant correlation of the two catches equals rho (table above). The ICC is on the latent scale, the
   same for both raters. p is the same for rater and B1 (true difference 0). Spec-file effects and plant noise are
   drawn once per replicate and shared by every cell, cap and stratum (common random numbers).
9. **Test.** Section 12's co-primary: analysis clusters are spec files; a cluster's score is the mean of
   (rater catch - B1 catch) over its plants in the stratum; the estimate is the mean of the m cluster scores; the
   bootstrap uses the study's own draws (SEED_B, PREREG-S section 11's scheme: replicate b, draw i = int(sha256(SEED_B
   \\n b \\n i)) mod m), the first B of them; the lower one-sided 95% bound is the ceil(0.05 B)-th smallest replicate
   (the 100th of 2000; the 500th of 10000 in the study, an assumption since section 12 does not name the order
   statistic). Pass iff the bound is above -0.15. A replicate with no plant in the stratum fails.
10. **False alarms.** For reference only: the faithful n follows the replicate's eligible bases (section 8); the
   binary correlation of the two alarms is capped at its attainable maximum for marginals 0.10 / 0.25 (0.577), so
   rho 0.6 is shown at that maximum.
"""


def outputs(quick: bool, log=None) -> dict[Path, str]:
    o = build(quick, log)
    f = OUTS[quick]
    out = {f["json"]: dump(o), f["md"]: render(o)}
    files = sorted([p for p in PINNED_INPUTS] + [f["json"], f["md"]])
    lines = []
    for p in files:
        b = out[p].encode() if p in out else p.read_bytes()
        lines.append(f"{sha256(b)}  {p.relative_to(SR)}")
    out[f["sums"]] = "\n".join(lines) + "\n"
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args(argv)
    out = outputs(a.quick, log=lambda s: print(s, flush=True))
    if a.check:
        bad = [p for p, s in out.items() if not p.is_file() or p.read_text() != s]
        print("ok" if not bad else "differs: " + ", ".join(p.name for p in bad))
        return 0 if not bad else 1
    for p, s in out.items():
        p.write_text(s)
    sums = OUTS[a.quick]["sums"]
    print("wrote " + ", ".join(p.name for p in out))
    print(f"sha256 of {sums.name}: {sha256(sums.read_bytes())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

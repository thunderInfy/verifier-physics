"""Seeded-referee power simulation: extra rows, REPORTED ONLY (they never change DECISION_RULE.md's choice, S2 under
K2, made by `sim.py`).

1. Size of the co-primary catch NI test at the margin (true rater catch = B1 catch - 0.15), S2/K2, S2/K1, S3/K2; and
   at S2/K2 the size and power of a cluster-level t bound, a BCa and a studentized bootstrap bound.
2. Power of S2/K2 at the planning cell when k new spec files are added, each a copy of the median S2 spec file.
3. The false-alarm McNemar on the faithful items without a leading ¬, beside the full set.
4. Both co-primaries under the adverse count of `unclear` verdicts.
5. Joint (intersection-union) power: catch NI and false alarms in the same replicate.
6. A count of committed scheme spec files a mechanical rule could add (files only: no sites, no plants).

It imports the structure model, the outcome model and the bootstrap draws from `sim.py` and does not touch `sim.py`'s
outputs. Writes `extra_out.json`, `EXTRA.md`, `EXTRA_SHA256SUMS`. Pure Python 3 + numpy, seeded and deterministic.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/power/extra.py              # R = 4000, B = 2000 (and 10000)
  uv run python research/next-paper/seeded-referee/power/extra.py --check      # exit 1 if any output would differ
  uv run python research/next-paper/seeded-referee/power/extra.py --quick [--check]   # tiny run (the fast test)
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import math
import posixpath
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = SR.parents[2]
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("seeded_power_sim", HERE / "sim.py")
SIM = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SIM)

SEED_TEXT = "seeded referee power sim extra"
SEED = int(hashlib.sha256(SEED_TEXT.encode()).hexdigest(), 16)
MARGIN = SIM.MARGIN
PLAN = SIM.PLAN                                         # p 0.7, rho 0.3, ICC 0.1
NULL = {"p_r": 0.55, "p_b": 0.70, "rho": 0.3, "icc": 0.1}   # the NI boundary: rater = B1 - 0.15
SIZE_CELLS = (("S2", "K2"), ("S2", "K1"), ("S3", "K2"))
KS = (0, 4, 8, 12, 16)                                  # row 2: added spec files
U_R = (0.0, 0.05, 0.10, 0.20)                           # row 4: rater unclear rates
U_B = (0.0, 0.05)                                       # row 4: B1 unclear rates
NEG_MOVE = 0.3                                          # row 3: share of ¬-base rewrites that lose the leading ¬
FA = SIM.FA                                             # rater 0.10, B1 0.25, alpha 0.05
FA_RHO = 0.3
SIZE_FLAG = 0.07
FULL = {"R": 4000, "B": 2000, "B_big": 10000}
QUICK = {"R": 40, "B": 200, "B_big": 1000}
OUTS = {False: {"json": HERE / "extra_out.json", "md": HERE / "EXTRA.md", "sums": HERE / "EXTRA_SHA256SUMS"},
        True: {"json": HERE / "extra_out_quick.json", "md": HERE / "EXTRA_quick.md",
               "sums": HERE / "EXTRA_SHA256SUMS_quick"}}
PINNED_INPUTS = [HERE / "extra.py", HERE / "sim.py", HERE / "SHA256SUMS", HERE / "DECISION_RULE.md",
                 HERE / "structure.json"]
sha256, dump = SIM.sha256, SIM.dump


# ---------------------------------------------------------------- distribution helpers (no scipy)

def latent_rho2(p1: float, p2: float, phi: float) -> float:
    """Latent correlation at which threshold-Bernoulli(p1) and (p2) outcomes have binary correlation phi."""
    t1, t2 = SIM.nquantile(p1), SIM.nquantile(p2)
    want = phi * math.sqrt(p1 * (1 - p1) * p2 * (1 - p2))
    lo, hi = -0.999999, 0.999999
    for _ in range(80):
        mid = (lo + hi) / 2
        if SIM.bvn_cdf(t1, t2, mid) - p1 * p2 < want:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


_GL200 = np.polynomial.legendre.leggauss(200)


def t_cdf(x: float, df: int) -> float:
    """Student t CDF (Gauss-Legendre on [0, |x|])."""
    if x == 0:
        return 0.5
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    g, w = _GL200
    a = abs(x)
    t = a / 2 * (g + 1)
    half = float(a / 2 * np.sum(w * c * (1 + t * t / df) ** (-(df + 1) / 2)))
    return 0.5 + half if x > 0 else 0.5 - half


_TQ: dict = {}


def t_quantile(q: float, df: int) -> float:
    if (q, df) not in _TQ:
        lo, hi = 0.0, 50.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if t_cdf(mid, df) < q:
                lo = mid
            else:
                hi = mid
        _TQ[(q, df)] = (lo + hi) / 2
    return _TQ[(q, df)]


Z05 = SIM.nquantile(0.05)


# ---------------------------------------------------------------- exact McNemar (section 12)

def _crit(nmax: int, alpha: float) -> list:
    """crit[d] = the smallest b with P(Bin(d, 1/2) >= b) <= alpha (d + 1 if none)."""
    out = []
    for d in range(nmax + 1):
        tail, b = 0.0, d + 1
        for bb in range(d, -1, -1):
            tail += math.comb(d, bb) / 2 ** d
            if tail <= alpha:
                b = bb
            else:
                break
        out.append(b)
    return out


CRIT = _crit(200, FA["alpha"])


def mcnemar_reject(b: int, c: int) -> bool:
    return b >= CRIT[b + c]


def mcnemar_power_cells(n: int, p10: float, p01: float) -> float:
    """Exact power for n paired items: p10 = P(B1 flags, rater does not), p01 = the reverse."""
    rest = 1 - p10 - p01
    lf = [math.lgamma(k + 1) for k in range(n + 1)]
    pw = 0.0
    for d in range(n + 1):
        for b in range(CRIT[d], d + 1):
            c = d - b
            if (b and p10 <= 0) or (c and p01 <= 0) or (n - d and rest <= 0):
                continue
            lp = lf[n] - lf[b] - lf[c] - lf[n - d]
            lp += (b * math.log(p10) if b else 0) + (c * math.log(p01) if c else 0) + \
                ((n - d) * math.log(rest) if n - d else 0)
            pw += math.exp(lp)
    return pw


def fa_cells(u_r: float, u_b: float) -> tuple[float, float]:
    """(p10, p01) of the false-alarm comparison under the adverse unclear count: a rater `unclear` (rate u_r,
    independent of the item) counts as flagged, a B1 `unclear` (rate u_b) as not flagged."""
    pr, pb = FA["rater"], FA["B1"]
    p11 = pr * pb + FA_RHO * math.sqrt(pr * (1 - pr) * pb * (1 - pb))
    fb = (1 - u_b) * pb
    fr = u_r + (1 - u_r) * pr
    f11 = (1 - u_b) * (u_r * pb + (1 - u_r) * p11)
    return fb - f11, fr - f11


# ---------------------------------------------------------------- bounds on the catch difference

def cluster_scores(spec: np.ndarray, d: np.ndarray) -> np.ndarray:
    """spec: (n,) spec index per plant; d: (cells, n) rater - B1 per plant -> (cells, m) cluster means."""
    present = np.unique(spec)
    j = np.searchsorted(present, spec)
    cnt = np.bincount(j, minlength=len(present))
    return np.array([np.bincount(j, weights=x, minlength=len(present)) / cnt for x in d])


def percentile_lb(scores: np.ndarray, idx: np.ndarray) -> np.ndarray:
    """The ceil(0.05 B)-th smallest of the B replicate means (sim.py's bound)."""
    reps = scores[:, idx].mean(axis=2)
    k = math.ceil(0.05 * idx.shape[0]) - 1
    return np.partition(reps, k, axis=1)[:, k]


def alt_lbs(scores: np.ndarray, idx: np.ndarray) -> dict:
    """Lower one-sided 95% bounds per cell: cluster-level t (df m - 1), BCa percentile, studentized bootstrap."""
    m = scores.shape[1]
    B = idx.shape[0]
    est = scores.mean(axis=1)
    out = {"t": np.full(len(scores), -np.inf), "bca": np.empty(len(scores)), "stud": np.empty(len(scores))}
    sd = scores.std(axis=1, ddof=1) if m > 1 else np.zeros(len(scores))
    se = sd / math.sqrt(m)
    if m > 1:
        out["t"] = est - t_quantile(0.95, m - 1) * se
    boot = scores[:, idx]                                   # (cells, B, m)
    reps = boot.mean(axis=2)
    for ci in range(len(scores)):
        r = np.sort(reps[ci])
        # BCa: bias correction from the share of replicates below the estimate (ties count half), acceleration from
        # the cluster jackknife
        share = (np.sum(r < est[ci] - 1e-12) + 0.5 * np.sum(np.abs(r - est[ci]) <= 1e-12)) / B
        share = min(max(share, 0.5 / B), 1 - 0.5 / B)
        z0 = SIM.nquantile(share)
        if m > 1:
            jack = (scores[ci].sum() - scores[ci]) / (m - 1)
            dj = jack.mean() - jack
            den = 6 * (np.sum(dj ** 2)) ** 1.5
            a = float(np.sum(dj ** 3) / den) if den > 0 else 0.0
        else:
            a = 0.0
        zz = z0 + Z05
        a1 = SIM.ncdf(z0 + zz / (1 - a * zz))
        k = min(max(math.ceil(a1 * B), 1), B) - 1
        out["bca"][ci] = r[k]
        # studentized: t* = (mean* - est) / se*, bound = est - t*_(0.95) se
        if m > 1 and se[ci] > 0:
            sds = boot[ci].std(axis=1, ddof=1) / math.sqrt(m)
            num = reps[ci] - est[ci]
            degen = np.where(num > 0, np.inf, np.where(num < 0, -np.inf, 0.0))   # se* = 0: all draws equal
            ts = np.sort(np.where(sds > 0, num / np.where(sds > 0, sds, 1), degen))
            kq = math.ceil(0.95 * B) - 1
            out["stud"][ci] = est[ci] - ts[kq] * se[ci]
        else:
            out["stud"][ci] = est[ci]
    return out


# ---------------------------------------------------------------- row 2: the median S2 spec file

def median_s2_spec(S: dict) -> dict:
    """The spec file with the median expected S2/K2 plant count among the S2 spec files: those with an O, C or D site
    whose route class is not `refute` (the others reach S2 only through the calibration prior's leak, about 0.01
    plants per replicate). Lower median on an even count; ties by name. Expected count: per (base, atom in O, C, D)
    group, the first min(2,
    sites) drawn sites' chance of truth TRUE or UNKNOWN-exhausted (posterior mean of the pooled calibration's
    Dirichlet(counts + 1/2)), times the atom's posterior mean certification rate, times the base's eligibility
    (1 for arm S, the mean 17.5 / 21 for a new base)."""
    st = S["raw"]
    k, n = SIM.ARM_S_RATE
    pe = (k + 0.5) / (n + 1)
    post = (S["cal"] + 0.5) / (S["cal"] + 0.5).sum(axis=1, keepdims=True)
    notfalse = 1 - post[:, SIM.TRUTHS.index("FALSE")]
    cert = {a: (st["certification"][a]["certified"] + 0.5) / (st["certification"][a]["drawn"] + 1) for a in st["atoms"]}
    exp = {s: 0.0 for s in S["specs"]}
    s2 = set()
    refute = S["classes"].index("refute")
    for g in S["groups"]:
        if g["atom"] not in SIM.STRATUM_ATOMS["S2"]:
            continue
        cl = g["classes"]
        e = min(2, len(cl)) * float(np.mean([notfalse[c] for c in cl])) * cert[g["atom"]]
        exp[S["specs"][g["spec"]]] += e * (pe if g["new"] else 1.0)
        if any(c != refute for c in cl):
            s2.add(S["specs"][g["spec"]])
    pos = sorted((v, s) for s, v in exp.items() if s in s2)
    v, spec = pos[(len(pos) - 1) // 2]
    si = S["specs"].index(spec)
    groups = [g for g in S["groups"] if g["spec"] == si and g["atom"] in SIM.STRATUM_ATOMS["S2"]]
    bases = sorted({g["base"] for g in groups})
    return {"spec": spec, "expected_S2_K2": round(v, 3), "n_positive": len(pos), "n_specs": len(S["specs"]),
            "groups": groups, "bases": bases,
            "base_names": [st["bases"][b]["base"] for b in bases],
            "expected_range": [round(pos[0][0], 3), round(pos[-1][0], 3)]}


# ---------------------------------------------------------------- row 3: faithful items, leading ¬

def faithful_items(elig_idx: np.ndarray, neg: np.ndarray, rng: np.random.Generator) -> dict:
    """n = 100 if >= 50 bases are eligible, else 2 x eligible (section 8); half unmutated texts (one per base, on
    distinct bases drawn uniformly), half rewrites (drawn uniformly over the remaining per-base slots, so at most 2
    items per base). An item has a leading ¬ iff its base does, except a rewrite of a ¬ base, which loses it with
    probability NEG_MOVE. Every random number is drawn whatever the outcome."""
    E = len(elig_idx)
    nf = 100 if E >= 50 else 2 * E
    half = nf // 2
    perm = rng.permutation(E)
    unm = perm[:half]
    slots = np.concatenate([unm, np.repeat(perm[half:], 2)])      # rewrite slots: 1 per unmutated base, else 2
    rw = slots[rng.permutation(len(slots))[:half]]
    base = elig_idx[np.concatenate([unm, rw])]
    rewrite = np.arange(nf) >= half
    move = rng.random(nf) < NEG_MOVE
    has_neg = neg[base] & ~(rewrite & move)
    return {"n": nf, "no_neg": ~has_neg}


# ---------------------------------------------------------------- the simulation

def prefix(S: dict, rng: np.random.Generator) -> dict:
    """Replays the first draws of sim.realize on a copy of the stream: the writer-run rate, per-base eligibility,
    truth probabilities and certification rates of this replicate."""
    st = S["raw"]
    k, n = SIM.ARM_S_RATE
    r = rng.beta(k + 0.5, n - k + 0.5)
    elig = np.ones(S["n_bases"], dtype=bool)
    u = rng.random(S["n_bases"])
    for i in S["new_bases"]:
        elig[i] = u[i] < r
    probs = np.array([rng.dirichlet(S["cal"][c] + 0.5) for c in range(len(S["classes"]))])
    cert_p = {a: rng.beta(st["certification"][a]["certified"] + 0.5,
                          st["certification"][a]["drawn"] - st["certification"][a]["certified"] + 0.5)
              for a in st["atoms"]}
    return {"r": r, "elig": elig, "probs": probs, "cert_p": cert_p}


def clone_rows(S: dict, med: dict, pre: dict, rng: np.random.Generator, nspec: int) -> list:
    """max(KS) copies of the median S2 spec file, spec index nspec + copy; their bases are new texts (eligible with
    the replicate's writer-run rate r)."""
    rows = []
    for c in range(max(KS)):
        el = {b: bool(rng.random() < pre["r"]) for b in med["bases"]}
        for g in med["groups"]:
            order = rng.permutation(len(g["classes"]))[:2]
            for pos, si in enumerate(order):
                t = int(rng.choice(len(SIM.TRUTHS), p=pre["probs"][g["classes"][si]]))
                cert = bool(rng.random() < pre["cert_p"][g["atom"]])
                rows.append((nspec + c, g["atom"], pos, t, cert, el[g["base"]]))
    return rows


def simulate(S: dict, grid: dict, log=None) -> dict:
    R, B, BB = grid["R"], grid["B"], grid["B_big"]
    boot = SIM.Boot(BB)
    nspec = len(S["specs"])
    med = median_s2_spec(S)
    neg = np.array([b["verdict"] == "REFUTED" for b in S["raw"]["bases"]])
    thr = SIM.nquantile
    rl_null = latent_rho2(NULL["p_r"], NULL["p_b"], NULL["rho"])
    rl_plan = SIM.latent_rho(PLAN["p"], PLAN["rho"])
    rl_fa = latent_rho2(FA["rater"], FA["B1"], FA_RHO)
    t_null = (thr(NULL["p_r"]), thr(NULL["p_b"]))
    t_plan = thr(PLAN["p"])
    t_fa = (thr(FA["rater"]), thr(FA["B1"]))
    icc = PLAN["icc"]
    cnt = {}

    def add(key, ok):
        cnt[key] = cnt.get(key, 0) + int(bool(ok))

    nf_all, nf_noneg = [], []
    for rep in range(R):
        rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(rep,)))
        pre = prefix(S, copy.deepcopy(rng))
        real = SIM.realize(S, rng)
        assert int(pre["elig"].sum()) == real["eligible_bases"]
        rows = real["rows"] + clone_rows(S, med, pre, rng, nspec)
        mk = SIM.masks(rows)
        nrow = len(rows)
        ur, ub = rng.standard_normal(nspec + max(KS)), rng.standard_normal(nspec + max(KS))
        er, eb = rng.standard_normal(nrow), rng.standard_normal(nrow)
        vr, vb = rng.random(nrow), rng.random(nrow)              # unclear draws per plant slot
        fi = faithful_items(np.flatnonzero(pre["elig"]), neg, rng)
        xr, xb = rng.standard_normal(fi["n"]), rng.standard_normal(fi["n"])
        wr, wb = rng.random(fi["n"]), rng.random(fi["n"])        # unclear draws per faithful item
        orig = mk["spec"] < nspec

        def latents(rl, sel):
            spec = mk["spec"][sel]
            ubr = rl * ur + math.sqrt(1 - rl * rl) * ub
            ebr = rl * er + math.sqrt(1 - rl * rl) * eb
            zr = math.sqrt(icc) * ur[spec] + math.sqrt(1 - icc) * er[sel]
            zb = math.sqrt(icc) * ubr[spec] + math.sqrt(1 - icc) * ebr[sel]
            return spec, zr, zb

        # row 1: size at the margin, and the planning cell's power beside it
        for s, cap in SIZE_CELLS:
            sel = mk["sel"][(s, cap)] & orig
            if not sel.any():
                continue
            spec, zr, zb = latents(rl_null, sel)
            dn = (zr < t_null[0]).astype(float) - (zb < t_null[1]).astype(float)
            spec2, zr2, zb2 = latents(rl_plan, sel)
            dp = (zr2 < t_plan).astype(float) - (zb2 < t_plan).astype(float)
            sc = cluster_scores(spec, np.array([dn, dp]))
            lb = percentile_lb(sc, boot.idx(sc.shape[1])[:B])
            lbb = percentile_lb(sc, boot.idx(sc.shape[1]))
            for i, cell in enumerate(("null", "plan")):
                add(("r1", s, cap, cell, "pct2000"), lb[i] > MARGIN + 1e-12)
                add(("r1", s, cap, cell, "pct10000"), lbb[i] > MARGIN + 1e-12)
            if (s, cap) == ("S2", "K2"):
                alt = alt_lbs(sc, boot.idx(sc.shape[1])[:B])
                for meth, v in alt.items():
                    for i, cell in enumerate(("null", "plan")):
                        add(("r1", s, cap, cell, meth), v[i] > MARGIN + 1e-12)
        # row 2: added spec files (S2/K2, planning cell)
        for k in KS:
            sel = mk["sel"][("S2", "K2")] & (mk["spec"] < nspec + k)
            if not sel.any():
                continue
            spec, zr, zb = latents(rl_plan, sel)
            d = (zr < t_plan).astype(float) - (zb < t_plan).astype(float)
            sc = cluster_scores(spec, d[None, :])
            add(("r2", k), percentile_lb(sc, boot.idx(sc.shape[1])[:B])[0] > MARGIN + 1e-12)
            cnt[("r2n", k)] = cnt.get(("r2n", k), 0) + int(sel.sum())
            cnt[("r2s", k)] = cnt.get(("r2s", k), 0) + sc.shape[1]
        # rows 4 and 5: catch NI under the adverse unclear count (S2/K2, planning cell)
        sel = mk["sel"][("S2", "K2")] & orig
        catch_pass = {}
        if sel.any():
            spec, zr, zb = latents(rl_plan, sel)
            cr, cb = zr < t_plan, zb < t_plan
            ds, keys = [], []
            for u in U_R:
                for w in U_B:
                    rr = cr & ~(vr[sel] < u)                       # rater unclear = not caught
                    bb = cb | (vb[sel] < w)                        # B1 unclear = caught
                    ds.append(rr.astype(float) - bb.astype(float))
                    keys.append((u, w))
            sc = cluster_scores(spec, np.array(ds))
            lb = percentile_lb(sc, boot.idx(sc.shape[1])[:B])
            catch_pass = {kk: bool(lb[i] > MARGIN + 1e-12) for i, kk in enumerate(keys)}
        # false alarms, simulated per item (full set and no-¬ subset), under the same unclear counts
        ar = xr < t_fa[0]
        ab = rl_fa * xr + math.sqrt(1 - rl_fa * rl_fa) * xb < t_fa[1]
        nf_all.append(fi["n"])
        nf_noneg.append(int(fi["no_neg"].sum()))
        for u in U_R:
            for w in U_B:
                fr = ar | (wr < u)                                 # rater unclear = flagged
                fb = ab & ~(wb < w)                                # B1 unclear = not flagged
                for sub, m in (("full", np.ones(fi["n"], bool)), ("noneg", fi["no_neg"])):
                    b = int((fb & ~fr & m).sum())
                    c = int((fr & ~fb & m).sum())
                    ok = mcnemar_reject(b, c)
                    add(("fa", sub, u, w), ok)
                    if sub == "full":
                        add(("catch", u, w), catch_pass.get((u, w), False))
                        add(("joint", u, w), ok and catch_pass.get((u, w), False))
        if log and (rep + 1) % 200 == 0:
            log(f"replicate {rep + 1}/{R}")
    return {"cnt": cnt, "R": R, "med": med, "nf_all": nf_all, "nf_noneg": nf_noneg,
            "latent": {"null": rl_null, "plan": rl_plan, "fa": rl_fa}}


# ---------------------------------------------------------------- the report data

def rate(k: int, R: int) -> dict:
    p = k / R
    return {"passes": k, "R": R, "rate": round(p, 4), "mcse": round(math.sqrt(p * (1 - p) / R), 4)}


def qn(x: list) -> dict:
    a = np.array(x)
    return {"mean": round(float(a.mean()), 2), "q05": int(np.quantile(a, 0.05, method="lower")),
            "q95": int(np.quantile(a, 0.95, method="higher"))}


def exact_over_n(ns: list, p10: float, p01: float) -> float:
    cache: dict = {}
    for n in ns:
        if n not in cache:
            cache[n] = mcnemar_power_cells(n, p10, p01)
    return float(np.mean([cache[n] for n in ns]))


def build(quick: bool, log=None) -> dict:
    grid = QUICK if quick else FULL
    S = SIM.load_structure()
    res = simulate(S, grid, log)
    c, R = res["cnt"], res["R"]
    g = lambda *k: c.get(k, 0)                               # noqa: E731
    r1 = []
    for s, cap in SIZE_CELLS:
        for meth in ("pct2000", "pct10000") + (("t", "bca", "stud") if (s, cap) == ("S2", "K2") else ()):
            r1.append({"stratum": s, "cap": cap, "method": meth, "size": rate(g("r1", s, cap, "null", meth), R),
                       "power": rate(g("r1", s, cap, "plan", meth), R)})
    s22 = next(x for x in r1 if (x["stratum"], x["cap"], x["method"]) == ("S2", "K2", "pct2000"))
    flag = s22["size"]["rate"] > SIZE_FLAG
    holds = [x["method"] for x in r1 if (x["stratum"], x["cap"]) == ("S2", "K2")
             and x["size"]["rate"] <= FA["alpha"] + 2 * x["size"]["mcse"]]
    r2 = [{"k": k, "n_mean": round(g("r2n", k) / R, 2), "m_mean": round(g("r2s", k) / R, 2), **rate(g("r2", k), R)}
          for k in KS]
    reach = next((x["k"] for x in r2 if x["rate"] >= 0.8), None)
    cells = fa_cells(0.0, 0.0)
    r3 = {"faithful_n": qn(res["nf_all"]), "no_neg_n": qn(res["nf_noneg"]),
          "full": {"sim": rate(g("fa", "full", 0.0, 0.0), R), "exact_over_n": round(exact_over_n(res["nf_all"], *cells), 4),
                   "exact_at_100": round(mcnemar_power_cells(100, *cells), 4)},
          "no_neg": {"sim": rate(g("fa", "noneg", 0.0, 0.0), R),
                     "exact_over_n": round(exact_over_n(res["nf_noneg"], *cells), 4)}}
    r4 = []
    for u in U_R:
        for w in U_B:
            cl = fa_cells(u, w)
            r4.append({"u_rater": u, "u_B1": w, "catch_S2_K2": rate(g("catch", u, w), R),
                       "fa_full": {"sim": rate(g("fa", "full", u, w), R),
                                   "exact_over_n": round(exact_over_n(res["nf_all"], *cl), 4)},
                       "fa_no_neg": {"sim": rate(g("fa", "noneg", u, w), R),
                                     "exact_over_n": round(exact_over_n(res["nf_noneg"], *cl), 4)}})
    r5 = [{"u_rater": u, "u_B1": w, "catch": rate(g("catch", u, w), R), "fa": rate(g("fa", "full", u, w), R),
           "joint": rate(g("joint", u, w), R),
           "product_of_marginals": round(g("catch", u, w) / R * g("fa", "full", u, w) / R, 4)}
          for u, w in ((0.0, 0.0), (0.05, 0.0), (0.05, 0.05))]
    med = res["med"]
    return {"meta": {"seed_text": SEED_TEXT, "seed_int": str(SEED), "seed_b": SIM.SEED_B, "R": R, "B": grid["B"],
                     "B_big": grid["B_big"], "margin": MARGIN, "planning_cell": PLAN, "null_cell": NULL,
                     "quick": quick, "numpy": np.__version__,
                     "latent_rho": {k: round(v, 4) for k, v in res["latent"].items()},
                     "inputs": {str(p.relative_to(SR)): sha256(p.read_bytes()) for p in PINNED_INPUTS
                                if p.name != "extra.py"}},
            "row1_size": {"rows": r1, "size_S2_K2_pct2000_above_0.07": flag, "methods_holding_size_S2_K2": holds},
            "row2_added_spec_files": {"median_spec_file": {k: med[k] for k in ("spec", "expected_S2_K2", "n_positive",
                                                                                 "n_specs", "base_names",
                                                                                 "expected_range")},
                                      "rows": r2, "first_k_reaching_0.8": reach},
            "row3_no_neg_false_alarms": r3, "row4_unclear": r4, "row5_joint": r5,
            "row6_spec_file_source": {} if quick else row6()}


# ---------------------------------------------------------------- row 6 (count only)

FW = ROOT / "research" / "next-paper" / "fresh-writer"
STRATA_CHECKS = ("positivity", "conservation", "consistency", "tvd_harten", "tv_increase", "max_principle_violation",
                 "monotonicity", "entropy_stability")          # select_pilot.STRATA
UID_BASE = {"benchmark/outside": "benchmark/outside/specs", "benchmark/scheme-claims": "benchmark/scheme-claims"}
CAT = {"used": "already used by a current base",
       "not_in_store": "no reference: never measured in the pinned store (MAIN_STORE)",
       "no_lean": "no reference: in the store, but no whole-statement `proven (Lean)` verdict of a population check",
       "no_ref_other": "no reference: other",
       "system": "ineligible: system spec (the population drops systems, select_pilot.py)",
       "no_pop": "ineligible: no population unit (other)",
       "cluster": "ineligible: every unit's cluster already holds a base (same store statement; select_bases.py "
                  "takes one base per uncovered cluster)",
       "ok": "qualifies"}


def _spec_kind(d) -> str | None:
    if not isinstance(d, dict) or "name" not in d:
        return None
    if "pde" in d and "scheme" in d:
        flux = d["pde"].get("flux") if isinstance(d["pde"], dict) else None
        return "system-scheme" if isinstance(flux, list) else "scalar-scheme"
    if "kind" in d:
        return f"kind:{d['kind']}"
    if "named_claims" in d:
        return "class"
    return None


def _uid_file(uid: str) -> str:
    if " [" in uid:
        pre, rest = uid.split(" ", 1)
        return posixpath.normpath(posixpath.join(UID_BASE[pre], json.loads(rest)[0]))
    return uid


def row6() -> dict:
    """Committed scheme spec files (a JSON outside research/ with `name`, `pde`, `scheme`) that no current base uses,
    that have a reference statement in the fresh-writer harness (`harness/data/references.json`, built by
    `harness/reference.py` from `store_units.json`, itself from the pinned store only), and that pass the base filter
    (a population.txt unit, i.e. a whole-statement `proven (Lean)` verdict of a population check on a scalar spec,
    in a cluster that holds no base yet). Counts files and units only: no sites, no plants."""
    rd = lambda p: json.loads(p.read_text())               # noqa: E731
    tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files", "*.json"], capture_output=True, text=True,
                             check=True).stdout.split()
    specs, research_copies = {}, 0
    for f in tracked:
        try:
            k = _spec_kind(json.loads((ROOT / f).read_text()))
        except (ValueError, UnicodeDecodeError, FileNotFoundError):
            continue
        if k is None:
            continue
        if f.startswith("research/"):
            research_copies += 1
            continue
        specs[f] = k
    bases = json.loads((HERE / "structure.json").read_text())["bases"]
    used = {b["spec_file"] for b in bases}
    base_clusters = {b["cluster"] for b in bases}
    su = rd(FW / "harness" / "data" / "store_units.json")
    refs = rd(FW / "harness" / "data" / "references.json")["references"]
    su_by_key = {u["key"]: u for u in su["units"]}
    assert set(su_by_key) == set(refs)
    pn = (ROOT / "papers" / "scheme-claims" / "paper_numbers.py").read_text()
    main_store = re.search(r'^MAIN_STORE = HERE / "([^"]+)"', pn, re.M).group(1)
    assert su["store"].endswith(main_store), (su["store"], main_store)
    ref_units: dict = {}
    for u in su["units"]:
        ref_units.setdefault(u["spec_file"], []).append(u["key"])
    mp = rd(FW / "harness" / "controls-v3c" / "population_map.json")["units"]
    pop: dict = {}
    for line in (FW / "population.txt").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        c = [x.strip() for x in line.split(" | ")]
        pop.setdefault(su_by_key[mp[c[0]]["key"]]["spec_file"], []).append((c[0], c[-1]))
    in_store, lean_strata = set(), set()
    for uid, rec in rd(ROOT / su["store"])["specs"].items():
        f = _uid_file(uid)
        in_store.add(f)
        if any(v.get("guarantee", "").startswith("proven (Lean)") and v.get("lean_check") in STRATA_CHECKS
               for v in rec.get("claims", [])):
            lean_strata.add(f)
    for u in su["units"]:
        if u["source"] == "store":
            assert _uid_file(u["uid"]) == u["spec_file"], u["uid"]
    assert used <= set(specs), sorted(used - set(specs))
    rows = {}
    for f, k in sorted(specs.items()):
        if not k.endswith("-scheme"):
            continue
        n_ref, n_pop = len(ref_units.get(f, [])), len(pop.get(f, []))
        if f in used:
            c = "used"
        elif not n_ref:
            c = "not_in_store" if f not in in_store else "no_lean" if f not in lean_strata else "no_ref_other"
        elif k == "system-scheme":
            c = "system"
        elif not n_pop:
            c = "no_pop"
        elif all(cl in base_clusters for _, cl in pop[f]):
            c = "cluster"
        else:
            c = "ok"
        rows[f] = {"category": c, "reference_units": n_ref, "population_units": n_pop,
                   "clusters": sorted({cl for _, cl in pop.get(f, [])})}
    cats = {CAT[k]: sum(r["category"] == k for r in rows.values()) for k in CAT}
    by_dir: dict = {}
    for f in rows:
        d = f.rsplit("/", 1)[0]
        by_dir[d] = by_dir.get(d, 0) + 1
    q = [f for f, r in rows.items() if r["category"] == "ok"]
    return {"store": su["store"], "scheme_spec_files": len(rows), "by_dir": dict(sorted(by_dir.items())),
            "other_spec_shaped_files": sum(not k.endswith("-scheme") for k in specs.values()),
            "research_copies_excluded": research_copies, "used_spec_files": len(used),
            "files_with_reference": len(ref_units), "reference_units": len(refs),
            "other_kind_files_with_reference": sum(f not in rows for f in ref_units),
            "categories": cats,
            "unused_with_reference": {f: {**r, "category": CAT[r["category"]]} for f, r in rows.items()
                                      if r["category"] not in ("used",) and r["reference_units"]},
            "qualifying_files": q, "qualifying_reference_units": sum(rows[f]["reference_units"] for f in q),
            "qualifying_population_units": sum(rows[f]["population_units"] for f in q)}


# ---------------------------------------------------------------- the report

def fmt(x: float) -> str:
    return f"{x:.3f}"


def pm(r: dict) -> str:
    return f"{fmt(r['rate'])} ± {fmt(r['mcse'])}"


METHOD = {"pct2000": "percentile, 100th of 2000 (section 12 as sim.py runs it)",
          "pct10000": "percentile, 500th of 10000 (the study's B)",
          "t": "cluster-level t, df m - 1", "bca": "BCa percentile (B 2000, jackknife over spec files)",
          "stud": "studentized bootstrap (B 2000)"}


def render(o: dict) -> str:
    m = o["meta"]
    R = m["R"]
    q = " (QUICK run, test fixture only)" if m["quick"] else ""
    L = ["# Seeded referee: power simulation, extra rows (reported only)" + q, "",
         "Written by `extra.py`; do not edit. `uv run python research/next-paper/seeded-referee/power/extra.py" +
         (" --quick" if m["quick"] else "") + " --check` reproduces this file, `" +
         OUTS[m["quick"]]["json"].name + "` and `" + OUTS[m["quick"]]["sums"].name + "` byte for byte.", "",
         "**Nothing here changes the decision.** `DECISION_RULE.md` was applied by `sim.py` (`SIM.md`): S2 under K2, "
         "the fallback, planning power 0.664. These rows are reported beside it.", "",
         f"Seed: sha256 of `{m['seed_text']}` as an integer (numpy SeedSequence, one spawn key per replicate). R = {R} "
         f"replicates; every row is computed on the same replicates (one shared draw of bases, sites, truth, "
         f"certification, latent outcomes and faithful items per replicate). The structure, outcome model and "
         f"bootstrap draws are `sim.py`'s (imported, not copied): its `realize`, `masks`, its latent threshold model "
         f"and the study's SEED_B draws, the first B = {m['B']} (and {m['B_big']}) of them. Because the seed differs, "
         f"the planning-cell power here is a fresh Monte Carlo estimate of the one in `SIM.md`, not the same number.",
         ""]
    # row 1
    r1 = o["row1_size"]
    L += ["## 1. Size of the catch NI test at the margin", "",
          f"Null at the boundary: true rater catch {NULL['p_r']}, B1 {NULL['p_b']} (difference -0.15 = the margin), "
          f"binary per-plant correlation {NULL['rho']} (latent {m['latent_rho']['null']}), spec-file ICC "
          f"{NULL['icc']}. Size = the share of replicates whose lower bound exceeds -0.15 (nominal 0.05). Power = the "
          f"same test at the planning cell (p 0.7 both, rho 0.3, ICC 0.1). ± is the Monte Carlo SE.", "",
          "| stratum | cap | bound | size (nominal 0.05) | power at the planning cell |", "|---|---|---|---:|---:|"]
    for x in r1["rows"]:
        L.append(f"| {x['stratum']} | {x['cap']} | {METHOD[x['method']]} | {pm(x['size'])} | {pm(x['power'])} |")
    s22 = next(x for x in r1["rows"] if (x["stratum"], x["cap"], x["method"]) == ("S2", "K2", "pct2000"))
    L += ["", f"Size of the section 12 test at S2/K2: {pm(s22['size'])}; "
          + ("above 0.07, so the alternatives are part of this row." if r1["size_S2_K2_pct2000_above_0.07"] else
             "not above 0.07 (the alternatives are shown anyway).") +
          " Bounds at S2/K2 whose size is within 2 MC SE of 0.05 or below: " +
          (", ".join(METHOD[x] for x in r1["methods_holding_size_S2_K2"]) or "none") + ".", ""]
    # row 2
    r2 = o["row2_added_spec_files"]
    md = r2["median_spec_file"]
    L += ["## 2. Power vs added spec files (S2/K2, planning cell)", "",
          f"Each added spec file is a copy of the median S2 spec file: `{md['spec']}` (expected S2/K2 plants "
          f"{md['expected_S2_K2']}, the lower median of the {md['n_positive']} S2 spec files, those with an O, C or D "
          f"site whose route class is not `refute`; their range {md['expected_range'][0]}-{md['expected_range'][1]}. "
          f"The other {md['n_specs'] - md['n_positive']} reach S2 at most through the calibration prior's leak (a "
          "`refute` site that comes out TRUE or UNKNOWN), under 0.1 plants a replicate. Its bases: " +
          ", ".join(md["base_names"]) +
          "). A copy's bases are new texts, eligible with the replicate's writer-run rate; their sites, route "
          "classes, truth and certification are drawn as for the originals; each copy is its own analysis cluster "
          "with its own spec-file effect.", "",
          "| added spec files k | expected n | spec files in the test | power |", "|---:|---:|---:|---:|"]
    for x in r2["rows"]:
        L.append(f"| {x['k']} | {x['n_mean']} | {x['m_mean']} | {pm(x)} |")
    L += ["", "First k with power >= 0.8: " + (str(r2["first_k_reaching_0.8"]) if r2["first_k_reaching_0.8"] is not None
                                               else f"not reached by k = {max(KS)}") +
          ". This informs a supply decision; it is not a rule.", ""]
    # row 3
    r3 = o["row3_no_neg_false_alarms"]
    L += ["## 3. False alarms on the faithful items without a leading ¬", "",
          f"Exact one-sided McNemar (alpha {FA['alpha']}), false alarms rater {FA['rater']} vs B1 {FA['B1']}, binary "
          f"correlation {FA_RHO}, items independent. The faithful items per replicate: n = 100 if >= 50 bases are "
          "eligible, else 2 x eligible; half unmutated texts (on distinct bases, drawn uniformly from the eligible), "
          "half rewrites (drawn uniformly over the remaining per-base slots: at most 2 items per base). An item has a "
          "leading ¬ iff its base does (the 20 REFUTED bases of 73: 18 of the 56 new, 2 of the 17 arm S; checked "
          "when this was written: on all 73 bases, REFUTED = the writer text and the reference statement begin "
          f"with ¬), except that a rewrite of a ¬ base loses the ¬ with probability {NEG_MOVE} (an assumption: the "
          "polarity rewrites can move the negation inward). A rewrite of a base without ¬ is assumed never to gain "
          "a leading one.", "",
          "| set | n mean (5-95%) | power, exact over the replicates' n | power, simulated |",
          "|---|---|---:|---:|",
          f"| full | {r3['faithful_n']['mean']} ({r3['faithful_n']['q05']}-{r3['faithful_n']['q95']}) | "
          f"{fmt(r3['full']['exact_over_n'])} | {pm(r3['full']['sim'])} |",
          f"| no leading ¬ | {r3['no_neg_n']['mean']} ({r3['no_neg_n']['q05']}-{r3['no_neg_n']['q95']}) | "
          f"{fmt(r3['no_neg']['exact_over_n'])} | {pm(r3['no_neg']['sim'])} |", "",
          f"Full set at n = 100: {fmt(r3['full']['exact_at_100'])} (SIM.md: 0.944).", ""]
    # row 4
    L += ["## 4. Adverse count of `unclear` verdicts", "",
          "Each verdict is `unclear` independently of the item with rate u (rater) or u_B1 (B1), and otherwise as "
          "in the model. Adverse count: on faithful items a rater `unclear` counts as flagged and a B1 `unclear` as "
          "not flagged; on catch targets a rater `unclear` counts as not caught and a B1 `unclear` as caught. So the "
          "rater's false-alarm rate is u + (1 - u) 0.10 and B1's (1 - u_B1) 0.25; the rater's catch (1 - u) 0.7 and "
          "B1's u_B1 + (1 - u_B1) 0.7.", "",
          "| u rater | u B1 | catch NI S2/K2 power | false alarms, full set: exact over n | simulated | "
          "no-¬ subset: exact over n |", "|---:|---:|---:|---:|---:|---:|"]
    for x in o["row4_unclear"]:
        L.append(f"| {x['u_rater']} | {x['u_B1']} | {pm(x['catch_S2_K2'])} | {fmt(x['fa_full']['exact_over_n'])} | "
                 f"{pm(x['fa_full']['sim'])} | {fmt(x['fa_no_neg']['exact_over_n'])} |")
    # row 5
    L += ["", "## 5. Joint (intersection-union) power", "",
          "Catch NI (S2/K2, planning cell, section 12 bound) and false alarms (full set) in the same replicate, one "
          "shared draw of bases. The two tests share only the base draw (eligibility moves the faithful n); the "
          "model has no link between a rater's catch and its false alarms, so the joint rate is close to the "
          "product of the marginals.", "",
          "| u rater | u B1 | catch | false alarms | both | product of marginals |", "|---:|---:|---:|---:|---:|---:|"]
    for x in o["row5_joint"]:
        L.append(f"| {x['u_rater']} | {x['u_B1']} | {pm(x['catch'])} | {pm(x['fa'])} | {pm(x['joint'])} | "
                 f"{fmt(x['product_of_marginals'])} |")
    # row 6
    L += ["", "## 6. A rule-based source of new spec files (count only)", ""] + render_row6(o["row6_spec_file_source"])
    L += ["", "## Inputs (sha256)", ""] + [f"- `{k}`: `{v}`" for k, v in m["inputs"].items()] + [""]
    return "\n".join(L)


def render_row6(x: dict) -> list:
    if not x:
        return ["Not computed in the quick run (it reads the repository's committed spec files; the full run does)."]
    L = ["Candidate rule: every committed scheme spec file (a JSON outside `research/` with `name`, `pde` and "
         "`scheme`) that no current base uses, that has a reference statement in the fresh-writer harness "
         "(`harness/data/references.json`; `harness/reference.py` builds it from `store_units.json`, which takes its "
         f"texts only from the pinned store `{x['store']}`), and that passes the base filter (a `population.txt` unit: "
         "a whole-statement `proven (Lean)` verdict of a population check on a scalar spec, in a cluster that holds no "
         "base yet, since `bases/select_bases.py` takes one base per uncovered cluster). Files counted, nothing else: "
         "no sites, route classes or plants.", "",
         f"Scheme spec files committed: {x['scheme_spec_files']} (" +
         ", ".join(f"`{d}` {n}" for d, n in x["by_dir"].items()) + f"). Not counted: {x['other_spec_shaped_files']} "
         f"spec-shaped files of other kinds (class specs, reconstructions, limiters, ...; "
         f"{x['other_kind_files_with_reference']} of them with a reference) and "
         f"{x['research_copies_excluded']} copies under `research/`. Files with a reference: "
         f"{x['files_with_reference']} ({x['reference_units']} reference units).", "",
         "| category | spec files |", "|---|---:|"]
    L += [f"| {k} | {v} |" for k, v in x["categories"].items() if v or k == CAT["ok"]]
    L += ["", "Unused files that do have a reference:", "", "| spec file | reference units | population units | "
          "clusters | category |", "|---|---:|---:|---|---|"]
    L += [f"| `{f}` | {r['reference_units']} | {r['population_units']} | {', '.join(r['clusters']) or '-'} | "
          f"{r['category']} |" for f, r in x["unused_with_reference"].items()]
    L += ["", f"**Qualifying: {len(x['qualifying_files'])} spec files, {x['qualifying_reference_units']} reference "
          f"units.**" + (" The rule is mechanical to state but yields nothing: every committed scheme spec with a "
                         "Lean reference is already used, is a system spec, or duplicates a base's statement (same "
                         "cluster). Any new spec file needs new Lean work first (a measurement in a new store, then the "
                         "reference sanity run), plus a new population and base selection past their pins, or a hand "
                         "pick. It is not a mechanical source of new spec files." if not x["qualifying_files"] else
                         " Qualifying: " + ", ".join(f"`{f}`" for f in x["qualifying_files"]) + "."),
          "", "This count reads the repository: `--check` of the full run differs if the committed spec files, the "
          "store units, the references or the population change."]
    return L


def outputs(quick: bool, log=None) -> dict[Path, str]:
    o = build(quick, log)
    f = OUTS[quick]
    out = {f["json"]: dump(o), f["md"]: render(o)}
    files = sorted(PINNED_INPUTS + [f["json"], f["md"]])
    lines = [f"{sha256(out[p].encode() if p in out else p.read_bytes())}  {p.relative_to(SR)}" for p in files]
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

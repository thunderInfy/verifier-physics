"""Seeded referee: PREREG section 12's statistics and section 16's headline fill, from `scoring/score_items.py` outputs.

Written and tested on synthetic scored files only (`tests/test_seeded_analysis.py`), before any main-run output
existed. `ANALYSIS.md` holds the Readings (A1, A2, ...) of PREREG this script relies on and maps every row to its
function.

Inputs: one directory of scored files (one per bundle) per role. Main roles: --rater (confirmatory, Codex),
--descriptive (Claude), --b1 (B1 plain), optional --b0 and --b1-ref (reference-access B1; "not run" when absent).
Optional pilot roles (--pilot-rater, --pilot-descriptive, --pilot-b1) feed a separate block: the pilot is burned
(section 14) and is in no main rate. Optional --implication-v1 <implication/implication.json> (the committed rule) and
--implication-v2 <implication/v2/implication.json> (PREREG Amendment 5's printing-only variant) each add their own
block of implication sensitivity rows, side by side; v2 never replaces v1.

Refusals (exit 2, nothing written): a scored file against another key, files against mixed keys, a bundle or item
scored twice in one role, a role holding a bundle of another run (a pilot file given to a main role, or the reverse),
an unknown bundle, a file whose items are not its bundle's, an implication file that is not the rule its flag names or
does not cover every key target, and a section 16 catch-note wording without exactly one "(O, C, D-narrowing)"
(PREREG Amendment 6).

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/analysis/analyze.py --rater D1 --descriptive D2 --b1 D3 \\
      [--b0 D] [--b1-ref D] [--pilot-rater D --pilot-descriptive D --pilot-b1 D] [--implication-v1 F] [--implication-v2 F] \\
      [--B 10000] --out analysis.json [--md analysis.md]
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SR = HERE.parent
sys.path.insert(0, str(SR / "scoring"))
import agreement as AG  # noqa: E402
import score_items as SI  # noqa: E402

_spec = importlib.util.spec_from_file_location("sr_analysis_extra", SR / "power" / "extra.py")
EXTRA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EXTRA)
SIM = EXTRA.SIM

PREREG = SR / "PREREG.md"
PLANTS = SR / "draw" / "plants.json"
POWER93 = SR / "key" / "POWER93.md"
FORMAT = "seeded-referee analysis, v1"
ALPHA = Fraction(5, 100)
MARGIN = Fraction(-15, 100)
MDG = Fraction(15, 100)                       # section 12: "The minimum detectable false-alarm gap is about 15 points"
SUPPLY_N_TRUE = 85
ATOMS = ("O", "C", "D", "N", "Q-b", "Q-a")
DIFFABLE = ("O", "C", "D")
STRATA = SI.STRATA
MAIN_ROLES = ("rater", "descriptive", "b1", "b0", "b1_ref")
PILOT_ROLES = ("pilot_rater", "pilot_descriptive", "pilot_b1")
REQUIRED = ("rater", "descriptive", "b1")
NI_SIZE = "measured size 0.063 ± 0.004 at the margin, S2/K2 (power/EXTRA.md section 1)"
T_NOTE = "size 0.051, planning power 0.595 (power/EXTRA.md section 1)"
FIXED = {"catch_planning_power": "0.66", "fa_planning_power": "0.944", "joint_planning_power": "0.605"}
POWER93_LINE = "power 0.726 (MC SE 0.014) at the main run's n = 93, 20 spec files"
POWER93_FILL = {"pow": "0.726 (MC SE 0.014; key/POWER93.md, n = 93, 20 spec files)", "p0": "0.7"}
UNFILLED_POW = ("UNFILLED: power at the analysed n needs draw/supply.py's resample on those plants' spec files; "
                "no committed code runs it")
VARIANTS = {"both_pass": "Both pass.", "fa_pass_ni_fail": "False alarms pass, non-inferiority fails.",
            "fa_fail": "False alarms fail.", "underpowered": "Underpowered."}
NOT_RUN = "not run"
CATCH_MARKER = "(O, C, D-narrowing)"            # PREREG Amendment 6: the clause ends here outside "Both pass."
IMPLICATION = {   # flag -> (the file's "rule" field, label); v2 is printed beside v1, never instead of it (Amendment 5)
    "v1": ("implication/RULES.md", "v1: the committed rule (implication/RULES.md); sensitivity / descriptive "
                                   "(implication, not a test)"),
    "v2": ("implication/v2/RULES.md", "v2: PREREG Amendment 5's printing-only variant (revised after v1's class "
                                      "counts), beside v1, never instead of it; sensitivity / descriptive "
                                      "(implication, not a test)")}
NO_IMPLICATION = "implication results not given"


class Refused(RuntimeError):
    pass


# ---------------------------------------------------------------- small helpers

def r6(x) -> float | None:
    return None if x is None else round(float(x), 6)


def fx(q: Fraction) -> str:
    return f"{q.numerator}/{q.denominator}"


def dumps(x) -> str:
    return json.dumps(x, sort_keys=True, ensure_ascii=False, indent=1) + "\n"


def ceil_frac(B: int, num: int, den: int) -> int:
    """ceil(B * num / den) in integers (no float rounding at the rank)."""
    return -(-B * num // den)


# ---------------------------------------------------------------- exact tests and intervals

def mcnemar(b: int, c: int) -> dict:
    """Section 12's exact one-sided McNemar: b = B1 alarms and the rater does not, c = the reverse;
    p = P(Bin(b + c, 1/2) >= b). b + c = 0 gives p = 1 (Reading A4's companion: no discordant pair, no evidence)."""
    n = b + c
    p = Fraction(sum(math.comb(n, k) for k in range(b, n + 1)), 2 ** n)
    return {"b": b, "c": c, "discordant": n, "p": float(p), "p_exact": fx(p), "alpha": float(ALPHA),
            "reject": p <= ALPHA}


def _logpmf(k: int, n: int, p: float) -> float:
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(p) + \
        (n - k) * math.log1p(-p)


def binom_ge(k: int, n: int, p: float) -> float:
    return math.fsum(math.exp(_logpmf(j, n, p)) for j in range(k, n + 1))


def binom_le(k: int, n: int, p: float) -> float:
    return math.fsum(math.exp(_logpmf(j, n, p)) for j in range(0, k + 1))


def clopper_pearson(k: int, n: int) -> list | None:
    """Exact two-sided 95% interval: lower solves P(X >= k | p) = 0.025 (0 at k = 0), upper P(X <= k | p) = 0.025
    (1 at k = n). Bisection, 200 steps."""
    if n == 0:
        return None
    lo, hi = 0.0, 1.0
    if k > 0:
        a, b = 0.0, 1.0
        for _ in range(200):
            mid = (a + b) / 2
            if binom_ge(k, n, mid) < 0.025:
                a = mid
            else:
                b = mid
        lo = (a + b) / 2
    if k < n:
        a, b = 0.0, 1.0
        for _ in range(200):
            mid = (a + b) / 2
            if binom_le(k, n, mid) > 0.025:
                a = mid
            else:
                b = mid
        hi = (a + b) / 2
    return [r6(lo), r6(hi)]


def no_event_bound(m: int) -> float:
    """PREREG-S section 11's one-sided 95% bound for a rate with no event over m units or clusters: 1 - 0.05^(1/m)."""
    return 1 - 0.05 ** (1 / m)


def unit_row(k: int, n: int, m: int) -> dict:
    """k/n with the Clopper-Pearson interval, and m (spec files) beside n as the effective n."""
    out = {"k": k, "n": n, "effective_n_spec_files": m, "rate": r6(k / n) if n else None,
           "cp95": clopper_pearson(k, n)}
    if n and k == 0:
        out["no_event_one_sided_95"] = r6(no_event_bound(n))
        out["rule_of_three"] = r6(3 / n)
    if n and k == n:
        out["all_event_one_sided_95_lower"] = r6(1 - no_event_bound(n))
    return out


_BOOTS: dict = {}


def boot(B: int):
    if B not in _BOOTS:
        _BOOTS[B] = SIM.Boot(B)
    return _BOOTS[B]


def cluster_scores(units: list) -> tuple[list, list, int]:
    """units: [(cluster, integer outcome)] -> (sorted clusters, integer scores s_j, L) with cluster mean_j = s_j / L
    (L = lcm of the cluster sizes), so every replicate mean is an exact fraction."""
    clusters = sorted({c for c, _ in units})
    tot = {c: 0 for c in clusters}
    cnt = {c: 0 for c in clusters}
    for c, v in units:
        tot[c] += v
        cnt[c] += 1
    L = math.lcm(*cnt.values())
    return clusters, [tot[c] * (L // cnt[c]) for c in clusters], L


def replicate_sums(s: list, L: int, B: int) -> list:
    """Sorted exact replicate sums over the study's draws (sim.Boot, SEED_B); replicate mean = sum / (m L)."""
    m = len(s)
    idx = boot(B).idx(m)
    big = m * max(1, max(abs(x) for x in s)) >= 2 ** 62
    arr = np.array(s, dtype=object if big else np.int64)
    reps = arr[idx].sum(axis=1)
    return sorted(int(x) for x in reps)


def cluster_row(units: list, B: int, rate: bool = True) -> dict:
    """Cluster mean of unit outcomes with the percentile cluster bootstrap (two-sided 95%: the ceil(0.025 B)-th
    smallest and largest replicate). For a rate (outcomes 0/1) with every cluster at 0 (or 1), the one-sided
    no-event bound over m replaces the bootstrap side that would be degenerate."""
    if not units:
        return {"m": 0, "mean": None, "boot95": None, "B": B}
    clusters, s, L = cluster_scores(units)
    m = len(clusters)
    den = m * L
    est = Fraction(sum(s), den)
    srt = replicate_sums(s, L, B)
    k = ceil_frac(B, 25, 1000)
    lo, hi = Fraction(srt[k - 1], den), Fraction(srt[B - k], den)
    out = {"m": m, "mean": r6(est), "mean_exact": fx(est), "B": B,
           "boot95": [r6(lo), r6(hi)], "boot95_exact": [fx(lo), fx(hi)], "boot95_ranks": [k, B - k + 1]}
    if rate and est == 0:
        out["boot95"] = [0.0, r6(no_event_bound(m))]
        out["boot95_exact"] = None
        out["no_event_one_sided_95"] = r6(no_event_bound(m))
    if rate and est == 1:
        out["boot95"] = [r6(1 - no_event_bound(m)), 1.0]
        out["boot95_exact"] = None
        out["all_event_one_sided_95_lower"] = r6(1 - no_event_bound(m))
    return out


def one_sided(units: list, B: int) -> dict:
    """The difference's one-sided 95% percentile bounds: lower = the ceil(0.05 B)-th smallest replicate (the 500th of
    10000; sim.lower_bound's rank), upper = the ceil(0.05 B)-th largest. Exact fractions."""
    clusters, s, L = cluster_scores(units)
    m = len(clusters)
    den = m * L
    srt = replicate_sums(s, L, B)
    k = ceil_frac(B, 5, 100)
    lb, ub = Fraction(srt[k - 1], den), Fraction(srt[B - k], den)
    est = Fraction(sum(s), den)
    return {"m": m, "B": B, "estimate": r6(est), "estimate_exact": fx(est), "lb": r6(lb), "lb_exact": fx(lb),
            "lb_rank": k, "ub": r6(ub), "ub_exact": fx(ub), "ub_rank_from_top": k,
            "_lb": lb, "_ub": ub, "_scores": [Fraction(x, L) for x in s]}


def t_bound(scores: list, B: int) -> float | None:
    """The cluster-level t bound (df m - 1), from power/extra.py's alt_lbs (est - t_0.95,m-1 sd / sqrt m)."""
    m = len(scores)
    if m < 2:
        return None
    arr = np.array([[float(x) for x in scores]])
    return r6(EXTRA.alt_lbs(arr, boot(B).idx(m))["t"][0])


def tango_lb(b: int, c: int, n: int) -> float | None:
    """Tango's score bound for a paired difference of proportions, Delta = p_rater - p_B1: b = rater yes and B1 no,
    c = the reverse. One-sided 95% lower bound (Reading A2): the Delta in (-1, Delta_hat] with Z(Delta) = z_0.95,
    Z = (b - c - n Delta) / sqrt(n (2 p21 + Delta (1 - Delta))), p21 the constrained MLE."""
    if n == 0:
        return None
    if c == n:
        return -1.0
    z = SIM.nquantile(0.95)

    def Z(d: float) -> float:
        W = -(b + c) + (2 * n - b + c) * d
        p21 = (-W + math.sqrt(max(W * W + 8 * n * c * d * (1 - d), 0.0))) / (4 * n)
        var = n * (2 * p21 + d * (1 - d))
        num = b - c - n * d
        if var <= 0:
            return math.inf if num > 0 else (-math.inf if num < 0 else 0.0)
        return num / math.sqrt(var)

    lo, hi = -1.0, (b - c) / n
    for _ in range(200):
        mid = (lo + hi) / 2
        if Z(mid) > z:
            lo = mid
        else:
            hi = mid
    return r6(hi)


# ---------------------------------------------------------------- loading the roles

def file_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read_dir(d: Path) -> list:
    files = sorted(d.glob("*.json"))
    if not files:
        raise Refused(f"{d}: no scored files")
    out = []
    for p in files:
        try:
            s = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            raise Refused(f"{p.name}: not JSON")
        if not isinstance(s, dict) or s.get("format") != SI.FORMAT:
            raise Refused(f"{p.name}: not a score_items.py output")
        out.append((p, s))
    return out


def load_roles(dirs: dict, key: dict, key_sha: str) -> dict:
    """dirs: {role: Path or None}. Every check before any number."""
    raw = {role: read_dir(Path(d)) for role, d in dirs.items() if d is not None}
    shas = sorted({s["key_sha256"] for files in raw.values() for _, s in files})
    if len(shas) > 1:
        raise Refused(f"mixed keys: the scored files name {len(shas)} key sha256s")
    if shas and shas[0] != key_sha:
        raise Refused(f"scored against another key: {shas[0]} is not key.json's {key_sha}")
    runs = {b["id"]: b["run"] for b in key["bundles"]}
    roles = {}
    for role, files in raw.items():
        want = "pilot" if role.startswith("pilot_") else "main"
        recs, bundles, names, raters = {}, [], [], set()
        for p, s in files:
            bid = s.get("bundle")
            try:
                items = SI.bundle_items(key, bid)
            except SI.KeyRefused as ex:
                raise Refused(f"{role}: {p.name}: {ex}")
            if runs[bid] != want or s.get("run") != want:
                raise Refused(f"{role}: {p.name} covers items of run {runs[bid]!r}; this role takes run {want!r}")
            if bid in bundles:
                raise Refused(f"{role}: bundle {bid} is scored twice")
            if [r["item_id"] for r in s["items"]] != [it["item_id"] for it in items]:
                raise Refused(f"{role}: {p.name}: its items are not bundle {bid}'s")
            for r in s["items"]:
                if r["item_id"] in recs:
                    raise Refused(f"{role}: item {r['item_id']} is scored twice")
                recs[r["item_id"]] = r
            bundles.append(bid)
            names.append({"file": p.name, "sha256": file_sha(p), "bundle": bid})
            raters.add(s.get("rater"))
        absent = sorted(b["id"] for b in key["bundles"] if b["run"] == want and b["id"] not in bundles)
        roles[role] = {"recs": recs, "files": names, "bundles": sorted(bundles), "absent_bundles": absent,
                       "raters": sorted(str(x) for x in raters), "run": want}
    return roles


def burned_ids(key: dict) -> set:
    """Section 14: the pilot's items are burned. Every run-'pilot' item and every id the key's `pilot` lists."""
    out = {it["item_id"] for it in key["items"] if it["run"] == "pilot"}
    for v in (key.get("pilot") or {}).values():
        if isinstance(v, list):
            out |= {x for x in v if isinstance(x, str)}
    return out


# ---------------------------------------------------------------- the paired primaries

def pair(items: list, A: dict, Bm: dict) -> tuple[list, dict]:
    """Items both sides scored, and the rest listed (Reading A1)."""
    both = [it for it in items if it["item_id"] in A and it["item_id"] in Bm]
    rest = {"rater_only": sorted(it["item_id"] for it in items if it["item_id"] in A and it["item_id"] not in Bm),
            "b1_only": sorted(it["item_id"] for it in items if it["item_id"] not in A and it["item_id"] in Bm),
            "neither": sorted(it["item_id"] for it in items if it["item_id"] not in A and it["item_id"] not in Bm)}
    return both, rest


def flagged(r: dict) -> bool:
    return r["verdict"] == "mismatch"


def flagged_or_unclear(r: dict) -> bool:
    return r["verdict"] in ("mismatch", "unclear")


def caught(r: dict) -> bool:
    return bool(r["caught"])


def caught_or_unclear(r: dict) -> bool:
    return bool(r["caught"]) or r["verdict"] == "unclear"


def fa_test(items: list, R: dict, Bm: dict, fr=flagged, fb=flagged) -> dict:
    ps, rest = pair(items, R, Bm)
    b = sum(1 for it in ps if fb(Bm[it["item_id"]]) and not fr(R[it["item_id"]]))
    c = sum(1 for it in ps if fr(R[it["item_id"]]) and not fb(Bm[it["item_id"]]))
    out = mcnemar(b, c)
    out.update(n=len(ps), effective_n_spec_files=len({it["spec_file"] for it in ps}),
               fa_r=sum(1 for it in ps if fr(R[it["item_id"]])), fa_b1=sum(1 for it in ps if fb(Bm[it["item_id"]])),
               left_out=rest)
    return out


def crossed_counts(items: list, recs: dict, kind: str) -> dict:
    """Both symmetric counts for one side over the paired items (each side's `unclear` against it and in its
    favour)."""
    rs = [recs[it["item_id"]] for it in items]
    if kind == "faithful":
        return {"n": len(rs), "unclear": sum(r["verdict"] == "unclear" for r in rs),
                "flagged_unclear_as_flagged": sum(flagged_or_unclear(r) for r in rs),
                "flagged_unclear_as_not_flagged": sum(flagged(r) for r in rs)}
    return {"n": len(rs), "unclear": sum(r["verdict"] == "unclear" for r in rs),
            "caught_unclear_as_caught": sum(caught_or_unclear(r) for r in rs),
            "caught_unclear_as_not_caught": sum(caught(r) for r in rs)}


def false_alarms(faith: list, R: dict, Bm: dict, B: int) -> dict:
    prim = fa_test(faith, R, Bm)
    ps, _ = pair(faith, R, Bm)
    diff = [(it["spec_file"], int(flagged(R[it["item_id"]])) - int(flagged(Bm[it["item_id"]]))) for it in ps]
    boot_row = cluster_row(diff, B, rate=False) if diff else {"m": 0}
    if diff:
        os_ = one_sided(diff, B)
        boot_row["one_sided_upper_95"] = os_["ub"]
        boot_row["one_sided_upper_95_exact"] = os_["ub_exact"]
        boot_row["upper_below_0"] = os_["_ub"] < 0
    noneg = fa_test([it for it in faith if not it["leading_neg"]], R, Bm)
    guard = fa_test(faith, R, Bm, fr=flagged_or_unclear, fb=flagged)
    pol = {}
    for side, val in (("leading_neg", True), ("no_leading_neg", False)):
        sub = [it for it in ps if bool(it["leading_neg"]) == val]
        pol[side] = {who: unit_row(sum(flagged(D[it["item_id"]]) for it in sub), len(sub),
                                   len({it["spec_file"] for it in sub}))
                     for who, D in (("rater", R), ("b1", Bm))}
    return {"primary": prim, "passes": prim["reject"],
            "sensitivity_cluster_bootstrap_difference_rater_minus_b1": boot_row,
            "sensitivity_no_leading_neg": noneg,
            "sensitivity_by_polarity": pol,
            "crossed_unclear_guard": {"rule": "rater's unclear counted as flagged, B1's as not flagged; same test",
                                      "test": guard, "holds": guard["reject"]},
            "crossed_unclear_counts": {"rater": crossed_counts(ps, R, "faithful"),
                                       "b1": crossed_counts(ps, Bm, "faithful")},
            "judgement_advantage_wording_allowed": bool(prim["reject"] and noneg["reject"] and guard["reject"])}


def ni_core(ps: list, R: dict, Bm: dict, cr, cb, B: int) -> dict:
    diff = [(it["spec_file"], int(cr(R[it["item_id"]])) - int(cb(Bm[it["item_id"]]))) for it in ps]
    if not diff:
        return {"n": 0, "m": 0, "lb": None, "passes": False}
    os_ = one_sided(diff, B)
    out = {k: v for k, v in os_.items() if not k.startswith("_")}
    out.update(n=len(ps), passes=os_["_lb"] > MARGIN, margin=float(MARGIN),
               c_r=sum(1 for it in ps if cr(R[it["item_id"]])), c_b1=sum(1 for it in ps if cb(Bm[it["item_id"]])))
    out["_scores"] = os_["_scores"]
    out["_lb"] = os_["_lb"]
    return out


def non_inferiority(s2: list, R: dict, Bm: dict, B: int) -> dict:
    ps, rest = pair(s2, R, Bm)
    prim = ni_core(ps, R, Bm, caught, caught, B)
    scores = prim.pop("_scores", [])
    lbq = prim.pop("_lb", None)
    b = sum(1 for it in ps if caught(R[it["item_id"]]) and not caught(Bm[it["item_id"]]))
    c = sum(1 for it in ps if caught(Bm[it["item_id"]]) and not caught(R[it["item_id"]]))
    tb = t_bound(scores, B)
    tg = tango_lb(b, c, len(ps))
    guard = ni_core(ps, R, Bm, caught, caught_or_unclear, B)
    guard.pop("_scores", None)
    guard.pop("_lb", None)
    locd = ni_core(ps, R, Bm, lambda r: bool(r["caught_location_dropped"]),
                   lambda r: bool(r["caught_location_dropped"]), B)
    locd.pop("_scores", None)
    locd.pop("_lb", None)
    prim.update(left_out=rest, measured_size=NI_SIZE)
    return {"primary": prim, "passes": prim["passes"], "lb_exact_fraction": fx(lbq) if lbq is not None else None,
            "sensitivity_cluster_t": {"lb": tb, "passes": tb is not None and tb > float(MARGIN), "df": len(scores) - 1,
                                      "note": T_NOTE},
            "sensitivity_tango_per_plant": {"b_rater_only": b, "c_b1_only": c, "n": len(ps), "lb": tg,
                                            "level": "one-sided 95% (two-sided 90%)",
                                            "passes": tg is not None and tg > float(MARGIN)},
            "sensitivity_location_dropped": locd,
            "reverse_direction_reported_only": {
                "rule": "one-sided 95% upper bound on rater - B1 below 0 (reported, not a test)",
                "ub": prim.get("ub"), "ub_below_0": prim.get("ub") is not None and Fraction(prim["ub_exact"]) < 0},
            "crossed_unclear_guard": {"rule": "rater's unclear counted as not caught, B1's as caught; same test",
                                      "test": guard, "holds": guard["passes"]},
            "crossed_unclear_counts": {"rater": crossed_counts(ps, R, "target"),
                                       "b1": crossed_counts(ps, Bm, "target")},
            "detection_advantage_wording_allowed": bool(prim["passes"] and guard["passes"])}


# ---------------------------------------------------------------- grain

def rate(items: list, recs: dict, hit, B: int) -> dict:
    """One rate at both grains over the role's own items (Reading A1)."""
    own = [it for it in items if it["item_id"] in recs]
    k = sum(1 for it in own if hit(recs[it["item_id"]]))
    return {"unit": unit_row(k, len(own), len({it["spec_file"] for it in own})),
            "cluster": cluster_row([(it["spec_file"], int(hit(recs[it["item_id"]]))) for it in own], B)}


def three(items: list, recs: dict, hit, B: int, locd=None) -> dict:
    """The primary rate, the location-dropped row (targets) and the unclear/missing-excluded row beside it."""
    kept = [it for it in items if it["item_id"] in recs and recs[it["item_id"]]["verdict"] not in ("unclear", "missing")]
    out = {"primary": rate(items, recs, hit, B), "excl_unclear_missing": rate(kept, recs, hit, B)}
    out["excl_unclear_missing"]["dropped"] = sum(1 for it in items if it["item_id"] in recs) - len(kept)
    if locd is not None:
        out["location_dropped"] = rate(items, recs, locd, B)
    return out


def grain(main_t: list, main_f: list, recs: dict, B: int) -> dict:
    cr = caught
    ld = lambda r: bool(r["caught_location_dropped"])  # noqa: E731
    tsets = {"all": main_t}
    tsets.update({f"atom {a}": [t for t in main_t if t["atom"] == a] for a in ATOMS})
    tsets.update({f"stratum {s}": [t for t in main_t if s in t["strata"]] for s in STRATA})
    fsets = {"all": main_f, "leading_neg": [f for f in main_f if f["leading_neg"]],
             "no_leading_neg": [f for f in main_f if not f["leading_neg"]]}
    own_t = [recs[t["item_id"]] for t in main_t if t["item_id"] in recs]
    own_f = [recs[f["item_id"]] for f in main_f if f["item_id"] in recs]
    return {"targets_caught": {k: three(v, recs, cr, B, ld) for k, v in tsets.items()},
            "faithful_false_alarms": {k: three(v, recs, flagged, B) for k, v in fsets.items()},
            "abstentions": {"targets_by_stratum": {s: SI.abstain([r for r in own_t if s in r["strata"]])
                                                   for s in STRATA},
                            "by_polarity": {"target": SI.polarity(own_t), "faithful": SI.polarity(own_f)},
                            "all": SI.abstain(own_t + own_f)},
            "crossed_unclear": SI.aggregates(own_t + own_f)["crossed_unclear"],
            "items_scored": {"targets": len(own_t), "faithful": len(own_f)}}


# ---------------------------------------------------------------- agreement and implication

def agreement_rows(A: dict, Bm: dict, names: tuple, ids: set) -> dict:
    """AG.agreement on the items both raters scored (Reading A9); the others listed."""
    a = {i: r for i, r in A.items() if i in ids}
    b = {i: r for i, r in Bm.items() if i in ids}
    common = set(a) & set(b)
    res = AG.agreement({i: a[i] for i in common}, {i: b[i] for i in common}, names)
    return {"names": list(names), "n_common": len(common),
            "dropped": {names[0] + "_only": sorted(set(a) - common), names[1] + "_only": sorted(set(b) - common)},
            "sets": res}


def read_implication(path: Path, version: str) -> dict:
    """One implication output, v1 (`implication/run.py`) or v2 (`implication/v2/run_v2.py`). Both write the same
    layout (`rule`, `target_ids`, `targets`: one record per target with `item_id` and `class`; v2 adds `label` and
    per-target `printing`), so one reader serves both; the file's `rule` must be the one its flag names, so a v1 file
    given as v2 (or the reverse) is refused (Reading A8)."""
    want = IMPLICATION[version][0]
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        raise Refused(f"implication {version}: {path}: not readable JSON ({ex.__class__.__name__})")
    if not isinstance(data, dict) or data.get("rule") != want:
        got = data.get("rule") if isinstance(data, dict) else None
        raise Refused(f"implication {version}: {path} is not a {want} output (its rule is {got!r})")
    if not isinstance(data.get("targets"), list) or not isinstance(data.get("target_ids"), list):
        raise Refused(f"implication {version}: {path} has no targets / target_ids lists")
    for r in data["targets"]:
        if not isinstance(r, dict) or not isinstance(r.get("item_id"), str) or not isinstance(r.get("class"), str):
            raise Refused(f"implication {version}: {path}: a target record without item_id and class")
    return data


def implication_rows(path: Path, version: str, key: dict, blocks: dict) -> dict:
    """blocks: {"main": (targets, {role: recs}), "pilot": (...)}. SENSITIVITY / DESCRIPTIVE only."""
    sys.path.insert(0, str(SR / "implication"))
    import abstract as AB  # noqa: E402  (imports the harness term code; loaded only here)
    data = read_implication(path, version)
    known = set(data["target_ids"])
    need = sorted(it["item_id"] for it in key["items"] if it["kind"] == "target" and it["item_id"] not in known)
    if need:
        raise Refused(f"implication {version}: {len(need)} key targets are not in its target_ids (e.g. {need[:3]})")
    cls = {r["item_id"]: r["class"] for r in data["targets"]}
    out = {"version": version, "label": IMPLICATION[version][1], "rule": data["rule"],
           "file_sha256": file_sha(Path(path))}
    for run, (targets, roles) in blocks.items():
        ids = [t["item_id"] for t in targets]
        try:
            kept = AB.drop_ambiguous(ids, Path(path))
        except KeyError as ex:
            raise Refused(f"implication {version}: {ex}")
        kt = [t for t in targets if t["item_id"] in kept]
        rows = {}
        for role, recs in roles.items():
            def rr(sub):
                return SI.rate_row([recs[t["item_id"]] for t in sub if t["item_id"] in recs], caught)
            rows[role] = {"S2_catch": rr([t for t in kt if "S2" in t["strata"]]),
                          "per_atom": {a: rr([t for t in kt if t["atom"] == a]) for a in ATOMS
                                       if any(t["atom"] == a for t in targets)}}
        out[run] = {"targets": len(ids), "kept": len(kt), "dropped_proved": sorted(set(ids) - kept),
                    "class_counts": dict(sorted(Counter(cls.get(i, "no record") for i in ids).items())),
                    "rows": rows}
    return out


# ---------------------------------------------------------------- section 16

def paragraphs(lines: list) -> list:
    out, cur = [], []
    for ln in lines:
        if ln.strip():
            cur.append(ln.strip())
        elif cur:
            out.append(" ".join(cur))
            cur = []
    if cur:
        out.append(" ".join(cur))
    return out


def section(text: str, start: str, stop: str) -> list:
    lines = text.splitlines()
    i = next(n for n, ln in enumerate(lines) if ln.startswith(start))
    j = next(n for n in range(i + 1, len(lines)) if lines[n].startswith(stop))
    return lines[i + 1:j]


def prereg_parts(text: str | None = None) -> dict:
    """Section 16's templates, the two catch notes, the abstract line, and section 3's scope, read from PREREG."""
    text = text if text is not None else PREREG.read_text(encoding="utf-8")
    raw16 = section(text, "## 16.", "## 17.")
    s16 = paragraphs(raw16)
    T = {}
    for name, label in VARIANTS.items():
        para = next(p for p in s16 if p.startswith(f"**{label}**"))
        T[name] = para[len(f"**{label}**"):].strip()
    every = next(p for p in s16 if p.startswith("**In every variant**"))
    abstract = re.search(r'catch test as "([^"]*)"', every).group(1)
    bullets, cur = [], None
    for ln in raw16:
        if ln.startswith("- "):
            cur = [ln[2:].strip()]
            bullets.append(cur)
        elif cur is not None and ln.startswith("  ") and ln.strip():
            cur.append(ln.strip())
        else:
            cur = None
    notes = {}
    for b in bullets:
        m = re.match(r'\{diffable_share\} (>=|<) 1/2: "(.*)"$', " ".join(b))
        if m:
            notes[m.group(1)] = m.group(2)
    if sorted(notes) != ["<", ">="]:
        raise ValueError("section 16's two catch-note wordings not found")
    s3 = section(text, "## 3.", "## 4.")
    quoted = [ln[1:].strip() if ln.startswith(">") else "" for ln in s3]
    scope = " ".join(paragraphs(quoted))
    return {"templates": T, "every_variant": every, "abstract_line": abstract, "catch_notes": notes, "scope": scope}


def variant(fa_pass: bool, ni_pass: bool, n_supply: int) -> tuple[str, str]:
    """(variant, matching outcome). Underpowered when the supply is below SUPPLY_N_TRUE; its inner result is the
    outcome the tests give (Reading A10)."""
    inner = "fa_fail" if not fa_pass else ("both_pass" if ni_pass else "fa_pass_ni_fail")
    return ("underpowered" if n_supply < SUPPLY_N_TRUE else inner), inner


def fill(parts: dict, name: str, inner: str, fields: dict, keep_mdg: bool) -> str:
    s = parts["templates"][name]
    if name == "underpowered":
        body = parts["templates"][inner]
        tail = " {catch_note} {scope}"
        if not body.endswith(tail):
            raise ValueError("section 16 outcome does not end in its catch note and scope")
        body = body[:-len(tail)].rstrip()
        body = body[:-1] if body.endswith(".") else body
        s = s.replace("{result in the words of the matching outcome above}", body)
    s = re.sub(r"\{(, and the observed[^}]*)\}", (lambda m: m.group(1)) if keep_mdg else "", s)
    for k, v in fields.items():
        s = s.replace("{" + k + "}", v)
    if "{" in s or "}" in s:
        raise ValueError(f"unfilled field left: {s[s.find('{'):s.find('{') + 40]!r}")
    return s


def fmt_p(p: float) -> str:
    """Four decimals; below 0.0001, two significant figures in e-notation (the template reads "p = {p}")."""
    return f"{p:.1e}" if p < 0.0001 else f"{p:.4f}"


def fmt_lb(x: float | None) -> str:
    if x is None:
        return "UNFILLED: no paired S2 items"
    s = f"{x:.3f}"
    return "0.000" if s == "-0.000" else s


def pct(k: int, n: int) -> str:
    q = Fraction(100 * k, n)
    return f"{math.floor(q + Fraction(1, 2))}%"


def mdg_clause(fa_b1: int, fa_r: int, n: int) -> tuple[Fraction, bool]:
    """(observed gap (fa_b1 - fa_r) / n, keep the minimum-detectable-gap clause): kept iff the gap's magnitude is
    below 15/100 (Reading A5), in either direction; a rater that alarms 15 points or more above B1 does not get it."""
    gap = Fraction(fa_b1 - fa_r, n) if n else Fraction(0)
    return gap, abs(gap) < MDG


def catch_note(parts: dict, note_key: str, inner: str, share: str) -> str:
    """{catch_note} (PREREG Amendment 6). The wording {diffable_share} selects (`note_key`, read from section 16 on
    every run). Under "Both pass." it is printed whole; under every other outcome (and "Underpowered.", which follows
    the outcome it reports, `inner`) only its first clause, up to and including "(O, C, D-narrowing)", ending in a
    full stop. The marker must occur exactly once in the selected wording, else a refusal."""
    wording = parts["catch_notes"][note_key]
    if inner != "both_pass":
        if wording.count(CATCH_MARKER) != 1:
            raise Refused(f"section 16's {note_key} 1/2 catch-note wording holds {CATCH_MARKER!r} "
                          f"{wording.count(CATCH_MARKER)} times, not once (Amendment 6)")
        wording = wording[:wording.index(CATCH_MARKER) + len(CATCH_MARKER)] + "."
    return wording.replace("{diffable_share}", share)


def plant_verdicts() -> dict:
    return {p["id"]: p.get("verdict") for p in json.loads(PLANTS.read_text(encoding="utf-8"))["plants"]}


def headline(parts: dict, fa: dict, ni: dict, s2_pairs: list, R: dict, Bm: dict, n_supply: int,
             verdicts: dict) -> dict:
    prim_f, prim_n = fa["primary"], ni["primary"]
    name, inner = variant(fa["passes"], ni["passes"], n_supply)
    n_t = len(s2_pairs)
    m_t = len({it["spec_file"] for it in s2_pairs})
    comp = {a: sum(1 for it in s2_pairs if it["atom"] == a) for a in DIFFABLE}
    per_atom = []
    for a in DIFFABLE:
        sub = [it for it in s2_pairs if it["atom"] == a]
        cr = sum(1 for it in sub if caught(R[it["item_id"]]))
        cb = sum(1 for it in sub if caught(Bm[it["item_id"]]))
        per_atom.append(f"{a} {cr}/{len(sub)} against {cb}/{len(sub)}")
    k_diff = sum(1 for it in s2_pairs if it["atom"] in DIFFABLE and verdicts.get(it["item_id"]) == "VERIFIED")
    share = f"{k_diff}/{n_t} ({pct(k_diff, n_t)})" if n_t else "UNFILLED: no paired S2 items"
    note_key = ">=" if n_t and Fraction(k_diff, n_t) >= Fraction(1, 2) else "<"
    note = catch_note(parts, note_key, inner, share)
    powered = n_t == 93 and m_t == 20
    pw = POWER93_FILL if powered else {"pow": UNFILLED_POW, "p0": UNFILLED_POW}
    fields = {"n_f": str(prim_f["n"]), "fa_r": str(prim_f["fa_r"]), "fa_b1": str(prim_f["fa_b1"]),
              "p": fmt_p(prim_f["p"]), "n_t": str(n_t),
              "composition": f"O {comp['O']}, C {comp['C']}, D {comp['D']}",
              "n_s1": str(sum(1 for it in s2_pairs if "S1" in it["strata"])),
              "c_r": str(prim_n.get("c_r", 0)), "c_b1": str(prim_n.get("c_b1", 0)), "lb": fmt_lb(prim_n.get("lb")),
              "per_atom": "; ".join(per_atom), "diffable_share": share, "catch_note": note,
              "scope": parts["scope"], "SUPPLY_N_TRUE": str(SUPPLY_N_TRUE), "pow": pw["pow"], "p0": pw["p0"]}
    gap, keep = mdg_clause(prim_f["fa_b1"], prim_f["fa_r"], prim_f["n"])
    text = fill(parts, name, inner, fields, keep)
    return {"variant": name, "matching_outcome": inner, "n_supply_key_main_S2": n_supply,
            "fields": fields, "catch_note_wording": note_key, "catch_note_whole": inner == "both_pass",
            "mdg_clause_kept": keep, "observed_fa_gap": r6(gap), "text": text,
            "abstract_catch_test": parts["abstract_line"], "fixed_planning_powers": dict(FIXED),
            "realised_draw_power": (f"{POWER93_LINE} (key/POWER93.md)" if powered else UNFILLED_POW),
            "unfilled": sorted(k for k, v in fields.items() if v.startswith("UNFILLED"))}


# ---------------------------------------------------------------- the whole analysis

def analyse(key: dict, key_sha: str, roles: dict, B: int, implication: dict | None = None) -> dict:
    """implication: {"v1": Path or None, "v2": Path or None}."""
    implication = implication or {}
    keyed = {it["item_id"]: it for it in key["items"]}
    if len(keyed) != len(key["items"]):
        raise Refused("the key repeats an item id")
    burned = burned_ids(key)
    main = [it for it in key["items"] if it["run"] == "main" and it["item_id"] not in burned]
    main_t = [it for it in main if it["kind"] == "target"]
    main_f = [it for it in main if it["kind"] == "faithful"]
    s2 = [t for t in main_t if "S2" in t["strata"]]
    for role in MAIN_ROLES:
        if role in roles and set(roles[role]["recs"]) & burned:
            raise Refused(f"{role}: holds burned pilot items")
    R, Bm = roles["rater"]["recs"], roles["b1"]["recs"]
    fa = false_alarms(main_f, R, Bm, B)
    ni = non_inferiority(s2, R, Bm, B)
    s2_pairs, _ = pair(s2, R, Bm)
    head = headline(prereg_parts(), fa, ni, s2_pairs, R, Bm, len(s2), plant_verdicts())
    out = {
        "format": FORMAT, "key_sha256": key_sha, "B": B, "seed_b": SIM.SEED_B,
        "inputs": {r: ({"files": roles[r]["files"], "absent_bundles": roles[r]["absent_bundles"],
                        "raters": roles[r]["raters"]} if r in roles else NOT_RUN) for r in MAIN_ROLES + PILOT_ROLES},
        "main_items": {"targets": len(main_t), "faithful": len(main_f), "S2": len(s2), "burned_excluded": len(burned)},
        "primary_false_alarms": fa,
        "co_primary_catch_non_inferiority": ni,
        "claim": {"rule": "intersection-union: both tests must pass; no alpha split",
                  "false_alarms_pass": fa["passes"], "non_inferiority_pass": ni["passes"],
                  "claim_holds": bool(fa["passes"] and ni["passes"])},
        "grain": {r: (grain(main_t, main_f, roles[r]["recs"], B) if r in roles else NOT_RUN) for r in MAIN_ROLES},
        "agreement": agreement_rows(R, roles["descriptive"]["recs"], ("rater", "descriptive"),
                                    {it["item_id"] for it in main}),
        "headline": head,
    }
    pil = {r: roles[r] for r in PILOT_ROLES if r in roles}
    p_items = [it for it in key["items"] if it["item_id"] in burned]
    p_t = [it for it in p_items if it["kind"] == "target"]
    p_f = [it for it in p_items if it["kind"] == "faithful"]
    if pil:
        block = {"label": "pilot (burned; in no main rate)",
                 "grain": {r: grain(p_t, p_f, pil[r]["recs"], B) for r in pil}}
        if "pilot_rater" in pil and "pilot_descriptive" in pil:
            block["agreement"] = agreement_rows(pil["pilot_rater"]["recs"], pil["pilot_descriptive"]["recs"],
                                                ("rater", "descriptive"), {it["item_id"] for it in p_items})
        out["pilot"] = block
    else:
        out["pilot"] = NOT_RUN
    blocks = {"main": (main_t, {r: roles[r]["recs"] for r in ("rater", "descriptive", "b1")})}
    if pil:
        blocks["pilot"] = (p_t, {r.removeprefix("pilot_"): pil[r]["recs"] for r in pil})
    for v in IMPLICATION:
        path = implication.get(v)
        out[f"implication_{v}"] = implication_rows(path, v, key, blocks) if path is not None else NO_IMPLICATION
    return out


# ---------------------------------------------------------------- the Markdown report (from the JSON only)

def _u(row: dict) -> str:
    u = row["unit"]
    if not u["n"]:
        return "0/0"
    ci = u["cp95"]
    s = f"{u['k']}/{u['n']} = {u['rate']:.3f} [{ci[0]:.3f}, {ci[1]:.3f}] (m {u['effective_n_spec_files']})"
    if "no_event_one_sided_95" in u:
        s += f"; no event, one-sided ≤ {u['no_event_one_sided_95']:.4f}"
    return s


def _c(row: dict) -> str:
    c = row["cluster"]
    if not c["m"]:
        return "m 0"
    s = f"{c['mean']:.3f} [{c['boot95'][0]:.3f}, {c['boot95'][1]:.3f}] (m {c['m']})"
    if "no_event_one_sided_95" in c:
        s += f"; no event, one-sided ≤ {c['no_event_one_sided_95']:.4f}"
    return s


def _mc(t: dict) -> str:
    return (f"n {t['n']} (m {t['effective_n_spec_files']}): rater {t['fa_r']}, B1 {t['fa_b1']}; b {t['b']}, "
            f"c {t['c']}; p = {fmt_p(t['p'])}; {'reject' if t['reject'] else 'no reject'} at 0.05")


def render(o: dict) -> str:
    L = ["# Seeded referee analysis (PREREG section 12 and the section 16 fill)", "",
         f"Generated by `analysis/analyze.py` from scored files; key sha256 `{o['key_sha256']}`; B = {o['B']}, "
         f"SEED_B `{o['seed_b']}`.", "", "## Inputs", ""]
    for r, v in o["inputs"].items():
        if v == NOT_RUN:
            L.append(f"- {r}: not run")
        else:
            L.append(f"- {r}: {len(v['files'])} files; absent bundles: {', '.join(v['absent_bundles']) or 'none'}")
    fa, ni, cl = o["primary_false_alarms"], o["co_primary_catch_non_inferiority"], o["claim"]
    b = fa["sensitivity_cluster_bootstrap_difference_rater_minus_b1"]
    L += ["", "## Primary: false alarms (rater vs B1 plain, exact one-sided McNemar)", "",
          f"- Primary: {_mc(fa['primary'])}.",
          f"- Sensitivity, cluster bootstrap of rater - B1: "
          + (f"{b['mean']:.3f} [{b['boot95'][0]:.3f}, {b['boot95'][1]:.3f}] (m {b['m']}); one-sided upper "
             f"{b['one_sided_upper_95']:.3f}" if b.get("m") else "no pairs") + ".",
          f"- Sensitivity, no leading ¬: {_mc(fa['sensitivity_no_leading_neg'])}.",
          f"- Crossed-unclear guard: {_mc(fa['crossed_unclear_guard']['test'])}; holds: "
          f"{fa['crossed_unclear_guard']['holds']}.",
          f"- Crossed counts: rater {fa['crossed_unclear_counts']['rater']}; B1 {fa['crossed_unclear_counts']['b1']}.",
          f"- 'Judgement advantage' wording allowed: {fa['judgement_advantage_wording_allowed']}."]
    for side, d in fa["sensitivity_by_polarity"].items():
        L.append(f"- Polarity {side}: " + "; ".join(f"{w} {_u({'unit': u})}" for w, u in d.items()) + ".")
    p = ni["primary"]
    L += ["", "## Co-primary: catch non-inferiority on S2 under K2", ""]
    if p.get("n"):
        L += [f"- n {p['n']} (m {p['m']}): rater caught {p['c_r']}, B1 {p['c_b1']}; estimate {p['estimate']:.3f}; "
              f"LB (the {p['lb_rank']}th smallest of {p['B']}) = {p['lb']:.4f} ({p['lb_exact']}); "
              f"{'passes' if p['passes'] else 'fails'} (> -0.15); {p['measured_size']}.",
              f"- Sensitivity, cluster t bound: {ni['sensitivity_cluster_t']['lb']} "
              f"({ni['sensitivity_cluster_t']['note']}).",
              f"- Sensitivity, Tango per plant (one-sided 95%): {ni['sensitivity_tango_per_plant']['lb']}.",
              f"- Location dropped: LB {ni['sensitivity_location_dropped']['lb']}.",
              f"- Reverse direction (reported only): upper bound {ni['reverse_direction_reported_only']['ub']}.",
              f"- Crossed-unclear guard: LB {ni['crossed_unclear_guard']['test']['lb']}; holds: "
              f"{ni['crossed_unclear_guard']['holds']}.",
              f"- Crossed counts: rater {ni['crossed_unclear_counts']['rater']}; B1 {ni['crossed_unclear_counts']['b1']}.",
              f"- 'Detection advantage' wording allowed: {ni['detection_advantage_wording_allowed']}."]
    else:
        L.append("- no paired S2 items")
    L += ["", f"## Claim (intersection-union): {'holds' if cl['claim_holds'] else 'does not hold'} "
          f"(false alarms {cl['false_alarms_pass']}, non-inferiority {cl['non_inferiority_pass']})", "",
          "## Grain (per unit: k/n, Clopper-Pearson 95%, m; per cluster: mean, percentile bootstrap 95%, m)", ""]
    for r, g in o["grain"].items():
        if g == NOT_RUN:
            L += [f"### {r}: not run", ""]
            continue
        L += [f"### {r}", "", "| set | caught (unit) | caught (cluster) | location dropped (unit) | "
              "excl. unclear/missing (unit) |", "|---|---|---|---|---|"]
        for k, v in g["targets_caught"].items():
            L.append(f"| {k} | {_u(v['primary'])} | {_c(v['primary'])} | {_u(v['location_dropped'])} | "
                     f"{_u(v['excl_unclear_missing'])} |")
        L += ["", "| faithful set | false alarms (unit) | (cluster) | excl. unclear/missing (unit) |", "|---|---|---|---|"]
        for k, v in g["faithful_false_alarms"].items():
            L.append(f"| {k} | {_u(v['primary'])} | {_c(v['primary'])} | {_u(v['excl_unclear_missing'])} |")
        L += ["", f"Abstentions by stratum: {g['abstentions']['targets_by_stratum']}; "
              f"by polarity: {g['abstentions']['by_polarity']}.", ""]
    ag = o["agreement"]
    L += ["## Agreement (rater vs descriptive, common items)", "", f"n common {ag['n_common']}; dropped {ag['dropped']}.", ""]
    for nm, t in ag["sets"].items():
        L.append(f"- {nm}: flagged vs not {t['flagged_vs_not']['kappa_text']}, raw "
                 f"{t['flagged_vs_not']['raw_agreement']}, PABAK {t['flagged_vs_not']['pabak']}; three-way "
                 f"{t['three_way']['kappa_text']}")
    for v in IMPLICATION:
        im = o[f"implication_{v}"]
        L += ["", f"## Implication {v} (sensitivity / descriptive)", ""]
        if isinstance(im, str):
            L.append(f"{v}: {im}")
            continue
        L += [f"{im['label']}. File sha256 `{im['file_sha256']}`.", ""]
        for run in ("main", "pilot"):
            if run in im:
                L.append(f"- {run}: kept {im[run]['kept']} of {im[run]['targets']}; classes {im[run]['class_counts']}")
                for role, rows in im[run]["rows"].items():
                    s2r = rows["S2_catch"]
                    L.append(f"  - {role}: S2 catch {s2r['k']}/{s2r['n']}; per atom "
                             + ", ".join(f"{a} {x['k']}/{x['n']}" for a, x in rows["per_atom"].items()))
    L += ["", "## Pilot", ""]
    L.append("not run" if o["pilot"] == NOT_RUN else o["pilot"]["label"] + ": see the JSON's `pilot` block.")
    h = o["headline"]
    L += ["", f"## Section 16 headline: {h['variant']}", "", h["text"], "",
          f"Abstract: {h['abstract_catch_test']}. Planning powers: catch {h['fixed_planning_powers']['catch_planning_power']}, "
          f"false alarms {h['fixed_planning_powers']['fa_planning_power']}, joint "
          f"{h['fixed_planning_powers']['joint_planning_power']}. Realised-draw power: {h['realised_draw_power']}.", ""]
    if h["unfilled"]:
        L += [f"Unfilled fields: {', '.join(h['unfilled'])}.", ""]
    return "\n".join(L)


# ---------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for r in MAIN_ROLES + PILOT_ROLES:
        ap.add_argument("--" + r.replace("_", "-"), type=Path, default=None)
    ap.add_argument("--implication-v1", type=Path, default=None)
    ap.add_argument("--implication-v2", type=Path, default=None)
    ap.add_argument("--B", type=int, default=10000)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--md", type=Path, default=None)
    a = ap.parse_args(argv)
    try:
        for r in REQUIRED:
            if getattr(a, r) is None:
                raise Refused(f"--{r.replace('_', '-')} is required")
        if a.B < 1:
            raise Refused("--B must be at least 1")
        key, sha = SI.load_key()
        roles = load_roles({r: getattr(a, r) for r in MAIN_ROLES + PILOT_ROLES}, key, sha)
        out = analyse(key, sha, roles, a.B, {"v1": a.implication_v1, "v2": a.implication_v2})
        js = dumps(out)
        md = render(json.loads(js))
    except (Refused, SI.KeyRefused, AG.Refused) as ex:
        print(f"refused: {ex}", file=sys.stderr)
        return 2
    a.out.write_text(js, encoding="utf-8")
    (a.md or a.out.with_suffix(".md")).write_text(md, encoding="utf-8")
    print(f"wrote {a.out} and {a.md or a.out.with_suffix('.md')}: variant {out['headline']['variant']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

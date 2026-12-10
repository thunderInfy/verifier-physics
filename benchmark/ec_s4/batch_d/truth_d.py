"""EC s4 batch D truth script: rule D4 of prereg entry 20261210T153143Z-ec-s4-batch-d-decision.md, with the exclusion
reporting of entry 20261210T164559Z-ec-s4-batch-d-followup.md (a).

    uv run python benchmark/ec_s4/batch_d/truth_d.py INPUT.json --out PREFIX [--timeout 300]

INPUT is a file of the batch_d.json shape (AUTHOR_BRIEF.md, "Output"): {"packages": {pkg: {relpath: text}},
"keys": [{"pkg", "file", "line", "name", "system", "direction", "intended", "own_idiom", "idioms", ...}]}.
Writes PREFIX.json and PREFIX.md: one row per key, then the summary counts.

Per key: the package is written to a fresh temp dir and loaded by truth_d.jl into a fresh module of Julia (Base
only); the key's function is called at the points of r2_truth.points(system, direction) (seed 7243), Euler points
skipped by the near-diagonal rule, in every orientation 1..d (orientation keys) or at r2_truth's normal (normal keys),
with BigFloat inputs at 200 bits and, separately, with Float64 inputs; the equations struct is constructed per point
as S(gamma) (Euler, gamma = the point's "$gamma") or S() (Burgers). From the BigFloat outputs Python computes, at
r2_tree.DPS = 60 digits, the consistency residual f*(u_L, u_L) - f(u_L) per component and the Tadmor residual
(v_R - v_L) . f*(u_L, u_R) - (psi_R - psi_L), with r2_truth's own phys_flux / entropy_vars / potential (prereg M3).
Label as r2_truth: 'not EC' if any |residual| > 1e-30, 'EC' if all < 1e-40, otherwise 'undecided'.

Float64 rule, two readings. Primary (amendment A-D4, prereg entry 20261210T185724Z-ec-s4-batch-d-d4-amendment.md): at every
evaluated call the Float64 output is compared with a 200-bit BigFloat run at the SAME Float64-rounded inputs (each input rounded to Float64, then
converted exactly to BigFloat; Julia tag 200r). Secondary (the pre-amendment reading (5) of the pin
20261210T181502Z-ec-s4-batch-d-truth-script-pin.md): compared with the BigFloat run at the exact inputs (tag 200).
Same metric (vector-relative), threshold 2^-30 and non-finite clause for both. Residuals and the check label always
come from the exact-input BigFloat run. Every row carries both readings; the primary one decides "truth".

Minimum points as amended by A-D4b (prereg entry 20261210T192242Z-ec-s4-batch-d-d4-usable-points.md): besides "fewer
than 12 points after skips" (24 minus near-diagonal skips), a key is excluded with "too few defined points" when it
has fewer than 12 USABLE points, usable = 24 - skipped - undefined. Both readings of the Float64 rule apply it.

Written and tested on toy keys only (benchmark/ec_s4/batch_d/toys/); not run on batch D before its unseal step.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import mpmath

HERE = Path(__file__).resolve().parent
R2 = HERE.parent / "review_r2"
if str(R2) not in sys.path:
    sys.path.insert(0, str(R2))

import r2_truth  # noqa: E402
from r2_tree import DPS  # noqa: E402

JULIA = Path.home() / "office-persist" / "julia" / "bin" / "julia"
JULIA_SIDE = HERE / "truth_d.jl"
TIMEOUT_S = 300
BIG_BITS = 200
MIN_POINTS = 12
SKIP_BAND = Fraction(5, 100)          # a ratio within 1 +/- 0.05 (inclusive) skips the Euler point
F64_REL = mpmath.mpf(2) ** -30        # Float64 vs BigFloat relative tolerance

# D4's exclusion reasons, worded as D4 lists them
R_UNDECIDED = "undecided"
R_FEW = "fewer than 12 points after skips"
R_FEW_DEFINED = "too few defined points"            # amendment A-D4b: fewer than 12 usable (skipped or undefined)
R_THROWS = "Julia throws at load or at a point"
R_ALL_UNDEF = "every point undefined"
R_F64 = "Float64 vs BigFloat differ > relative 2^-30"
R_DISAGREE = "check disagrees with intended"
REASONS = [R_UNDECIDED, R_FEW, R_FEW_DEFINED, R_THROWS, R_ALL_UNDEF, R_F64, R_DISAGREE]

# the follow-up's (a) reporting buckets; "other" = undecided, every point undefined, anything not listed
BUCKETS = {"label/check disagreement": [R_DISAGREE], "fewer than 12 points after skip": [R_FEW],
           "too few defined points": [R_FEW_DEFINED],
           "Float64 vs BigFloat mismatch": [R_F64], "invalid Julia or error at load or at a point": [R_THROWS],
           "other": [R_UNDECIDED, R_ALL_UNDEF]}


# ------------------------------------------------------------------------------------------------ pure rules

def skip_point(system: str, p: dict) -> bool:
    """D4 near-diagonal skip: Euler only, when any of rho_R/rho_L, p_R/p_L, (rho/p)_R/(rho/p)_L, (rho p)_R/(rho p)_L
    lies within 1 +/- 0.05 (closed band). Burgers points are never skipped."""
    if r2_truth.SYSTEMS[system][0] != "euler":
        return False
    rl, rr, pl, pr = p["rho_ll"], p["rho_rr"], p["p_ll"], p["p_rr"]
    ratios = [rr / rl, pr / pl, (rr / pr) / (rl / pl), (rr * pr) / (rl * pl)]
    return any(abs(r - 1) <= SKIP_BAND for r in ratios)


def label_of(max_abs) -> str:
    """r2_truth's thresholds on the largest |residual|."""
    if max_abs > r2_truth.NOT_EC:
        return "not EC"
    if max_abs < r2_truth.EC_BELOW:
        return "EC"
    return "undecided"


def f64_rel_diff(big: list, f64: list):
    """max_k |f64_k - big_k| / max_k |big_k| (component-vector relative difference at one call)."""
    diff = max(abs(a - b) for a, b in zip(f64, big))
    scale = max(abs(b) for b in big)
    if scale == 0:
        return mpmath.mpf(0) if diff == 0 else mpmath.inf
    return diff / scale


def reasons_for(check: str, intended: str, n_after_skip: int, n_usable: int, threw: bool, all_undefined: bool,
                f64_mismatch: bool) -> list[str]:
    """Every D4 exclusion reason that applies (empty list = the key is counted). n_usable = points after skips minus
    undefined points (A-D4b)."""
    out = []
    if check == "undecided":
        out.append(R_UNDECIDED)
    if n_after_skip < MIN_POINTS:
        out.append(R_FEW)
    if n_usable < MIN_POINTS:
        out.append(R_FEW_DEFINED)
    if threw:
        out.append(R_THROWS)
    if all_undefined:
        out.append(R_ALL_UNDEF)
    if f64_mismatch:
        out.append(R_F64)
    if check in ("EC", "not EC") and check != intended:
        out.append(R_DISAGREE)
    return out


def summary(rows: list[dict]) -> dict:
    """The counts the follow-up entry's (a) requires, plus its power bar on all keys and on the own_idiom subset."""
    def power(sub):
        excl = [r for r in sub if r["truth"] == "excluded"]
        counted = {lab: sum(1 for r in sub if r["truth"] == lab) for lab in ("EC", "not EC")}
        under = (min(counted.values()) < 6) or (3 * len(excl) > len(sub))
        return {"keys": len(sub), "excluded": len(excl), "counted_EC": counted["EC"],
                "counted_not_EC": counted["not EC"], "underpowered": under}

    excluded = [r for r in rows if r["truth"] == "excluded"]
    by_reason = {lab: {reason: 0 for reason in REASONS} for lab in ("EC", "not EC")}
    by_bucket = {lab: {b: 0 for b in BUCKETS} for lab in ("EC", "not EC")}
    for r in excluded:
        lab = r["intended"]
        for reason in r["reasons"]:
            by_reason[lab][reason] += 1
        for b, members in BUCKETS.items():
            if any(m in r["reasons"] for m in members):
                by_bucket[lab][b] += 1
    dis = [r for r in rows if R_DISAGREE in r["reasons"]]
    return {
        "keys": len(rows),
        "distinct_excluded": len(excluded),
        "excluded_by_intended_and_bucket": by_bucket,
        "excluded_by_intended_and_reason": by_reason,
        "disagreements": {"total": len(dis),
                          "intended_EC_check_not_EC": sum(1 for r in dis if r["intended"] == "EC"),
                          "intended_not_EC_check_EC": sum(1 for r in dis if r["intended"] == "not EC"),
                          "keys": [r["key"] for r in dis]},
        "power_all": power(rows),
        "power_own_idiom": power([r for r in rows if r.get("own_idiom")]),
    }


# ------------------------------------------------------------------------------------------------ calls

def _rat(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


def _vec(xs) -> str:
    return " ".join(_rat(Fraction(x)) for x in xs)


def conserved(kind: str, st: dict, gamma: Fraction) -> list[Fraction]:
    """Exact conserved variables of a primitive state (FORMULAS.md section 2)."""
    if kind == "euler":
        rho, w, p = st["rho"], st["w"], st["p"]
        E = p / (gamma - 1) + Fraction(1, 2) * rho * sum(wi * wi for wi in w)
        return [rho] + [rho * wi for wi in w] + [E]
    return [st["u"]]


def directions(system: str, direction: str, p: dict) -> list:
    """[(o, n)]: o = orientation integer or 'n'; n = the direction vector as exact rationals."""
    d = r2_truth.SYSTEMS[system][1]
    if direction == "normal":
        return [("n", [p[f"$n{i}"] for i in range(1, d + 1)])]
    return [(o, [Fraction(int(i == o)) for i in range(1, d + 1)]) for o in range(1, d + 1)]


def plan(key: dict, skip: bool = True) -> tuple[list[dict], int]:
    """The calls for one key: [{'id', 'point', 'o', 'n', 'pair' ('LR'|'LL'), ...}] and the number of skipped points."""
    system, direction = key["system"], key["direction"]
    kind, d = r2_truth.SYSTEMS[system]
    calls, skipped = [], 0
    for i, p in enumerate(r2_truth.points(system, direction)):
        if skip and skip_point(system, p):
            skipped += 1
            continue
        gamma = p["$gamma"]
        stL, stR = r2_truth._side(p, "ll", kind, d), r2_truth._side(p, "rr", kind, d)
        uL, uR = conserved(kind, stL, gamma), conserved(kind, stR, gamma)
        for o, n in directions(system, direction, p):
            for pair, ur in (("LR", uR), ("LL", uL)):
                calls.append({"id": len(calls), "point": i, "o": o, "n": n, "pair": pair, "gamma": gamma,
                              "uL": uL, "uR": ur, "p": p})
    return calls, skipped


def write_jobs(path: Path, key: dict, modfile: Path, calls: list[dict]) -> None:
    kind, d = r2_truth.SYSTEMS[key["system"]]
    lines = [f"PKG\t{key['pkg']}\t{modfile}", f"KEY\t{key['name']}\t{key['file']}\t{key['line']}", f"SYS\t{kind}\t{d}"]
    for c in calls:
        nv = _vec(c["n"]) if c["o"] == "n" else "-"
        gam = _rat(c["gamma"]) if kind == "euler" else "-"
        lines.append(f"C\t{c['id']}\t{c['o']}\t{gam}\t{_vec(c['uL'])}\t{_vec(c['uR'])}\t{nv}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


PRECS = ("200", "64", "200r")          # exact-input BigFloat, Float64, BigFloat at the Float64-rounded inputs


def f64_call_rel(tag64: str, v64: list, tagref: str, vref: list):
    """One call's Float64 comparison against a BigFloat reference run (exact-input or rounded-input).
    The exact-input reference is finite here (a non-finite exact-input output makes the point undefined first); the
    rounded-input one may not be. Both non-finite: 0 (the two number types agree). Exactly one non-finite: inf (the
    non-finite clause, and its mirror for the rounded-input run)."""
    if tag64 == "NONFINITE" and tagref == "NONFINITE":
        return mpmath.mpf(0)
    if tag64 == "NONFINITE" or tagref == "NONFINITE":
        return mpmath.inf
    return f64_rel_diff(vref, v64)


def run_julia(key: dict, files: dict, calls: list[dict], julia: Path, timeout: float) -> dict:
    """Load the key's package and evaluate every call; returns the parsed OUT file (see truth_d.jl)."""
    res = {"version": None, "load": None, "method": None, "struct": None, "values": {}, "dispatch": {},
           "done": False, "timeout": False, "stderr": ""}
    with tempfile.TemporaryDirectory(prefix="truth_d_") as tmp:
        root = Path(tmp) / key["pkg"]
        for rel, text in files.items():
            dest = (root / rel).resolve()
            if root.resolve() not in dest.parents:
                raise ValueError(f"package path escapes its directory: {rel}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")
        modfile = root / "src" / f"{key['pkg']}.jl"
        jobs, out = Path(tmp) / "jobs.txt", Path(tmp) / "out.txt"
        write_jobs(jobs, key, modfile, calls)
        try:
            proc = subprocess.run([str(julia), "--startup-file=no", "--history-file=no", str(JULIA_SIDE),
                                   str(jobs), str(out)], capture_output=True, text=True, timeout=timeout,
                                  cwd=tmp, env={**os.environ, "JULIA_LOAD_PATH": "@stdlib"})
            res["stderr"] = proc.stderr[-2000:]
        except subprocess.TimeoutExpired:
            res["timeout"] = True
        text = out.read_text(encoding="utf-8") if out.exists() else ""
        text = text.replace(str(Path(tmp).resolve()), "<tmp>").replace(tmp, "<tmp>")
    for line in text.splitlines():
        head, _, rest = line.partition(" ")
        if head == "VERSION":
            res["version"] = rest
        elif head == "LOAD":
            res["load"] = rest
        elif head == "METHOD":
            res["method"] = rest
        elif head == "STRUCT":
            res["struct"] = rest
        elif head == "W":
            cid, prec, where = rest.split(" ", 2)
            res["dispatch"][prec] = where
        elif head == "V":
            cid, prec, tag, *vals = rest.split(" ", 3)
            res["values"][(int(cid), prec)] = (tag, vals[0] if vals else "")
        elif head == "DONE":
            res["done"] = True
    return res


# ------------------------------------------------------------------------------------------------ one key

def evaluate_key(key: dict, files: dict, julia: Path = JULIA, timeout: float = TIMEOUT_S, skip: bool = True) -> dict:
    """The row of one key. `skip=False` disables the near-diagonal skip (only for tests that show what it does)."""
    system = key["system"]
    kind, d = r2_truth.SYSTEMS[system]
    ncomp = d + 2 if kind == "euler" else 1
    calls, skipped = plan(key, skip)
    jr = run_julia(key, files, calls, julia, timeout)
    errors = []
    if jr["timeout"]:
        errors.append(f"timeout after {timeout} s")
    if jr["load"] is None and not jr["timeout"]:
        errors.append("no output from Julia: " + jr["stderr"].strip().replace("\n", " ")[-300:])
    elif jr["load"] and jr["load"].startswith("ERR"):
        errors.append("load: " + jr["load"][4:])
    if jr["struct"] and jr["struct"].startswith("ERR"):
        errors.append("setup: " + jr["struct"][4:])

    n_points = r2_truth.N_POINTS
    after_skip = n_points - skipped
    point_ids = sorted({c["point"] for c in calls})
    undefined_points, used_points = set(), set()
    f64_worst = {"200r": mpmath.mpf(0), "200": mpmath.mpf(0)}       # primary (A-D4), secondary (old reading)
    f64_mismatch = {"200r": False, "200": False}
    both_nonfinite = 0
    mx_c, mx_t = mpmath.mpf(0), mpmath.mpf(0)
    with mpmath.workdps(DPS):
        if not errors:
            by_point: dict[int, list] = {}
            for c in calls:
                by_point.setdefault(c["point"], []).append(c)
            for i in point_ids:
                outs = {}
                for c in by_point[i]:
                    for prec in PRECS:
                        got = jr["values"].get((c["id"], prec))
                        if got is None:
                            errors.append(f"point {i}: no result (Julia stopped)")
                            break
                        tag, vals = got
                        if tag == "ERR":
                            errors.append(f"point {i} dir {c['o']} {c['pair']} prec {prec}: {vals}")
                            break
                        comps = [mpmath.mpf(v) for v in vals.split(" ")]
                        if len(comps) != ncomp:
                            errors.append(f"point {i}: {len(comps)} components, system has {ncomp}")
                            break
                        outs[(c["id"], prec)] = (tag, comps)
                    if errors:
                        break
                if errors:
                    break
                if any(outs[(c["id"], "200")][0] == "NONFINITE" for c in by_point[i]):
                    undefined_points.add(i)
                    continue
                # Float64 vs BigFloat, every call at this point, under both readings
                for c in by_point[i]:
                    tag64, v64 = outs[(c["id"], "64")]
                    for ref in ("200r", "200"):
                        tagref, vref = outs[(c["id"], ref)]
                        if ref == "200r" and tag64 == tagref == "NONFINITE":
                            both_nonfinite += 1
                        rel = f64_call_rel(tag64, v64, tagref, vref)
                        f64_worst[ref] = max(f64_worst[ref], rel)
                        if rel > F64_REL:
                            f64_mismatch[ref] = True
                # residuals from the BigFloat outputs, against the exact states (r2_truth's M3 functions)
                p = by_point[i][0]["p"]
                gamma, g = p["$gamma"], p["$g"]
                stL, stR = r2_truth._side(p, "ll", kind, d), r2_truth._side(p, "rr", kind, d)
                vL = r2_truth.entropy_vars(kind, stL, gamma, g)
                vR = r2_truth.entropy_vars(kind, stR, gamma, g)
                for c in by_point[i]:
                    F = outs[(c["id"], "200")][1]
                    if c["pair"] == "LL":
                        f = r2_truth.phys_flux(kind, stL, gamma, g, c["n"])
                        for a, b in zip(F, f):
                            mx_c = max(mx_c, abs(a - r2_truth._mpf(b)))
                    else:
                        acc = mpmath.mpf(0)
                        for a, b, Fk in zip(vL, vR, F):
                            acc += (r2_truth._mpf(b) - r2_truth._mpf(a)) * Fk
                        dpsi = r2_truth._mpf(r2_truth.potential(kind, stR, g, c["n"])) - \
                            r2_truth._mpf(r2_truth.potential(kind, stL, g, c["n"]))
                        mx_t = max(mx_t, abs(acc - dpsi))
                used_points.add(i)
        threw = bool(errors)
        all_undefined = not threw and bool(point_ids) and not used_points
        if threw:
            check = "error"
        elif not used_points:
            check = "undecided"
        else:
            check = label_of(max(mx_c, mx_t))
        # usable = 24 - skipped - undefined (A-D4b); after a throw, "undefined" counts only the points read before it
        usable = after_skip - len(undefined_points)
        reasons = reasons_for(check, key["intended"], after_skip, usable, threw, all_undefined, f64_mismatch["200r"])
        reasons_old = reasons_for(check, key["intended"], after_skip, usable, threw, all_undefined,
                                  f64_mismatch["200"])
        no_numbers = threw or not used_points
        row = {
            "key": f"{key['pkg']}:{key['name']}",
            "pkg": key["pkg"], "name": key["name"], "file": key["file"], "line": key["line"],
            "system": system, "direction": key["direction"], "own_idiom": bool(key.get("own_idiom", False)),
            "intended": key["intended"], "check": check,
            "truth": "excluded" if reasons else check,
            "reasons": reasons,
            "points": n_points, "skipped": skipped, "after_skip": after_skip,
            "undefined": len(undefined_points), "usable": usable, "used": len(used_points),
            "max_consistency": None if no_numbers else mpmath.nstr(mx_c, 5),
            "max_tadmor": None if no_numbers else mpmath.nstr(mx_t, 5),
            "max_f64_rel": None if no_numbers else mpmath.nstr(f64_worst["200r"], 5),
            "f64_both_nonfinite_calls": both_nonfinite,
            "old_reading": {"truth": "excluded" if reasons_old else check, "reasons": reasons_old,
                            "max_f64_rel": None if no_numbers else mpmath.nstr(f64_worst["200"], 5)},
            "errors": errors[:3],
            "julia_version": jr["version"],
            "key_method": jr["method"], "struct": jr["struct"] if not (jr["struct"] or "").startswith("ERR") else None,
            "dispatched_to": {k: jr["dispatch"][k] for k in PRECS if k in jr["dispatch"]},
        }
    return row


# ------------------------------------------------------------------------------------------------ whole file

def old_rows(rows: list[dict]) -> list[dict]:
    """The rows as the pre-amendment reading (5) has them (the secondary column)."""
    return [{**r, "truth": r["old_reading"]["truth"], "reasons": r["old_reading"]["reasons"]} for r in rows]


def run(data: dict, julia: Path = JULIA, timeout: float = TIMEOUT_S) -> dict:
    rows = [evaluate_key(k, data["packages"][k["pkg"]], julia, timeout) for k in data["keys"]]
    versions = sorted({r["julia_version"] for r in rows if r["julia_version"]})
    return {"rule": "D4 of benchmark/prereg/20261210T153143Z-ec-s4-batch-d-decision.md, its Float64 rule as amended by "
                    "A-D4 (benchmark/prereg/20261210T185724Z-ec-s4-batch-d-d4-amendment.md), its minimum points as "
                    "amended by A-D4b (benchmark/prereg/20261210T192242Z-ec-s4-batch-d-d4-usable-points.md); "
                    "reporting per "
                    "benchmark/prereg/20261210T164559Z-ec-s4-batch-d-followup.md (a)",
            "julia_version": versions, "seed": r2_truth.SEED, "points_per_key": r2_truth.N_POINTS,
            "dps": DPS, "bigfloat_bits": BIG_BITS, "rows": rows, "summary": summary(rows),
            "summary_old_reading": summary(old_rows(rows))}


def markdown(result: dict) -> str:
    out = ["# Batch D truth check (rule D4, Float64 rule as amended by A-D4, minimum points by A-D4b)", "",
           f"Julia {', '.join(result['julia_version']) or '(none ran)'}; r2_truth points, seed {result['seed']}, "
           f"{result['points_per_key']} per key; residuals at {result['dps']} digits; BigFloat {result['bigfloat_bits']} bits.",
           "", "## Primary: A-D4 (Float64 vs BigFloat at the same Float64-rounded inputs)", "",
           "| key | system | direction | own idiom | check | intended | truth | reasons | usable | skipped "
           "| undefined | max consistency | max Tadmor | max F64 rel |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in result["rows"]:
        out.append(f"| {r['key']} | {r['system']} | {r['direction']} | {'yes' if r['own_idiom'] else 'no'} "
                   f"| {r['check']} | {r['intended']} | {r['truth']} | {'; '.join(r['reasons']) or '-'} "
                   f"| {r['usable']} | {r['skipped']} | {r['undefined']} | {r['max_consistency'] or '-'} "
                   f"| {r['max_tadmor'] or '-'} "
                   f"| {r['max_f64_rel'] or '-'} |")
    out += [""] + _summary_md(result["summary"])
    out += ["", "## Secondary: the pre-amendment reading (Float64 vs BigFloat at the exact inputs)", "",
            "Shown so the effect of A-D4 can be seen; not the rule. Check, residuals and skips are as above.", "",
            "| key | intended | check | truth (old reading) | reasons (old reading) | max F64 rel, exact inputs "
            "| changed by A-D4 |", "|---|---|---|---|---|---|---|"]
    for r in result["rows"]:
        o = r["old_reading"]
        changed = "yes" if (o["truth"], o["reasons"]) != (r["truth"], r["reasons"]) else "no"
        out.append(f"| {r['key']} | {r['intended']} | {r['check']} | {o['truth']} | {'; '.join(o['reasons']) or '-'} "
                   f"| {o['max_f64_rel'] or '-'} | {changed} |")
    out += [""] + _summary_md(result["summary_old_reading"])
    return "\n".join(out) + "\n"


def _summary_md(s: dict) -> list[str]:
    out = [f"Keys: {s['keys']}. Distinct excluded keys: {s['distinct_excluded']}.", "",
            "Excluded keys by intended label and reason (a key with several reasons is counted under each):", "",
            "| reason | intended EC | intended not EC |", "|---|---|---|"]
    for b in BUCKETS:
        out.append(f"| {b} | {s['excluded_by_intended_and_bucket']['EC'][b]} "
                   f"| {s['excluded_by_intended_and_bucket']['not EC'][b]} |")
    out += ["", "The same, by D4's own reason list:", "", "| D4 reason | intended EC | intended not EC |",
            "|---|---|---|"]
    for reason in REASONS:
        out.append(f"| {reason} | {s['excluded_by_intended_and_reason']['EC'][reason]} "
                   f"| {s['excluded_by_intended_and_reason']['not EC'][reason]} |")
    dis = s["disagreements"]
    out += ["", f"Label/check disagreements: {dis['total']} of {s['keys']} keys (intended EC, check not EC: "
            f"{dis['intended_EC_check_not_EC']}; intended not EC, check EC: {dis['intended_not_EC_check_EC']})"
            + (f": {', '.join(dis['keys'])}." if dis["keys"] else "."), ""]
    for name, pw in (("all keys", s["power_all"]), ("own_idiom keys", s["power_own_idiom"])):
        out.append(f"Power bar, {name}: {pw['keys']} keys, {pw['excluded']} excluded, counted EC {pw['counted_EC']}, "
                   f"counted not EC {pw['counted_not_EC']}: {'UNDERPOWERED' if pw['underpowered'] else 'not underpowered'}.")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("input")
    ap.add_argument("--out", required=True, help="output prefix: writes PREFIX.json and PREFIX.md")
    ap.add_argument("--timeout", type=float, default=TIMEOUT_S)
    ap.add_argument("--julia", default=str(JULIA))
    a = ap.parse_args(argv)
    data = json.loads(Path(a.input).read_text(encoding="utf-8"))
    result = run(data, Path(a.julia), a.timeout)
    Path(a.out + ".json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    Path(a.out + ".md").write_text(markdown(result), encoding="utf-8")
    print(markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())

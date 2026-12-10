"""EC s4 Julia differential driver (prereg 2026-12-10 PREREG EC S4 JULIA DIFFERENTIAL): the reader's reading of each
round-2 toy against what Julia computes from the toy's text.

    uv run python benchmark/ec_s4/differential/diff_run.py all --batch A --work DIR [--limit N]
    uv run python benchmark/ec_s4/differential/diff_run.py counts --markdown benchmark/ec_s4/differential/COUNTS.md
    uv run python benchmark/ec_s4/differential/diff_run.py crosscheck --batch A --work DIR --r2-out R2_A.jsonl

Environment: JULIA_BIN (the Julia binary, default `julia` on PATH), EC_DIFF_WORK (the default --work; otherwise a
directory under the system temp dir).

Phases of `all` (each resumable; state in --work):
  prepare  regenerate the batch exactly as r2_run.py does, check its size against COUNTS.md, run the reader on every
           toy (reader_<B>.jsonl, appended per toy), take its reading (certificate, or the replay of D2), write the
           Julia jobs file (jobs_<B>.txt) with the D3 points;
  julia    run diff_julia.jl on the jobs, MAX_TOYS per process, until every toy is done (julia_<B>.txt);
  compare  evaluate the readings at the points (mpmath 300 digits / exact), apply D5 / D6 / D7, write the per-toy
           JSONL (out/<B>.jsonl).
`crosscheck` (refreeze rerun, ADDENDUM_READER_2.md B1): D2's verdict check made per toy against the A+B+C mutation
rerun of the same reader (r2_run.py --out JSONL: id, reader verdict and reason per case) instead of the round-2
COUNTS.md lines; writes freeze_check_<B>.json.
Imports the reader and the round-2 generator; modifies neither.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from pathlib import Path

import mpmath

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
R2 = HERE.parent / "review_r2"
READER = HERE.parent / "reader"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(R2))
sys.path.insert(0, str(READER))

import diff_core as D  # noqa: E402

JULIA = os.environ.get("JULIA_BIN", "julia")
DEFAULT_WORK = os.environ.get("EC_DIFF_WORK", str(Path(tempfile.gettempdir()) / "ec-s4-differential"))
JULIA_SCRIPT = HERE / "diff_julia.jl"
EXPECTED = {"A": 3326, "B": 1975, "C": 1703}
MAX_TOYS = 300
READER_TREE = "83639005c15e05296c467884bbd8a5440b54b981"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


# ------------------------------------------------------------------------------------------------ generation

def regenerate(batch):
    """The batch's cases exactly as r2_run.main builds them (prereg D1)."""
    import r2_run
    import r2_truth
    cases, rng = r2_run.build_cases(batch=batch)
    for c in cases:
        c["truth"] = r2_truth.label(c["flux"])
    cases += r2_run.add_surface(cases, rng, batch=batch)
    if batch == "B":
        cases = [c for c in cases if c["group"] in ("seed", "surface", "surface_mutant")]
    return cases


def toy_text(c):
    from r2_printer import print_case
    return print_case(c["flux"], c["style"], header=f"case {c['id']}")


# ------------------------------------------------------------------------------------------------ reader side

def replay(files, path, system, name):
    """D2: the reader's own evaluation steps, as ec_check.check_key runs them up to its refusal check, without
    the refusal check. Returns ({'trace', 'readings', 'literals'}, None) or (None, why)."""
    import ec_check as C
    from ec_poly import set_deadline, Deadline
    from ec_reader import Source, KeyReader, Stop
    kind, d = C.SYSTEMS[system]
    src = Source(files)
    if path in src.errors:
        return None, "file does not parse"
    fd = src.find_key(path, None, name, None)
    if fd is None:
        return None, "key method not found"
    kr = KeyReader(src, fd, system, "PRIMARY")
    set_deadline(time.monotonic() + C.LIMIT_SECONDS)
    readings = []
    try:
        st = kr.run_static()
        dkind = kr.direction_kind()
        if st.reasons:
            return None, "static refusal"
        if dkind is None:
            return None, "direction kind"
        A = kr.alg
        dirs = list(range(1, d + 1)) if dkind == "orientation" else ["n"]
        for dr in dirs:
            if dr == "n":
                nvec = kr.normal()
                darg = nvec
            else:
                nvec = [A.const(1 if i == dr else 0) for i in range(1, d + 1)]
                darg = dr
            stL, stR = kr.state("L"), kr.state("R")
            uL, uR = kr.conserved(stL), kr.conserved(stR)
            inputs_c = {"u_ll": [x.node for x in uL], "u_rr": [x.node for x in uL],
                        "normal": [x.node for x in nvec] if dr == "n" else None}
            F = kr.evaluate(uL, uL, darg)
            f = kr.alg and C.physical_flux(A, kind, stL, nvec)
            if len(F) != len(f):
                return None, "component count"
            readings.append({"check": "consistency", "direction": dr, "inputs": inputs_c,
                             "outputs": [x.node for x in F]})
            for a, b in zip(F, f):
                A.sub(a, b)
            F2 = kr.evaluate(uL, uR, darg)
            inputs_t = {"u_ll": [x.node for x in uL], "u_rr": [x.node for x in uR], "normal": inputs_c["normal"]}
            readings.append({"check": "tadmor", "direction": dr, "inputs": inputs_t,
                             "outputs": [x.node for x in F2]})
            vL, vR = C.entropy_vars(A, kind, stL), C.entropy_vars(A, kind, stR)
            acc = None
            for a, b, Fk in zip(vL, vR, F2):
                t = A.mul(A.sub(b, a), Fk)
                acc = t if acc is None else A.add(acc, t)
            A.sub(acc, A.sub(C.potential(A, kind, stR, nvec), C.potential(A, kind, stL, nvec)))
            F3 = kr.evaluate(uR, uL, darg)
            all(A.sub(a, b).rf.is_zero() for a, b in zip(F2, F3))     # short-circuits, as check_key's does
    except Stop as e:
        return None, f"stop: {e}"
    except Deadline:
        return None, "time"
    finally:
        set_deadline(None)
    lits = C._dedupe(kr.ev.literals, lambda r: (r["text"], r["loc"])) if kr.ev is not None else []
    return {"trace": kr.trace.nodes, "readings": readings, "literals": lits}, None


def extract(trace, readings, literals):
    """The tadmor readings of D2, pruned to the nodes they need. None if one depends on an opaque node."""
    tad = [r for r in readings if r["check"] == "tadmor"]
    roots = []
    for r in tad:
        roots.append(r["outputs"])
        roots.append(r["inputs"]["u_ll"] + r["inputs"]["u_rr"] + (r["inputs"]["normal"] or []))
    nodes, new = D.prune(trace, roots)
    if any(n[0] == "opaque" for n in nodes):
        return None
    out = []
    for r in tad:
        ins = r["inputs"]
        out.append({"dir": r["direction"], "outputs": [new[i] for i in r["outputs"]],
                    "u_ll": [new[i] for i in ins["u_ll"]], "u_rr": [new[i] for i in ins["u_rr"]],
                    "normal": None if ins["normal"] is None else [new[i] for i in ins["normal"]]})
    return {"nodes": nodes, "dirs": out, "litmap": {k: str(v) for k, v in D.literal_rounding_map(literals).items()}}


def read_toy(c, pc):
    import ec_check
    rec = {k: c[k] for k in ("id", "group", "seed", "ops", "desc")}
    rec["truth"] = c["truth"]["label"]
    rec["system"] = pc["system"]
    rec["direction"] = c["flux"]["direction"]
    rec["src"] = pc["files"]["case.jl"]
    t = time.monotonic()
    try:
        r = ec_check.check_key(pc["files"], pc["path"], pc["system"], name=pc["name"])
        cert = r["certificate"]
        rec |= {"verdict": r["verdict"], "reason": r["reason"], "tags": r["tags"],
                "recheck_ok": (r["recheck"] or {}).get("ok"), "reader_verdict": cert.get("reader_verdict")}
    except Exception as e:      # a crash is a result to count (none expected: COUNTS.md has 0)
        cert = {}
        rec |= {"verdict": "CRASH", "reason": f"{type(e).__name__}: {e}", "tags": []}
    rec["reader_s"] = round(time.monotonic() - t, 2)
    rec["replay_check"] = None
    if "readings" in cert:
        rec["reading_kind"] = "certificate"
        rd = extract(cert["trace"], cert["readings"], cert.get("literals"))
        rec["no_reading_why"] = None if rd else "opaque node"
        if rec["verdict"] in ("VERIFIED", "REFUTED"):
            rp, why = replay(pc["files"], pc["path"], pc["system"], pc["name"])
            rec["replay_check"] = bool(rp and rp["trace"] == cert["trace"] and rp["readings"] == cert["readings"])
    else:
        rp, why = (None, "crash") if rec["verdict"] == "CRASH" else replay(pc["files"], pc["path"], pc["system"],
                                                                          pc["name"])
        rd = extract(rp["trace"], rp["readings"], rp["literals"]) if rp else None
        rec["reading_kind"] = "partial" if rd else "none"
        rec["no_reading_why"] = None if rd else (why or "opaque node")
    if rd is None:
        rec["reading_kind"] = "none"
    rec["reading"] = rd
    return rec


def load_jsonl(p):
    out = []
    if not Path(p).exists():
        return out
    for line in Path(p).read_text().splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:      # a torn last line after a kill
            pass
    return out


def check_freeze_lines(batch, cases, recs):
    """D2: the reader's verdicts reproduce COUNTS.md's freeze lines for the batch."""
    import r2_run
    byid = {r["id"]: r for r in recs}
    rows = []
    for c in cases:
        r = byid[c["id"]]
        cc = {"truth": c["truth"], "reader": {"verdict": r["verdict"], "reason": r["reason"]}, "ops": c["ops"],
              "group": c["group"], "seed": c["seed"], "desc": c["desc"], "id": c["id"]}
        cc["outcome"] = r2_run.classify(cc)
        rows.append(cc)
    lines = r2_run.freeze_md(rows).strip().splitlines()
    counts = (R2 / "COUNTS.md").read_text()
    missing = [ln for ln in lines if ln not in counts]
    return lines, missing


def crosscheck(batch, work: Path, r2_out: Path):
    """The reader verdict and reason of every toy against the mutation rerun's record of the same case id."""
    recs = load_jsonl(work / f"reader_{batch}.jsonl")
    r2 = {c["id"]: c for c in load_jsonl(r2_out)}
    missing = []
    for r in recs:
        c = r2.get(r["id"])
        got = None if c is None else [c["reader"]["verdict"], c["reader"]["reason"]]
        if got != [r["verdict"], r["reason"]]:
            missing.append({"id": r["id"], "differential": [r["verdict"], r["reason"]], "mutation_rerun": got})
    if len(r2) != len(recs):
        missing.append({"id": None, "why": f"{len(r2)} cases in the mutation rerun, {len(recs)} toys here"})
    line = (f"per-toy verdict and reason against {Path(r2_out).name}: {len(recs)} toys compared, "
            f"{len(missing)} differ")
    (work / f"freeze_check_{batch}.json").write_text(json.dumps({"lines": [line], "missing": missing,
                                                                 "against": Path(r2_out).name}, indent=1))
    log(f"batch {batch}: crosscheck: {line}")


def prepare(batch, work: Path, limit=None, stride=1, skip_freeze_check=False):
    work.mkdir(parents=True, exist_ok=True)
    log(f"batch {batch}: regenerating")
    cases = regenerate(batch)
    log(f"batch {batch}: {len(cases)} cases")
    if limit is None and len(cases) != EXPECTED[batch]:
        raise SystemExit(f"batch {batch}: {len(cases)} cases, COUNTS.md says {EXPECTED[batch]}: stop (D1)")
    if limit:
        cases = cases[::stride][:limit]
    rp = work / f"reader_{batch}.jsonl"
    done = {r["id"] for r in load_jsonl(rp)}
    with open(rp, "a") as fh:
        for i, c in enumerate(cases):
            if c["id"] in done:
                continue
            rec = read_toy(c, toy_text(c))
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            if i % 100 == 0:
                log(f"batch {batch}: reader {i}/{len(cases)}")
    recs = {r["id"]: r for r in load_jsonl(rp)}
    recs = [recs[c["id"]] for c in cases]
    missing = []
    if not skip_freeze_check:
        lines, missing = check_freeze_lines(batch, cases, recs) if limit is None else ([], [])
        (work / f"freeze_check_{batch}.json").write_text(json.dumps({"lines": lines, "missing": missing}, indent=1))
    if missing:
        log(f"batch {batch}: WARNING freeze lines not in COUNTS.md: {missing}")
    write_jobs(batch, recs, work / f"jobs_{batch}.txt")
    log(f"batch {batch}: jobs written")


def param_kind(system):
    kind = D.SYSTEMS[system][0]
    return {"euler": "gamma", "swe": "gravity"}.get(kind, "none")


def struct_name(system):
    from r2_printer import STRUCTS
    return STRUCTS[system][0]


def dirs_of(rec):
    d = D.SYSTEMS[rec["system"]][1]
    return list(range(1, d + 1)) if rec["direction"] == "orientation" else ["n"]


def me(q):
    m, e = D.mant_exp(Fraction(q))
    return f"{m}:{e}"


def write_jobs(batch, recs, path):
    with open(path, "w", encoding="utf-8") as fh:
        for r in recs:
            src = r["src"].encode()
            pk = param_kind(r["system"])
            fh.write(f"TOY {r['id']} {struct_name(r['system'])} {pk} {len(src)}\n")
            fh.write(r["src"])
            fh.write("\n")
            normal = r["direction"] == "normal"
            for k, pt in enumerate(D.points(batch, r["id"], r["system"], normal)):
                par = pt["gamma"] if pk == "gamma" else (pt["g"] if pk == "gravity" else 0)
                ul = " ".join(me(x) for x in D.conserved(r["system"], pt, "L"))
                ur = " ".join(me(x) for x in D.conserved(r["system"], pt, "R"))
                nv = " ".join(me(x) for x in D.normal_of(r["system"], pt)) if normal else ""
                for dr in dirs_of(r):
                    fh.write(f"E {k} {dr} {me(par)} {ul} | {ur} | {nv}\n")
            fh.write("END\n")


# ------------------------------------------------------------------------------------------------ julia

def julia_phase(batch, work: Path):
    jobs, out = work / f"jobs_{batch}.txt", work / f"julia_{batch}.txt"
    n_toys = sum(1 for line in open(jobs, encoding="utf-8") if line.startswith("TOY "))
    while True:
        done = sum(1 for line in open(out) if line.startswith("D ")) if out.exists() else 0
        log(f"batch {batch}: julia {done}/{n_toys}")
        if done >= n_toys:
            return
        with open(work / f"julia_{batch}.err", "a") as err:
            p = subprocess.run([JULIA, "--startup-file=no", "--history-file=no", str(JULIA_SCRIPT), str(jobs),
                                str(out), str(MAX_TOYS)], stdout=err, stderr=err)
        after = sum(1 for line in open(out) if line.startswith("D ")) if out.exists() else 0
        if after == done:
            raise SystemExit(f"julia made no progress (exit {p.returncode}); see julia_{batch}.err")


def parse_julia(path):
    """id -> {'load', 'parse', 'evals': {(k, dir, prec): ('OK', close, [str]) | ('ERR', msg)}} (last block wins)."""
    res = {}
    cur = None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line:
            continue
        tag, rest = line[0], line[2:]
        if tag == "L":
            tid, st = rest.split(" ", 1)
            cur = {"load": st, "parse": None, "evals": {}}
            res[tid] = cur
        elif tag == "P":
            tid, st = rest.split(" ", 1)
            res[tid]["parse"] = st
        elif tag == "V":
            tid, k, dr, prec, st, *more = rest.split(" ")
            key = (int(k), dr, int(prec))
            if st == "OK":
                res[tid]["evals"][key] = ("OK", more[0] == "1", more[1:])
            else:
                res[tid]["evals"][key] = ("ERR", " ".join(more))
        elif tag == "D":
            res[rest]["done"] = True
    return {k: v for k, v in res.items() if v.get("done")}


# ------------------------------------------------------------------------------------------------ compare

def compare_toy(batch, r, j):
    """Codes per (point, direction): a agree, r agree (rounding, 1024), l agree (literal rounding), m mismatch,
    s skipped (D5), e Julia error with the reader value defined, u Julia error and reader undefined,
    J / E (no reading: Julia value / Julia error)."""
    normal = r["direction"] == "normal"
    pts = D.points(batch, r["id"], r["system"], normal)
    rd = r["reading"]
    out = {"codes": [], "mismatches": [], "julia_errors": [], "max_log2_256": None, "f64": [], "input_check": 0,
           "lit_evals": 0, "round_evals": 0}
    if j is None:
        out["codes"] = None
        return out
    dirs = dirs_of(r)
    byd = {str(x["dir"]): x for x in rd["dirs"]} if rd else {}
    litmap = {k: Fraction(v) for k, v in rd["litmap"].items()} if rd else {}
    worst = None
    for k, pt in enumerate(pts):
        M = D.max_input(r["system"], pt, normal)
        for dr in dirs:
            ev = {p: j["evals"].get((k, str(dr), p)) for p in (256, 1024, 64)}
            j256 = ev[256]
            if rd is None:
                c = "J" if j256 and j256[0] == "OK" else "E"
                if c == "E" and j256:
                    out["julia_errors"].append({"point": k, "dir": dr, "error": j256[1]})
                out["codes"].append(c)
                continue
            x = byd[str(dr)]
            want = x["outputs"]
            ins = x["u_ll"] + x["u_rr"] + (x["normal"] or [])
            undefined = None
            try:
                vals, close = D.eval_reading(rd["nodes"], want + ins, pt)
                rv, iv = vals[:len(want)], vals[len(want):]
                exp_in = D.conserved(r["system"], pt, "L") + D.conserved(r["system"], pt, "R") + (
                    D.normal_of(r["system"], pt) if x["normal"] else [])
                if [Fraction(v) if isinstance(v, Fraction) else None for v in iv] != exp_in:
                    out["input_check"] += 1
            except D.Undefined as e:
                undefined, close, rv = str(e), False, None
            jclose = bool(j256 and j256[0] == "OK" and j256[1])
            if close or jclose:
                out["codes"].append("s")
                continue
            jerr = j256 is None or j256[0] == "ERR"
            if undefined is not None:
                if jerr:
                    out["codes"].append("u")
                    out["julia_errors"].append({"point": k, "dir": dr, "error": j256[1] if j256 else "missing",
                                                "reader": undefined})
                else:
                    out["codes"].append("m")
                    out["mismatches"].append(_detail(k, dr, pt, None, ev, f"reader undefined: {undefined}"))
                continue
            if jerr:
                out["codes"].append("e")
                out["julia_errors"].append({"point": k, "dir": dr, "error": j256[1] if j256 else "missing"})
                continue
            jv = [mpmath.mpf(s) for s in j256[2]]
            if len(jv) != len(rv):
                out["codes"].append("m")
                out["mismatches"].append(_detail(k, dr, pt, rv, ev, f"{len(jv)} components in Julia, "
                                                                     f"{len(rv)} in the reading"))
                continue
            diffs = [D.rel_diff(a, b, M)[0] for a, b in zip(jv, rv)]
            dmax = max(diffs) if diffs else mpmath.mpf(0)
            worst = dmax if worst is None else max(worst, dmax)
            if ev[64] and ev[64][0] == "OK" and len(ev[64][2]) == len(rv):
                f = max(D.rel_diff(mpmath.mpf(s), b, M)[0] for s, b in zip(ev[64][2], rv)) if rv else 0
                out["f64"].append(float(f))
            if dmax < D.TOL_256:
                out["codes"].append("a")
                continue
            j1024 = ev[1024]
            if j1024 and j1024[0] == "OK" and len(j1024[2]) == len(rv):
                jw = [mpmath.mpf(s) for s in j1024[2]]
                if all(D.matches(a, b, M, D.TOL_1024) for a, b in zip(jw, rv)):
                    out["codes"].append("r")
                    out["round_evals"] += 1
                    continue
                if litmap:
                    sv, _ = D.eval_reading(rd["nodes"], want, pt, const_map={k2: v for k2, v in litmap.items()})
                    if all(D.matches(a, b, M, D.TOL_1024) for a, b in zip(jw, sv)):
                        out["codes"].append("l")
                        out["lit_evals"] += 1
                        continue
            out["codes"].append("m")
            out["mismatches"].append(_detail(k, dr, pt, rv, ev, "difference above the thresholds",
                                             d256=D.log2(dmax)))
    out["max_log2_256"] = D.log2(worst) if worst is not None else None
    return out


def _s(v, n=40):
    if v is None:
        return None
    return mpmath.nstr(v if not isinstance(v, Fraction) else D._mp(v), n)


def _detail(k, dr, pt, rv, ev, why, d256=None):
    def jv(e):
        if e is None:
            return None
        return e[2] if e[0] == "OK" else "ERR " + e[1]
    return {"point": k, "dir": dr, "why": why, "atoms": {a: str(v) for a, v in sorted(pt.items())},
            "reader": None if rv is None else [_s(v) for v in rv], "julia_256": jv(ev[256]),
            "julia_1024": None if ev[1024] is None else ([_s(mpmath.mpf(s)) for s in ev[1024][2]]
                                                         if ev[1024][0] == "OK" else "ERR " + ev[1024][1]),
            "julia_f64": jv(ev[64]), "log2_rel_diff_256": d256}


def toy_class(r, cmp, j):
    if j is None:
        return "not run"
    if r["reading"] is None:
        return "no reading"
    codes = cmp["codes"]
    if "m" in codes:
        return "mismatch"
    if j["load"] != "OK" or any(c in "eu" for c in codes):
        return "julia-error"
    if any(c in "arl" for c in codes):
        return "agree"
    return "skipped"


def verdict_group(r):
    v = r["verdict"]
    if v in ("VERIFIED", "REFUTED", "CRASH"):
        return v
    return {"certificate": "UNKNOWN (certificate reading)", "partial": "UNKNOWN (partial reading)",
            "none": "UNKNOWN (no reading)"}[r["reading_kind"]]


def norm_reason(reason):
    if not reason:
        return ""
    return re.sub(r"line \d+", "line N", reason)


def compare(batch, work: Path, outp: Path):
    mpmath.mp.dps = D.DPS
    recs = load_jsonl(work / f"reader_{batch}.jsonl")
    jl = parse_julia(work / f"julia_{batch}.txt")
    outp.parent.mkdir(parents=True, exist_ok=True)
    with open(outp, "w") as fh:
        for i, r in enumerate(recs):
            j = jl.get(r["id"])
            cmp = compare_toy(batch, r, j)
            row = {"id": r["id"], "batch": batch, "group": r["group"], "seed": r["seed"], "ops": r["ops"],
                   "desc": r["desc"], "truth": r["truth"], "system": r["system"], "direction": r["direction"],
                   "verdict": r["verdict"], "reason": r["reason"], "tags": r["tags"],
                   "reading_kind": r["reading_kind"], "no_reading_why": r["no_reading_why"],
                   "replay_check": r["replay_check"], "verdict_group": verdict_group(r),
                   "class": toy_class(r, cmp, j),
                   "codes": "".join(cmp["codes"]) if cmp["codes"] is not None else None,
                   "max_log2_rel_diff_256": cmp["max_log2_256"],
                   "f64_max_rel_diff": max(cmp["f64"]) if cmp["f64"] else None,
                   "f64_rel_diffs": cmp["f64"],
                   "agree_rounding_evals": cmp["round_evals"], "agree_literal_evals": cmp["lit_evals"],
                   "input_check_failures": cmp["input_check"],
                   "julia_load": None if j is None else j["load"], "julia_parse": None if j is None else j["parse"],
                   "julia_errors": cmp["julia_errors"][:3], "julia_error_count": len(cmp["julia_errors"]),
                   "mismatches": cmp["mismatches"][:3], "mismatch_count": len(cmp["mismatches"])}
            if row["class"] == "mismatch" and r["verdict"] in ("VERIFIED", "REFUTED"):
                row["src"] = r["src"]
            fh.write(json.dumps(row) + "\n")
            if i % 500 == 0:
                log(f"batch {batch}: compare {i}/{len(recs)}")
    log(f"batch {batch}: compared -> {outp}")


# ------------------------------------------------------------------------------------------------ counts

CLASSES = ["agree", "mismatch", "julia-error", "skipped", "no reading"]
VGROUPS = ["VERIFIED", "REFUTED", "UNKNOWN (certificate reading)", "UNKNOWN (partial reading)",
           "UNKNOWN (no reading)", "CRASH"]


def counts_md(outdir: Path, work: Path | None, frozen=READER_TREE, title_extra=""):
    head = subprocess.run(["git", "-C", str(ROOT), "merge-base", "HEAD", "main"], capture_output=True,
                          text=True).stdout.strip()
    tree = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD:benchmark/ec_s4/reader"], capture_output=True,
                          text=True).stdout.strip()
    L = ["# EC s4 Julia differential: counts (raw, before any interpretation)" + title_extra, "",
         "Prereg: `benchmark/prereg/20261210T091839Z-prereg-ec-s4-julia-differential.md`. Generated by",
         "`uv run python benchmark/ec_s4/differential/diff_run.py counts --markdown ...` from `out/<batch>.jsonl`.",
         f"Run on a branch from main {head} (the harness of this directory, unchanged by later commits except "
         f"these COUNTS lines); reader tree `HEAD:benchmark/ec_s4/reader` = {tree} "
         f"({'the frozen tree' if tree == frozen else 'NOT the frozen tree ' + frozen}). "
         "Julia 1.10.14 (Base only).", ""]
    f64_all = {}
    for batch in ("A", "B", "C"):
        p = outdir / f"{batch}.jsonl"
        if not p.exists():
            L += [f"## Batch {batch}: not run", ""]
            continue
        rows = load_jsonl(p)
        L += [f"## Batch {batch} ({len(rows)} toys)", ""]
        if work and (work / f"freeze_check_{batch}.json").exists():
            fc = json.loads((work / f"freeze_check_{batch}.json").read_text())
            if "against" in fc:
                L.append("Reader verdicts against the mutation rerun of the same reader (D2, refreeze B1): "
                         + fc["lines"][0] + ("." if not fc["missing"] else f": {fc['missing']}"))
            else:
                L.append("Reader verdicts against review_r2/COUNTS.md (D2): "
                         + ("every freeze line reproduced." if not fc["missing"] else
                            f"{len(fc['missing'])} freeze lines NOT reproduced: {fc['missing']}"))
            L.append("")
        tab = collections.defaultdict(collections.Counter)
        for r in rows:
            tab[r["verdict_group"]][r["class"]] += 1
        L += ["| reader verdict | toys | " + " | ".join(CLASSES) + " |", "|---|---|" + "---|" * len(CLASSES)]
        for g in VGROUPS:
            if g in tab:
                L.append(f"| {g} | {sum(tab[g].values())} | " + " | ".join(str(tab[g].get(c, 0)) for c in CLASSES)
                         + " |")
        tot = collections.Counter(r["class"] for r in rows)
        L.append(f"| all | {len(rows)} | " + " | ".join(str(tot.get(c, 0)) for c in CLASSES) + " |")
        codes = collections.Counter(ch for r in rows for ch in (r["codes"] or ""))
        L += ["", "Evaluations (point x direction): " + ", ".join(
            f"{name} {codes.get(ch, 0)}" for ch, name in (
                ("a", "agree"), ("r", "agree (rounding, 1024 bits)"), ("l", "agree (literal rounding)"),
                ("m", "mismatch"), ("s", "skipped (log-mean arguments within 2^-20)"),
                ("e", "Julia error, reader defined"), ("u", "Julia error, reader undefined"),
                ("J", "no reading, Julia value"), ("E", "no reading, Julia error"))) + "."]
        rt = sum(1 for r in rows if r["agree_rounding_evals"])
        lt = sum(1 for r in rows if r["agree_literal_evals"])
        L.append(f"Toys with an 'agree (rounding)' evaluation: {rt}; with an 'agree (literal rounding)' one: {lt}.")
        bad_in = sum(r["input_check_failures"] for r in rows)
        rc = collections.Counter(r["replay_check"] for r in rows if r["replay_check"] is not None)
        L.append(f"Harness checks: reading inputs differing from the D3 conserved inputs: {bad_in}; replay equal to "
                 f"the certificate on VERIFIED/REFUTED toys: {rc.get(True, 0)} yes, {rc.get(False, 0)} no.")
        L.append("")
        vr = [r for r in rows if r["class"] == "mismatch" and r["verdict"] in ("VERIFIED", "REFUTED")]
        L.append(f"Mismatches on VERIFIED/REFUTED toys: {len(vr)}" + (": " + ", ".join(
            f"{r['id']} ({r['verdict']}, {r['mismatch_count']} evaluations)" for r in vr) if vr else "."))
        um = [r for r in rows if r["class"] == "mismatch" and r["verdict"] not in ("VERIFIED", "REFUTED")]
        L.append(f"Mismatches on UNKNOWN toys (logged only): {len(um)}" + (": " + ", ".join(
            f"{r['id']} ({r['reason']})" for r in um) if um else "."))
        allm = [r for r in rows if r["class"] == "mismatch"]
        if allm:
            byop = collections.Counter((r["ops"][-1], r["verdict"]) for r in allm)
            L.append("Mismatch toys by last operator / variant and reader verdict: " + ", ".join(
                f"{op} / {v}: {n}" for (op, v), n in sorted(byop.items())) + ".")
            f = [r["f64_max_rel_diff"] for r in allm if r["f64_max_rel_diff"] is not None]
            L.append(f"On the mismatch toys, Julia Float64 against the reading (not graded): max relative difference "
                     f"{max(f):.3g} over {len(f)} toys with a Float64 value." if f else
                     "On the mismatch toys: no Float64 value.")
        L.append("")
        je = [r for r in rows if r["class"] == "julia-error" or (r["class"] == "no reading" and (
            r["julia_load"] != "OK" or "E" in (r["codes"] or "")))]
        jt = collections.Counter((r["verdict"], r["truth"], "load" if r["julia_load"] != "OK" else "call") for r in je)
        L += ["Toys on which Julia throws (load or any point; incl. 'no reading' toys), by reader verdict, ground "
              "truth and where:", "", "| reader verdict | ground truth | where | toys |", "|---|---|---|---|"]
        for (v, t, w), n in sorted(jt.items()):
            L.append(f"| {v} | {t} | {w} | {n} |")
        L.append("")
        unp = [r for r in rows if (r["reason"] or "").startswith("unparsed")]
        pc = collections.defaultdict(collections.Counter)
        for r in unp:
            pc[norm_reason(r["reason"])[:90]]["accepted" if r["julia_parse"] == "OK" else "rejected"] += 1
        L += ["Parse check (D9): toys the reader refused as 'unparsed', does Meta.parseall accept the text?", "",
              "| reader reason | toys | Julia parses | Julia rejects |", "|---|---|---|---|"]
        for k in sorted(pc):
            L.append(f"| {k.replace('|', '/')} | {sum(pc[k].values())} | {pc[k].get('accepted', 0)} | "
                     f"{pc[k].get('rejected', 0)} |")
        L.append("")
        f64 = [x for r in rows for x in r["f64_rel_diffs"]]
        f64_all[batch] = f64
        if f64:
            L.append(f"Float64 (not graded): {len(f64)} compared evaluations; relative difference to the reading "
                     f"(absolute / M where the reading is 0): max {max(f64):.3g}, median {D.median(f64):.3g}.")
        L.append("")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["prepare", "julia", "compare", "all", "counts", "crosscheck"])
    ap.add_argument("--batch", choices=["A", "B", "C"])
    ap.add_argument("--work", default=DEFAULT_WORK)
    ap.add_argument("--r2-out", help="crosscheck: the mutation rerun's r2_run.py --out JSONL of --batch")
    ap.add_argument("--frozen-tree", default=READER_TREE, help="counts: the reader tree the run must use")
    ap.add_argument("--title-extra", default="", help="counts: appended to the COUNTS.md title")
    ap.add_argument("--skip-freeze-check", action="store_true",
                    help="prepare: no check against review_r2/COUNTS.md (refreeze rerun: crosscheck instead)")
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--limit", type=int, help="smoke test: only the first N toys (of every --stride-th)")
    ap.add_argument("--stride", type=int, default=1)
    ap.add_argument("--markdown")
    a = ap.parse_args(argv)
    work, outdir = Path(a.work), Path(a.out)
    t0 = time.monotonic()
    if a.phase == "counts":
        txt = counts_md(outdir, work, a.frozen_tree, a.title_extra)
        if a.markdown:
            Path(a.markdown).write_text(txt)
        print(txt)
        return
    if a.phase == "crosscheck":
        crosscheck(a.batch, work, Path(a.r2_out))
        return
    if a.phase in ("prepare", "all"):
        prepare(a.batch, work, a.limit, a.stride, a.skip_freeze_check)
    if a.phase in ("julia", "all"):
        julia_phase(a.batch, work)
    if a.phase in ("compare", "all"):
        compare(a.batch, work, outdir / f"{a.batch}.jsonl")
    log(f"batch {a.batch}: phase {a.phase} done in {time.monotonic() - t0:.0f}s")


if __name__ == "__main__":
    main()

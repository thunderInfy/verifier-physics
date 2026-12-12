"""J0: no reader yes unless Julia loads and runs the flux, and agrees with the reader's exact value (a precondition,
NOT a proof). The rule is fixed by the prereg entry that pins this file by sha256; this docstring restates it.
Every Julia result J0 writes carries the environment it ran under (Julia version, StaticArrays version, the depot's
Manifest.toml sha256, `julia --version`), and every row of the report names it (entry 20261212T101700Z). J0 is pinned
to Julia 1.10.14; the v5 reader is pinned to 1.13.4; J0 on 1.13.4 is not measured.

J0 wraps a recorded reader verdict VERIFIED / VERIFIED-UNDER on a key (package, flux, system, claim) in one stack. It
never changes a reading rule; REFUTED and UNKNOWN pass through untouched. A yes stays a yes only if all of:

  J0a (runs)        Julia 1.10.14 + StaticArrays 1.9.26 (pinned depot) loads the package (src/ToyPkg.jl), builds the
                    package's equations type (Euler: T(1.4); Burgers: T()), and evaluates the key flux
                    f(u_ll, u_rr, 1, equations) on SVector{N, Float64} states at every counted point of P without a
                    throw. P = julia_blind1.point_sets(system)["P"] (the f5 sweep's 24 distinct + 4 equal pairs).
                    Counted points: all of P for VERIFIED; for VERIFIED-UNDER, the points where the stated hypotheses
                    hold (below). Load / construct failure, a throw at a counted point, a dead process or a timeout:
                    UNKNOWN [J0: threw <ExceptionType>].
  J0c (same method) which(f, Tuple{SVector{N,Float64}, SVector{N,Float64}, Int, typeof(equations)}) names the same
                    file:line as the method the reader read (certificate key.method.loc); else UNKNOWN
                    [J0: different method]. Callees are not compared (out of scope for J0, a v5 matter).
  J0b (differential) at each counted point, per component k: Julia's Float64 value j_k against the exact value e_k of
                    the flux the reader read: the certificate's Tadmor reading (direction 1) evaluated at the point's
                    Float64 values taken as exact rationals (atoms rho = u1, w1 = u2/u1, p = G (u3 - u2^2/(2 u1)),
                    G = Fraction(1.4) - 1; Burgers u = u1), rationals exact, ln / sqrt / the log mean at 256 bits.
                    strict:  |j_k - e_k| <= TOL_ABS * S + TOL_REL * |e_k|      (S = max_k |e_k| at the point)
                    loose:   |j_k - e_k| <= LOOSE * M_k                        (M_k: magnitude, `magnitude` below)
                    A point passes if every component is strict. If some component fails strict but every component is
                    within loose: the same Julia flux is rerun at the point with BigFloat (256-bit) states and
                    equations; it is used only if the code is generic there (which() at BigFloat argument types is the
                    same file:line as at Float64, and every component is a BigFloat), and the point passes if
                    |b_k - e_k| <= BIG_REL * M_k for every k (rounding only: counted as a BigFloat-only pass). Else, or
                    any component above loose: UNKNOWN [J0: differential] (above loose there is no BigFloat route).
                    No exact value (an opaque node, a missing atom or reading, ln / sqrt of a non-positive value at
                    the point): UNKNOWN [J0: no exact value].
  J0d (enough points) VERIFIED-UNDER: at least N_MIN points of P satisfy the hypotheses (every helper call of the
                    reading in its log branch, q(x, y) op thr exactly, for every A4 helper method recorded in the
                    certificate; every sqrt argument op 0 when A4 recorded the package sqrt; the positive atoms > 0);
                    else UNKNOWN [J0: too few points]. No point is ever added.

Order of reasons when several fire: not materialisable, no points (a system the harness does not build), threw,
different method, no exact value, too few points, differential (the first is reported; all are recorded).

Not materialisable: the key's files are compared byte for byte (sha256) with the bytes the record's run read, i.e.
the files as they are in the tree of the commit that last wrote the record. A key whose bytes are not on record
(round 2, generated in memory) or differ is UNKNOWN [J0: not materialisable]; nothing is reconstructed or repaired.
A fragment without src/ToyPkg.jl gets J0's own wrapper src/ToyPkg.jl (`module ToyPkg`, `using StaticArrays`, an
include of each .jl file outside ext/: files with a struct / abstract type first, then the rest, each in path order),
recorded with its sha256; the reader's files are not changed.

    uv run python benchmark/ec_s4/v4/j0_gate.py run [--only SET ...]    # out/j0/run/ (resumable), then report
    uv run python benchmark/ec_s4/v4/j0_gate.py report                   # out/j0/J0_RESULTS.md, j0_results.json
    uv run python benchmark/ec_s4/v4/j0_gate.py --reader STACK SET IDS_JSON   (internal: reader rows, JSON)
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
REPO = HERE.parents[2]
OUT = HERE / "out" / "j0"
RUN = OUT / "run"
SCOPE = OUT / "yes_verdicts.json"
BLIND1 = HERE / "out" / "blind1" / "toys_blind1.json"
PERSIST = Path.home() / "office-persist" / "w1281-j0"
DEPOT = Path(os.environ.get("J0_DEPOT", PERSIST / "depot"))
PROJECT = Path(os.environ.get("J0_PROJECT", PERSIST / "env"))

N_MIN = 12               # J0d: counted points a VERIFIED-UNDER needs
TOL_REL = 1e-12          # J0b strict
TOL_ABS = 1e-12          # J0b strict, times S = max_k |e_k| at the point
LOOSE = 1e-8             # J0b loose bound, times M_k
BIG_REL = 1e-60          # J0b BigFloat route, times M_k
PREC = 256               # bits: transcendental functions, and every non-rational value
TIMEOUT = 600            # s per Julia process
MAX_JULIA = 3            # parallel Julia processes
YES = ("VERIFIED", "VERIFIED-UNDER")
# J0's pinned environment (entry 20261212T083100Z; depot correction 20261212T101500Z): Julia, StaticArrays, and the
# depot's Manifest.toml sha256 before (run 1) and after the correction (MuladdMacro and Preferences added)
JULIA_PIN = "1.10.14"
STATICARRAYS_PIN = "1.9.26"
MANIFEST_RUN1 = "900d940d5635f62353332e4378228384c712cfcea2f186355b741cb0e6b38e97"
MANIFEST_CORRECTED = "9fffceab35a663f28a74714d67a772c5a3f9f8ee59004be89df8af2fbee0d8b8"
SYSTEMS = {"euler1d": 3, "burgers": 1}
REASONS = ("not materialisable", "no points", "threw", "different method", "no exact value", "too few points",
           "differential")
STACK_OF = {"a6": "a6", "a4": "a4", "frozen": "frozen", "a4 (as merged)": "a4", "v4 (a2 and a6 stacks)": "a6",
            "a6 (main before A7)": "a6", "a4 (main before A7)": "a4", "s6": "a6", "s4": "a4"}


class NoExact(Exception):
    pass


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ================================================================================================ points

def points(system: str) -> list:
    """P: julia_blind1.point_sets(system)["P"] unchanged (24 distinct pairs, then 4 equal pairs), flat u_ll + u_rr."""
    sys.path.insert(0, str(HERE))
    import julia_blind1 as JB  # noqa: PLC0415
    return JB.point_sets(system)["P"][0]


def _hex(x: float) -> str:
    return struct.pack(">d", x).hex()


def _unhex(s: str) -> float:
    return struct.unpack(">d", bytes.fromhex(s.rjust(16, "0")))[0]


# ================================================================================================ exact evaluation

def _mp():
    import mpmath as mp  # noqa: PLC0415
    return mp


def _f(x):
    """A value as an mpf at the current precision."""
    mp = _mp()
    if isinstance(x, Fraction):
        return mp.mpf(x.numerator) / x.denominator
    return mp.mpf(x)


def atom_values(system: str, pt) -> dict:
    """The reader's atoms at a point of P (Float64 values taken as exact rationals)."""
    n = SYSTEMS[system]
    G = Fraction(1.4) - 1
    vals = {"G": G}
    for side, u in (("L", pt[:n]), ("R", pt[n:2 * n])):
        q = [Fraction(x) for x in u]
        if system == "burgers":
            vals[f"u_{side}"] = q[0]
        else:
            rho, m, E = q
            w = m / rho
            vals[f"rho_{side}"], vals[f"w1_{side}"], vals[f"p_{side}"] = rho, w, G * (E - m * w / 2)
    return vals


def evaluate_trace(nodes: list, vals: dict, want: list) -> tuple[list, list, dict]:
    """Exact values of trace nodes `want` at the atom values `vals`: (values, magnitudes M, all node values).
    Values are Fractions while every operation is rational, else mpf at PREC bits (ln, sqrt, ln_mean / inv_ln_mean
    at 2 * PREC inside, then rounded). M (the cancellation scale of J0b's loose bound): |v| at a leaf; Ma + Mb for
    + and -; Ma Mb for *; (Ma / |b|) max(1, Mb / |b|) for /; |v| max(1, k Ma / |a|) for a power k; |v| max(1, c / 2)
    for sqrt and max(|v|, c) for ln, c = Ma / |a|; |v| max(1, cx, cy) for the log mean. Raises NoExact."""
    mp = _mp()
    val, mag = {}, {}
    with mp.workprec(PREC):
        for i in range(max(want) + 1 if want else 0):
            n = nodes[i]
            op = n[0]
            if op == "const":
                v = Fraction(n[1])
                m = abs(v)
            elif op == "atom":
                if n[1] not in vals:
                    val[i] = mag[i] = None
                    continue
                v = vals[n[1]]
                m = abs(v)
            elif op in ("add", "sub", "mul", "div"):
                a, b = val.get(n[1]), val.get(n[2])
                if a is None or b is None:
                    val[i] = mag[i] = None
                    continue
                ma, mb = mag[n[1]], mag[n[2]]
                both = isinstance(a, Fraction) and isinstance(b, Fraction)
                x, y = (a, b) if both else (_f(a), _f(b))
                if op == "add":
                    v, m = x + y, _f(ma) + _f(mb)
                elif op == "sub":
                    v, m = x - y, _f(ma) + _f(mb)
                elif op == "mul":
                    v, m = x * y, _f(ma) * _f(mb)
                else:
                    if y == 0:
                        val[i] = mag[i] = None
                        continue
                    v = x / y
                    m = _f(ma) / abs(_f(y)) * max(1, _f(mb) / abs(_f(y)))
            elif op == "neg":
                a = val.get(n[1])
                if a is None:
                    val[i] = mag[i] = None
                    continue
                v, m = -a, mag[n[1]]
            elif op == "pow":
                a, k = val.get(n[1]), int(n[2])
                if a is None or (a == 0 and k < 0):
                    val[i] = mag[i] = None
                    continue
                v = a ** k
                m = abs(_f(v)) * max(1, abs(k) * _f(mag[n[1]]) / abs(_f(a))) if a != 0 else _f(mag[n[1]]) ** k
            elif op in ("ln", "sqrt"):
                a = val.get(n[1])
                if a is None or a < 0 or (op == "ln" and a == 0):
                    val[i] = mag[i] = None
                    continue
                c = _f(mag[n[1]]) / abs(_f(a)) if a != 0 else _f(1)
                with mp.workprec(2 * PREC):
                    r = mp.log(_f(a)) if op == "ln" else mp.sqrt(_f(a))
                v = +r
                m = max(abs(v), c) if op == "ln" else abs(v) * max(1, c / 2)
            elif op in ("ln_mean", "inv_ln_mean"):
                a, b = val.get(n[1]), val.get(n[2])
                if a is None or b is None or a <= 0 or b <= 0:
                    val[i] = mag[i] = None
                    continue
                if a == b:
                    v = a if op == "ln_mean" else 1 / a
                else:
                    with mp.workprec(2 * PREC):
                        x, y = _f(a), _f(b)
                        L = (x - y) / (mp.log(x) - mp.log(y))
                        r = L if op == "ln_mean" else 1 / L
                    v = +r
                cx, cy = _f(mag[n[1]]) / _f(a), _f(mag[n[2]]) / _f(b)
                m = abs(_f(v)) * max(1, cx, cy)
            else:                       # opaque or a node kind J0 does not know: no exact value
                val[i] = mag[i] = None
                continue
            val[i], mag[i] = v, m
    out = [val.get(w) for w in want]
    if any(x is None for x in out):
        bad = [w for w in want if val.get(w) is None]
        raise NoExact(f"no exact value for node {bad[0]} ({_why(nodes, val, bad[0])})")
    return out, [_f(mag[w]) if not isinstance(mag[w], Fraction) else mag[w] for w in want], val


def _why(nodes, val, i):
    """The first node below i that has no value, as text."""
    seen = [i]
    while seen:
        k = seen.pop()
        n = nodes[k]
        kids = [c for c in n[1:3] if isinstance(c, int) and n[0] not in ("const", "atom", "opaque", "pow")]
        if n[0] == "pow":
            kids = [n[1]]
        bad = [c for c in kids if val.get(c) is None]
        if not bad:
            return f"{n[0]}" + (f" {n[1]}" if n[0] in ("atom", "opaque") else "")
        seen.append(bad[0])
    return "?"


def tadmor_outputs(cert: dict) -> list | None:
    """Output nodes of the certificate's Tadmor reading in direction 1 (the reading on independent L / R atoms)."""
    for r in cert.get("readings") or []:
        if r.get("check") == "tadmor" and r.get("direction") == 1:
            return r["outputs"]
    return None


def subtree(nodes, roots) -> set:
    seen, todo = set(), list(roots)
    while todo:
        k = todo.pop()
        if k in seen:
            continue
        seen.add(k)
        n = nodes[k]
        if n[0] in ("add", "sub", "mul", "div", "ln_mean", "inv_ln_mean"):
            todo += [n[1], n[2]]
        elif n[0] in ("neg", "pow", "ln", "sqrt"):
            todo.append(n[1])
    return seen


def _q(kind, x, y):
    if kind == "f2":
        return ((x - y) / (x + y)) ** 2
    if kind == "ratio_xy":
        return abs(x / y - 1)
    if kind == "ratio_yx":
        return abs(y / x - 1)
    if kind == "diff":
        return abs(x - y)
    raise NoExact(f"A4 q kind {kind!r} unknown to J0")


def _holds(v, op, thr):
    return v > thr if op == ">" else (v >= thr if op == ">=" else None)


def hypotheses_hold(cert: dict, nodes: list, val: dict, outs: list) -> tuple[bool, list]:
    """J0d: at one point, do the hypotheses of a VERIFIED-UNDER hold? (every helper call of the reading in its log
    branch for every A4 helper method; every sqrt argument op 0 if A4 recorded a package sqrt; every positive atom of
    the reading > 0). Raises NoExact when a record J0 needs is missing."""
    a4 = cert.get("a4")
    if a4 is None:
        raise NoExact("no A4 record in the certificate (hypotheses unknown)")
    mp = _mp()
    sub = subtree(nodes, outs)
    why = []
    with mp.workprec(PREC):
        for name, recs in (a4.get("helpers") or {}).items():
            for k in sorted(sub):
                if nodes[k][0] != name:
                    continue
                x, y = _f(val[nodes[k][1]]), _f(val[nodes[k][2]])
                for h in recs:
                    ok = _holds(_q(h["q"], x, y), h["op"], _f(Fraction(h["thr_value"])))
                    if ok is None:
                        raise NoExact(f"A4 op {h['op']!r} unknown to J0")
                    if not ok:
                        why.append(f"{name} call {k}: {h['q']} not {h['op']} {h['thr']}")
        sq = a4.get("sqrt") or []
        if sq:
            strict = any(s.get("op") == ">" for s in sq)
            for k in sorted(sub):
                if nodes[k][0] == "sqrt":
                    a = val[nodes[k][1]]
                    if not (a > 0 if strict else a >= 0):
                        why.append(f"sqrt argument at node {k} not {'>' if strict else '>='} 0")
        for k in sorted(sub):
            n = nodes[k]
            if n[0] == "atom" and n[1].split("_")[0] in ("rho", "p", "h", "G", "g") and not val[k] > 0:
                why.append(f"atom {n[1]} not > 0")
    return not why, why


def exact_at_points(cert: dict, system: str) -> dict:
    """Reader side of J0 for one certificate: per point of P the exact flux (75 significant digits), M_k, and whether
    the VERIFIED-UNDER hypotheses hold ('holds': None with 'holds_error' when they cannot be decided).
    {'error': ...} when the certificate has no reading."""
    mp = _mp()
    nodes = cert.get("trace")
    outs = tadmor_outputs(cert)
    if not nodes or outs is None:
        return {"error": "no reading in the certificate (no trace / no Tadmor reading in direction 1)"}
    rows = []
    for pt in points(system):
        try:
            with mp.workprec(PREC):
                vals, mags, allv = evaluate_trace(nodes, atom_values(system, pt), outs)
                row = {"e": [mp.nstr(_f(v), 75, min_fixed=1, max_fixed=0) for v in vals],
                       "M": [mp.nstr(_f(m), 6, min_fixed=1, max_fixed=0) for m in mags]}
        except NoExact as e:
            rows.append({"error": str(e)})
            continue
        try:
            ok, why = hypotheses_hold(cert, nodes, allv, outs)
            row["holds"], row["fails"] = ok, why[:3]
        except NoExact as e:
            row["holds"], row["holds_error"] = None, str(e)
        rows.append(row)
    return {"points": rows}


# ================================================================================================ key sources

def git_bytes(commit: str, path: str) -> bytes | None:
    cp = subprocess.run(["git", "-C", str(REPO), "show", f"{commit}:{path}"], capture_output=True)
    return cp.stdout if cp.returncode == 0 else None


def record_commit(record: str) -> str | None:
    cp = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%H", "--", record], capture_output=True,
                        text=True)
    return cp.stdout.strip() or None


def _sets():
    sys.path.insert(0, str(HERE))
    import step2_a7 as S  # noqa: PLC0415
    return S


def key_source(set_: str, id_: str) -> dict:
    """Where the reader's files of a key come from: {'files': {rel: text}, 'ext': {...}, 'key': {...},
    'disk': {rel: repo path} | None, 'case_file': repo path | None, 'kw': stack keyword hints} or {'none': why}."""
    S = _sets()
    if set_ == "dir":                           # a package directory with KEY.json (tests' fixtures)
        d = Path(id_)
        import run_toys_a2 as RT  # noqa: PLC0415
        src, ext = RT.load(d)
        return {"files": src, "ext": ext, "key": json.loads((d / "KEY.json").read_text())["key"], "disk": None,
                "case_file": None, "runner": "toys", "dir": str(d)}
    if set_.startswith("r2"):
        return {"none": "round 2: generated in memory by review_r2/r2_run.py; no bytes on record"}
    if set_ == "c3":
        p = S.A3P / "mutation_a3" / "CASES.json"
        c = next(x for x in json.loads(p.read_text(encoding="utf-8"))["cases"] if x["id"] == id_)
        src = {k: t for k, t in c["files"].items() if not k.startswith("ext/")}
        ext = {k: t for k, t in c["files"].items() if k.startswith("ext/")}
        return {"files": src, "ext": ext, "key": c["key"], "disk": None,
                "case_file": str(p.relative_to(REPO)), "case_id": id_, "runner": "c3"}
    if set_ == "frozen-toys":
        f, name, reading = id_.split(":")
        toys = EC / "reader" / "toys"
        files = {n: (toys / n).read_text() for n in (f, "math_helpers.jl")}
        system = S.SWE.get(name) if f == "swe_advection_1d.jl" else S.SYS.get(f)
        return {"files": files, "ext": {}, "key": {"path": f, "name": name, "system": system, "reading": reading,
                                                    "direction": None},
                "disk": {n: str((toys / n).relative_to(REPO)) for n in files}, "case_file": None, "runner": "frozen"}
    d = (S.A6_SETS | S.A4_SETS | {"blind1": HERE / "toys" / "blind1", "a6s2": HERE / "toys" / "a6s2"}).get(set_)
    if d is None:
        return {"none": f"set {set_} unknown to J0"}
    t = next((x for x in json.loads((d / "MANIFEST.json").read_text())["toys"] if x["id"] == id_), None)
    if t is None:
        return {"none": f"{set_}/{id_} not in its MANIFEST"}
    import run_toys_a2 as RT  # noqa: PLC0415
    src, ext = RT.load(d / id_)
    disk = {k: str((d / id_ / k).relative_to(REPO)) for k in list(src) + list(ext)}
    return {"files": src, "ext": ext, "key": t["key"], "disk": disk, "case_file": None, "runner": "toys",
            "dir": str((d / id_).relative_to(REPO))}


def on_record_bytes(src: dict, commit: str) -> dict:
    """{rel: sha256 of the bytes at the record's commit, or None} for every file of the key."""
    out = {}
    if src.get("case_file"):
        b = git_bytes(commit, src["case_file"])
        cases = {} if b is None else {x["id"]: x for x in json.loads(b.decode("utf-8"))["cases"]}
        c = cases.get(src["case_id"])
        for rel in list(src["files"]) + list(src["ext"]):
            t = None if c is None else c["files"].get(rel)
            out[rel] = None if t is None else sha256_bytes(t.encode("utf-8"))
        return out
    for rel, path in (src.get("disk") or {}).items():
        b = git_bytes(commit, path)
        out[rel] = None if b is None else sha256_bytes(b)
    return out


def wrapper_text(files: dict) -> str:
    """J0's wrapper src/ToyPkg.jl for a fragment: module ToyPkg, using StaticArrays, include every .jl file outside
    ext/ (struct / abstract type files first, then the rest, each group in path order), paths relative to src/."""
    rels = sorted(r for r in files if r.endswith(".jl") and not r.startswith("ext/"))
    first = [r for r in rels if any(ln.lstrip().startswith(("struct ", "mutable struct ", "abstract type "))
                                    for ln in files[r].splitlines())]
    order = first + [r for r in rels if r not in first]
    inc = [os.path.relpath(r, "src") if not r.startswith("src/") else r[4:] for r in order]
    return "module ToyPkg\nusing StaticArrays\n" + "".join(f'include("{p}")\n' for p in inc) + "end\n"


def materialise(src: dict, dest: Path) -> dict:
    """Write the key's files byte for byte (UTF-8 of the text the reader read) under dest, plus J0's wrapper
    src/ToyPkg.jl when the key has none. Returns {'files': {rel: sha256 written}, 'wrapper_sha256': ... | None}."""
    files = dict(src["files"]) | dict(src["ext"])
    out = {}
    for rel, text in files.items():
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("utf-8"))
        out[rel] = sha256_bytes(p.read_bytes())
    wsha = None
    if "src/ToyPkg.jl" not in files:
        w = wrapper_text(files)
        p = dest / "src" / "ToyPkg.jl"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(w)
        wsha = sha256_bytes(w.encode())
    return {"files": out, "wrapper_sha256": wsha}


def materialisable(written: dict, on_record: dict) -> str | None:
    """None when every written file equals the bytes on record; else the reason text."""
    for rel, h in sorted(written.items()):
        r = on_record.get(rel)
        if r is None:
            return f"{rel}: no bytes on record"
        if r != h:
            return f"{rel}: sha256 {h[:12]} written, {r[:12]} on record"
    return None


# ================================================================================================ reader side

def _stack(stack):
    S = _sets()
    if stack == "frozen":
        sys.path.insert(0, str(EC / "a3prime"))
        import tripwire_a3 as TW  # noqa: PLC0415
        import ec_check as C  # noqa: PLC0415
        assert Path(C.__file__).resolve().parent == EC / "a3prime" / "reader", C.__file__
        return None, TW.judge_package, C.check_key, TW.combine
    return S._load(None, stack)


def reader_rows(stack: str, set_: str, ids: list) -> list:
    """Run in its own process: the stack's check_key on each key (as the set's runner calls it), the counted verdict
    now, the method read, and J0's exact values from the certificate."""
    _, judge, check, combine = _stack(stack)
    rows = []
    for id_ in ids:
        src = key_source(set_, id_)
        row = {"set": set_, "id": id_, "stack": stack}
        if "none" in src:
            rows.append(row | {"error": src["none"]})
            continue
        k = src["key"]
        try:
            if src["runner"] == "frozen":           # the frozen reader's toy files: check only (step2_a7.one_frozen)
                r = check(src["files"], k["path"], k["system"], name=k["name"], reading=k["reading"])
                verdict = r["verdict"]
            elif stack == "frozen":                 # a3prime reader + tripwire (run_toys_a2.run_one, v4 False)
                r = check(src["files"], k["path"], k["system"], name=k["name"], reading=k["reading"],
                          direction=k["direction"])
                verdict = combine(judge(src["files"], src["ext"]), r)["verdict"]
            else:
                kw = {"ext": src["ext"]}
                if src["runner"] == "toys":
                    kw["claim"] = k.get("claim", "reals")
                    if stack == "a4" and k.get("domain") is not None:
                        kw["domain"] = k["domain"]
                r = check(src["files"], k["path"], k["system"], name=k["name"], reading=k["reading"],
                          direction=k["direction"], **kw)
                verdict = combine(judge(src["files"], src["ext"]), r)["verdict"]
        except Exception as e:      # noqa: BLE001  (recorded; J0 then has no exact value)
            rows.append(row | {"error": f"reader raised {type(e).__name__}: {e}"})
            continue
        cert = r.get("certificate") or {}
        m = (cert.get("key") or {}).get("method") or {}
        params = m.get("params") or []
        row |= {"verdict_now": verdict, "reader_now": r["verdict"], "method_loc": m.get("loc"),
                "eq_type": params[3][1] if len(params) > 3 else None, "flux": k["name"], "system": k["system"],
                "inlined": cert.get("inlined") or []}
        if k["system"] in SYSTEMS:
            row["exact"] = exact_at_points(cert, k["system"])
        rows.append(row)
    return rows


def reader_sub(stack: str, set_: str, ids: list) -> list:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(ids, f)
        p = f.name
    try:
        cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--reader", stack, set_, p],
                            capture_output=True, text=True)
    finally:
        os.unlink(p)
    if cp.returncode != 0:
        raise RuntimeError(f"reader {stack} {set_} failed: {cp.stderr[-2000:]}")
    return json.loads(cp.stdout.splitlines()[-1])


# ================================================================================================ Julia side

DRIVER = r"""
using StaticArrays
setprecision(BigFloat, 256)
const PKG, OUT, SYS, FLUX, EQT, INP = ARGS[1], ARGS[2], ARGS[3], ARGS[4], ARGS[5], ARGS[6]
w(s) = open(io -> print(io, s), OUT, "w")
function errtext(e)
    while e isa LoadError || (e isa CompositeException && !isempty(e.exceptions))
        e = e isa LoadError ? e.error : e.exceptions[1]
    end
    m = try
        first(replace(sprint(showerror, e), "\n" => " ", "\t" => " "), 4000)
    catch
        ""
    end
    return string(nameof(typeof(e))) * ": " * m
end
hx(x::Float64) = string(reinterpret(UInt64, x), base = 16)
fx(s) = reinterpret(Float64, parse(UInt64, s, base = 16))
const N = SYS == "burgers" ? 1 : 3
function out(x, mode)
    if mode == "float64"
        x isa Float64 && return hx(x)
        return "t:" * string(nameof(typeof(x))) * ":" * (x isa Real ? hx(Float64(x)) : "")
    end
    x isa BigFloat && return "b:" * string(x)
    return "t:" * string(nameof(typeof(x))) * ":" * (x isa Real ? string(BigFloat(x)) : "")
end
pts = [split(l) for l in eachline(INP) if !isempty(l)]
lines = String[]
loaded = try
    include(joinpath(PKG, "src", "ToyPkg.jl"))
    true
catch e
    w("failed to load\t" * errtext(e))
    false
end
if loaded
    for (mode, conv) in (("float64", x -> x), ("bigfloat", x -> BigFloat(x)))
        eq = try
            T = getfield(ToyPkg, Symbol(EQT))
            SYS == "burgers" ? Base.invokelatest(T) : Base.invokelatest(T, conv(1.4))
        catch e
            push!(lines, mode * "\tconstruct\tthrew\t" * errtext(e))
            continue
        end
        f = try
            getfield(ToyPkg, Symbol(FLUX))
        catch e
            push!(lines, mode * "\tconstruct\tthrew\t" * errtext(e))
            continue
        end
        R = typeof(conv(1.0))
        wh = try
            m = which(f, Tuple{SVector{N, R}, SVector{N, R}, Int, typeof(eq)})
            "ok\t" * string(m.file) * ":" * string(m.line)
        catch e
            "threw\t" * errtext(e)
        end
        push!(lines, mode * "\twhich\t" * wh)
        for (i, p) in enumerate(pts)
            r = try
                v = [conv(fx(h)) for h in p]
                ul, ur = SVector{N}(v[1:N]...), SVector{N}(v[N+1:2N]...)
                fl = Base.invokelatest(f, ul, ur, 1, eq)
                length(fl) == N || error("flux has $(length(fl)) components, expected $N")
                "ok\t" * join([out(x, mode) for x in fl], " ")
            catch e
                "threw\t" * errtext(e)
            end
            push!(lines, mode * "\t" * string(i) * "\t" * r)
        end
    end
    w("ran\n" * join(lines, "\n"))
end
"""


def julia_bin():
    sys.path.insert(0, str(HERE))
    import julia_a6 as JA  # noqa: PLC0415
    return JA.julia_bin()


def julia_env() -> dict:
    return dict(os.environ, JULIA_DEPOT_PATH=str(DEPOT), JULIA_PROJECT=str(PROJECT))


def julia_versions(jl) -> str | None:
    cp = subprocess.run([jl, "--startup-file=no", "-e",
                         'using StaticArrays; print(VERSION, " StaticArrays ", pkgversion(StaticArrays))'],
                        capture_output=True, text=True, timeout=TIMEOUT, env=julia_env())
    return cp.stdout.strip() if cp.returncode == 0 else None


def parse_versions(ver: str) -> dict:
    """'1.10.14 StaticArrays 1.9.26' (julia_versions' output) -> {'julia_version', 'staticarrays_version'}."""
    parts = ver.split()
    if len(parts) != 3 or parts[1] != "StaticArrays":
        raise ValueError(f"not a J0 version string: {ver!r}")
    return {"julia_version": parts[0], "staticarrays_version": parts[2]}


def julia_env_record(jl) -> dict | None:
    """The environment of this J0 run, measured with the binary and depot J0 uses: Julia and StaticArrays as loaded
    (julia_versions), the depot's Manifest.toml sha256, and `julia --version`. None when StaticArrays does not load."""
    ver = julia_versions(jl)
    if not ver:
        return None
    cp = subprocess.run([jl, "--version"], capture_output=True, text=True, timeout=TIMEOUT, env=julia_env())
    man = PROJECT / "Manifest.toml"
    return parse_versions(ver) | {"depot_manifest_sha256": sha256_bytes(man.read_bytes()) if man.exists() else None,
                                  "julia_version_output": cp.stdout.strip()}


def julia_result_record(ver: str, env: dict, res: dict) -> dict:
    """What run_julia_side writes per Julia process: the version string (as run 1 wrote it), the environment, the
    result."""
    return {"julia_version": ver, "env": env, "julia": res}


def env_of_result(obj: dict, name: str) -> dict:
    """The environment of one Julia result file, with where it comes from. Files written since entry
    20261212T101700Z carry it ('env', recorded). Run 1 and its rerun recorded only the version string (Julia and
    StaticArrays, measured in the run's process before its Julia jobs): those are recorded; the depot Manifest.toml
    sha256 is stamped from the entries (the corrected depot for the results the depot correction reran, i.e. those
    with a run-1 copy in julia_run1/, the run-1 depot for the rest)."""
    if obj.get("env"):
        return dict(obj["env"]) | {"source": "recorded by the run (env)"}
    v = parse_versions(obj["julia_version"])
    rerun = (RUN / "julia_run1" / f"{name}.json").exists()
    return v | {"depot_manifest_sha256": MANIFEST_CORRECTED if rerun else MANIFEST_RUN1,
                "source": "Julia and StaticArrays recorded by the run; Manifest sha256 stamped from entry "
                          + ("20261212T101500Z (rerun after the depot correction)" if rerun
                             else "20261212T083100Z (run 1)")}


def pinned_env(why: str) -> dict:
    """A row with no Julia process: J0's pinned environment, labelled as such."""
    return {"julia_version": JULIA_PIN, "staticarrays_version": STATICARRAYS_PIN,
            "depot_manifest_sha256": None, "source": f"no Julia process for this row ({why}); J0's pinned version"}


def _strip(text: str, pkg: Path) -> str:
    sys.path.insert(0, str(HERE))
    import julia_f5 as JF  # noqa: PLC0415
    return JF.local_paths_out(text.replace(str(pkg) + "/", ""))[:300]


def run_julia(jl, pkg: Path, system: str, flux: str, eqt: str, tmp: Path) -> dict:
    """One Julia process for one package: load, build, which() and the flux at every point of P in Float64, then
    the same in BigFloat. Explicit outcome; never read as agreement unless it ran."""
    drv = tmp / "j0_driver.jl"
    drv.write_text(DRIVER, encoding="utf-8")
    inp = tmp / "points.in"
    inp.write_text("".join(" ".join(_hex(x) for x in p) + "\n" for p in points(system)))
    res = tmp / "result.out"
    try:
        cp = subprocess.run([jl, "--startup-file=no", str(drv), str(pkg), str(res), system, flux, eqt, str(inp)],
                            capture_output=True, text=True, timeout=TIMEOUT, env=julia_env())
    except subprocess.TimeoutExpired:
        return {"outcome": "threw", "error": f"Timeout: no result after {TIMEOUT} s"}
    if not res.exists():
        tail = [ln for ln in cp.stderr.splitlines() if ln.strip()][-3:]
        return {"outcome": "threw", "error": f"ProcessDied: exit {cp.returncode}: " + _strip(" | ".join(tail), pkg)}
    text = res.read_text()
    if not text.startswith("ran\n"):
        kind, _, err = text.partition("\t")
        return {"outcome": kind, "error": _strip(err, pkg)}
    out = {"outcome": "ran", "float64": {"points": {}}, "bigfloat": {"points": {}}}
    for ln in text[4:].splitlines():
        mode, what, rest = ln.split("\t", 2)
        o = out[mode]
        if what == "construct":
            o["construct"] = _strip(rest.split("\t", 1)[1], pkg)
        elif what == "which":
            kind, _, v = rest.partition("\t")
            if kind == "ok":
                f, _, line = v.rpartition(":")
                try:
                    rel = os.path.relpath(os.path.normpath(f), pkg)
                except ValueError:
                    rel = f
                o["which"] = f"{rel}:{line}"
            else:
                o["which_error"] = _strip(v, pkg)
        else:
            kind, _, v = rest.partition("\t")
            o["points"][int(what)] = {"ok": v.split()} if kind == "ok" else {"threw": _strip(v, pkg)}
    n = len(points(system))
    for mode in ("float64", "bigfloat"):         # a list, point i at index i - 1 (a missing result is a throw)
        d = out[mode]["points"]
        out[mode]["points"] = [d.get(i, {"threw": "Missing: no result for this point"}) for i in range(1, n + 1)]
    return out


# ================================================================================================ the gate

def exc_type(err: str) -> str:
    return (err or "?").split(":", 1)[0].strip() or "?"


def _num_f64(s: str) -> Fraction | None:
    if s.startswith("t:"):
        parts = s.split(":")
        return Fraction(_unhex(parts[2])) if len(parts) > 2 and parts[2] else None
    x = _unhex(s)
    return Fraction(x) if x == x and abs(x) != float("inf") else None


def _num_big(s: str):
    if not s.startswith("b:"):
        return None
    mp = _mp()
    with mp.workprec(PREC):
        v = mp.mpf(s[2:])
    return v if mp.isfinite(v) else None


def gate(verdict: str, system: str | None, reader: dict, julia: dict | None, mat: str | None = None) -> dict:
    """J0 on one recorded verdict. `reader`: a reader row (method_loc, exact[verdict] = {'points': [...]} or
    {'error'}); `julia`: run_julia's result; `mat`: the not-materialisable reason or None. Returns {'verdict',
    'reason' (None when J0 keeps the yes), 'reasons' (all that fired), 'counted', 'bigfloat_only', ...}."""
    if verdict not in YES:
        return {"verdict": verdict, "reason": None, "reasons": [], "j0": "not applied"}
    fired = {}
    det = {}
    if mat is not None:
        fired["not materialisable"] = mat
    if system not in SYSTEMS:
        fired["no points"] = f"system {system!r}: the harness builds {sorted(SYSTEMS)} only"
    if fired:
        return _out(verdict, fired, det)
    if reader.get("error"):
        ex = {"error": reader["error"]}
    else:
        ex = reader.get("exact") or {"error": "no exact values"}
    pts = points(system)
    # counted points (VERIFIED-UNDER: those where the hypotheses hold)
    if "error" in ex:
        counted = list(range(len(pts)))
        no_exact = ex["error"]
    else:
        no_exact = None
        if verdict == "VERIFIED-UNDER":
            und = [i for i, r in enumerate(ex["points"]) if "error" in r or r.get("holds") is None]
            counted = [i for i, r in enumerate(ex["points"]) if r.get("holds")]
            if und:
                r = ex["points"][und[0]]
                no_exact = f"point {und[0] + 1}: {r.get('error') or r.get('holds_error')}"
        else:
            counted = list(range(len(pts)))
            bad = [i for i, r in enumerate(ex["points"]) if "error" in r]
            if bad:
                no_exact = f"point {bad[0] + 1}: {ex['points'][bad[0]]['error']}"
    det["counted"] = len(counted)
    # J0a
    if julia is None:
        fired["threw"] = "NoJulia: no Julia result"
    elif julia["outcome"] != "ran":
        fired["threw"] = f"{exc_type(julia['error'])} ({julia['outcome']}: {julia['error'][:160]})"
    else:
        f64 = julia["float64"]
        if "construct" in f64:
            fired["threw"] = f"{exc_type(f64['construct'])} (construct: {f64['construct'][:160]})"
        else:
            th = [(i, f64["points"][i]) for i in counted]
            th = [(i, r["threw"]) for i, r in th if "threw" in r]
            if th:
                fired["threw"] = f"{exc_type(th[0][1])} (point {th[0][0] + 1}: {th[0][1][:160]})"
            # J0c
            if "which" not in f64:
                fired.setdefault("threw", f"{exc_type(f64.get('which_error'))} (which: "
                                          f"{(f64.get('which_error') or '')[:160]})")
            elif f64["which"] != reader.get("method_loc"):
                fired["different method"] = f"Julia {f64['which']}, reader {reader.get('method_loc')}"
            det["which"] = f64.get("which")
    if no_exact is not None:
        fired["no exact value"] = no_exact
    if verdict == "VERIFIED-UNDER" and "error" not in ex and len(counted) < N_MIN:
        fired["too few points"] = f"{len(counted)} of {len(pts)} points of P satisfy the hypotheses (N = {N_MIN})"
    # J0b
    if not fired:
        diff, big_only = differential(julia, ex, counted)
        det["bigfloat_only_points"] = big_only
        if diff:
            fired["differential"] = diff
    return _out(verdict, fired, det)


def differential(julia: dict, ex: dict, counted: list) -> tuple[str | None, list]:
    """J0b over the counted points: (first failure text or None, points that passed only by the BigFloat route)."""
    mp = _mp()
    f64, big = julia["float64"], julia["bigfloat"]
    generic = "which" in big and big.get("which") == f64.get("which") and "construct" not in big
    big_only = []
    with mp.workprec(PREC):
        for i in counted:
            r = ex["points"][i]
            e = [mp.mpf(x) for x in r["e"]]
            M = [mp.mpf(x) for x in r["M"]]
            jv = [_num_f64(s) for s in f64["points"][i]["ok"]]
            if len(jv) != len(e):
                return f"point {i + 1}: Julia gave {len(jv)} components, the reading {len(e)}", big_only
            S = max(abs(x) for x in e)
            strict_ok, loose_ok = True, True
            worst = None
            for k, (j, ek, mk) in enumerate(zip(jv, e, M)):
                if j is None:
                    strict_ok = loose_ok = False
                    worst = (k, "non-finite")
                    break
                d = abs(_f(j) - ek)
                if d > TOL_ABS * S + TOL_REL * abs(ek):
                    strict_ok = False
                    if d > LOOSE * mk:
                        loose_ok = False
                        worst = (k, f"|julia - exact| = {mp.nstr(d, 3)} > {LOOSE:g} M = {mp.nstr(LOOSE * mk, 3)}")
                        break
                    worst = worst or (k, f"|julia - exact| = {mp.nstr(d, 3)}")
            if strict_ok:
                continue
            if not loose_ok:
                return f"point {i + 1} component {worst[0] + 1}: {worst[1]} (above the loose bound)", big_only
            if not generic:
                return (f"point {i + 1} component {worst[0] + 1}: {worst[1]}, within the loose bound, but the code is "
                        f"not generic (BigFloat which {big.get('which') or big.get('which_error') or big.get('construct')}"
                        f" vs Float64 {f64.get('which')})"), big_only
            b = big["points"][i] if i < len(big.get("points") or []) else {}
            if "ok" not in b:
                return (f"point {i + 1}: within the loose bound; the BigFloat run threw "
                        f"({(b.get('threw') or 'no result')[:120]})"), big_only
            bv = [_num_big(s) for s in b["ok"]]
            if any(x is None for x in bv) or len(bv) != len(e):
                return f"point {i + 1}: within the loose bound; BigFloat components not all BigFloat", big_only
            for k, (bk, ek, mk) in enumerate(zip(bv, e, M)):
                if abs(bk - ek) > BIG_REL * mk:
                    return (f"point {i + 1} component {k + 1}: within the loose bound, but BigFloat differs from the "
                            f"exact value by {mp.nstr(abs(bk - ek), 3)} > {BIG_REL:g} M"), big_only
            big_only.append(i + 1)
    return None, big_only


def _out(verdict, fired, det):
    order = [r for r in REASONS if r in fired]
    if not order:
        return {"verdict": verdict, "reason": None, "reasons": [], "j0": "passed"} | det
    first = order[0]
    tag = f"J0: threw {fired['threw'].split(' ', 1)[0]}" if first == "threw" else f"J0: {first}"
    return {"verdict": "UNKNOWN", "reason": tag, "reason_detail": fired[first],
            "reasons": [{"reason": r, "detail": fired[r]} for r in order], "j0": "refused"} | det


# ================================================================================================ scope and run

def scope() -> list:
    """Every (set, id, stack, recorded yes verdict, record) J0 is applied to: yes_verdicts.json's 'yes' rows (one per
    (key, stack), the verdict on its latest yes record), its 'cited_false' rows whose verdict is a yes, and the blind
    codex1 set's yes verdicts (out/blind1/toys_blind1.json, s6 / s4)."""
    d = json.loads(SCOPE.read_text())
    out = []
    for x in d["yes"]:
        # the latest yes on record; 'VERIFIED (reader alone)' (the reader's own verdict where the counted one is not
        # a yes) is a yes of the reader and is gated the same way
        v = next((v.split(" (")[0] for v in reversed(list(x["verdicts"].values())) if v.split(" (")[0] in YES), None)
        out.append({"set": x["set"], "id": x["id"], "entry": x.get("entry"), "stack": STACK_OF[x["stack"]],
                    "stack_label": x["stack"], "verdict": v, "verdicts": x["verdicts"], "record": x["records"][0],
                    "group": "yes"})
    for g, rows in d["cited_false"].items():
        for x in rows:
            out.append({"set": x["set"], "id": x["id"], "entry": x.get("entry"), "stack": STACK_OF[x["stack"]],
                        "stack_label": x["stack"], "verdict": x["verdict"], "record": x["record"],
                        "record_sha256": x.get("record_sha256"), "group": f"cited_false:{g}"})
    for x in json.loads(BLIND1.read_text()):
        for k in ("s6", "s4"):
            if x[k]["counted"] in YES:
                out.append({"set": "blind1", "id": x["id"], "entry": x["id"], "stack": STACK_OF[k], "stack_label": k,
                            "verdict": x[k]["counted"], "record": str(BLIND1.relative_to(REPO)), "group": "blind1"})
    return out


def _pkg_key(s):
    return f"{s['set']}__{s['id']}".replace("/", "_").replace(":", "_")


def run_reader_side(rows, only=None):
    RUN.mkdir(parents=True, exist_ok=True)
    want = {}
    for s in rows:
        if only and s["set"] not in only:
            continue
        want.setdefault((s["stack"], s["set"]), set()).add(s["id"])
    for (stack, set_), ids in sorted(want.items()):
        p = RUN / f"reader__{stack}__{set_}.json"
        have = {r["id"]: r for r in json.loads(p.read_text())} if p.exists() else {}
        todo = sorted(ids - set(have))
        if not todo:
            continue
        if set_.startswith("r2"):
            got = [{"set": set_, "id": i, "stack": stack, "error": key_source(set_, i)["none"]} for i in todo]
        else:
            got = []
            for j in range(0, len(todo), 40):          # in chunks, saved after each (resumable)
                got += reader_sub(stack, set_, todo[j:j + 40])
                have |= {r["id"]: r for r in got}
                p.write_text(json.dumps([have[k] for k in sorted(have)], separators=(",", ":")) + "\n")
                print("reader", stack, set_, len(have), "/", len(ids), flush=True)
        have |= {r["id"]: r for r in got}
        p.write_text(json.dumps([have[k] for k in sorted(have)], separators=(",", ":")) + "\n")


def prepare_package(s: dict, work: Path) -> dict:
    """Materialise / locate the package of one key and decide materialisability against the record's commit."""
    src = key_source(s["set"], s["id"])
    if "none" in src:
        return {"mat": src["none"]}
    commit = record_commit(s["record"])
    if commit is None:
        return {"mat": f"record {s['record']} not in git"}
    dest = work / _pkg_key(s)
    dest.mkdir(parents=True, exist_ok=True)
    w = materialise(src, dest)
    onrec = on_record_bytes(src, commit)
    why = materialisable(w["files"], onrec)
    return {"mat": why, "dir": str(dest), "files": w["files"], "wrapper_sha256": w["wrapper_sha256"],
            "record_commit": commit, "system": src["key"]["system"], "flux": src["key"]["name"]}


def content_sha256(files: dict, wrapper: str | None) -> str:
    """One hash of a package's bytes (its files' sha256 by path, and J0's wrapper if any)."""
    return sha256_bytes(json.dumps({"files": files, "wrapper": wrapper}, sort_keys=True).encode())


def eq_type_of(readers: dict, s: dict, system: str) -> str:
    """The package's equations type: the key method's declared fourth parameter type, as the reader read it."""
    for stk in (s["stack"], "a6", "a4", "frozen"):
        r = readers.get((stk, s["set"], s["id"]))
        if r and r.get("eq_type"):
            return r["eq_type"].split("{")[0]
    return "InviscidBurgersEquation1D" if system == "burgers" else "CompressibleEulerEquations1D"


def run_julia_side(rows, only=None):
    """Prepare every key's package against its record (packages.json), then one Julia process per distinct
    package content (julia/<content sha256>.json), at most MAX_JULIA at a time. Resumable."""
    jl = julia_bin()
    if not jl:
        raise SystemExit("no Julia")
    env = julia_env_record(jl)
    if not env:
        raise SystemExit("StaticArrays not loadable in the J0 depot")
    ver = f"{env['julia_version']} StaticArrays {env['staticarrays_version']}"
    jdir = RUN / "julia"
    jdir.mkdir(parents=True, exist_ok=True)
    readers = load_reader_side()
    work = Path(tempfile.mkdtemp(prefix="j0-pkg-"))
    pp = RUN / "packages.json"
    pkgs = {tuple(x["k"]): x for x in json.loads(pp.read_text())} if pp.exists() else {}
    todo = {}
    for s in rows:
        if (only and s["set"] not in only) or s["set"].startswith("r2"):
            continue
        k = (s["set"], s["id"], s["record"])
        if k not in pkgs:
            info = prepare_package(s, work)
            x = {"k": list(k)} | {a: b for a, b in info.items() if a != "dir"}
            if info.get("files") is not None:
                x["content_sha256"] = content_sha256(info["files"], info["wrapper_sha256"])
            if info["mat"] is None and info.get("system") in SYSTEMS:
                x["eq_type"] = eq_type_of(readers, s, info["system"])
            pkgs[k] = x
            pkgs[k]["_dir"] = info.get("dir")
        x = pkgs[k]
        if x["mat"] is None and x.get("system") in SYSTEMS:
            name = f"{x['content_sha256']}__{x['flux']}__{x['eq_type']}"
            if not (jdir / f"{name}.json").exists() and name not in todo:
                if not x.get("_dir"):
                    x["_dir"] = prepare_package(s, work)["dir"]
                todo[name] = x
    pp.write_text(json.dumps([{a: b for a, b in v.items() if a != "_dir"} for _, v in sorted(pkgs.items())],
                             separators=(",", ":")) + "\n")
    print("packages", len(pkgs), "julia runs to do", len(todo), flush=True)

    def one(item):
        name, x = item
        with tempfile.TemporaryDirectory(prefix="j0-run-") as td:
            res = run_julia(jl, Path(x["_dir"]), x["system"], x["flux"], x["eq_type"], Path(td))
        (jdir / f"{name}.json").write_text(json.dumps(julia_result_record(ver, env, res), separators=(",", ":"))
                                           + "\n")
        print("julia", x["k"][0], x["k"][1], res["outcome"], res.get("error", "")[:80], flush=True)

    with cf.ThreadPoolExecutor(MAX_JULIA) as ex:
        list(ex.map(one, sorted(todo.items())))


def load_reader_side() -> dict:
    out = {}
    for p in sorted(RUN.glob("reader__*.json")):
        for r in json.loads(p.read_text()):
            out[(r["stack"], r["set"], r["id"])] = r
    return out


def load_julia_side() -> dict:
    """{(set, id, record): {'package': ..., 'julia': run_julia result or None, 'env': env_of_result or None}}."""
    pp = RUN / "packages.json"
    if not pp.exists():
        return {}
    out = {}
    for x in json.loads(pp.read_text()):
        j = env = None
        if x["mat"] is None and x.get("system") in SYSTEMS:
            name = f"{x['content_sha256']}__{x['flux']}__{x['eq_type']}"
            p = RUN / "julia" / f"{name}.json"
            if p.exists():
                obj = json.loads(p.read_text())
                j, env = obj["julia"], env_of_result(obj, name)
        out[tuple(x["k"])] = {"package": x, "julia": j, "env": env}
    return out


def results(rows=None) -> list:
    """Apply the gate to every scope row from the run files."""
    rows = rows if rows is not None else scope()
    rd, jd = load_reader_side(), load_julia_side()
    out = []
    for s in rows:
        r = rd.get((s["stack"], s["set"], s["id"])) or {"error": "no reader row"}
        j = jd.get((s["set"], s["id"], s["record"]))
        if s["set"].startswith("r2"):
            mat, system, jr = "round 2: generated in memory by review_r2/r2_run.py; no bytes on record", None, None
        elif j is None:
            mat, system, jr = None, r.get("system"), None
        else:
            mat, system, jr = j["package"]["mat"], j["package"].get("system"), j.get("julia")
        g = gate(s["verdict"], system, r, jr, mat)
        if j is not None and j.get("env"):
            env = j["env"]
        else:
            env = pinned_env("not materialisable" if mat else ("no points" if system not in SYSTEMS
                                                               else "no Julia result"))
        out.append(s | {"j0": g, "verdict_now": r.get("verdict_now"), "method_loc": r.get("method_loc"),
                        "julia_outcome": None if jr is None else jr.get("outcome"), "julia_env": env})
    return out


def j0_dir(pkg: Path, stack: str, verdict: str, reader_pkg: Path | None = None) -> dict:
    """J0 on a package directory with KEY.json (no record, so no materialisability check): the stack's reading of
    `reader_pkg` (default: the same package) against Julia on `pkg`. For tests and fixtures."""
    rrow = reader_sub(stack, "dir", [str(reader_pkg or pkg)])[0]
    key = json.loads((pkg / "KEY.json").read_text())["key"]
    jl = julia_bin()
    jr = None
    if jl and key["system"] in SYSTEMS:
        with tempfile.TemporaryDirectory(prefix="j0-dir-") as td:
            eqt = (rrow.get("eq_type") or ("InviscidBurgersEquation1D" if key["system"] == "burgers"
                                           else "CompressibleEulerEquations1D")).split("{")[0]
            jr = run_julia(jl, pkg, key["system"], key["name"], eqt, Path(td))
    return {"reader": rrow, "julia": jr, "gate": gate(verdict, key["system"], rrow, jr)}


# ================================================================================================ CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=("run", "reader", "julia", "report"))
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--reader", nargs=3)
    a = ap.parse_args(argv)
    if a.reader:
        stack, set_, p = a.reader
        ids = json.loads(Path(p).read_text())
        import contextlib  # noqa: PLC0415
        import io  # noqa: PLC0415
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rows = reader_rows(stack, set_, ids)
        print(json.dumps(rows, default=str, separators=(",", ":")))
        return 0
    rows = scope()
    if a.cmd in ("run", "reader"):
        run_reader_side(rows, a.only)
    if a.cmd in ("run", "julia"):
        run_julia_side(rows, a.only)
    if a.cmd in ("run", "report"):
        import j0_report as RP  # noqa: PLC0415
        RP.write(results(rows))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    raise SystemExit(main())

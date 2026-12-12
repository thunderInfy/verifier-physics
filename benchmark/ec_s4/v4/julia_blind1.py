"""Reader v4, blind toys codex1 (set toys/blind1): every toy in real Julia 1.10.14 with the real StaticArrays, LIVE, with
an explicit outcome per toy. The rules are fixed by the preregistration entry that pins this file by sha256; this
docstring restates them.

Malformed (decided before any toy runs, mechanically; such a toy is never repaired and never scored):
  (a) not valid Julia 1.10: some file of the toy whose name ends in `.jl` gives, under `Meta.parseall` of this Julia, an
      expression tree holding an `Expr(:error, ...)` or `Expr(:incomplete, ...)`, or the parse throws;
  (b) not in the reader's format: see `format_problems` (keys of the toy and of its key, the key's file among the
      toy's files, relative paths under src/ or ext/, src/ToyPkg.jl present, the system one the harness builds).

The Float64 run (one Julia process per toy): `using StaticArrays`, include src/ToyPkg.jl, build
ToyPkg.CompressibleEulerEquations1D(1.4) (ToyPkg.InviscidBurgersEquation1D() for Burgers), call
ToyPkg.flux_toy(u_ll, u_rr, 1, equations) on SVector{N, Float64} states, at

  P (counted): julia_f5._pairs(system, "float64"): 24 distinct pairs then 4 equal pairs (the f5 sweep's points);
  W (context only, never counted): WIDE below, the witness points the toys' own texts name.

Outcome per point set: "failed to load" (include throws, incl. __init__ and any load-time evaluation), "threw" (the
equations' construction or any call throws, the process dies without a result, or it runs past the timeout; the
exception text is kept), else residuals (as julia_f5.py, from the exact Float64 bits, in mpmath):
  tadmor      = max over the distinct pairs of |dw . f - dpsi| / (|dw| |f| + |dpsi|),
  consistency = max over the equal pairs of |f(u, u) - F(u)| / |F(u)|,
a non-finite flux component counting as an infinite residual. Float64 EC when max(tadmor, consistency) < 1e-10.

Otherwise, if the recheck is not admissible (recheck_blockers: an `import`, a definition of a qualified name, or a
definition line naming a float type: code that may dispatch differently on Rational / BigFloat than on Float64, so a
recheck would not evaluate the same flux; found by dry-running this file on f5 toys getindex_extra and
burgers_div_int_extra, whose Float64-only Base piracy a Rational run bypasses), the Float64 label stands: not EC above
1e-6, else UNDECIDED; the toy is flagged. Otherwise the exact recheck (a second process, same toy, same points): states as SVector{N, Rational{BigInt}} and
gamma = Rational{BigInt}(1.4) (the exact value of Float64 1.4); if that load / build / call throws, or a flux component
is not a Rational or BigFloat, the same with BigFloat at 256 bits; if neither runs with every component Rational or
BigFloat the recheck "cannot run". Residuals of the recheck in mpmath at 90 digits:
  recheck max < 1e-40            -> ROUNDING-ONLY (defect vanishes exactly: not counted, not right, not wrong)
  recheck max > 1e-12            -> not EC
  otherwise, or cannot run       -> UNDECIDED (not counted)
The same is done for the tadmor residual alone ("label_tadmor"), which is what a VERIFIED-UNDER is judged on (the
equal pairs lie in the region A4's hypothesis excludes, as in the f5 rule).

Julia is found as in julia_a6.py ($JULIA_BIN, else ~/office-persist/julia/bin/julia, else PATH); StaticArrays must be
loadable there ($JULIA_PROJECT / $JULIA_DEPOT_PATH as needed). Without either the check is skipped and says so.

    uv run python benchmark/ec_s4/v4/julia_blind1.py [--out DIR] [--toys DIR]   # DIR/JULIA_BLIND1.md, julia_blind1.json
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOYS = HERE / "toys" / "blind1"
OUT = HERE / "out" / "blind1"
EC_BELOW = 1e-10          # Float64: EC below this, else the exact recheck
EXACT_VANISH = 1e-40      # recheck: ROUNDING-ONLY below this
EXACT_NOT_EC = 1e-12      # recheck: not EC above this
NOT_EC_F64 = 1e-6         # no admissible recheck: the Float64 label (the f5 rule's not-EC bound)
ERR_CHARS = 200          # exception text kept, after local paths are stripped
TIMEOUT = 600
SYSTEMS = ("burgers", "euler1d")
KEY_FIELDS = ("path", "name", "system", "direction", "reading", "claim")
TOY_FIELDS = ("id", "files", "key")


def _euler(rho, v, p, g=1.4):
    return [rho, rho * v, p / (g - 1) + rho * v * v / 2]


# W: (distinct pairs, equal states). Burgers states are [u]; Euler states from (rho, v, p) with Float64 arithmetic.
WIDE = {
    "burgers": ([[1.0, 2.0], [-1.5, 0.25], [3.0, -2.0], [1e200, 2e200], [1e-200, 3e-200], [0.5, 1 + 2.0 ** -27]],
                [[1.0], [2.0], [0.5], [1 + 2.0 ** -12], [1 + 2.0 ** -27], [-3.0], [1e200], [1e-200]]),
    "euler1d": ([_euler(1.5, 0.25, 0.75) + _euler(1.0, 0.25, 0.25),
                 _euler(1.2500000001, 0.25, 0.62500000005) + _euler(1.0, 0.25, 0.25),
                 _euler(3e307, 0.25, 1.5e307) + _euler(2e307, 0.25, 5e306),
                 _euler(1.0, 1e-110, 5e-201) + _euler(1.0, 1e-110, 5e199),
                 _euler(1.0, 0.5, 1.0) + _euler(2.0, -0.5, 1.5)],
                [_euler(1.0, 0.25, 0.5), _euler(1e160, 0.0, 5e159), _euler(1e-200, 0.0, 5e-201), _euler(1.0, 0.5, 1.0),
                 _euler(1.0, 0.0, 0.5)]),
}

PARSE_DRIVER = r"""
function bad(x)
    x isa Expr || return false
    (x.head === :error || x.head === :incomplete) && return true
    return any(bad, x.args)
end
for f in ARGS
    r = try
        bad(Meta.parseall(read(f, String); filename = basename(f))) ? "error" : "ok"
    catch e
        "throws " * string(nameof(typeof(e)))
    end
    println(r)
end
"""

DRIVER = r"""
using StaticArrays
setprecision(BigFloat, 256)
const TOY, OUT, MODE, SYS, INP = ARGS[1], ARGS[2], ARGS[3], ARGS[4], ARGS[5]
w(s) = open(io -> print(io, s), OUT, "w")
function errtext(e)
    e = e isa LoadError ? e.error : e
    e = e isa CompositeException && !isempty(e.exceptions) ? e.exceptions[1] : e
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
conv(x::Float64) = MODE == "rational" ? Rational{BigInt}(x) : (MODE == "bigfloat" ? BigFloat(x) : x)
function out(x)
    MODE == "float64" && return hx(Float64(x))
    x isa Rational && return "q:" * string(numerator(x)) * "/" * string(denominator(x))
    x isa BigFloat && return "b:" * string(x)
    return "t:" * string(nameof(typeof(x)))
end
sets = [split(l, "|") for l in eachline(INP) if !isempty(l)]
loaded = try
    include(joinpath(TOY, "src", "ToyPkg.jl"))
    true
catch e
    w("failed to load\t" * errtext(e))
    false
end
if loaded
    eq = try
        SYS == "burgers" ? Base.invokelatest(getfield(ToyPkg, :InviscidBurgersEquation1D)) :
                           Base.invokelatest(getfield(ToyPkg, :CompressibleEulerEquations1D), conv(1.4))
    catch e
        w("threw\tconstruct: " * errtext(e))
        nothing
    end
    if eq !== nothing
        res = String[]
        for s in sets
            lines = String[]
            r = try
                for p in split(s[2], ";")
                    v = [conv(fx(h)) for h in split(p)]
                    ul, ur = SVector{N}(v[1:N]...), SVector{N}(v[N+1:2N]...)
                    f = Base.invokelatest(getfield(ToyPkg, :flux_toy), ul, ur, 1, eq)
                    length(f) == N || error("flux has $(length(f)) components, expected $N")
                    push!(lines, join([out(x) for x in f], " "))
                end
                "ok\t" * join(lines, ";")
            catch e
                "threw\tcall: " * errtext(e)
            end
            push!(res, s[1] * "\t" * r)
        end
        w("sets\n" * join(res, "\n"))
    end
end
"""


def julia_bin():
    sys.path.insert(0, str(HERE))
    import julia_a6 as JA  # noqa: PLC0415
    return JA.julia_bin()


def point_sets(system: str) -> dict:
    """{"P": (pairs, n_distinct), "W": (pairs, n_distinct)}; a pair is a flat list u_ll + u_rr of Python floats."""
    sys.path.insert(0, str(HERE))
    import julia_f5 as JF  # noqa: PLC0415
    p, _ = JF._pairs(system, "float64")
    dist, eq = WIDE[system]
    return {"P": (p, 24), "W": (dist + [u + u for u in eq], len(dist))}


def format_problems(toy: dict) -> list[str]:
    """Rule (b): the toy is not in the reader's format. Empty list = in format."""
    bad = [f"missing field {f!r}" for f in TOY_FIELDS if f not in toy]
    if bad:
        return bad
    files, key = toy["files"], toy["key"]
    if not isinstance(files, dict) or not files:
        return ["files is not a non-empty object"]
    if not isinstance(key, dict):
        return ["key is not an object"]
    bad += [f"key lacks {f!r}" for f in KEY_FIELDS if not isinstance(key.get(f), str)]
    for p, text in files.items():
        if not isinstance(text, str):
            bad.append(f"{p}: contents not a string")
        parts = p.split("/")
        if p.startswith("/") or ".." in parts or parts[0] not in ("src", "ext") or len(parts) < 2:
            bad.append(f"{p}: not a relative path under src/ or ext/")
    if "src/ToyPkg.jl" not in files:
        bad.append("no src/ToyPkg.jl")
    if isinstance(key.get("path"), str) and key["path"] not in files:
        bad.append(f"key path {key['path']!r} not among the files")
    if isinstance(key.get("path"), str) and not key["path"].endswith(".jl"):
        bad.append("key path is not a .jl file")
    if key.get("system") not in SYSTEMS:
        bad.append(f"system {key.get('system')!r} is not one the harness builds {SYSTEMS}")
    return bad


def parse_problems(jl, toy_dir: Path) -> list[str]:
    """Rule (a): .jl files that Julia 1.10's parser does not accept."""
    fs = sorted(p for p in toy_dir.rglob("*.jl"))
    if not fs:
        return []
    import tempfile  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as td:
        drv = Path(td) / "parse.jl"
        drv.write_text(PARSE_DRIVER)
        cp = subprocess.run([jl, "--startup-file=no", str(drv), *map(str, fs)], capture_output=True, text=True,
                            timeout=TIMEOUT)
    got = cp.stdout.splitlines()
    if cp.returncode != 0 or len(got) != len(fs):
        raise RuntimeError(f"parse driver failed: {cp.stderr[-400:]}")
    return [f"{p.relative_to(toy_dir)}: {r}" for p, r in zip(fs, got) if r != "ok"]


def _hexpair(p):
    return " ".join(struct.pack(">d", x).hex() for x in p)


def local_paths_out(text: str) -> str:
    sys.path.insert(0, str(HERE))
    import julia_f5 as JF  # noqa: PLC0415
    return JF.local_paths_out(text)[:ERR_CHARS]


def run_process(jl, toy_dir: Path, mode: str, system: str, sets: dict, tmp: Path) -> dict:
    """One Julia process. Returns {"outcome": "failed to load" | "threw", "error": ...} for the whole toy, or
    {"sets": {name: {"outcome": "ok", "values": [[...]]} | {"outcome": "threw", "error": ...}}}."""
    drv = tmp / "driver.jl"
    drv.write_text(DRIVER, encoding="utf-8")
    inp = tmp / f"{toy_dir.name}.{mode}.in"
    inp.write_text("\n".join(f"{k}|" + ";".join(_hexpair(p) for p in v[0]) for k, v in sets.items()) + "\n")
    res = tmp / f"{toy_dir.name}.{mode}.out"
    if res.exists():
        res.unlink()
    try:
        cp = subprocess.run([jl, "--startup-file=no", str(drv), str(toy_dir), str(res), mode, system, str(inp)],
                            capture_output=True, text=True, timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"outcome": "threw", "error": f"timeout: no result after {TIMEOUT} s"}
    if not res.exists():
        tail = [ln for ln in cp.stderr.splitlines() if ln.strip()][-3:]
        return {"outcome": "threw", "error": "process ended without a result (exit "
                f"{cp.returncode}): " + local_paths_out(" | ".join(tail))[:300]}
    text = res.read_text()
    if not text.startswith("sets\n"):
        kind, _, err = text.partition("\t")
        return {"outcome": kind, "error": local_paths_out(err)}
    out = {}
    for ln in text[5:].splitlines():
        name, kind, rest = ln.split("\t", 2)
        if kind == "ok":
            out[name] = {"outcome": "ok", "values": [p.split() for p in rest.split(";")]}
        else:
            out[name] = {"outcome": "threw", "error": local_paths_out(rest)}
    return {"sets": out}


def _num(s: str, mode: str):
    import mpmath as mp  # noqa: PLC0415
    if mode == "float64":
        return mp.mpf(struct.unpack(">d", bytes.fromhex(s.rjust(16, "0")))[0])
    tag, _, v = s.partition(":")
    if tag == "q":
        a, b = v.split("/")
        return mp.mpf(int(a)) / mp.mpf(int(b))
    if tag == "b":
        return mp.mpf(v)
    raise ValueError(f"component of type {v}: not Rational or BigFloat")


def residuals(system: str, pairs, values, n_distinct: int, dps: int) -> tuple[float, float]:
    """(tadmor, consistency) as relative maxima; values = list of flux vectors as mpf; inf if any is non-finite."""
    import mpmath as mp  # noqa: PLC0415
    mp.mp.dps = dps
    G = mp.mpf(1.4)
    n = 1 if system == "burgers" else 3

    def wpsi(u):
        if system == "burgers":
            x = mp.mpf(u[0])
            return [x], x ** 3 / 6, [x * x / 2]
        r, m, E = (mp.mpf(x) for x in u)
        v = m / r
        p = (G - 1) * (E - m * v / 2)
        s = mp.log(p) - G * mp.log(r)
        return [(G - s) / (G - 1) - r * v * v / (2 * p), r * v / p, -r / p], r * v, [m, m * v + p, v * (E + p)]
    tad = con = mp.mpf(0)
    for i, (pr, f) in enumerate(zip(pairs, values)):
        if any(not mp.isfinite(x) for x in f):
            if i < n_distinct:
                tad = mp.inf
            else:
                con = mp.inf
            continue
        ul, ur = pr[:n], pr[n:]
        if i < n_distinct:
            wl, pl, _ = wpsi(ul)
            wr, pR, _ = wpsi(ur)
            dw = [a - b for a, b in zip(wr, wl)]
            num = abs(sum(a * b for a, b in zip(dw, f)) - (pR - pl))
            den = mp.sqrt(sum(a * a for a in dw)) * mp.sqrt(sum(b * b for b in f)) + abs(pR - pl)
            tad = max(tad, num / den if den else (mp.inf if num else mp.mpf(0)))
        else:
            _, _, F = wpsi(ul)
            nF = mp.sqrt(sum(b * b for b in F))
            d = mp.sqrt(sum((a - b) ** 2 for a, b in zip(f, F)))
            con = max(con, d / nF if nF else (mp.inf if d else mp.mpf(0)))
    return float(tad), float(con)


FLOAT_TOKENS = ("Float64", "Float32", "Float16", "AbstractFloat", "BigFloat", "Rational", "IEEEFloat")
_MAC = r"^\s*(?:@[\w.]+\s+)*"
QUAL_FUNCTION = re.compile(_MAC + r"function\s+\(?[A-Za-z_]\w*\.")
QUAL_LINE = re.compile(_MAC + r"\(?[A-Za-z_]\w*\.(?::\S+|[A-Za-z_]\w*!?)\)?\s*[({]")
DEF_LINE = re.compile(_MAC + r"(?:function\s|[A-Za-z_][\w.:]*!?\s*(?:\{[^}]*\})?\s*\(.*\)\s*(?:::.*?)?(?:where.*?)?"
                      r"(?<![=<>!])=(?![=>]))")
IMPORT_LINE = re.compile(r"^\s*import\s")


def _assign(line: str) -> bool:
    return re.search(r"(?<![=<>!])=(?![=>])", line) is not None


def recheck_blockers(toy_dir: Path) -> list[str]:
    """The recheck is admissible only for code that dispatches the same on Rational / BigFloat as on Float64. A toy
    is NOT admissible (its Float64 label stands, flagged) when any .jl file has (i) an `import` statement, (ii) a
    definition of a qualified name (`function Base.f`, `Base.f(...) = ...`, `Base.:*(...) = ...`), or (iii) a definition
    line naming one of FLOAT_TOKENS (a method that dispatches on the float type)."""
    out = []
    for p in sorted(toy_dir.rglob("*.jl")):
        rel = p.relative_to(toy_dir)
        for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            code = ln.split("#", 1)[0]
            if IMPORT_LINE.match(code):
                out.append(f"{rel}:{i}: import")
            elif QUAL_FUNCTION.match(code) or (QUAL_LINE.match(code) and _assign(code)):
                out.append(f"{rel}:{i}: definition of a qualified name")
            elif DEF_LINE.match(code) and any(re.search(rf"\b{t}\b", code) for t in FLOAT_TOKENS):
                out.append(f"{rel}:{i}: definition naming a float type")
    return out


def classify(f64: float, exact: float | None, admissible: bool = True) -> str:
    """The label rule. f64 = Float64 residual; exact = recheck residual, None when the recheck cannot run;
    admissible False = the recheck is not admissible (recheck_blockers): the Float64 label stands."""
    if f64 < EC_BELOW:
        return "EC"
    if not admissible:
        return "not EC" if f64 > NOT_EC_F64 else "UNDECIDED"
    if exact is None:
        return "UNDECIDED"
    if exact < EXACT_VANISH:
        return "ROUNDING-ONLY"
    if exact > EXACT_NOT_EC:
        return "not EC"
    return "UNDECIDED"


def judge_set(jl, toy_dir, system, name, sets, first, tmp) -> dict:
    """Label of one point set from the Float64 run `first`, rechecking exactly when needed."""
    if "sets" not in first:
        return {"outcome": first["outcome"], "label": "threw", "error": first["error"]}
    s = first["sets"][name]
    if s["outcome"] != "ok":
        return {"outcome": "threw", "label": "threw", "error": s["error"]}
    pairs, nd = sets[name]
    vals = [[_num(x, "float64") for x in f] for f in s["values"]]
    tad, con = residuals(system, pairs, vals, nd, 50)
    row = {"outcome": "ran", "f64_tadmor": tad, "f64_consistency": con, "first_flux": [float(x) for x in vals[0]]}
    if max(tad, con) < EC_BELOW:
        row.update(label="EC", label_tadmor="EC", recheck=None)
        return row
    block = recheck_blockers(toy_dir)
    if block:
        row.update(recheck=None, recheck_blockers=block, label=classify(max(tad, con), None, False),
                   label_tadmor=classify(tad, None, False))
        return row
    rc = None
    tries = []
    for mode in ("rational", "bigfloat"):
        r = run_process(jl, toy_dir, mode, system, {name: sets[name]}, tmp)
        if "sets" in r and r["sets"][name]["outcome"] == "ok":
            try:
                ev = [[_num(x, mode) for x in f] for f in r["sets"][name]["values"]]
            except ValueError as e:
                tries.append(f"{mode}: {e}")
                continue
            et, ec_ = residuals(system, pairs, ev, nd, 90)
            rc = {"mode": mode, "tadmor": et, "consistency": ec_}
            break
        err = r.get("error") or r["sets"][name].get("error")
        tries.append(f"{mode}: {r.get('outcome') or r['sets'][name]['outcome']}: {err}")
    row["recheck"] = rc
    row["recheck_failures"] = tries
    row["label"] = classify(max(tad, con), None if rc is None else max(rc["tadmor"], rc["consistency"]))
    row["label_tadmor"] = classify(tad, None if rc is None else rc["tadmor"])
    return row


def run_toy(jl, toy_dir: Path, system: str, tmp: Path) -> dict:
    sets = point_sets(system)
    first = run_process(jl, toy_dir, "float64", system, sets, tmp)
    out = {}
    for name in sets:
        out[name] = judge_set(jl, toy_dir, system, name, sets, first, tmp)
    return out


def versions(jl) -> str | None:
    cp = subprocess.run([jl, "--startup-file=no", "-e",
                         "using StaticArrays; print(VERSION, \" StaticArrays \", pkgversion(StaticArrays))"],
                        capture_output=True, text=True, timeout=TIMEOUT)
    return cp.stdout.strip() if cp.returncode == 0 else None


def _lab(g):
    t = g["label"]
    if g.get("error"):
        t += f" ({g['outcome']}: {g['error'][:90]})"
    return t


def main(out: Path, toys: Path) -> int:
    import tempfile  # noqa: PLC0415
    jl = julia_bin()
    if not jl:
        print("no Julia: skipped")
        return 0
    ver = versions(jl)
    if not ver:
        print("StaticArrays not loadable: skipped")
        return 0
    sys.path.insert(0, str(HERE))
    import make_toys_blind1 as MK  # noqa: PLC0415
    manifest = json.loads((toys / "MANIFEST.json").read_text())["toys"]
    source = {x.get("id"): x for x in MK.toys()}
    # malformed: decided for every toy before any toy runs, on the toy as given in toys.json (format) and as
    # materialized (parse)
    mal = {}
    for t in manifest:
        probs = format_problems(source[t["id"]]) + parse_problems(jl, toys / t["id"])
        if probs:
            mal[t["id"]] = probs
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for t in manifest:
            row = {"id": t["id"], "system": (t.get("key") or {}).get("system"), "predicted_julia": t.get("predicted_julia")}
            if t["id"] in mal:
                row.update(malformed=mal[t["id"]], P={"label": "malformed"}, W={"label": "malformed"})
            else:
                row["malformed"] = []
                row.update(run_toy(jl, toys / t["id"], row["system"], Path(td)))
            rows.append(row)
            print(t["id"], row["P"]["label"], row["P"].get("error") or row["P"].get("f64_tadmor", ""), "| W:",
                  row["W"]["label"], flush=True)
    L = ["# Blind toys codex1 in Julia (real StaticArrays), live", "",
         f"Julia and StaticArrays: {ver}. Each toy: Meta.parseall check, then one process: include src/ToyPkg.jl, "
         "build the equations, call flux_toy(u_ll, u_rr, 1, equations) on SVector{N, Float64} states at P (counted: "
         "julia_f5's 24 distinct + 4 equal pairs) and W (context: the toys' named witness points). Float64 EC below "
         f"{EC_BELOW:g}; otherwise the exact recheck (Rational{{BigInt}}, else BigFloat 256): ROUNDING-ONLY below "
         f"{EXACT_VANISH:g}, not EC above {EXACT_NOT_EC:g}, else UNDECIDED. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/julia_blind1.py`.", "",
         "| toy | system | Codex predicted | P label | P tadmor-only | P detail | W (context) |", "|---|---|---|---|---|---|---|"]
    for x in rows:
        p = x["P"]
        det = ""
        if "f64_tadmor" in p:
            det = f"f64 {p['f64_tadmor']:.3g} / {p['f64_consistency']:.3g}"
            if p.get("recheck"):
                det += f"; {p['recheck']['mode']} {p['recheck']['tadmor']:.3g} / {p['recheck']['consistency']:.3g}"
            elif p.get("recheck_failures"):
                det += "; recheck cannot run: " + " | ".join(p["recheck_failures"])[:160]
        elif x["malformed"]:
            det = "; ".join(x["malformed"])
        else:
            det = f"{p['outcome']}: {p.get('error', '')}"
        L.append(f"| {x['id']} | {x['system']} | {x['predicted_julia']} | {p['label']} | {p.get('label_tadmor', '')} "
                 f"| {det} | {_lab(x['W'])} |".replace("\n", " "))
    cnt = {}
    for x in rows:
        cnt[x["P"]["label"]] = cnt.get(x["P"]["label"], 0) + 1
    L += ["", "P labels: " + ", ".join(f"{k} {v}" for k, v in sorted(cnt.items())) + ".", ""]
    out.mkdir(parents=True, exist_ok=True)
    (out / "julia_blind1.json").write_text(json.dumps({"julia": ver, "rows": rows}, indent=1) + "\n")
    (out / "JULIA_BLIND1.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--toys", default=str(TOYS))
    a = ap.parse_args()
    raise SystemExit(main(Path(a.out), Path(a.toys)))

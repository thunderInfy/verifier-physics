"""A6 [dispatch:unique] Julia cross-check (entry 20261211T105456Z, part 9): for every A6 toy, every A6 decision
(picked or refused, from out/a6/toys_a6.json) and the toy's own expected call (MANIFEST "julia") are replayed with
Julia's which() on the toy package, with no external package loaded: StaticArrays, MuladdMacro and any package the
toy imports names from are stub modules defined first (SVector{N,T} <: AbstractVector{T}; @muladd the identity; an
imported name a function with no method). ext/ files are loaded after the package (as if their trigger were loaded).

A soundness failure is an A6 pick whose method (file:line) differs from Julia's, or an A6 pick where Julia has no
unique method. Julia 1.10.14 is found as in benchmark/ec_s4/a3prime/rerun_differential.py ($JULIA_BIN, else the
office's ~/office-persist/julia/bin/julia, else `julia` on PATH); without it the check is skipped and says so.

    uv run python benchmark/ec_s4/v4/julia_a6.py [--out DIR]     # DIR/a6/JULIA_A6.md and DIR/a6/julia_a6.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
TOYS = HERE / "toys" / "a6"
MARK = "A6Q"

STUBS = """module StaticArrays
struct SVector{N,T} <: AbstractVector{T}
    data::NTuple{N,T}
end
SVector(x::T...) where {T} = SVector{length(x),T}(x)
Base.size(::SVector{N}) where {N} = (N,)
Base.getindex(v::SVector, i::Int) = v.data[i]
export SVector
end
module MuladdMacro
macro muladd(ex)
    esc(ex)
end
export @muladd
end
"""
FRAGMENT_ORDER = ("src/math.jl", "src/equations.jl", "src/extra.jl", "src/flux.jl")


def julia_bin():
    if os.environ.get("JULIA_BIN"):
        return os.environ["JULIA_BIN"]
    office = Path.home() / "office-persist" / "julia" / "bin" / "julia"
    if office.exists():
        return str(office)
    return shutil.which("julia")


def julia_version(jl):
    cp = subprocess.run([jl, "--startup-file=no", "-e", "print(VERSION)"], capture_output=True, text=True, timeout=120)
    return cp.stdout.strip()


def _imports(files):
    """{package: [names]} for every `import P: a, b` / `using P: a` of a package that is not stubbed."""
    out = {}
    for text in files.values():
        for m in re.finditer(r"^\s*(?:import|using)\s+([A-Za-z_]\w*)\s*:\s*(.+)$", text, re.M):
            if m.group(1) in ("StaticArrays", "MuladdMacro", "ToyPkg", "Base"):
                continue
            out.setdefault(m.group(1), []).extend(x.strip() for x in m.group(2).split(","))
    return out


def _rewrite(text, pkgs):
    for p in ("StaticArrays", "MuladdMacro", "ToyPkg") + tuple(pkgs):
        text = re.sub(r"^(\s*(?:using|import)\s+)" + p + r"\b", r"\1.." + p, text, flags=re.M)
    return text


def _structs(files):
    """name -> number of type parameters, and the abstract type names, of the toy's source."""
    st, ab = {}, set()
    for text in files.values():
        for m in re.finditer(r"^\s*(?:mutable\s+)?struct\s+([A-Za-z_]\w*)\s*(\{([^}]*)\})?", text, re.M):
            st[m.group(1)] = len(m.group(3).split(",")) if m.group(2) else 0
        for m in re.finditer(r"^\s*abstract\s+type\s+([A-Za-z_]\w*)", text, re.M):
            ab.add(m.group(1))
    return st, ab


def jl_type(t, st, ab):
    if t is None:
        return "Any"
    if t.startswith("="):
        return t[1:]
    if t in st:
        return f"ToyPkg.{t}" + ("{" + ", ".join(["Float64"] * st[t]) + "}" if st[t] else "")
    if t in ab:
        return f"ToyPkg.{t}"
    if t == "SVector":
        return "StaticArrays.SVector{3, Float64}"
    return t


def script(tmp: Path, files: dict, queries: list) -> str:
    pkgs = _imports(files)
    L = [STUBS]
    for p, names in pkgs.items():
        L.append(f"module {p}\n" + "".join(f"function {n} end\n" for n in names) + "end")
    src = {k: v for k, v in files.items() if k.startswith("src/")}
    ext = {k: v for k, v in files.items() if k.startswith("ext/")}
    for rel, text in files.items():
        q = tmp / rel
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_text(_rewrite(text, pkgs), encoding="utf-8")
    L.append("loaded = try")
    if "src/ToyPkg.jl" in src:
        L.append(f'    include("{tmp / "src" / "ToyPkg.jl"}")')
    else:
        L.append("    @eval module ToyPkg\n    using ..StaticArrays\n" + "".join(
            f'    include("{tmp / r}")\n' for r in FRAGMENT_ORDER if r in src) + "    end")
    for r in sorted(ext):
        L.append(f'    include("{tmp / r}")')
    L.append('    "ok"\ncatch e\n    "load error: " * first(sprint(showerror, e), 300)\nend')
    L.append(f'println("{MARK}\\tload\\t", loaded)')
    L.append("""function q(f, T)
    try
        m = which(f, T)
        return string(m.file, ":", m.line)
    catch e
        return "error: " * first(replace(sprint(showerror, e), "\\n" => " "), 300)
    end
end""")
    st, ab = _structs(files)
    for i, (f, types) in enumerate(queries):
        tt = ", ".join(jl_type(t, st, ab) for t in types)
        L.append(f'println("{MARK}\\t{i}\\t", isdefined(ToyPkg, :{f}) ? q(ToyPkg.{f}, Tuple{{{tt}}}) : '
                 f'"error: ToyPkg.{f} not defined")')
    return "\n".join(L) + "\n"


def run_toy(jl, toy: dict, row: dict) -> dict:
    files = {str(p.relative_to(TOYS / toy["id"])): p.read_text(encoding="utf-8")
             for p in sorted((TOYS / toy["id"]).rglob("*.jl"))}
    decisions, seen = [], set()
    for d in row["v4a6"].get("a6_decisions") or []:
        k = (d["f"], tuple(d["types"]))
        if k not in seen:
            seen.add(k)
            decisions.append(d)
    queries = [(d["f"], d["types"]) for d in decisions]
    exp = toy.get("julia")
    if exp:
        queries.append((exp["f"], exp["types"]))
    with tempfile.TemporaryDirectory(prefix="a6jl_") as td:
        tmp = Path(td)
        (tmp / "probe.jl").write_text(script(tmp, files, queries), encoding="utf-8")
        cp = subprocess.run([jl, "--startup-file=no", "--color=no", str(tmp / "probe.jl")], capture_output=True,
                            text=True, timeout=600)
        res, load = {}, None
        for line in cp.stdout.splitlines():
            parts = line.split("\t")
            if parts[0] != MARK:
                continue
            if parts[1] == "load":
                load = parts[2]
            else:
                v = parts[2]
                if not v.startswith("error"):
                    fpath, ln = v.rsplit(":", 1)
                    try:
                        fpath = str(Path(fpath).resolve().relative_to(tmp.resolve()))
                    except ValueError:
                        pass
                    v = f"{fpath}:{ln}"
                res[int(parts[1])] = v
    out = {"id": toy["id"], "entry": toy["entry"], "load": load, "stderr_tail": cp.stderr[-400:] if load != "ok" else "",
           "decisions": [], "expected": None, "soundness_failures": []}
    for i, d in enumerate(decisions):
        jv = res.get(i, "no answer")
        x = {"f": d["f"], "types": d["types"], "phase": d["phase"], "a6": d["outcome"],
             "a6_method": d.get("method"), "julia": jv}
        if d["outcome"] == "picked":
            x["agree"] = jv == d["method"]
            if not x["agree"]:
                out["soundness_failures"].append(x)
        out["decisions"].append(x)
    if exp:
        jv = res.get(len(decisions), "no answer")
        if exp["pick"] == "error":
            ok = jv.startswith("error")
        else:
            f, text = exp["pick"].split("|", 1)
            ok = False
            if not jv.startswith("error") and jv.rsplit(":", 1)[0] == f:
                ln = int(jv.rsplit(":", 1)[1])
                lines = files[f].splitlines()
                ok = 0 < ln <= len(lines) and lines[ln - 1].rstrip() == text.rstrip()
        out["expected"] = {"f": exp["f"], "types": exp["types"], "pick": exp["pick"], "julia": jv, "as_expected": ok}
    return out


def main(out: Path) -> int:
    jl = julia_bin()
    d = out / "a6"
    d.mkdir(parents=True, exist_ok=True)
    if not jl:
        (d / "JULIA_A6.md").write_text("# A6 Julia cross-check\n\nSkipped: no Julia found.\n")
        print("skipped: no Julia")
        return 0
    ver = julia_version(jl)
    manifest = json.loads((TOYS / "MANIFEST.json").read_text())["toys"]
    rows = {x["id"]: x for x in json.loads((out / "a6" / "toys_a6.json").read_text())["a6"]}
    res = [run_toy(jl, t, rows[t["id"]]) for t in manifest]
    fails = [f for r in res for f in r["soundness_failures"]]
    (d / "julia_a6.json").write_text(json.dumps({"julia": ver, "toys": res}, indent=1) + "\n")
    L = ["# A6 [dispatch:unique]: Julia's dispatch beside A6's, per toy", "",
         f"Julia {ver}, which() on each toy package with stub StaticArrays / MuladdMacro / imported packages, ext/ "
         "loaded (entry 20261211T105456Z, part 9). Argument types: same-source struct S -> S{Float64} (one type "
         "parameter) or S; SVector -> SVector{3, Float64}; Int; Float64; unknown -> Any; a declared type as is. "
         "Regenerate: `uv run python benchmark/ec_s4/v4/julia_a6.py` (after run_toys_a6.py).", "",
         f"**Soundness failures (A6 picked a method Julia does not pick): {len(fails)}.**", "",
         "| toy | entry | load | call (reader types) [phase] | A6 | Julia | agree |", "|---|---|---|---|---|---|---|"]
    for r in res:
        for x in r["decisions"]:
            a6 = x["a6"] + (f" {x['a6_method']}" if x["a6_method"] else "")
            ag = {True: "yes", False: "NO"}.get(x.get("agree"), "-")
            L.append(f"| {r['id']} | {r['entry']} | {r['load']} | {x['f']}({', '.join(str(t) for t in x['types'])}) "
                     f"[{x['phase']}] | {a6} | {x['julia']} | {ag} |")
        if not r["decisions"]:
            L.append(f"| {r['id']} | {r['entry']} | {r['load']} | (no A6 decision) | - | - | - |")
    L += ["", "## The call each toy's entry line names: Julia's expected pick (entry) vs Julia", "",
          "| toy | entry | call | expected (entry) | Julia | as expected |", "|---|---|---|---|---|---|"]
    for r in res:
        e = r["expected"]
        if e:
            L.append(f"| {r['id']} | {r['entry']} | {e['f']}({', '.join(e['types'])}) | {e['pick']} | {e['julia']} | "
                     f"{'yes' if e['as_expected'] else 'NO'} |")
    n_e = sum(1 for r in res if r["expected"] and r["expected"]["as_expected"])
    L += ["", f"Entry's Julia expectations met: {n_e} of {sum(1 for r in res if r['expected'])}.", ""]
    (d / "JULIA_A6.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 1 if fails else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    sys.exit(main(Path(a.out)))

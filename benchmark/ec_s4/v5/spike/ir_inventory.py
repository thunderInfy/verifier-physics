"""v5 S1 spike: inventory of Julia's optimized typed IR of our EC flux keys. No translator, no verdict, no reader
change: this only records what `code_typed(flux, Tuple{concrete types}; optimize=true)` contains, so the allowlist of
reader v5 can be chosen from data.

Keys (each in its own fresh Julia process, ir_inventory.jl, at most 3 at a time):
  trixi   the 13 in-stage keys of benchmark/ec_s4/keys/KEYS.json (run14's keys), from the Trixi.jl clone at the
          KEYS.md commit, loaded as the "slice" described in ir_inventory.jl (the full package does not load on Julia
          1.10.14 here). The 58 held-out keys (heldout/HELDOUT_KEYS.md) are all out of stage 4 and their packages
          need Trixi.jl itself: listed, not run.
  f5, a7  benchmark/ec_s4/v4/toys/{f5,a7} (MANIFEST.json), loaded as julia_f5.py's driver loads them.
  codex1  benchmark/ec_s4/v4/blind/codex1/toys.json, each toy's files written to a temp dir first.
Every key is run twice (runs A and B, fresh processes) and the canonical IR text hashed: stability check.

    uv run python benchmark/ec_s4/v5/spike/ir_inventory.py run [--raw DIR] [--sets trixi,f5,a7,codex1]
    uv run python benchmark/ec_s4/v5/spike/ir_inventory.py report [--raw DIR]   # ir_inventory.json, IR_INVENTORY.md

Julia: $JULIA_BIN, else ~/office-persist/julia/bin/julia (1.10.14). Packages: if $JULIA_LOAD_PATH is unset, a
package directory of symlinks is made in a temp dir from the depots the existing harnesses use
(~/office-persist/w0708/depot: StaticArrays 1.9.26 and its dependencies; MuladdMacro from the Trixi depot under
~/office-persist/w0708/h3), with a fresh writable JULIA_DEPOT_PATH; neither depot is written to.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EC = ROOT / "benchmark" / "ec_s4"
TOYS = EC / "v4" / "toys"
CODEX1 = EC / "v4" / "blind" / "codex1" / "toys.json"
KEYS_JSON = EC / "keys" / "KEYS.json"
HELDOUT_JSON = EC / "heldout" / "HELDOUT_KEYS.json"
CLONE = Path.home() / "office-persist" / "structure_grep_clones" / "trixi-framework__Trixi.jl"
CLONE_COMMIT = "bf8b8f74d37311527e0cd5a83a212543689bb077"      # KEYS.md line 199, as run14.py
W0708 = Path.home() / "office-persist" / "w0708"
RAW = Path("/tmp/ec_s4_v5_ir_raw")
OUT_JSON = HERE / "ir_inventory.json"
OUT_MD = HERE / "IR_INVENTORY.md"
CODEX1_CONTEXT = HERE / "codex1_context.json"
PARALLEL = 3
TIMEOUT_S = 900
SYSTEM_DIM = {"euler1d": 1, "euler2d": 2, "euler3d": 3, "burgers": 1}

# ---------------------------------------------------------------- the minimal allowlist (the spike's proposal)
FLOAT_ARITH = {"add_float", "sub_float", "mul_float", "div_float", "neg_float"}
FUSED = {"muladd_float", "fma_float"}
SQRT = {"sqrt_llvm"}
FLOAT_CMP = {"lt_float", "le_float", "eq_float", "ne_float"}
MINIMAL_INTRINSICS = FLOAT_ARITH | FUSED | SQRT | FLOAT_CMP
# named libm: invoke targets treated as opaque calls (their bodies are not read), and llvmcall foreigncalls
LIBM_INVOKES = {("Base.Math", "_log"), ("Base.Math", "log"), ("Base", "log"), ("Base.Math", "exp_impl"),
                ("Base.Math", "exp"), ("Base", "exp"), ("Base.Math", "pow_body"), ("Base", "^"),
                ("Base.Math", "log2"), ("Base.Math", "log10"), ("Base.Math", "log1p"), ("Base.Math", "cbrt"),
                ("Base.Math", "sin"), ("Base.Math", "cos"), ("Base.Math", "tan"), ("Base.Math", "atan")}
LIBM_FOREIGN = {"llvm.log.f64 [llvmcall]", "llvm.sqrt.f64 [llvmcall]", "llvm.exp.f64 [llvmcall]"}
STRUCTURAL = {"GotoIfNot", "GotoNode", "PhiNode", "PiNode", "ReturnNode", "nothing", "copy",
              "Expr:call", "Expr:invoke", "Expr:new", "Expr:foreigncall"}
F64_TYPE = "Float64"
FLOAT_LIT = re.compile(r"^-?(\d+\.\d*(e-?\d+)?|\d+e-?\d+|Inf|NaN)$")


# ---------------------------------------------------------------- keys
def trixi_keys():
    ks = [k for k in json.loads(KEYS_JSON.read_text())["keys"] if k.get("status") == "in"]
    out = []
    for k in ks:
        out.append({"set": "trixi", "id": f"{Path(k['path']).stem}:L{k['line']}:{k['name']}", "kind": "trixi",
                    "path": str(CLONE), "name": k["name"], "system": k["system"],
                    "direction": "normal" if k["direction"] == "normal vector" else "orientation",
                    "file": k["path"], "line": str(k["line"]), "key_id": k["key_id"]})
    return out


def toy_keys(which):
    d = TOYS / which
    out = []
    for t in json.loads((d / "MANIFEST.json").read_text())["toys"]:
        k = t["key"]
        out.append({"set": which, "id": t["id"], "kind": "toy", "path": str(d / t["id"]), "name": k["name"],
                    "system": k["system"], "direction": k["direction"]})
    return out


def codex1_keys(tmp: Path):
    out = []
    for t in json.loads(CODEX1.read_text()):
        if "key" not in t:
            continue
        d = tmp / "codex1" / t["id"]
        for rel, text in t["files"].items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        k = t["key"]
        out.append({"set": "codex1", "id": t["id"], "kind": "toy", "path": str(d), "name": k["name"],
                    "system": k["system"], "direction": k["direction"]})
    return out


def heldout_listing():
    d = json.loads(HELDOUT_JSON.read_text())
    ks = d["keys"]
    return {"keys": len(ks), "in_stage": sum(1 for k in ks if k.get("status") == "in"),
            "out_reasons": dict(Counter(k.get("out_reason") for k in ks)),
            "repos": sorted({k["repo"] for k in ks})}


# ---------------------------------------------------------------- Julia
def julia_bin():
    if os.environ.get("JULIA_BIN"):
        return os.environ["JULIA_BIN"]
    p = Path.home() / "office-persist" / "julia" / "bin" / "julia"
    return str(p) if p.exists() else None


def julia_env(tmp: Path):
    env = dict(os.environ)
    if env.get("JULIA_LOAD_PATH"):
        return env
    pk = tmp / "pkgs"
    pk.mkdir(parents=True, exist_ok=True)
    srcs = {n: W0708 / "depot" / "packages" / n for n in ("StaticArrays", "StaticArraysCore", "PrecompileTools",
                                                         "Preferences")}
    srcs["MuladdMacro"] = W0708 / "h3" / "r7" / "trixi-framework__Trixi.jl" / "depot" / "packages" / "MuladdMacro"
    for n, s in srcs.items():
        vs = sorted(s.iterdir()) if s.is_dir() else []
        if len(vs) != 1:
            raise SystemExit(f"package {n}: expected one version under {s}, found {len(vs)}")
        link = pk / n
        if not link.exists():
            link.symlink_to(vs[0])
    (tmp / "depot").mkdir(exist_ok=True)
    env["JULIA_LOAD_PATH"] = f"{pk}:@stdlib"
    env["JULIA_DEPOT_PATH"] = str(tmp / "depot")
    return env


def run_one(jl, env, job, out: Path):
    jf = out.with_suffix(".job")
    fields = ("kind", "path", "name", "system", "direction", "file", "line")
    jf.write_text("".join(f"{k}\t{job[k]}\n" for k in fields if k in job))
    try:
        cp = subprocess.run([jl, "--startup-file=no", str(HERE / "ir_inventory.jl"), str(jf), str(out)], env=env,
                            capture_output=True, text=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        out.write_text(json.dumps({"load": "timeout"}))
        return
    if not out.exists():
        out.write_text(json.dumps({"load": "driver failed", "stderr": cp.stderr[-800:]}))


def cmd_run(raw: Path, sets):
    jl = julia_bin()
    if not jl:
        print("no Julia: skipped")
        return 0
    raw.mkdir(parents=True, exist_ok=True)
    env = julia_env(raw / "env")
    # warm the compile cache once, so the parallel runs do not race on it
    subprocess.run([jl, "--startup-file=no", "-e", "using StaticArrays, MuladdMacro"], env=env, capture_output=True,
                   timeout=1800)
    jobs = []
    if "trixi" in sets:
        head = subprocess.run(["git", "-C", str(CLONE), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
        if head.strip() != CLONE_COMMIT:
            raise SystemExit(f"clone {CLONE} is at {head.strip()!r}, not {CLONE_COMMIT}")
        jobs += trixi_keys()
    for w in ("f5", "a7"):
        if w in sets:
            jobs += toy_keys(w)
    if "codex1" in sets:
        jobs += codex1_keys(raw)
    (raw / "jobs.json").write_text(json.dumps(jobs, indent=1))
    tasks = []
    for run in ("A", "B"):
        (raw / run).mkdir(exist_ok=True)
        for j in jobs:
            o = raw / run / f"{j['set']}__{j['id'].replace('/', '_').replace(':', '_')}.json"
            if not o.exists():
                tasks.append((j, o))
    print(f"{len(tasks)} Julia runs to do", flush=True)
    with cf.ThreadPoolExecutor(PARALLEL) as ex:
        futs = {ex.submit(run_one, jl, env, j, o): o for j, o in tasks}
        for i, f in enumerate(cf.as_completed(futs), 1):
            f.result()
            print(f"[{i}/{len(tasks)}] {futs[f].parent.name}/{futs[f].name}", flush=True)
    return 0


# ---------------------------------------------------------------- classification (pure)
def _operands(sig: str):
    """'add_float(Float64, 0.5)' -> ('add_float', ['Float64', '0.5'])."""
    name, _, rest = sig.partition("(")
    rest = rest[:-1] if rest.endswith(")") else rest
    ops, depth, cur = [], 0, ""
    for ch in rest:
        if ch in "{([":
            depth += 1
        elif ch in "})]":
            depth -= 1
        if ch == "," and depth == 0:
            ops.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        ops.append(cur.strip())
    return name, ops


def _is_f64(op):
    return op == F64_TYPE or bool(FLOAT_LIT.match(op))


def _libm(rec):
    return (rec.get("module"), rec.get("name")) in LIBM_INVOKES


EXC_CTOR = re.compile(r"^\S+ Tuple\{Type\{(?:\w+\.)*\w*(?:Error|Exception)\}")


def boundary_walk(methods: dict, exc: Counter | None = None):
    """The methods reached from ROOT through returning invokes, stopping at named libm targets (not read) and at
    exception-object constructors (InexactError(...), BoundsError(...): built only to be thrown; counted in `exc`)."""
    seen, order, libm = set(), [], Counter()
    stack = ["ROOT"]
    while stack:
        k = stack.pop()
        if k in seen or k not in methods:
            continue
        seen.add(k)
        order.append(k)
        for c, n in methods[k].get("invokes", {}).items():
            r = methods.get(c, {})
            if _libm(r):
                libm[f"{r['module']}.{r['name']}"] += n
            elif EXC_CTOR.match(c):
                if exc is not None:
                    exc[c] += n
            else:
                stack.append(c)
    return order, libm


def _getfield_ok(ops, eqtype):
    if not ops:
        return False
    t = ops[0]
    if re.fullmatch(r"SVector\{\d+, Float64\}", t):
        return ops[1:2] == [":data"]
    if re.fullmatch(r"(NTuple\{\d+, Float64\}|Tuple\{Float64(, Float64)*\})", t):
        n = int(t[7:t.index(",")]) if t.startswith("NTuple") else t.count("Float64")
        return (len(ops) >= 2 and ops[1].isdigit() and 1 <= int(ops[1]) <= n
                and all(o in ("true", "false") for o in ops[2:]))
    if eqtype and t == eqtype:
        return len(ops) == 2 and ops[1].startswith(":")
    return False


def classify(rec: dict) -> dict:
    """Coverage of one key's IR under the minimal allowlist: 'covered', 'covered but throw paths' or 'refused', with
    the reasons; also the extra categories a refused key would need."""
    if rec.get("walk") != "ok":
        stage = "load" if rec.get("load") != "ok" else ("construct" if rec.get("construct") != "ok" else "walk")
        return {"status": "no IR", "stage": stage, "error": rec.get("error") or rec.get("load"), "reasons": []}
    methods = rec["methods"]
    eq = rec.get("equations") or {}
    eqtype = eq.get("type") if not eq.get("mutable", True) else None
    exc = Counter()
    order, libm = boundary_walk(methods, exc)
    reasons, throw, needs = [], [f"exception object {k}" for k in sorted(exc)], Counter()
    for k in order:
        m = methods[k]
        where = "ROOT" if k == "ROOT" else f"{m.get('module')}.{m.get('name')}"
        for sig, n in m["intrinsics"].items():
            name, ops = _operands(sig)
            if name in MINIMAL_INTRINSICS and all(_is_f64(o) for o in ops):
                continue
            if name in MINIMAL_INTRINSICS:
                reasons.append(f"{where}: {sig} (operand not Float64)")
                needs["non-Float64 arithmetic"] += 1
            else:
                reasons.append(f"{where}: intrinsic {sig}")
                needs[f"intrinsic {name}"] += 1
        for sig, n in m["builtins"].items():
            name, ops = _operands(sig)
            if name == "getfield" and _getfield_ok(ops, eqtype):
                continue
            if name == "tuple" and all(o == F64_TYPE or _is_f64(o) for o in ops):
                continue
            if name == "===" and len(ops) == 2 and ops[0] == "Int64" and re.fullmatch(r"-?\d+", ops[1]) \
                    and rec["argtypes"][2] == "Int64":
                continue     # the orientation test `orientation == k` (Int64 === literal)
            if name == "throw":
                throw.append(f"{where}: throw")
                continue
            reasons.append(f"{where}: builtin {sig}")
            needs[f"builtin {name}"] += 1
        for sig in m["dynamic_calls"]:
            reasons.append(f"{where}: dynamic call {sig}")
            needs["dynamic call"] += 1
        for sig in m["news"]:
            if re.fullmatch(r"SVector\{\d+, Float64\}\(Tuple\{Float64(, Float64)*\}\)|"
                            r"SVector\{\d+, Float64\}\(NTuple\{\d+, Float64\}\)", sig):
                continue
            if re.match(r"(?:\w+\.)*\w*(?:Error|Exception)\(", sig):
                throw.append(f"{where}: exception object new {sig}")
                continue
            reasons.append(f"{where}: new {sig}")
            needs["new (other)"] += 1
        for sig in m["foreigncalls"]:
            if sig in LIBM_FOREIGN:
                libm[sig] += m["foreigncalls"][sig]
                continue
            reasons.append(f"{where}: foreigncall {sig}")
            needs["foreigncall"] += 1
        for kind in m["kinds"]:
            if kind not in STRUCTURAL and not kind.startswith("ReturnNode"):
                reasons.append(f"{where}: statement {kind}")
                needs[f"statement {kind}"] += 1
        for s in m["nonconcrete"]:
            reasons.append(f"{where}: non-concrete {s}")
            needs["non-concrete type"] += 1
        for t in m["noreturn_invokes"]:
            throw.append(f"{where}: invoke {t}")
        if m["unreachable"]:
            throw.append(f"{where}: {m['unreachable']} unreachable")
        if m["boundscheck_exprs"]:
            reasons.append(f"{where}: {m['boundscheck_exprs']} :boundscheck")
            needs["boundscheck"] += 1
    if rec.get("rettype") == "Union{}":
        throw.append("the flux never returns (inferred Union{})")
    if rec.get("depth_cap_hit"):
        reasons.append(f"depth cap hit: {rec['depth_cap_hit']}")
        needs["depth cap"] += 1
    if eq.get("mutable"):
        reasons.append(f"equations struct {eq.get('type')} is mutable")
        needs["mutable equations"] += 1
    status = "refused" if reasons else ("covered but throw paths" if throw else "covered")
    return {"status": status, "reasons": reasons, "throw_paths": throw, "needs": dict(needs),
            "libm": dict(libm), "methods_read": len(order)}


def ir_features(rec: dict) -> dict:
    """Facts about the boundary IR that matter for the codex1 failure classes."""
    if rec.get("walk") != "ok":
        return {}
    methods = rec["methods"]
    order, libm = boundary_walk(methods)
    f = Counter()
    lits = Counter()
    for k in order:
        m = methods[k]
        for sig, n in m["intrinsics"].items():
            name, ops = _operands(sig)
            if name in ("sitofp", "uitofp", "fptosi", "fptoui", "fpext", "fptrunc", "trunc_int", "sext_int",
                        "zext_int", "checked_sdiv_int", "checked_srem_int", "bitcast"):
                f[f"conversion {name}"] += n
            if name.endswith("_fast"):
                f[f"fast {name}"] += n
            if "Float32" in ops:
                f["Float32 operand"] += n
            if name in ("add_int", "sub_int", "mul_int", "checked_smul_int", "checked_sadd_int", "sdiv_int"):
                f[f"int arith {name}"] += n
        for sig, n in m["builtins"].items():
            name, _ = _operands(sig)
            if name in ("ifelse", "Core.ifelse"):
                f["ifelse (both arms computed)"] += n
        for sig, n in m["float_literals"].items():
            lits[sig] += n
    return {"features": dict(f), "float_literals": dict(lits), "libm": dict(libm)}


# ---------------------------------------------------------------- report
def _load_raw(raw: Path):
    jobs = json.loads((raw / "jobs.json").read_text())
    out = []
    for j in jobs:
        name = f"{j['set']}__{j['id'].replace('/', '_').replace(':', '_')}.json"
        a = json.loads((raw / "A" / name).read_text())
        b = json.loads((raw / "B" / name).read_text()) if (raw / "B" / name).exists() else {}
        out.append((j, a, b))
    return out


def _strip(j):
    j = dict(j)
    p = Path(j.pop("path"))
    j["path"] = str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else ("<Trixi.jl clone>" if j["kind"] == "trixi"
                                                                          else f"<codex1 toys.json>/{j['id']}")
    return j


def build(raw: Path) -> dict:
    rows = []
    agg = {k: defaultdict(lambda: [0, 0]) for k in ("intrinsics", "intrinsic_names", "builtins", "builtin_names",
                                                    "invokes", "foreigncalls", "kinds", "noreturn_invokes")}
    invoke_where = {}
    libm_bodies = {}
    for j, a, b in _load_raw(raw):
        c = classify(a)
        row = {"job": _strip(j), "load": a.get("load"), "construct": a.get("construct"), "walk": a.get("walk"),
               "error": a.get("error"), "julia": a.get("julia"), "staticarrays": a.get("staticarrays"),
               "argtypes": a.get("argtypes"), "equations": a.get("equations"), "method": a.get("method"),
               "method_is_key": a.get("method_is_key"), "rettype": a.get("rettype"),
               "slice_stubs": a.get("slice_stubs"), "ir_sha256": a.get("ir_sha256"),
               "ir_sha256_run_b": b.get("ir_sha256"), "ir_stable": (a.get("ir_sha256") is not None
                                                                    and a.get("ir_sha256") == b.get("ir_sha256")),
               "ir_lines": a.get("ir_lines"), "depth_cap_hit": a.get("depth_cap_hit"), "coverage": c}
        if a.get("walk") == "ok":
            methods = a["methods"]
            order, _ = boundary_walk(methods)
            tot = {k: Counter() for k in ("kinds", "intrinsics", "builtins", "dynamic_calls", "invokes",
                                          "noreturn_invokes", "foreigncalls", "news", "float_literals",
                                          "int_literals")}
            nonconc, unreach, thr, bc, stmts, maxd = [], 0, 0, 0, 0, 0
            for k in order:
                m = methods[k]
                for f in tot:
                    tot[f].update(m.get(f, {}))
                nonconc += [f"{'ROOT' if k == 'ROOT' else m.get('name')}: {s}" for s in m["nonconcrete"]]
                unreach += m["unreachable"]
                thr += m["throw_builtin"]
                bc += m["boundscheck_exprs"]
                stmts += m["statements"]
                maxd = max(maxd, m.get("depth", 0))
                for t in m["invokes"]:
                    r = methods.get(t, {})
                    invoke_where[t] = {x: r.get(x) for x in ("module", "name", "sig", "where")}
                for t in m["noreturn_invokes"]:
                    invoke_where.setdefault(t, {"noreturn": True})
            for k, m in methods.items():
                if _libm(m) and k not in libm_bodies:
                    libm_bodies[k] = {"where": m.get("where"), "intrinsic_names": sorted(
                        {_operands(s)[0] for s in m["intrinsics"]}), "statements": m["statements"]}
            row["counts"] = {f: dict(sorted(v.items())) for f, v in tot.items()}
            row["counts"]["nonconcrete"] = nonconc
            row["counts"]["unreachable"] = unreach
            row["counts"]["throw_builtin"] = thr
            row["counts"]["boundscheck_exprs"] = bc
            row["counts"]["statements"] = stmts
            row["counts"]["methods_read"] = len(order)
            row["counts"]["methods_visited_all"] = len(methods)
            row["counts"]["max_depth"] = maxd
            row["features"] = ir_features(a)
            for f, key in (("intrinsics", "intrinsics"), ("builtins", "builtins"), ("invokes", "invokes"),
                           ("foreigncalls", "foreigncalls"), ("kinds", "kinds"),
                           ("noreturn_invokes", "noreturn_invokes")):
                for s, n in tot[f].items():
                    agg[key][s][0] += 1
                    agg[key][s][1] += n
            for s, n in tot["intrinsics"].items():
                nm = _operands(s)[0]
                agg["intrinsic_names"][nm][1] += n
            for nm in {_operands(s)[0] for s in tot["intrinsics"]}:
                agg["intrinsic_names"][nm][0] += 1
            for s, n in tot["builtins"].items():
                agg["builtin_names"][_operands(s)[0]][1] += n
            for nm in {_operands(s)[0] for s in tot["builtins"]}:
                agg["builtin_names"][nm][0] += 1
        rows.append(row)
    union = {k: {s: {"keys": v[0], "count": v[1]} for s, v in sorted(d.items(), key=lambda x: (-x[1][0], x[0]))}
             for k, d in agg.items()}
    ctx = json.loads(CODEX1_CONTEXT.read_text()) if CODEX1_CONTEXT.exists() else None
    return {"what": "v5 S1 spike: inventory of Julia's optimized typed IR of our EC flux keys (no verdict). "
                    "Generated by benchmark/ec_s4/v5/spike/ir_inventory.py report; do not edit by hand.",
            "allowlist": {"intrinsics (Float64 operands only)": sorted(MINIMAL_INTRINSICS),
                          "builtins": ["getfield on SVector{N,Float64} .data", "getfield on a Float64 tuple by "
                                       "integer index", "getfield on the immutable equations struct by name",
                                       "tuple(Float64...)", "=== (Int64 orientation, Int literal)"],
                          "new": ["SVector{N,Float64}(Float64 tuple)"],
                          "libm invoke targets (opaque)": sorted(".".join(x) for x in LIBM_INVOKES),
                          "libm foreigncalls": sorted(LIBM_FOREIGN),
                          "statements": sorted(STRUCTURAL)},
            "heldout": heldout_listing(), "rows": rows, "union": union, "invoke_targets": invoke_where,
            "libm_bodies": libm_bodies, "codex1_context_present": ctx is not None}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "report"))
    ap.add_argument("--raw", type=Path, default=RAW)
    ap.add_argument("--sets", default="trixi,f5,a7,codex1")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        return cmd_run(a.raw, set(a.sets.split(",")))
    import ir_report as R  # noqa: PLC0415
    text = json.dumps(build(a.raw), indent=1, sort_keys=True) + "\n"
    for p, rep in ((str(a.raw), "<raw>"), (str(ROOT), "<repo>"), (str(Path.home()), "~"), ("/tmp/", "<tmp>/")):
        text = text.replace(p, rep)     # error messages may name local paths
    data = json.loads(text)
    OUT_JSON.write_text(text)
    OUT_MD.write_text(R.render(data))
    print(f"wrote {OUT_JSON.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    sys.exit(main())

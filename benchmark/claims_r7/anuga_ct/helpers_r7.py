"""Entry items 1(ii) and 1(v): the C helpers the shipped generic RK2/RK3 step calls, their branches, and a coverage tool.

Pieces:
- `build-cov --src TREE --objdir DIR`: compile `anuga/abstract_2d_finite_volumes/quantity_openmp.c` from the record
  commit as a standalone shared object with `gcc -O0 --coverage` (serial: no -fopenmp; the shipped build has OpenMP,
  which changes no per-element arithmetic but is a different binary; this object is ONLY for coverage, never the
  reference of a bitwise check).
- `cover --src TREE --objdir DIR --inputs FILE`: reset the counters, run the calls listed in FILE (JSON, below) in a
  child process through ctypes, then read `gcov --json-format` and report line and branch coverage per helper.
- `build --src TREE --objdir DIR --traces DIR --demo-inputs FILE`: write HELPERS_R7.{json,md}: the helper list (from
  the committed traces of trace_step.py and the source at the record commit), branch arcs per helper (gcov), the
  Python-level state operations (item (v)), and the demo coverage of FILE.
- `--check`: the MD is the render of the JSON, and the helper list and Python state operations in the JSON equal what
  the committed traces give; with --src/--objdir/--demo-inputs, a fresh build equals the JSON.

Input-set file format (doubles as float.hex strings or JSON numbers; int64 arrays as integers):
  {"calls": [{"helper": "_update", "args": {"N": 3, "timestep": "0x1.0p-3", "centroid_values": [...], ...}}]}
"""
from __future__ import annotations

import argparse
import ctypes
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(HERE, "HELPERS_R7.json")
OUT_MD = os.path.join(HERE, "HELPERS_R7.md")
TRACES = os.path.join(HERE, "traces")
DEMO_INPUTS = os.path.join(HERE, "demo_inputs_coverage.json")
SCHEMA = "anuga-ct-helpers-r7/1"
RECORD_COMMIT = "2eb1c9b8731cb3a9999128c81de49762d22be3e0"
C_REL = "anuga/abstract_2d_finite_volumes/quantity_openmp.c"
PYX_REL = "anuga/abstract_2d_finite_volumes/quantity_openmp_ext.pyx"
INC_REL = "anuga/utilities"
LIB = "libquantity_cov.so"
CFLAGS = ["-O0", "-g", "--coverage", "-fPIC"]
STATE = "centroid_values"
BACKUP = "centroid_backup_values"

# ctypes signatures of the helpers the traces show (quantity_openmp_ext.pyx:12-31 at the record commit).
D, DP, IP, N_ = "double", "double*", "int64*", "int64"
SIGS = {
    "_update": [("N", N_), ("timestep", D), ("centroid_values", DP), ("explicit_update", DP),
                ("semi_implicit_update", DP)],
    "_saxpy_centroid_values": [("N", N_), ("a", D), ("b", D), ("centroid_values", DP),
                               ("centroid_backup_values", DP)],
    "_backup_centroid_values": [("N", N_), ("centroid_values", DP), ("centroid_backup_values", DP)],
    "_compute_gradients": [("N", N_), ("centroids", DP), ("centroid_values", DP), ("number_of_boundaries", IP),
                           ("surrogate_neighbours", IP), ("a", DP), ("b", DP)],
    "_extrapolate_from_gradient": [("N", N_), ("centroids", DP), ("centroid_values", DP),
                                   ("vertex_coordinates", DP), ("vertex_values", DP), ("edge_values", DP),
                                   ("a", DP), ("b", DP)],
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def read(src: str, rel: str) -> bytes:
    with open(os.path.join(src, *rel.split("/")), "rb") as fh:
        return fh.read()


# ---------------------------------------------------------------- source reading


def c_function_ranges(text: str) -> dict[str, tuple[int, int]]:
    """name -> (first line, last line) of each top-level `anuga_int _name(...) { ... }` definition."""
    lines = text.splitlines()
    out = {}
    i = 0
    while i < len(lines):
        m = re.match(r"^anuga_int\s+(_\w+)\s*\(", lines[i])
        if not m:
            i += 1
            continue
        depth, started, j = 0, False, i
        while j < len(lines):
            depth += lines[j].count("{") - lines[j].count("}")
            started = started or "{" in lines[j]
            if started and depth == 0:
                break
            j += 1
        out[m.group(1)] = (i + 1, j + 1)
        i = j + 1
    return out


def pyx_wrappers(text: str) -> dict[str, dict]:
    """python name -> {'line': def line, 'calls': [C helper names called in its body], 'call_line': first call}."""
    lines = text.splitlines()
    defs = [(i, re.match(r"^def\s+(\w+)\s*\(", ln).group(1)) for i, ln in enumerate(lines)
            if re.match(r"^def\s+\w+\s*\(", ln)]
    externs = set(re.findall(r"^\s+\w+\s+(_\w+)\s*\(", text, re.M))
    out = {}
    for k, (i, name) in enumerate(defs):
        end = defs[k + 1][0] if k + 1 < len(defs) else len(lines)
        calls, call_line = [], None
        for j in range(i, end):
            for c in re.findall(r"\b(_\w+)\s*\(", lines[j]):
                if c in externs and c not in calls:
                    calls.append(c)
                    call_line = call_line or j + 1
        out[name] = {"line": i + 1, "calls": calls, "call_line": call_line}
    return out


# ---------------------------------------------------------------- traces


def load_traces(tdir: str) -> dict[str, dict]:
    out = {}
    for p in sorted(glob.glob(os.path.join(tdir, "trace_*.json"))):
        with open(p) as fh:
            out[os.path.basename(p)] = json.load(fh)
    return out


def summarise_traces(traces: dict[str, dict]) -> dict:
    """Compiled functions called (with sites, writes), and Python-level writes to the state, per trace."""
    compiled: dict[str, dict] = {}
    py_state_ops: dict[str, dict] = {}
    paths = {}
    for tname, t in traces.items():
        seq = []
        for e in t["events"]:
            if e["kind"] == "compiled":
                key = e["function"]
                c = compiled.setdefault(key, {"module": e["module"], "called_from": set(), "writes": set(),
                                              "traces": set(), "float_args": set()})
                c["called_from"].add(e["called_from"])
                c["writes"].update(w.split(".", 1)[1] for w in e["writes"])
                c["traces"].add(tname)
                c["float_args"].add(tuple(e["float_args"]))
                seq.append(f"C {e['function']}({e['quantity']}{''.join(', ' + repr(x) for x in e['float_args'])})")
            elif e["kind"] == "python":
                fields = sorted({w.split(".", 1)[1] for w in e["writes"]})
                seq.append(f"PY {e['site']} writes {','.join(e['writes'])}")
                if e["site"].startswith("anuga/") and any(f in (STATE, BACKUP) for f in fields):
                    p = py_state_ops.setdefault(e["site"], {"writes": set(), "traces": set()})
                    p["writes"].update(fields)
                    p["traces"].add(tname)
            elif e["kind"] == "yield":
                seq.append(f"yield t={e['time']}")
        paths[tname] = {"method": t["method"], "order": t["order"], "sequence": seq}
    comp = {k: {"module": v["module"], "called_from": sorted(v["called_from"]), "writes": sorted(v["writes"]),
                "writes_state": STATE in v["writes"], "traces": sorted(v["traces"]),
                "float_args_seen": sorted(list(x) for x in v["float_args"])} for k, v in compiled.items()}
    py = {k: {"writes": sorted(v["writes"]), "traces": sorted(v["traces"])} for k, v in py_state_ops.items()}
    return {"compiled": comp, "python_state_ops": py, "paths": paths}


# ---------------------------------------------------------------- coverage


def build_cov(src: str, objdir: str) -> list[str]:
    os.makedirs(objdir, exist_ok=True)
    obj = os.path.join(objdir, "quantity_openmp.o")
    c1 = ["gcc", *CFLAGS, "-I" + os.path.join(src, *INC_REL.split("/")), "-c", os.path.join(src, *C_REL.split("/")),
          "-o", obj]
    c2 = ["gcc", "-shared", "--coverage", obj, "-o", os.path.join(objdir, LIB)]
    for c in (c1, c2):
        subprocess.run(c, check=True)
    return [" ".join(["gcc", *CFLAGS, "-I<src>/" + INC_REL, "-c", "<src>/" + C_REL, "-o", "quantity_openmp.o"]),
            " ".join(["gcc", "-shared", "--coverage", "quantity_openmp.o", "-o", LIB])]


def _ctype(kind):
    return {"double": ctypes.c_double, "int64": ctypes.c_int64}[kind]


def _num(x):
    return float.fromhex(x) if isinstance(x, str) else float(x)


def run_calls(lib_path: str, calls: list[dict]) -> list[dict]:
    """Call each helper through ctypes; return every pointer argument after the call (doubles as hex) and the
    return value. Used by the coverage child process, and usable as the C side of a bitwise check."""
    lib = ctypes.CDLL(lib_path)
    out = []
    for c in calls:
        sig = SIGS[c["helper"]]
        fn = getattr(lib, c["helper"])
        fn.restype = ctypes.c_int64
        cargs, bufs = [], {}
        for name, kind in sig:
            v = c["args"][name]
            if kind.endswith("*"):
                base = _ctype(kind[:-1])
                vals = [_num(x) for x in v] if base is ctypes.c_double else [int(x) for x in v]
                arr = (base * len(vals))(*vals)
                bufs[name] = arr
                cargs.append(arr)
            elif kind == "double":
                cargs.append(ctypes.c_double(_num(v)))
            else:
                cargs.append(ctypes.c_int64(int(v)))
        ret = fn(*cargs)
        res = {"helper": c["helper"], "return": int(ret)}
        for name, arr in bufs.items():
            res[name] = [float(x).hex() if isinstance(x, float) else int(x) for x in arr]
        out.append(res)
    return out


def gcov_json(src: str, objdir: str) -> dict:
    r = subprocess.run(["gcov", "--json-format", "--stdout", "--branch-probabilities", "--branch-counts",
                        "-o", objdir, os.path.join(src, *C_REL.split("/"))], capture_output=True, text=True,
                       check=True, cwd=objdir)
    docs = [json.loads(ln) for ln in r.stdout.splitlines() if ln.strip().startswith("{")]
    for d in docs:
        for f in d["files"]:
            if f["file"].endswith("quantity_openmp.c"):
                return f
    raise SystemExit("gcov gave no record for quantity_openmp.c")


def per_helper(gfile: dict, helpers: list[str]) -> dict:
    funcs = {f["name"]: f for f in gfile["functions"]}
    out = {}
    for h in helpers:
        f = funcs.get(h)
        if f is None:
            out[h] = None
            continue
        lo, hi = f["start_line"], f["end_line"]
        lines = [ln for ln in gfile["lines"] if lo <= ln["line_number"] <= hi]
        arcs = [(ln["line_number"], b["count"]) for ln in lines for b in ln.get("branches", [])]
        out[h] = {"start_line": lo, "end_line": hi, "executions": f["execution_count"],
                  "lines_instrumented": len(lines), "lines_executed": sum(ln["count"] > 0 for ln in lines),
                  "lines_not_executed": [ln["line_number"] for ln in lines if ln["count"] == 0],
                  "branch_arcs": len(arcs), "branch_arcs_taken": sum(c > 0 for _l, c in arcs),
                  "branch_lines": sorted({ln for ln, _c in arcs}),
                  "branch_arcs_not_taken_at": sorted({ln for ln, c in arcs if c == 0})}
    return out


def cover(src: str, objdir: str, inputs_path: str) -> dict:
    for p in glob.glob(os.path.join(objdir, "*.gcda")):
        os.remove(p)
    with open(inputs_path) as fh:
        calls = json.load(fh)["calls"]
    with tempfile.TemporaryDirectory() as td:
        outp = os.path.join(td, "out.json")
        subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "_run", "--lib", os.path.join(objdir, LIB),
                        "--inputs", inputs_path, "--out", outp], check=True)
        with open(outp) as fh:
            outputs = json.load(fh)
    helpers = sorted({c["helper"] for c in calls})
    return {"helpers_called": helpers, "per_helper": per_helper(gcov_json(src, objdir), sorted(SIGS)),
            "outputs_sha256": sha256_bytes(json.dumps(outputs, sort_keys=True).encode())}


# ---------------------------------------------------------------- build / render


def build(src: str, objdir: str, tdir: str, demo_inputs: str) -> dict:
    ctext, pyx = read(src, C_REL).decode(), read(src, PYX_REL).decode()
    ranges, wrappers = c_function_ranges(ctext), pyx_wrappers(pyx)
    ts = summarise_traces(load_traces(tdir))
    cmds = build_cov(src, objdir)
    cov = cover(src, objdir, demo_inputs)
    gcc = subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    helpers = []
    for py_name, info in sorted(ts["compiled"].items()):
        w = wrappers.get(py_name, {"line": None, "calls": [], "call_line": None})
        for cname in w["calls"]:
            lo, hi = ranges.get(cname, (None, None))
            pc = cov["per_helper"].get(cname) or {}
            helpers.append({
                "python_function": py_name, "module": info["module"],
                "pyx": f"{PYX_REL}:{w['line']}", "pyx_call": f"{PYX_REL}:{w['call_line']}",
                "c_helper": cname, "c_source": f"{C_REL}:{lo}-{hi}" if lo else None,
                "called_from": info["called_from"], "traces": info["traces"], "writes": info["writes"],
                "writes_state": info["writes_state"], "float_args_seen": info["float_args_seen"],
                "branch_arcs": pc.get("branch_arcs"), "branch_lines": pc.get("branch_lines"),
                "lines_instrumented": pc.get("lines_instrumented")})
    me = open(os.path.abspath(__file__), "rb").read()
    with open(demo_inputs, "rb") as fh:
        demo_bytes = fh.read()
    return {"schema": SCHEMA, "record_commit": RECORD_COMMIT, "builder_sha256": sha256_bytes(me),
            "sources": {C_REL: sha256_bytes(read(src, C_REL)), PYX_REL: sha256_bytes(read(src, PYX_REL))},
            "coverage_build": {"compiler": gcc, "commands": cmds},
            "helpers": helpers,
            "python_state_ops": ts["python_state_ops"],
            "paths": ts["paths"],
            "demo_coverage": {"inputs": os.path.basename(demo_inputs), "inputs_sha256": sha256_bytes(demo_bytes),
                              **cov}}


def dumps(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def render_md(doc: dict) -> str:
    L = ["# HELPERS_R7: the C helpers of anuga's generic RK2/RK3 step, their branches, and the coverage tool", "",
         "Generated by `helpers_r7.py build`; `helpers_r7.py --check` re-renders this file. PREREG_R7.md, "
         "compiled-grades entry, items 1(ii) and 1(v). Upstream record id (anuga_core) `" + doc["record_commit"]
         + "`. "
         "No coefficient, order or grade is computed here; the demo input set below is a tooling demonstration, "
         "not the probed inputs.", "",
         "## Compiled functions the shipped step calls (from the traces in `traces/`)", "",
         "| Python entry (Cython) | C helper | C source at the record commit | called from | writes | writes the "
         "state | gcov branch arcs (lines) |", "|---|---|---|---|---|---|---|"]
    for h in doc["helpers"]:
        L.append(f"| `{h['python_function']}` ({h['pyx']}, C call at {h['pyx_call'].rsplit(':', 1)[1]}) | "
                 f"`{h['c_helper']}` | {h['c_source']} | " + "; ".join(h["called_from"]) + " | "
                 + ", ".join(h["writes"] or ["(none tracked)"]) + f" | {'yes' if h['writes_state'] else 'no'} | "
                 f"{h['branch_arcs']} (lines " + ", ".join(str(x) for x in h["branch_lines"] or []) + ") |")
    L += ["", "\"writes\" lists the tracked arrays (per quantity: centroid_values = the state, centroid_backup_values, "
          "explicit_update, semi_implicit_update, vertex_values, edge_values, boundary_values) whose bytes changed "
          "during the call in at least one trace. A write that stores the bytes already there is invisible to the "
          "tracer; trace completeness (item (iv)) is the replay check's job, not this list's.", "",
          "## Python-level operations on the state (item (v))", ""]
    if doc["python_state_ops"]:
        for site, v in sorted(doc["python_state_ops"].items()):
            L.append(f"- `{site}` writes " + ", ".join(v["writes"]) + " in " + ", ".join(v["traces"]))
    else:
        L.append("- none")
    L += ["", "Any other Python line that changed a tracked array (e.g. `extrapolate_first_order` writing vertex/edge "
          "values, or our own `compute_fluxes` writing explicit_update) is in the per-trace sequences below; none "
          "of them writes centroid_values.", "",
          "## Coverage tool demo (one small doubles input set)", "",
          f"Input set `{doc['demo_coverage']['inputs']}` (sha256 `{doc['demo_coverage']['inputs_sha256']}`), helpers "
          "called: " + ", ".join(f"`{h}`" for h in doc["demo_coverage"]["helpers_called"]) + ". Built with: "
          + "; ".join(f"`{c}`" for c in doc["coverage_build"]["commands"]) + f" ({doc['coverage_build']['compiler']}).",
          "", "| C helper | lines | executed | not executed | branch arcs | taken | arcs not taken at line |",
          "|---|---|---|---|---|---|---|"]
    for h, c in sorted(doc["demo_coverage"]["per_helper"].items()):
        if c is None:
            continue
        L.append(f"| `{h}` ({c['start_line']}-{c['end_line']}) | {c['lines_instrumented']} | {c['lines_executed']} | "
                 + (", ".join(str(x) for x in c["lines_not_executed"]) or "-") + f" | {c['branch_arcs']} | "
                 f"{c['branch_arcs_taken']} | " + (", ".join(str(x) for x in c["branch_arcs_not_taken_at"]) or "-")
                 + " |")
    L += ["", "## Call sequences per trace", ""]
    for tname, p in sorted(doc["paths"].items()):
        L += [f"### `{tname}` (method {p['method']}, order {p['order']})", "", "```"] + p["sequence"] + ["```", ""]
    return "\n".join(L) + "\n"


def check(a) -> int:
    with open(a.out_json) as fh:
        doc = json.load(fh)
    ok = True
    if open(a.out_md).read() != render_md(doc):
        print("FAIL: the MD is not the render of the JSON")
        ok = False
    ts = summarise_traces(load_traces(a.traces))
    if sorted({h["python_function"] for h in doc["helpers"]}) != sorted(ts["compiled"]):
        print("FAIL: the helper list differs from the committed traces")
        ok = False
    if doc["python_state_ops"] != ts["python_state_ops"] or doc["paths"] != ts["paths"]:
        print("FAIL: python_state_ops / paths differ from the committed traces")
        ok = False
    if a.src and a.objdir:
        fresh = build(a.src, a.objdir, a.traces, a.demo_inputs)
        if dumps(fresh) != dumps(doc):
            print("FAIL: a fresh build differs from the committed JSON")
            ok = False
        else:
            print("fresh build equals the committed JSON")
    else:
        print("no --src/--objdir: checked the render and the traces only")
    print("OK" if ok else "CHECK FAILED")
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=["build", "build-cov", "cover", "_run"])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--src", help="anuga_core checkout at the record commit")
    ap.add_argument("--objdir", help="coverage build directory")
    ap.add_argument("--traces", default=TRACES)
    ap.add_argument("--inputs", help="input-set JSON for cover/_run")
    ap.add_argument("--demo-inputs", default=DEMO_INPUTS)
    ap.add_argument("--lib")
    ap.add_argument("--out")
    ap.add_argument("--out-json", default=OUT_JSON)
    ap.add_argument("--out-md", default=OUT_MD)
    a = ap.parse_args(argv)
    if a.check:
        return check(a)
    if a.cmd == "_run":
        with open(a.inputs) as fh:
            res = run_calls(a.lib, json.load(fh)["calls"])
        with open(a.out, "w") as fh:
            json.dump(res, fh, indent=1)
        return 0
    if a.cmd == "build-cov":
        print("\n".join(build_cov(a.src, a.objdir)))
        return 0
    if a.cmd == "cover":
        print(dumps(cover(a.src, a.objdir, a.inputs)))
        return 0
    if a.cmd == "build":
        doc = build(a.src, a.objdir, a.traces, a.demo_inputs)
        with open(a.out_json, "w") as fh:
            fh.write(dumps(doc))
        with open(a.out_md, "w") as fh:
            fh.write(render_md(doc))
        print(f"{len(doc['helpers'])} helpers; python state ops {sorted(doc['python_state_ops'])}")
        return 0
    ap.error("give a command or --check")
    return 2


if __name__ == "__main__":
    sys.exit(main())

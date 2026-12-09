"""Entry item 1(i): bitwise comparison harness and seeded-fault generator, demonstrated on a toy helper only.

- `compare(reference, candidate, inputs)`: runs both callables on independent copies of every input set and compares,
  bit for bit, the return value and every array argument afterwards (the helpers write through pointers). Doubles are
  compared by their 8 IEEE bytes, so 0.0 vs -0.0 and different NaN payloads count as differences. A candidate that
  raises fails.
- `CFunction(lib_path, name, signature)`: a C function from a shared object as such a callable (ctypes), so the
  reference can be the shipped or a rebuilt C helper; `py_function(source, name)`: a Python candidate from source.
- `mutants(source)`: for the Python source of one helper, one mutant per fault kind, each a separate source text:
    sign         the first binary + or - in an arithmetic expression flips (an augmented += / -= counts too);
    index        the first subscript whose index is a plain name k becomes k - 1 (in Python k - 1 at k = 0 reads the
                 last element instead of raising, so the fault changes values rather than crashing);
    coefficient  the first float or int literal inside an arithmetic expression c becomes c + 1; if there is none,
                 the left operand of the first multiplication x becomes (x + 1.0).
  `mutants(source, every_site=True)` gives one mutant per site of each kind instead of the first only.
  A kind with no site in the source is reported as such (the prereg rule then has no mutant for that kind; say so).

The demo (`demo` command) uses ONLY the toy axpy below (C and Python); it does not read any anuga code. Writes
MUTATION_DEMO_R7.{json,md}; `--check` re-runs it and compares (needs gcc).
"""
from __future__ import annotations

import argparse
import ast
import copy
import ctypes
import hashlib
import json
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(HERE, "MUTATION_DEMO_R7.json")
OUT_MD = os.path.join(HERE, "MUTATION_DEMO_R7.md")
SCHEMA = "anuga-ct-mutation-demo-r7/1"
KINDS = ("sign", "index", "coefficient")

TOY_C = """#include <stdint.h>
int64_t toy_axpy(int64_t n, double a, const double* x, double* y) {
  for (int64_t k = 0; k < n; k++) {
    y[k] = a * x[k] + y[k];
  }
  return 0;
}
"""
TOY_PY = """def toy_axpy(n, a, x, y):
    for k in range(n):
        y[k] = a * x[k] + y[k]
    return 0
"""
# An equivalent rewrite (IEEE addition is commutative), which must PASS: the check is not failing everything.
TOY_PY_EQUIV = """def toy_axpy(n, a, x, y):
    for k in range(n):
        y[k] = y[k] + a * x[k]
    return 0
"""
TOY_SIG = [("n", "int64"), ("a", "double"), ("x", "double*"), ("y", "double*")]
TOY_CFLAGS = ["-O2", "-ffp-contract=off", "-fPIC", "-shared"]
# Demo inputs: values whose products and sums round (0.1, 1/3, 1e16 + small), signs, a zero and a negative zero.
TOY_INPUTS = [
    {"n": 4, "a": 0.1, "x": [1.0, -2.5, 3.0, 1e16], "y": [0.2, 0.0, -0.3, 1.0]},
    {"n": 5, "a": -1.0 / 3.0, "x": [3.0, 0.1, -0.0, 7.0, 2.0 ** -30], "y": [1.0, 1.0, -0.0, -2.0, 1e-300]},
    {"n": 3, "a": 2.5, "x": [0.5, -0.25, 1e308 / 4], "y": [-1.25, 0.625, -1e308]},
]


# ---------------------------------------------------------------- callables


def _bits(v) -> str:
    if isinstance(v, float):
        return struct.pack("<d", v).hex()
    return repr(v)


class CFunction:
    """A C function from a shared object, called with a dict of arguments; arrays are written back into the dict."""

    def __init__(self, lib_path: str, name: str, signature: list[tuple[str, str]]):
        self.fn = getattr(ctypes.CDLL(lib_path), name)
        self.fn.restype = ctypes.c_int64
        self.sig = signature

    def __call__(self, args: dict):
        cargs, bufs = [], {}
        for name, kind in self.sig:
            v = args[name]
            if kind == "double*":
                arr = (ctypes.c_double * len(v))(*[float(x) for x in v])
                bufs[name] = arr
                cargs.append(arr)
            elif kind == "int64*":
                arr = (ctypes.c_int64 * len(v))(*[int(x) for x in v])
                bufs[name] = arr
                cargs.append(arr)
            elif kind == "double":
                cargs.append(ctypes.c_double(float(v)))
            elif kind == "int64":
                cargs.append(ctypes.c_int64(int(v)))
            else:
                raise ValueError(kind)
        ret = self.fn(*cargs)
        for name, arr in bufs.items():
            args[name][:] = list(arr)
        return int(ret)


def py_function(source: str, name: str, signature: list[tuple[str, str]]):
    ns: dict = {}
    exec(compile(source, f"<candidate {name}>", "exec"), ns)  # noqa: S102 - our own toy or mutant source
    f = ns[name]

    def call(args: dict):
        return f(*[args[n] for n, _k in signature])
    return call


def compare(reference, candidate, inputs: list[dict]) -> dict:
    """PASS iff, on every input set, return value and every argument afterwards are bitwise equal."""
    for i, inp in enumerate(inputs):
        ra, ca = copy.deepcopy(inp), copy.deepcopy(inp)
        rr = reference(ra)
        try:
            cr = candidate(ca)
        except Exception as e:  # a raising candidate is a failed check
            return {"verdict": "FAIL", "input": i, "why": f"candidate raised {type(e).__name__}: {e}"}
        if _bits(rr) != _bits(cr):
            return {"verdict": "FAIL", "input": i, "why": f"return {rr!r} vs {cr!r}"}
        for k in inp:
            rv, cv = ra[k], ca[k]
            if isinstance(rv, list):
                if len(rv) != len(cv):
                    return {"verdict": "FAIL", "input": i, "why": f"{k}: length {len(rv)} vs {len(cv)}"}
                for j, (x, y) in enumerate(zip(rv, cv)):
                    if _bits(float(x)) != _bits(float(y)):
                        return {"verdict": "FAIL", "input": i,
                                "why": f"{k}[{j}]: {float(x).hex()} vs {float(y).hex()}"}
    return {"verdict": "PASS", "inputs": len(inputs)}


# ---------------------------------------------------------------- seeded faults


def _arith_parent_map(tree):
    parents = {}
    for node in ast.walk(tree):
        for ch in ast.iter_child_nodes(node):
            parents[ch] = node
    return parents


def _in_arith(node, parents) -> bool:
    """Inside a BinOp / AugAssign value, and not inside a subscript index or a call (range(n), etc.)."""
    p, seen_arith = parents.get(node), False
    child = node
    while p is not None:
        if isinstance(p, ast.Subscript) and child is p.slice:
            return False
        if isinstance(p, ast.Call):
            return False
        if isinstance(p, (ast.BinOp, ast.AugAssign, ast.UnaryOp)):
            seen_arith = True
        child, p = p, parents.get(p)
    return seen_arith


def _order(nodes):
    return sorted(nodes, key=lambda n: (n.lineno, n.col_offset))


def _sites(tree) -> dict[str, list]:
    parents = _arith_parent_map(tree)
    sign = [n for n in ast.walk(tree)
            if (isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)) and not _in_index(n, parents))
            or (isinstance(n, ast.AugAssign) and isinstance(n.op, (ast.Add, ast.Sub)))]
    index = [n for n in ast.walk(tree) if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Name)]
    const = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value) in (int, float)
             and _in_arith(n, parents)]
    mult = [n for n in ast.walk(tree) if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult)]
    return {"sign": _order(sign), "index": _order(index), "coefficient": _order(const) or _order(mult)}


def _in_index(node, parents) -> bool:
    child, p = node, parents.get(node)
    while p is not None:
        if isinstance(p, ast.Subscript) and child is p.slice:
            return True
        if isinstance(p, ast.Call):
            return True
        child, p = p, parents.get(p)
    return False


def _apply(source: str, kind: str, site: int) -> tuple[str, str]:
    tree = ast.parse(source)
    node = _sites(tree)[kind][site]
    before = ast.unparse(node)
    if kind == "sign":
        node.op = ast.Sub() if isinstance(node.op, ast.Add) else ast.Add()
    elif kind == "index":
        node.slice = ast.BinOp(left=node.slice, op=ast.Sub(), right=ast.Constant(1))
    elif isinstance(node, ast.Constant):
        node.value = node.value + 1
    else:
        node.left = ast.BinOp(left=node.left, op=ast.Add(), right=ast.Constant(1.0))
    after = ast.unparse(node)
    if kind == "index":
        after += " (store)" if isinstance(node.ctx, ast.Store) else " (load)"
    ast.fix_missing_locations(tree)
    return ast.unparse(tree) + "\n", f"line {node.lineno}: {before} -> {after}"


def mutants(source: str, every_site: bool = False) -> list[dict]:
    sites = _sites(ast.parse(source))
    out = []
    for kind in KINDS:
        n = len(sites[kind])
        if n == 0:
            out.append({"kind": kind, "site": None, "source": None, "change": "no site of this kind"})
            continue
        for s in (range(n) if every_site else [0]):
            src, change = _apply(source, kind, s)
            out.append({"kind": kind, "site": s, "source": src, "change": change})
    return out


# ---------------------------------------------------------------- toy demo


def build_toy(workdir: str) -> str:
    c = os.path.join(workdir, "toy_axpy.c")
    lib = os.path.join(workdir, "libtoy_axpy.so")
    with open(c, "w") as fh:
        fh.write(TOY_C)
    subprocess.run(["gcc", *TOY_CFLAGS, c, "-o", lib], check=True)
    return lib


def demo(every_site: bool = True) -> dict:
    with tempfile.TemporaryDirectory() as td:
        ref = CFunction(build_toy(td), "toy_axpy", TOY_SIG)
        rows = [{"candidate": "toy_axpy (faithful Python)", "kind": None, "change": None,
                 **compare(ref, py_function(TOY_PY, "toy_axpy", TOY_SIG), TOY_INPUTS)},
                {"candidate": "toy_axpy (equivalent rewrite y[k] + a * x[k])", "kind": None, "change": None,
                 **compare(ref, py_function(TOY_PY_EQUIV, "toy_axpy", TOY_SIG), TOY_INPUTS)}]
        for m in mutants(TOY_PY, every_site=every_site):
            if m["source"] is None:
                rows.append({"candidate": f"mutant {m['kind']}", "kind": m["kind"], "change": m["change"],
                             "verdict": "NO MUTANT"})
                continue
            res = compare(ref, py_function(m["source"], "toy_axpy", TOY_SIG), TOY_INPUTS)
            rows.append({"candidate": f"mutant {m['kind']} #{m['site']}", "kind": m["kind"], "change": m["change"],
                         "mutant_source": m["source"], **res})
    gcc = subprocess.run(["gcc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    me = open(os.path.abspath(__file__), "rb").read()
    faithful_pass = all(r["verdict"] == "PASS" for r in rows if r["kind"] is None)
    all_mutants_fail = all(r["verdict"] == "FAIL" for r in rows if r["kind"] is not None)
    return {"schema": SCHEMA, "builder_sha256": hashlib.sha256(me).hexdigest(), "compiler": gcc,
            "toy_c": TOY_C, "toy_py": TOY_PY, "toy_py_equivalent": TOY_PY_EQUIV, "cflags": TOY_CFLAGS,
            "inputs": [{k: (v if not isinstance(v, list) else [float(x).hex() for x in v]) if k != "a"
                        else float(v).hex() for k, v in inp.items()} for inp in TOY_INPUTS],
            "rows": rows, "faithful_passes": faithful_pass, "every_mutant_fails": all_mutants_fail}


def dumps(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def render_md(doc: dict) -> str:
    L = ["# MUTATION_DEMO_R7: the bitwise harness and seeded faults on a toy helper", "",
         "Generated by `mutation_harness.py demo`; `--check` re-runs it. PREREG_R7.md, compiled-grades entry, item "
         "1(i). Toy only: no anuga code is read or transcribed here.", "",
         f"Reference: the C toy below, built with `gcc {' '.join(doc['cflags'])}` ({doc['compiler']}). Candidate: the "
         "Python toy and its mutants (one per site of each fault kind). Inputs: "
         f"{len(doc['inputs'])} sets (doubles in the JSON as hex).", "",
         "```c", doc["toy_c"].rstrip(), "```", "", "```python", doc["toy_py"].rstrip(), "```", "",
         "| candidate | fault | verdict | first difference |", "|---|---|---|---|"]
    for r in doc["rows"]:
        why = r.get("why") or (f"all {r['inputs']} input sets bitwise equal" if r["verdict"] == "PASS" else "")
        L.append(f"| {r['candidate']} | {('`' + r['change'] + '`') if r['change'] else '-'} | {r['verdict']} | "
                 f"{why} |")
    L += ["", f"Faithful candidates (the toy and its equivalent rewrite) pass: **{doc['faithful_passes']}**. Every "
          "mutant fails: "
          f"**{doc['every_mutant_fails']}**.", ""]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=["demo"])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "demo":
        doc = demo()
        with open(OUT_JSON, "w") as fh:
            fh.write(dumps(doc))
        with open(OUT_MD, "w") as fh:
            fh.write(render_md(doc))
        print(f"faithful passes: {doc['faithful_passes']}; every mutant fails: {doc['every_mutant_fails']}; "
              f"rows {len(doc['rows'])}")
        return 0 if doc["faithful_passes"] and doc["every_mutant_fails"] else 1
    if a.check:
        with open(OUT_JSON) as fh:
            doc = json.load(fh)
        ok = open(OUT_MD).read() == render_md(doc)
        if not ok:
            print("FAIL: the MD is not the render of the JSON")
        fresh = demo()
        # the compiler banner may differ between machines (CI); every row, input and verdict must not
        if dumps({**fresh, "compiler": None}) != dumps({**doc, "compiler": None}):
            print("FAIL: a fresh demo differs from the committed JSON")
            ok = False
        print("OK" if ok else "CHECK FAILED")
        return 0 if ok else 1
    ap.error("give demo or --check")
    return 2


if __name__ == "__main__":
    sys.exit(main())

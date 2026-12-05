"""s13.5 (iii) mutant generator: AST edits on COPIES of real step code, keys computed statically (keys.py), never by
running a mutant. Usage: uv run python mutate.py PYGIMLI_SRC MOOSE_SRC OUTDIR   (writes OUTDIR/<id>.py, the mutated
copies, which are not committed: third-party code) and prints nothing; mutants.json (committed) is written next to
this file with every mutant, its edit, its map(s), the sha256 of its source and its key.

Bases (copied, then parsed and unparsed with ast so base and mutants go through the same printer):
* pyGIMLi: class RungeKutta of pygimli/solver/solver.py at 70fbea8f (sha256 74eada56...), prefixed with
  `import numpy as np` and `from copy import deepcopy`. Maps: step() with order 1, 3, 4 (order 5's loop over class
  tables is not mutated: the static reader does not unroll loops).
* moose: compute_gold_values.py at 3ecc5d2d (sha256 f5e3c207...) up to the ssprk33 table (the float gold-value
  loop after it is dropped). Maps: solveStep on ssprk11, ssprk22, ssprk33.

Operators (every site enumerated, no sampling):
* M1 coefficient: (a) every numeric literal v of a stage statement (pyGIMLi: the statements of the order's branch;
  moose: the entries of a table's a, b, c) becomes the double nearest v + 1/7, written as its repr; (b) every
  quotient of two literals p / q becomes p / (q - 1) (the brief's 1/6 -> 1/5), skipped where q - 1 = 0.
* M2 time argument: t + c h -> t (pyGIMLi: `self.time + X` in an explicitRHS time argument -> `self.time`; moose:
  `t_old + self.c[i] * dt` -> `t_old`, one code edit run on the three tables).
* M3 swap two consecutive statements: pyGIMLi, consecutive statements of the order's branch; moose, the two
  statements of solveStep's i loop (one code edit, three tables). A swap whose key reader meets a name used before
  its definition is INVALID (counted, never detected). Swaps of solveStep's top-level statements are not generated
  (their key needs the loop semantics the reader does not model).
* M4 delete one additive term: pyGIMLi, one operand of a maximal +/- chain in a stage statement (time arguments
  excluded, M2's job); moose, one nonzero entry of a (an alpha term) or b (a beta term) set to 0.0.
The list is shuffled with random.Random('20261204:mut3') and numbered M001...; every mutant is run (the seed fixes
the ids, there is no draw)."""
from __future__ import annotations

import ast
import copy
import hashlib
import json
import os
import random
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import keys as K  # noqa: E402

SEED = "20261204:mut3"
PYG_FILE = "pygimli/solver/solver.py"
PYG_COMMIT = "70fbea8fa9422657524123203b232416d6af2627"   # the record commit (third-party, not ours)
MOOSE_COMMIT = "3ecc5d2d590b53bdb3087a2c599fed762e918e66"
PYG_SHA = "74eada56517239d8ed3a5a2ed2091d404489bc366d2ecb2ab00811fd54477113"
MOOSE_FILE = "test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py"
MOOSE_SHA = "f5e3c20785274d50bc329e2cbfdd04bcea8c09fad91350ef45db5cf30dd8fc7d"
PYG_ORDERS = (1, 3, 4)
TABLES = ("ssprk11", "ssprk22", "ssprk33")


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def base_pygimli(src_root):
    raw = open(os.path.join(src_root, PYG_FILE), "rb").read()
    assert _sha(raw) == PYG_SHA, "pyGIMLi solver.py is not the pinned file"
    tree = ast.parse(raw.decode())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "RungeKutta")
    mod = ast.parse("import numpy as np\nfrom copy import deepcopy\n")
    mod.body.append(cls)
    return mod


def base_moose(src_root):
    raw = open(os.path.join(src_root, MOOSE_FILE), "rb").read()
    assert _sha(raw) == MOOSE_SHA, "moose compute_gold_values.py is not the pinned file"
    tree = ast.parse(raw.decode())
    end = next(i for i, n in enumerate(tree.body) if isinstance(n, ast.Assign) and
               ast.unparse(n.targets[0]) == "ssprk33")
    tree.body = tree.body[:end + 1]
    return tree


def _plus_seventh(v):
    return float(Fraction(v) + Fraction(1, 7))


class _Sites(ast.NodeVisitor):
    """Collects nodes by role inside a list of statements (pyGIMLi branch)."""

    def __init__(self):
        self.consts, self.quots, self.timeargs, self.chains = [], [], [], []
        self._in_time = 0

    def visit_Call(self, n):
        if ast.unparse(n.func) == "self.solver.explicitRHS" and len(n.args) == 2:
            self.visit(n.func)
            self.visit(n.args[0])
            self.timeargs.append(n)
            self._in_time += 1
            self.visit(n.args[1])
            self._in_time -= 1
        else:
            self.generic_visit(n)

    def visit_Constant(self, n):
        if K._num(n.value):
            self.consts.append(n)

    def visit_BinOp(self, n):
        if isinstance(n.op, ast.Div) and K._pyconst(n.left) is not None and isinstance(n.right, ast.Constant) \
                and K._num(n.right.value):
            self.quots.append(n)
        self.generic_visit(n)


def _chains(stmts):
    """Maximal +/- chains outside time arguments: (top node, [(sign, term)])."""
    out = []

    def flat(n, sign, acc):
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)):
            flat(n.left, sign, acc)
            flat(n.right, sign if isinstance(n.op, ast.Add) else -sign, acc)
        else:
            acc.append((sign, n))

    def walk(n, top_ok):
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "self.solver.explicitRHS" and len(n.args) == 2:
            walk(n.args[0], True)
            return
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)):
            if top_ok:
                acc = []
                flat(n, 1, acc)
                out.append((n, acc))
                for _, t in acc:
                    walk(t, True)
                return
        for ch in ast.iter_child_nodes(n):
            walk(ch, not (isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub))))
    for st in stmts:
        walk(st, True)
    return out


def _rebuild(terms):
    expr = None
    for sign, t in terms:
        t = copy.deepcopy(t)
        if expr is None:
            expr = t if sign > 0 else ast.UnaryOp(ast.USub(), t)
        else:
            expr = ast.BinOp(expr, ast.Add() if sign > 0 else ast.Sub(), t)
    return expr


def _replace(tree, target, new):
    """A deep copy of tree with the node at target's position replaced by new (found by identity in a parallel
    walk)."""
    t2 = copy.deepcopy(tree)
    pairs = zip(ast.walk(tree), ast.walk(t2))
    mp = {id(a): b for a, b in pairs}
    tgt = mp[id(target)]
    for parent in ast.walk(t2):
        for field, val in ast.iter_fields(parent):
            if val is tgt:
                setattr(parent, field, new)
                return t2
            if isinstance(val, list):
                for i, x in enumerate(val):
                    if x is tgt:
                        val[i] = new
                        return t2
    raise RuntimeError("target not found")


def _swap(tree, body_owner_path, i):
    t2 = copy.deepcopy(tree)
    body = body_owner_path(t2)
    body[i], body[i + 1] = body[i + 1], body[i]
    return t2


def _const(v):
    return ast.Constant(v)


def pygimli_mutants(base):
    out = []
    for order in PYG_ORDERS:
        branch = K.order_branch(base, order)
        sites = _Sites()
        for st in branch:
            sites.visit(st)
        for n in sites.consts:
            out.append(("M1", f"order={order}", n.lineno, f"literal {n.value!r} -> {_plus_seventh(n.value)!r}",
                        _replace(base, n, _const(_plus_seventh(n.value)))))
        for n in sites.quots:
            q = n.right.value
            if q - 1 == 0:
                continue
            new = ast.BinOp(copy.deepcopy(n.left), ast.Div(), _const(type(q)(q - 1)))
            out.append(("M1", f"order={order}", n.lineno, f"{ast.unparse(n)} -> {ast.unparse(new)}",
                        _replace(base, n, new)))
        for call in sites.timeargs:
            ta = call.args[1]
            if isinstance(ta, ast.BinOp) and isinstance(ta.op, ast.Add) and ast.unparse(ta.left) == "self.time":
                out.append(("M2", f"order={order}", ta.lineno, f"{ast.unparse(ta)} -> self.time",
                            _replace(base, ta, ast.parse("self.time", mode="eval").body)))
        for i in range(len(branch) - 1):
            def path(t, order=order):
                return K.order_branch(t, order)
            out.append(("M3", f"order={order}", branch[i].lineno,
                        f"swap statements at lines {branch[i].lineno} and {branch[i + 1].lineno}",
                        _swap(base, path, i)))
        for top, terms in _chains(branch):
            for d in range(len(terms)):
                rest = terms[:d] + terms[d + 1:]
                new = _rebuild(rest)
                out.append(("M4", f"order={order}", top.lineno,
                            f"delete term {'+' if terms[d][0] > 0 else '-'}{ast.unparse(terms[d][1])} of "
                            f"{ast.unparse(top)}", _replace(base, top, new)))
    return [{"base": "pyGIMLi", "operator": op, "maps": [m], "line_in_base_copy": ln, "edit": e, "tree": t}
            for op, m, ln, e, t in out]


def moose_mutants(base):
    out = []
    for name in TABLES:
        call = K._table_call(base, name)
        arr, b, c = call.args[1], call.args[2], call.args[3]
        entries = [("a", e) for row in arr.args[0].elts for e in row.elts] + [("b", e) for e in b.elts] + \
                  [("c", e) for e in c.elts]
        for role, e in entries:
            for n in ast.walk(e):
                if isinstance(n, ast.Constant) and K._num(n.value):
                    out.append(("M1", [name], f"{name} {role} literal {n.value!r} -> {_plus_seventh(n.value)!r}",
                                _replace(base, n, _const(_plus_seventh(n.value))), n.lineno))
            if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Div) and isinstance(e.right, ast.Constant) \
                    and e.right.value - 1 != 0:
                new = ast.BinOp(copy.deepcopy(e.left), ast.Div(), _const(type(e.right.value)(e.right.value - 1)))
                out.append(("M1", [name], f"{name} {role} {ast.unparse(e)} -> {ast.unparse(new)}",
                            _replace(base, e, new), e.lineno))
            if role in ("a", "b") and K._lit(e) != 0:
                out.append(("M4", [name], f"{name} {role} entry {ast.unparse(e)} -> 0.0 (term deleted)",
                            _replace(base, e, _const(0.0)), e.lineno))
    cls = next(n for n in base.body if isinstance(n, ast.ClassDef) and n.name == "SSPRK")
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "solveStep")
    tcall = next(n for n in ast.walk(fn) if isinstance(n, ast.Call) and ast.unparse(n.func) == "f")
    out.append(("M2", list(TABLES), f"{ast.unparse(tcall.args[1])} -> t_old",
                _replace(base, tcall.args[1], ast.parse("t_old", mode="eval").body), tcall.lineno))

    def loop_body(t):
        c2 = next(n for n in t.body if isinstance(n, ast.ClassDef) and n.name == "SSPRK")
        f2 = next(n for n in c2.body if isinstance(n, ast.FunctionDef) and n.name == "solveStep")
        return f2.body[2].body
    out.append(("M3", list(TABLES), "swap the two statements of solveStep's i loop", _swap(base, loop_body, 0),
                loop_body(base)[0].lineno))
    return [{"base": "moose", "operator": op, "maps": m, "line_in_base_copy": ln, "edit": e, "tree": t}
            for op, m, e, t, ln in out]


def key_for(base, src, m):
    try:
        if base == "pyGIMLi":
            return K.key_pygimli(src, int(m.split("=")[1]))
        return K.key_moose(src, m)
    except K.Invalid as e:
        return {"verdict": "INVALID", "reason": str(e)}
    except K.HDependent as e:
        return {"verdict": "REJECTED", "class": "h-dependent coefficients", "reason": str(e)}
    except K.NoKey as e:
        return {"verdict": "NO KEY", "reason": str(e)}


def generate(pyg_src, moose_src, outdir, json_path=os.path.join(HERE, "mutants.json")):
    os.makedirs(outdir, exist_ok=True)
    bases = {"pyGIMLi": base_pygimli(pyg_src), "moose": base_moose(moose_src)}
    muts = pygimli_mutants(bases["pyGIMLi"]) + moose_mutants(bases["moose"])
    muts.sort(key=lambda m: (m["base"], m["operator"], m["maps"], m["line_in_base_copy"], m["edit"]))
    random.Random(SEED).shuffle(muts)
    rows = []
    for name, tree in bases.items():
        src = ast.unparse(tree) + "\n"
        open(os.path.join(outdir, f"BASE_{name}.py"), "w").write(src)
        maps = [f"order={o}" for o in PYG_ORDERS] if name == "pyGIMLi" else list(TABLES)
        rows.append({"id": f"BASE_{name}", "base": name, "operator": "none", "maps": maps, "edit": "unmutated copy",
                     "sha256": _sha(src.encode()), "keys": {m: key_for(name, src, m) for m in maps}})
    for i, m in enumerate(muts, 1):
        src = ast.unparse(m["tree"]) + "\n"
        mid = f"M{i:03d}"
        open(os.path.join(outdir, f"{mid}.py"), "w").write(src)
        rows.append({"id": mid, "base": m["base"], "operator": m["operator"], "maps": m["maps"], "edit": m["edit"],
                     "line_in_base_copy": m["line_in_base_copy"], "sha256": _sha(src.encode()),
                     "keys": {mp: key_for(m["base"], src, mp) for mp in m["maps"]}})
    doc = {"seed": SEED, "sources": {"pyGIMLi": {"file": PYG_FILE, "sha256": PYG_SHA,
                                                 "commit": PYG_COMMIT},
                                     "moose": {"file": MOOSE_FILE, "sha256": MOOSE_SHA,
                                               "commit": MOOSE_COMMIT}},
           "generator": "benchmark/stepmap/mutants/mutate.py", "key_reader": "benchmark/stepmap/mutants/keys.py",
           "mutants": rows}
    with open(json_path, "w") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    return doc


if __name__ == "__main__":
    generate(*sys.argv[1:5])        # PYGIMLI_SRC MOOSE_SRC OUTDIR [JSON_PATH]

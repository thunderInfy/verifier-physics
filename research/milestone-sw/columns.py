"""Column projection and storage for the two pinned real solves. See COLUMNS.md."""
import ast
from itertools import product

from physverify.solvers.clawpack import vendored_source

MODULE = """
import numpy as np
num_eqn = 2
num_waves = 2
def shallow_roe_1D(q_l, q_r, aux_l, aux_r, problem_data): pass
def shallow_hll_1D(q_l, q_r, aux_l, aux_r, problem_data): pass
def shallow_fwave_1d(q_l, q_r, aux_l, aux_r, problem_data): pass
def shallow_exact_1D(q_l, q_r, aux_l, aux_r, problem_data): pass
"""
GUARD = """
if problem_data['efix']:
    raise NotImplementedError("Entropy fix has not been implemented.")
else: pass
"""
# One fixed block with a separate proof from its entry shapes (COLUMNS.md).
SPLIT = """
s_index = np.zeros((2, num_rp))
for m in range(num_eqn):
    for mw in range(num_waves):
        s_index[0,:] = s[mw,:]
        amdq[m,:] += np.min(s_index, axis=0) * wave[m,mw,:]
        apdq[m,:] += np.max(s_index, axis=0) * wave[m,mw,:]
"""
INPUTS = ("q_l", "q_r")
OUTPUTS = {"wave": (2, 2), "s": (2,), "amdq": (2,), "apdq": (2,)}


class Unsupported(ValueError):
    """Outside the proof's syntax or fixed path."""


class Violation(ValueError):
    """A specific structural obligation failed."""


def insist(condition, reason):
    if not condition:
        raise Unsupported(reason)


def exact(nodes, code, label):
    insist(list(map(ast.dump, nodes)) == list(map(ast.dump, ast.parse(code).body)), label)


def full(index):
    return isinstance(index, ast.Slice) and (index.lower, index.upper, index.step) == (None, None, None)


def dimension(node):
    match node:
        case ast.Name("num_eqn" | "num_waves"):
            return 2
        case ast.Constant(n) if type(n) is int and n in (2, 4):
            return n
    raise Unsupported("allocation size")


def rows(shape):
    # Omit the final, symbolic axis J. Even () has one row, the whole vector.
    return set(product(*map(range, shape)))


def straight_line(kind, body, ret):
    candidates = []  # HLL scratch row writes and reductions in evaluation order
    shapes = dict.fromkeys(INPUTS, (2,))
    ready = {name: rows(shape) for name, shape in shapes.items()}

    def select(node):
        match node:
            case ast.Name(name) if name in shapes:
                return name, shapes[name], rows(shapes[name])
            case ast.Subscript(ast.Name(name), ast.Tuple([*indices, last])) if name in shapes:
                match last:
                    case ast.Slice(None, None, ast.UnaryOp(ast.USub(), ast.Constant(1))):
                        raise Violation("column reversal")
                insist(full(last), "expected full column slice")
                shape = shapes[name]
                insist(len(indices) == len(shape), "rank")
                keep, selected = [], rows(shape)
                for axis, (index, size) in enumerate(zip(indices, shape, strict=True)):
                    if full(index):
                        keep.append(size)
                    elif isinstance(index, ast.Constant) and type(index.value) is int:
                        if not 0 <= index.value < size:
                            raise Violation("row outside array")
                        selected = {r for r in selected if r[axis] == index.value}
                    else:
                        raise Unsupported("row index")
                return name, tuple(keep), selected
        raise Unsupported(f"array reference {ast.unparse(node)}")

    def read(node):
        name, shape, selected = select(node)
        if missing := selected - ready[name]:
            raise Violation(f"uninitialized {name} {sorted(missing)}")
        return shape

    def value(node):
        # Every array carries J implicitly. Only scalar operands may broadcast.
        match node:
            case ast.Name("num_rp"):
                raise Violation("width in data")
            case ast.Constant(value=x) if type(x) in (float, int) and x in (0.5, 2):
                return None  # scalar, distinct from a vector
            case ast.Subscript(ast.Name("problem_data"), ast.Constant("grav")):
                return None
            case ast.Name() | ast.Subscript():
                return read(node)
            case ast.UnaryOp(ast.USub(), x) | ast.Call(ast.Attribute(ast.Name("np"), "sqrt"), [x], []):
                return value(x)
            case ast.BinOp(x, ast.Add() | ast.Sub() | ast.Mult() | ast.Div() | ast.Pow(), y):
                a, b = value(x), value(y)
                insist(a is None or b is None or a == b, "array broadcasting")
                return b if a is None else a
            case ast.Call(ast.Attribute(ast.Name("np"), "min" | "max" as op), [x],
                          [ast.keyword("axis", ast.Constant(axis))]) if type(axis) is int:
                shape = value(x)
                insist(shape is not None, "scalar reduction")
                if axis == len(shape):
                    raise Violation("column reduction")
                insist(axis == 0, "reduction axis")
                insist(isinstance(x, ast.Name) and x.id == "s_index" and shape == (4,), "candidates")
                candidates.append(op)
                return shape[1:]
        raise Unsupported(f"expression {ast.unparse(node)}")

    for stmt in body:
        match stmt:
            case ast.Assign([ast.Name(name)], rhs):
                reserved = ("num_rp", "num_eqn", "num_waves", "np", "range", "problem_data",
                            "aux_l", "aux_r", "m", "mw")
                insist(name not in shapes and name not in reserved, "rebinding")
                match rhs:
                    case ast.Call(ast.Attribute(ast.Name("np"), "empty" | "zeros" as op),
                                  [ast.Tuple([*dims, ast.Name("num_rp")])], []):
                        shape = tuple(map(dimension, dims))
                        ready[name] = rows(shape) if op == "zeros" else set()
                    case _:
                        # No persistent views or aliases, including aliases of scratch arrays.
                        shape = value(rhs)
                        insist(shape is not None and isinstance(rhs, (ast.BinOp, ast.UnaryOp, ast.Call)),
                               "expected fresh array")
                        ready[name] = rows(shape)
                shapes[name] = shape
            case ast.Assign([ast.Subscript() as target], rhs):
                name, shape, selected = select(target)
                if name in INPUTS:
                    raise Violation("input write")
                insist(all(not isinstance(n, ast.Name) or n.id != name for n in ast.walk(rhs)),
                       "self assignment")
                insist(value(rhs) == shape, "assignment shape")
                if name == "s_index":
                    insist(shapes[name] == (4,) and shape == (), "candidate row")
                    (row,), = selected
                    candidates.append(row)
                ready[name].update(selected)
            case _:
                raise Unsupported(f"statement {ast.unparse(stmt)}")

    expected_accesses = [0, 1, 2, 3, "min", 2, 3, "max"] if kind == "hll" else []
    insist(candidates == expected_accesses, "candidate sequence")
    # The fixed split preserves all four bindings. Check its entry and the return.
    for name, expected in OUTPUTS.items():
        if read(ast.Name(id=name, ctx=ast.Load())) != expected:
            raise Violation(f"wrong shape for {name}")
    insist(isinstance(ret, ast.Return) and isinstance(ret.value, ast.Tuple), "return tuple")
    for item in ret.value.elts:
        name, _, _ = select(item)
        if name in INPUTS:
            raise Violation("returned input alias")
    exact([ret], "return wave, s, amdq, apdq", "return order")


def analyze(source):
    module = ast.parse(source)
    bodies = {}
    for fn in module.body:
        if isinstance(fn, ast.FunctionDef):
            if fn.name in ("shallow_roe_1D", "shallow_hll_1D"):
                insist(ast.get_docstring(fn) is not None, "function docstring")
                bodies[fn.name] = fn.body[1:]
            fn.body = [ast.Pass()]  # compare the entire module outside the function bodies
    insist(ast.get_docstring(module) is not None, "module docstring")
    exact(module.body[1:], MODULE, "module bindings")
    for kind in ("roe", "hll"):
        statements = bodies[f"shallow_{kind}_1D"]
        insist(len(statements) >= 3, "incomplete solver")
        width, *body, ret = statements
        exact([width], "num_rp = q_l.shape[1]", "width")
        if kind == "roe":
            guard = body.pop()
            insist(isinstance(guard, ast.If), "expected efix guard")
            split, guard.orelse = guard.orelse, [ast.Pass()]
            exact([guard], GUARD, "efix guard")
        else:
            exact(body[:2], "num_eqn = 2\nnum_waves = 2", "local counts")
            body, split = body[2:-2], body[-2:]
        exact(split, SPLIT, "speed split")
        straight_line(kind, body, ret)


def controls(source):
    def reject(old, new, reason, error=Violation):
        if source.count(old) != 1:
            raise ValueError(f"ambiguous or missing control site {old}")
        try:
            analyze(source.replace(old, new))
        except error as exc:
            if not str(exc).startswith(reason):
                raise
            print(type(exc).__name__, exc)
        else:
            raise ValueError(f"missed control {new}")

    reject("delta = q_r -", "delta = q_r[:,::-1] -", "column reversal")
    reject("np.min(s_index,axis=0)\n", "np.min(s_index,axis=1)\n", "column reduction")
    reject("a1 = 0.5 * (-delta", "a1 = num_rp * 0.5 * (-delta", "width in data")
    reject("s_index[3,:] = u_l - c_l", "", "uninitialized s_index")
    reject("wave[1,1,:] = a2 * (ubar + cbar)", "", "uninitialized wave")
    roe = "s = np.zeros( (num_waves, num_rp) )"
    reject(roe, roe.replace("num_waves", "4"), "wrong shape for s")
    reject("delta = q_r", "q_l[0,:] = q_r[0,:]\n    delta = q_r", "input write")
    end = "return wave, s, amdq, apdq\n\ndef shallow_hll"
    reject(end, end.replace("apdq", "q_l[:,:]"), "returned input alias")
    reject(end, end.replace("amdq, apdq", "apdq, amdq"), "return order", Unsupported)
    reject("s_index[2,:] = u_r + c_r", "", "candidate sequence", Unsupported)
    reject("s_index = np.zeros((2,num_rp))\n    for m", "s_index = np.empty((2,num_rp))\n    for m",
           "speed split", Unsupported)
    reject("num_eqn = 2\nnum_waves", "num_eqn = 1\nnum_waves", "module bindings", Unsupported)
    reject("delta = q_r", "delta = np.copy(q_r)", "expression", Unsupported)


if __name__ == "__main__":
    source = vendored_source("riemann/shallow_1D_py.py")
    analyze(source)
    print("Roe and HLL: column projection, initialized shapes and fresh outputs for all J >= 1")
    controls(source)

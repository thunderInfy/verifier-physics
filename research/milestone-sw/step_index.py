"""Check the pinned 1D order-1 stencil for all N >= 1. See STEP_INDEX.md."""
import ast
from dataclasses import dataclass

import z3

from physverify.solvers.clawpack import CLASSIC, STATE, vendored_source

# Structural patterns only. Capture the actual AST at each _name. An ellipsis
# skips a whole inactive suite, never a prefix or suffix of an active one.
STEP = """
def step_hyperbolic(self, solution):
    import numpy as np
    state = solution.states[0]
    grid = state.grid
    self._apply_bcs(state)
    num_eqn, num_ghost = state.num_eqn, self.num_ghost
    if self.kernel_language == 'Fortran':
        ...
    elif self.kernel_language == 'Python':
        q = self.qbc
        aux = self.auxbc
        limiter = np.array(self._mthlim, ndmin=1)
        dtdx = np.zeros(_width)
        if state.index_capa >= 0:
            ...
        else:
            dtdx += self.dt / grid.delta[0]
        q_l = q[:, _left]
        q_r = q[:, _right]
        if state.aux is not None:
            aux_l = aux[:, _aux_left]
            aux_r = aux[:, _aux_right]
        else:
            aux_l = None
            aux_r = None
        wave, s, amdq, apdq = self.rp(q_l, q_r, aux_l, aux_r, state.problem_data)
        LL = _lower
        UL = _upper
        for m in range(num_eqn):
            q[m, _cell1] -= dtdx[_scale1] * _side1[m, _face1]
            q[m, _cell2] -= dtdx[_scale2] * _side2[m, _face2]
        cfl = 0.0
        for mw in range(wave.shape[1]):
            smax1 = np.max(dtdx[_dt1] * s[mw, _speed1])
            smax2 = np.max(-dtdx[_dt2] * s[mw, _speed2])
            cfl = max(cfl, smax1, smax2)
        if self.order == 2:
            ...
    else:
        ...
    self.cfl.update_global_max(cfl)
    state.set_q_from_qbc(num_ghost, self.qbc)
    if state.num_aux > 0:
        state.set_aux_from_auxbc(num_ghost, self.auxbc)
"""
COPY = """
def set_q_from_qbc(self, num_ghost, qbc):
    num_dim = self.patch.num_dim
    if num_dim == 1:
        self.q = qbc[:, _physical]
    else:
        ...
"""
COPY_AUX = """
def set_aux_from_auxbc(self, num_ghost, auxbc):
    patch = self.patch
    if patch.num_dim == 1:
        self.aux = auxbc[:, _physical]
    else:
        ...
"""


class Unsupported(ValueError):
    """Outside the selected syntax and path."""


class Incorrect(ValueError):
    """Counterexample to a required index property."""


def extract(source, cls, pattern):
    expected, = ast.parse(pattern).body
    owner, = [c for c in ast.parse(source).body if isinstance(c, ast.ClassDef) and c.name == cls]
    method, = [f for f in owner.body if isinstance(f, ast.FunctionDef) and f.name == expected.name]
    if ast.get_docstring(method) is not None:
        method.body.pop(0)
    terms = {}

    def match(p, a):
        if isinstance(p, ast.Name) and p.id.startswith("_"):
            terms[p.id[1:]] = a
        elif type(p) is not type(a):
            raise Unsupported(f"expected {type(p).__name__}, got {type(a).__name__}")
        elif isinstance(p, ast.AST):
            for field, value in ast.iter_fields(p):
                match(value, getattr(a, field))
        elif isinstance(p, list):
            if len(p) == 1 and isinstance(p[0], ast.Expr) and isinstance(p[0].value, ast.Constant) \
                    and p[0].value.value is Ellipsis:
                return
            if len(p) != len(a):
                raise Unsupported(f"{expected.name} expected {len(p)} entries, got {len(a)}")
            for x, y in zip(p, a, strict=True):
                match(x, y)
        elif p != a:
            raise Unsupported(f"expected {p!r}, got {a!r}")

    match(expected, method)
    return terms


N, i = z3.Ints("N i")  # i is a column in the padded array


def check(label, *claims, where=True):
    solver = z3.Solver()
    solver.add(N >= 1, where, z3.Not(z3.And(*claims)))
    for lengths in (N == 1, N == 2, N >= 3):
        result = solver.check(lengths)
        if result == z3.sat:
            raise Incorrect(f"{label} failed at {solver.model()}")
        if result != z3.unsat:
            raise Unsupported(f"{label} undecided")


def integer(node, env):
    match node:
        case ast.Constant(value=k) if type(k) is int:
            return z3.IntVal(k)
        case ast.UnaryOp(ast.USub(), x):
            return -integer(x, env)
        case ast.BinOp(x, ast.Add(), y):
            return integer(x, env) + integer(y, env)
        case ast.BinOp(x, ast.Sub(), y):
            return integer(x, env) - integer(y, env)
        case ast.BinOp(ast.Constant(value=k), ast.Mult(), y) if type(k) is int:
            return k * integer(y, env)
    name = ast.dump(node)
    if name not in env:
        raise Unsupported(f"unknown bound {ast.unparse(node)}")
    return env[name]


def key(expr):
    return ast.dump(ast.parse(expr, mode="eval").body)


@dataclass(frozen=True)
class Span:
    lo: z3.ArithRef
    hi: z3.ArithRef

    @property
    def length(self):
        return self.hi - self.lo

    def contains(self, index):
        return z3.And(self.lo <= index, index < self.hi)


def span(node, size, env):
    if not isinstance(node, ast.Slice) or node.step is not None:
        raise Unsupported("expected a basic unit-stride slice")

    def endpoint(term, default):
        if term is None:
            return default
        raw = integer(term, env)
        pos = z3.If(raw < 0, size + raw, raw)
        clipped = z3.If(pos < 0, 0, z3.If(pos > size, size, pos))
        check(f"no clipping of {ast.unparse(node)}", clipped == pos)
        return clipped

    s = Span(endpoint(node.lower, 0), endpoint(node.upper, size))
    check(f"bounds of {ast.unparse(node)}", 0 <= s.lo, s.lo < s.hi, s.hi <= size)
    return s


def analyze(classic, state):
    t = extract(classic, "ClawSolver1D", STEP)
    ghosts = 2
    padded = N + 2 * ghosts
    env = {key("self.num_ghost"): ghosts, key("grid.num_cells[0]"): N}
    width = integer(t["width"], env)
    check("dtdx allocation", width == padded)
    left, right = (span(t[k], padded, env) for k in ("left", "right"))
    faces = left.length
    check("Riemann inputs", faces == padded - 1, right.length == faces,
          left.lo == 0, right.lo == 1)

    # Both setters receive num_ghost and the respective padded array.
    def copyback(pattern):
        terms = extract(state, "State", pattern)
        return span(terms["physical"], padded, {key("num_ghost"): ghosts})

    physical = copyback(COPY)
    check("copyback", physical.lo == ghosts, physical.length == N)
    for name, q_slice in (("aux_left", left), ("aux_right", right)):
        aux = span(t[name], padded, env)
        check(name, aux.lo == q_slice.lo, aux.length == faces)
    aux = copyback(COPY_AUX)
    check("aux copyback", aux.lo == ghosts, aux.length == N)

    env[key("LL")] = integer(t["lower"], env)
    env[key("UL")] = integer(t["upper"], env)

    for k, expected, start in (("1", "apdq", 1), ("2", "amdq", 0)):
        side = t["side" + k]
        if not isinstance(side, ast.Name) or side.id not in ("amdq", "apdq"):
            raise Unsupported("expected a returned fluctuation")
        shift = -1 if side.id == "apdq" else 0
        cell = span(t["cell" + k], padded, env)
        scale = span(t["scale" + k], width, env)
        face = span(t["face" + k], faces, env)
        check(f"write {k} lengths", cell.length == scale.length, cell.length == face.length)
        check(f"write {k} coverage", cell.contains(i), where=physical.contains(i))

        # A unit-stride target receives the element at the same relative
        # position in each factor. Include every written ghost column here.
        offset = i - cell.lo
        j = face.lo + offset
        check(f"write {k} {side.id} alignment", left.lo + j == i + shift,
              right.lo + j == i + shift + 1, where=physical.contains(i))
        check(f"write {k} including ghosts", scale.lo + offset == i, j == i + shift,
              scale.contains(i), face.contains(j), where=cell.contains(i))
        check(f"write {k} extent", side.id == expected, cell.lo == start, cell.length == N + 2)

        dt = span(t["dt" + k], width, env)
        speed = span(t["speed" + k], faces, env)
        check(f"CFL pair {k}", dt.length == speed.length, dt.length == cell.length,
              dt.lo == scale.lo, speed.lo == face.lo)


def controls(classic, state):
    # Only these in-memory variants enter the analyzer without a digest check.
    def edit(source, old, new):
        if source.count(old) != 1:
            raise ValueError(f"missing or ambiguous control site {old}")
        return source.replace(old, new)

    def reject(label, error, reason, step=classic, copy=state):
        try:
            analyze(step, copy)
        except error as exc:
            if not str(exc).startswith(reason):
                raise
            print(label, type(exc).__name__, exc)
        else:
            raise ValueError(f"missed control {label}")

    swap = edit(classic, "UL]*apdq", "UL]*amdq")
    reject("swap sides", Incorrect, "write 1 amdq alignment",
           step=edit(swap, "UL-1]*amdq", "UL-1]*apdq"))
    reject("shift face", Incorrect, "write 1 apdq alignment",
           step=edit(classic, "apdq[m,LL-1:UL-1]", "apdq[m,LL:UL]"))
    second = "q[m,LL-1:UL-1] -= dtdx[LL-1:UL-1]*amdq[m,LL-1:UL-1]"
    reject("omit last cell", Incorrect, "write 2 coverage",
           step=edit(classic, second, second.replace("UL-1", "UL-2")))
    # Python agrees with the original target in both finite cases.
    for n in (1, 2):
        if slice(1, 9 - 5 * n).indices(n + 4) != (1, n + 3, 1):
            raise ValueError(f"control changed the first target at N={n}")
    reject("first write (N >= 3 branch)", Incorrect, "no clipping of ",
           step=edit(classic, "q[m,LL:UL] -=", "q[m,LL:9-5*grid.num_cells[0]] -="))
    reject("early write", Unsupported, "step_hyperbolic",
           step=edit(classic, "q_r=q[:,1:]", "q_r=q[:,1:]\n            q[0,2] = 0"))
    reject("shift copyback", Incorrect, "copyback",
           copy=edit(state, "self.q = qbc[:,num_ghost:-num_ghost]", "self.q = qbc[:,1:-3]"))


if __name__ == "__main__":
    classic, state = vendored_source(CLASSIC), vendored_source(STATE)
    analyze(classic, state)
    print("All N >= 1, both rows: apdq[i-1], amdq[i], common dt/dx, physical copyback")
    controls(classic, state)

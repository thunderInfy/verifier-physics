# The spec language: how a spec file is read

Quoted from the repository, with file:line. These conventions define what a spec file says: which symbols are time levels, that `h > 0` is added to every domain, that kernel assignments and update-map steps run in order, and how expression strings parse. Use them to read the specs. Where they also describe the Lean side (layout, what Lean sees), they are claims to check against lib/, not facts. Three per-claim fields that record the spec author's own assessment were removed from every spec copy in this bundle; the quotes below had their mentions of those fields cut, and one parser error message was shortened. Nothing else differs from the repository.

## Variational integrator specs and their Lean layout: `physverify/variational.py:8-35`

```text
Claim file (`benchmark/variational/*.json`), one integrator and the claims made about it:
{
  "kind": "variational",
  "name": "...",
  "coordinates": ["x", "y"],                       # level j of coordinate x is the symbol x_j
  "symbols": {"x": {"dim": "L"}, "h": {"dim": "T"}, "m": {"dim": "M"}, ...},
  "discrete_lagrangian": "m/2*((x_1 - x_0)/h)^2*h - ...",   # L_d(q0, q1; h): levels 0, 1 only
  "lagrangian": "m/2*x_dot^2 - ...",               # continuous L(q, q_dot), for the order claim
  "domain": ["m > 0"],                             # atoms over levels 0, 1, 2, h, parameters;
                                                   # `h > 0` is always added
  "claims": [
    {"claim": "del_equations", "update": [{"lhs": "x_2", "rhs": "..."}]},
    {"claim": "discrete_momentum_conserved", "quantity": "J(x_0, x_1, ...)", ...},
    {"claim": "consistent_order_p", "p": 2, ...},   # order at least p
    {"claim": "exact_order_p", "p": 2, ...}         # at least p, and not p + 1
  ]
}

Lean layout (`PhysVerify/Discrete.lean`), the continuous layout with time levels in place of
the jet: `x_0` ↦ k, `x_1` ↦ n + k, `x_2` ↦ 2n + k, `h` and the parameters ↦ 3n, 3n+1, … in
sorted order. So `L_d` and `J` mention no level-2 variable exactly when `NoAccel n` holds.

Sign convention (derived once, used everywhere). With `L_d ≈ h·L(q, (q1 − q0)/h)`,
`D2 L_d(q0, q1) ≈ ∂L/∂q̇` at the first interval and `D1 L_d(q1, q2) ≈ h ∂L/∂q − ∂L/∂q̇` at the
second, so `DEL = D2 L_d(q0, q1) + D1 L_d(q1, q2) ≈ −h·(d/dt ∂L/∂q̇ − ∂L/∂q) = −h·EL`. The order
claim therefore tests `(1/h)·DEL + EL = O(h^p)`, with `q_j = q(t + (j − 1)h)`: the stencil is
centred on the middle level. (Centring on `q0`, `q_j = q(t + j h)`, makes every DEL look first
order, since `EL(t + h) − EL(t) = O(h)`.)
```

## The domain: `h > 0` is always added: `physverify/variational.py:116-127`

```python
def _parse_domain(spec: dict) -> list[tuple[str, E, E]]:
    """The domain atoms, with `h > 0` always added."""
    dom = []
    atoms = list(spec.get("domain", []))
    if "h>0" not in [a.replace(" ", "") for a in atoms]:
        atoms.append("h > 0")
    for a in atoms:
        m = _ATOM.match(a)
        if not m:
            raise Malformed(f"domain atom {a!r} is not `a > b`, `a < b` or `a != b`")
        dom.append((m.group(2), parse(m.group(1)), parse(m.group(3))))
    return dom
```

## Explicit update-map specs: `physverify/variational.py:563-578`

```text
# ---------------------------------------------------------------- explicit update maps
# An integrator given as z' = Φ(z; h, params), no variational structure assumed. Claim file
# (`"kind": "update_map"`, also in `benchmark/variational/`):
# {
#   "kind": "update_map", "name": "...",
#   "state": ["x", "y", "px", "py"],                 # z; Lean index k for the k-th entry
#   "symbols": {"x": {"dim": "L"}, ..., "h": {"dim": "T"}, "k": {...}},
#   "update": [{"px": "px - h*k*x", "py": "..."},    # a list of steps, each a simultaneous
#              {"x": "x + h*px", "y": "..."}],       # assignment (a single dict is one step)
#   "domain": ["k > 0"],                             # atoms over z, h, parameters; h > 0 added
#   "claims": [{"claim": "update_conserves", "quantity": "x*py - y*px"},
#              {"claim": "update_conserves_order_p", "quantity": "...", "p": 1, ...}]
# }
# Steps run in order and each reads the state the previous one wrote, as code does. The judge
# composes them by substitution into one simultaneous map Φ_k (`UpdateMap.phi`); Lean sees Φ
# only, so that composition (a few lines of `substitute`) is trusted Python, like the literal
```

## How update-map steps compose into one map Phi: `physverify/variational.py:653-658`

```python
def compose_steps(state: list[str], steps: list[dict[str, E]]) -> list[E]:
    """Φ_k for a list of simultaneous steps run in order (each sees the previous one's state)."""
    cur = {z: var(z) for z in state}
    for st in steps:
        cur.update({v: substitute(rhs, cur) for v, rhs in st.items()})
    return [cur[z] for z in state]
```

## Straight-line kernel specs: `physverify/kernel.py:4-19`

```text
Claim file (`benchmark/kernels/*.json`):
{
  "kind": "kernel", "name": "...",
  "state": ["q", "p"],                              # z; Lean index k for the k-th entry
  "symbols": {"q": {"dim": "L"}, "p": {...}, "h": {"dim": "T"}, "w": {...}},
  "program": [{"set": "p", "to": "p - h*w^2*q"},    # run in order: each assignment reads the
              {"set": "q", "to": "q + h*p"}],       # values the previous ones wrote
  "domain": ["w > 0"],                              # atoms over z, h, parameters; h > 0 added
  "claims": [...]                                   # as for "update_map" (variational.py)
}

An assignment writes a state variable or a temporary (any name not in `symbols`); it may not
write `h` or a parameter. A temporary must be assigned before it is read; its dimension is that
of its first assignment. The domain and the claimed quantities may not mention temporaries.
Lean layout: state 0..n-1, then `h` and the parameters (sorted), then the temporaries in
order of first assignment.
```

## Kernel variable layout and program serialisation: `physverify/kernel.py:54-61`

```python
    def index(self) -> dict[str, int]:
        idx = super().index()
        idx.update({t: len(idx) + i for i, t in enumerate(self.temps)})
        return idx

    def lean_prog(self) -> str:
        idx = self.index()
        return "([" + ", ".join(f"({idx[x]}, {to_lean(e, idx)})" for x, e in self.program) + "] : Prog)"
```

## The expression grammar (spec strings are parsed by this): `physverify/expr.py:37-163`

```python
_TOKEN = re.compile(r"\s*(?:(\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+(?:[eE][-+]?\d+)?)|([A-Za-z_][A-Za-z_0-9]*)|(\*\*|[-+*/^(),]))")


def _tokens(s: str) -> list[str]:
    out, pos = [], 0
    s = s.strip()
    while pos < len(s):
        m = _TOKEN.match(s, pos)
        if not m or m.end() == pos:
            raise ValueError(f"cannot parse {s[pos:]!r}")
        out.append(m.group(m.lastindex))
        pos = m.end()
    return [("^" if t == "**" else t) for t in out]


class _Parser:
    def __init__(self, s: str):
        self.t, self.i, self.depth = _tokens(s), 0, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self, want=None):
        tok = self.peek()
        if tok is None or (want is not None and tok != want):
            raise ValueError(f"want {want!r}, got {tok!r}")
        self.i += 1
        return tok

    def expr(self) -> E:
        node = self.term()
        while self.peek() in ("+", "-"):
            op = self.take()
            node = E("add" if op == "+" else "sub", (node, self.term()))
        return node

    def term(self) -> E:
        node = self.unary()
        while self.peek() in ("*", "/"):
            op = self.take()
            node = E("mul" if op == "*" else "div", (node, self.unary()))
        return node

    def unary(self) -> E:
        if self.peek() == "-":
            self.take()
            return E("neg", (self.unary(),))
        if self.peek() == "+":
            self.take()
            return self.unary()
        return self.power()

    def power(self) -> E:
        base = self.atom()
        if self.peek() == "^":
            self.take()
            q = self._exponent()
            if q.denominator == 1:
                return E("powi", (base,), q=int(q))
            return E("rpow", (base,), q=q)
        return base

    def _exponent(self, paren: bool = False) -> Fraction:
        # exponents are literal numbers: 2, -3, -2.1, (1/2), (-21/10)
        neg = False
        if self.peek() == "(":
            self.take()
            q = self._exponent(paren=True)
            self.take(")")
            return q
        if self.peek() == "-":
            self.take()
            neg = True
        q = limits.fraction(self.take())
        if paren and self.peek() == "/":
            self.take()
            q /= limits.fraction(self.take())
        return -q if neg else q

    def atom(self) -> E:
        tok = self.take()
        if tok == "(":
            node = self.expr()
            self.take(")")
            return node
        if re.match(r"[\d.]", tok):
            return lit(limits.fraction(tok))
        if tok == "pi":
            return PI
        if tok in PIECEWISE and self.peek() == "(":
            self.take("(")
            self.depth += 1
            limits.depth_ok(self.depth, tok)
            args = [self.expr()]
            while self.peek() == ",":
                self.take(",")
                args.append(self.expr())
            self.take(")")
            self.depth -= 1
            if len(args) != PIECEWISE[tok]:
                raise ValueError(f"{tok} takes {PIECEWISE[tok]} argument(s), got {len(args)}")
            return piecewise(tok, *args)
        if tok in FUNCS or tok == "sqrt":
            self.take("(")
            arg = self.expr()
            self.take(")")
            return E("sqrt", (arg,)) if tok == "sqrt" else E("app", (arg,), name=tok)
        return var(tok)


PIECEWISE = {"abs": 1, "min": 2, "max": 2, "minmod": 2}


def piecewise(name: str, *a: E) -> E:
    """abs, min, max and minmod, written with |x| = sqrt(x^2) so the AST (and its Lean mirror) needs
    no new node: |x| = sqrt(x^2), max(a, b) = (a + b + |a - b|)/2, min(a, b) = (a + b - |a - b|)/2,
    minmod(a, b) = max(0, min(a, b)) + min(0, max(a, b)) (the argument of smaller magnitude if a and
    b have the same sign, else 0). Each |x| is later split into the closed cells x >= 0 and x <= 0
    (`schemes.checks.sign_cells`), where the expression is a polynomial."""
    if name == "abs":
        return E("sqrt", (E("powi", (a[0],), q=2),))
    if name == "minmod":
        zero = lit(0)
        return E("add", (piecewise("max", zero, piecewise("min", *a)), piecewise("min", zero, piecewise("max", *a))))
    s = E("add" if name == "max" else "sub", (E("add", a), piecewise("abs", E("sub", a))))
    return E("div", (s, lit(2)))

```

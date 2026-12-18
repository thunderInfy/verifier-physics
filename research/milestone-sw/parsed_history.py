"""Three prescribed periodic steps of the two parsed shallow-water updates."""

import json
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from math import ceil, floor, isqrt
from pathlib import Path

from physverify import schemes
from physverify.expr import E, intern, parse
from physverify.schemes import systems

SPECS = Path(__file__).resolve().parents[2] / "specs" / "shallow-water"
PINS = {
    "Roe": ("broken-shallow-water-roe-order1.json",
            "f2a6031c512179cd7f964d61320a524a414c2a1be673dbd2c03af63259a5a784"),
    "HLL": ("shallow-water-hll-order1.json",
            "a2a3a69008eb1e99f604f304458a8a09662d4ccc4e133b213a996afd99fd8a9a"),
}
DT = (Q(1, 11), Q(1, 13), Q(1, 24))
D = 1 << 128


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_update(name):
    filename, digest = PINS[name]
    path = SPECS / filename
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, f"unexpected SHA-256 for {filename}")
    spec = schemes.load(path)
    require(spec == json.loads(raw), "loaded spec differs from pinned content")
    system = systems.read(spec)
    require(system["state"] == ["h", "m"] and system["domain"] == {"h"}
            and system["params"] == {"g"} and not spec.get("params"), "unexpected system")
    require(set(spec["scheme"]) == {"numerical_flux"} and len(system["nf"]) == 2,
            "expected a two-component numerical flux")
    h, m = system["update"]
    table = {}
    return intern(h, table), intern(m, table)


@dataclass(frozen=True)
class Interval:
    lo: Q
    hi: Q

    def __post_init__(self):
        require(isinstance(self.lo, Q) and isinstance(self.hi, Q) and self.lo <= self.hi,
                "expected ordered rational endpoints")

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __add__(self, other):
        return Interval(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        corners = [x * y for x in (self.lo, self.hi) for y in (other.lo, other.hi)]
        return outward(min(corners), max(corners))

    def __truediv__(self, other):
        require(other.hi < 0 or other.lo > 0, "divisor contains zero")
        return self * Interval(1 / other.hi, 1 / other.lo)

    def square(self):
        a, b = self.lo**2, self.hi**2
        return outward(0 if self.lo <= 0 <= self.hi else min(a, b), max(a, b))

    def sqrt(self):
        require(self.lo >= 0, "possibly negative radicand")
        a = isqrt(floor(self.lo * D**2))
        b = isqrt(floor(self.hi * D**2))
        if b**2 < self.hi * D**2:
            b += 1
        return Interval(Q(a, D), Q(b, D))

    def __str__(self):
        # Outward display to twelve decimal places, even for negative values.
        scale = 10**12

        def decimal(n):
            a, b = divmod(abs(n), scale)
            return f"{'-' if n < 0 else ''}{a}.{b:012d}"

        return f"[{decimal(floor(self.lo * scale))}, {decimal(ceil(self.hi * scale))}]"


def point(x):
    require(type(x) in (int, Q), "expected an exact number")
    return Interval(Q(x), Q(x))


def outward(lo, hi):
    return Interval(Q(floor(lo * D), D), Q(ceil(hi * D), D))


def evaluate(roots, env):
    """One memo for both roots on one frozen stencil. Visit every operand."""
    memo = {}

    def visit(e: E):
        if id(e) not in memo:
            args = tuple(visit(child) for child in e.args)
            match e.kind, args:
                case "lit", ():
                    value = point(e.q)
                case "var", ():
                    require(e.name in env, f"missing variable {e.name}")
                    value = env[e.name]
                    require(isinstance(value, Interval), f"invalid interval for {e.name}")
                case "neg", (x,):
                    value = -x
                case "sqrt", (x,):
                    value = x.sqrt()
                case "powi", (x,) if type(e.q) is int and e.q == 2:
                    value = x.square()
                case "add", (x, y):
                    value = x + y
                case "sub", (x, y):
                    value = x - y
                case "mul", (x, y):
                    value = x * y
                case "div", (x, y):
                    value = x / y
                case _:
                    raise ValueError(f"unsupported node, power or arity for {e.kind}")
            memo[id(e)] = value
        return memo[id(e)]

    return tuple(visit(root) for root in roots)


INITIAL = tuple((point(h), point(m)) for h, m in ((1, 0), (1, -4), (3, 4)))


def speeds(state):
    require(all(h.lo > 0 for h, m in state), "input depth not strictly positive")
    return [(m / h, h.sqrt()) for h, m in state]  # g = 1


def check_wet():
    pairs = speeds(INITIAL)
    for i, (u, c) in enumerate(pairs):
        v, d = pairs[(i + 1) % 3]
        margin = point(2) * (c + d) - (v - u)
        require(margin.lo > 0, f"initial wetness unresolved at face {i}")
        print(f"initial wet margin {i} -> {(i + 1) % 3}  {margin}")


def step(update, state, dt):
    require(dt > 0, "nonpositive dt")
    lam = point(dt)  # dx = 1
    bounds = [u.square().sqrt() + c for u, c in speeds(state)]
    cfl = lam * Interval(max(x.lo for x in bounds), max(x.hi for x in bounds))
    require(cfl.hi < Q(1, 2), f"strict state CFL bound failed at {cfl}")

    def cell(i):
        env = {"lam": lam, "g": point(1)}
        for suffix, j in (("m1", i - 1), ("0", i), ("p1", i + 1)):
            env["h" + suffix], env["m" + suffix] = state[j % 3]
        return evaluate(update, env)

    new = tuple(cell(i) for i in range(3))
    mass, momentum = (sum(row, point(0)) for row in zip(*new, strict=True))
    require(mass.lo <= 5 <= mass.hi and momentum.lo <= 0 <= momentum.hi,
            "initial totals outside output enclosures")
    return new, cfl, mass, momentum


def roe_loss(h):
    return Q(-29, 1000) < h.lo and h.hi < Q(-28, 1000)


def momentum_control(update, after_one, after_two):
    # Flip only the second step's momentum root. The total still encloses zero.
    h, m = update
    changed, *_ = step((h, E("neg", (m,))), after_one, DT[1])
    require(all(a == c and b == -d for (a, b), (c, d) in zip(changed, after_two, strict=True)),
            "unexpected mutation effect at step two")
    last, *_ = step(update, changed, DT[2])
    depth = last[1][0]
    require(depth.lo > 0 and not roe_loss(depth), "momentum mutation escaped depth check")
    print(f"  control only, negating step 2 momentum gives step 3 h1 {depth} (loss check fails)")


def replay(name):
    update = read_update(name)
    print(name, *PINS[name])
    state = INITIAL
    for n, dt in enumerate(DT, 1):
        new, cfl, mass, momentum = step(update, state, dt)
        depths = [h for h, m in new]
        for i, h in enumerate(depths):
            loss = name == "Roe" and n == 3 and i == 1
            require(roe_loss(h) if loss else h.lo > 0, f"{name} step {n} h{i} unresolved at {h}")
        print(f"  step {n} dt={dt} input state CFL {cfl}")
        print("    output h", *depths)
        print(f"    total h {mass}  total m {momentum}")
        if name == "Roe" and n == 2:
            momentum_control(update, state, new)
        if name == "HLL" and n == 3:
            a, b, c = depths
            require(b.hi < min(a.lo, c.lo), "HLL minimum location unresolved")
            require(Q("0.850860557063") < b.lo and b.hi < Q("0.850860557064"),
                    f"HLL minimum outside expected bounds at {b}")
            print(f"    final minimum h1 {b}")
        state = new


def controls():
    env = {"x": Interval(Q(-2), Q(1))}
    square, root = evaluate((parse("x^2"), parse("sqrt(2)")), env)
    require(square == Interval(Q(0), Q(4)), "wrong square across zero")
    require(0 < root.lo**2 < 2 < root.hi**2 and root.hi - root.lo == Q(1, D),
            "incorrect irrational enclosure")
    for e in (parse("0*(1/x)"), parse("sqrt(x)"), parse("y"), parse("x^3"),
              parse("sin(x)"), E("add", (parse("x"),))):
        try:
            evaluate((e,), env)
        except ValueError:
            continue
        raise ValueError(f"failed to reject invalid {e.kind}")
    print("interval and rejection controls passed")


if __name__ == "__main__":
    controls()
    check_wet()
    replay("Roe")
    replay("HLL")

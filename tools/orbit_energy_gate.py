"""Usage: uv run python tools/orbit_energy_gate.py

The numeric side of the gate on the orbit energy joint condition (docs/theories.md; mpmath, 60 digits): for every
theory with a central force and every orbit file, take x = perihelion box midpoint, y = aphelion box midpoint, l^2
from the energy equality with V' = f (closed form per law, V' = f checked numerically), and test h(x) <= l^2 <= h(y).
"sat" means a pair satisfies it, so the joint condition does not refute the theory on that orbit file. The argument
that covers every pair is Rolle's theorem (docs/theories.md); this only checks it on the data."""
from fractions import Fraction
from pathlib import Path

import mpmath as mp

from physverify import registry
from physverify.theory import load_theory
from physverify.tools import orbit

mp.mp.dps = 60
E = registry.load(sorted(Path("data").glob("**/*.json")))
r0 = mp.mpf(149597870700)
# (f, V) per theory, with K (or GM) = 1: the conditions are homogeneous in K, so K's value does not matter
LAWS = {
    "newton-gravity": (lambda r: 1 / r**2, lambda r: -1 / r),
    "power-law-2.1": (lambda r: r**-2 * (r / r0) ** mp.mpf("-0.1"),
                      lambda r: (r / r0) ** mp.mpf("-0.1") * r**-1 / mp.mpf("-1.1")),
    "inverse-cube-force": (lambda r: 1 / r**3, lambda r: -1 / (2 * r**2)),
    "inverse-fourth-force": (lambda r: 1 / r**4, lambda r: -1 / (3 * r**3)),
}
for name, (f, V) in LAWS.items():
    th = load_theory(Path("theories") / f"{name}.json")
    row = []
    for ev in E:
        spec = orbit._orbit_spec(th, ev)
        if spec is None:
            continue
        _, _, (a1, b1, a2, b2), _, _ = spec
        x, y = mp.mpf(Fraction(a1 + b1) / 2), mp.mpf(Fraction(a2 + b2) / 2)
        # check V' = f numerically at x
        assert abs(mp.diff(V, x) - f(x)) <= mp.mpf(10) ** -40 * abs(f(x))
        l2 = 2 * (V(y) - V(x)) / (1 / x**2 - 1 / y**2)
        hx, hy = x**3 * f(x), y**3 * f(y)
        ok = hx <= l2 * (1 + mp.mpf(10) ** -40) and l2 <= hy * (1 + mp.mpf(10) ** -40)
        row.append(f"{ev.id}:{'sat' if ok else 'UNSAT'}")
    print(name, " ".join(row))

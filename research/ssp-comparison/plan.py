"""Deterministic order. References are confined to the diagnostic schedule."""

from fractions import Fraction as Q
from itertools import product

from protocol import ACCS, TOLS


def points(name, data):
    delta = Q(1, 10**12)
    if name in ("explicit_midpoint", "rk4", "boundary_minus"):
        return [Q(0), delta, 2*delta]
    center = Q(1)
    if name.startswith("ssp_"):
        center = Q(len(data["b"])-1)
    if name == "boundary_plus":
        center = Q(2, 9999999999)
    return [center-delta, center, center+delta]


def schedule(cases, smoke):
    names = ["ssprk22", "explicit_midpoint"] if smoke else list(cases)
    reps = range(1 if smoke else 4)
    cells = [dict(acc=a, tol=t, rmax=200) for a, t in product(ACCS, TOLS)]

    def job(case, budget, side, rep=None, settings=None):
        return dict(case=case, budget=budget, side=side, rep=rep, settings=settings or {})

    for rep in reps:
        for i, name in enumerate(names):
            pair = ("nodepy", "numspec")
            for side in pair[::-1] if (i+rep) % 2 else pair:
                yield job(name, "primary", side, rep, cells[0] if side == "nodepy" else {})
    for rep in reps:
        for cap in (0.5, 2):
            yield job("forward_euler", "cap", "nodepy", rep, dict(cells[0], rmax=cap))
        if not smoke:
            for name in names:
                for settings in cells[1:]:
                    yield job(name, "sensitivity", "nodepy", rep, settings)
    if not smoke:
        for name in names:
            for r in points(name, cases[name]):
                yield job(name, "point", "point", settings={"r": str(r)})
            yield job(name, "generation", "generation")

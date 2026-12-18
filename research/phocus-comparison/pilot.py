"""Exact Burgers LF translation tests, with an optional restricted two-source smoke."""
import runpy
import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path
from unittest.mock import patch

RATIO = Q(1, 2)
TARGET = (Q(-1, 16), Q(7, 8))


def step(u, periodic=False):
    """One simultaneous update, using a secant speed (also defined at equal states)."""
    v = list(u)
    for i in (range(len(u)) if periodic else range(1, len(u) - 1)):
        left, right = u[i - 1], u[(i + 1) % len(u)]
        speed = (left + right) / 2
        v[i] = speed * (1 - RATIO * (right - left) / 2)
    return v


def interval_step(left, right):
    """Exact direct interval rule on a product of two rational intervals."""
    def term(box, sign):
        a, b = box
        stationary = -sign / RATIO
        points = [a, b] + ([stationary] if a <= stationary <= b else [])
        values = [x/2 + sign*RATIO*x*x/4 for x in points]
        return min(values), max(values)

    l, r = term(left, 1), term(right, -1)
    return l[0] + r[0], l[1] + r[1]


def initial(sign):
    return [Q(3 * x * max(15 - x, 0), 200) + sign * Q(1, 20)
            for x in range(0, 40, 2)]


# Dyadics keep the concrete floating-point checks exact. Include both sonic
# orientations, CFL equality, asymmetric endpoints and a displaced impulse.
STATES = [list(map(Q, xs)) for xs in (
    (1, 1, 1, 1, 1), (-2, 0, 2, -1, 1), (2, 0, -2, 1, -1),
    (0, 1, 0, 0, 0), (Q(-1, 16), 0, Q(1, 8), 1, Q(-1, 2)),
)]


class Translation(unittest.TestCase):
    def test_flux_difference(self):
        def flux(a, b):
            return (a*a + b*b)/4 - (b-a)/(2*RATIO)

        for u in STATES:
            faces = [flux(a, b) for a, b in zip(u, u[1:] + u[:1])]
            v = [x - RATIO * (faces[i] - faces[i-1]) for i, x in enumerate(u)]
            self.assertEqual(step(u, True), v)
            self.assertEqual(step(u), u[:1] + v[1:-1] + u[-1:])
            self.assertEqual(sum(v), sum(u))

    def test_orientation_and_boundary(self):
        u = list(map(Q, (0, 1, 0, 0, 0)))
        self.assertEqual(step(u), [0, 0, Q(5, 8), 0, 0])
        self.assertEqual(step(u, True), [Q(3, 8), 0, Q(5, 8), 0, 0])

    def test_direct_intervals(self):
        boxes = list(zip(initial(-1), initial(1)))
        interior = [interval_step(a, b) for a, b in zip(boxes, boxes[2:])]
        first = [boxes[0], *interior, boxes[-1]]
        self.assertEqual([a for a, _ in first], step(initial(-1)))
        self.assertEqual([b for _, b in first], step(initial(1)))
        self.assertEqual(interval_step(TARGET, TARGET), TARGET)
        # Beyond the CFL box, endpoint-only maxima or minima would miss ±2.
        wide = (Q(-3), Q(3))
        self.assertEqual(interval_step(wide, wide), (Q(-25, 8), Q(25, 8)))

    def test_range(self):
        # Given order preservation, the two corner runs enclose the first row.
        low, high = initial(-1), initial(1)
        self.assertTrue(-2 <= min(low) and max(high) <= 2)
        self.assertGreater(max(high), TARGET[1])  # exclude time zero
        self.assertEqual(min(step(low)), Q(-1, 20))
        self.assertEqual(max(step(high)), Q(16849, 20000))
        self.assertTrue(TARGET[0] <= min(step(low)) <= max(step(high)) <= TARGET[1])
        for k in TARGET:
            self.assertEqual(step([k]*3), [k]*3)


def smoke(root):
    """Use only the pinned, inspected source trees described in README.md."""
    phocus = root / "Phocus"
    sys.path[:0] = [str(root), str(phocus)]
    import experiment as ex
    from physverify import parametric
    from physverify.schemes import checks, load, replay

    spec = load(root / "schemes/burgers-lax-friedrichs.json")
    family = {"lam": "1", "before": ["0", "0", "1"], "after": ["0", "0", "c"]}
    for row in (checks.consistency(spec), checks.monotonicity(spec),
                parametric.monotonicity_sharp(spec, "1", family)):
        print(row["check"], row["status"], row["detail"])
        if row["status"] != checks.VERIFIED:
            raise ValueError(row)

    # Capture the entry point's actual arguments without running its full driver.
    with patch.object(ex, "Driver") as driver:
        runpy.run_path(str(phocus / "run_burgers.py"))
        driver.assert_called_once()
        package, (u0,), (bc,), (dt,), (dx,), (n,), _ = driver.call_args.args
    if (package[-1], bc, dt, dx, n, len(u0)) != ("burgers", ["dirichlet"], 1, 2, 25, 20):
        raise ValueError("unexpected example")
    for x, lo, hi in zip(u0, initial(-1), initial(1), strict=True):
        if max(abs(float(x.bounds.inf)-float(lo)), abs(float(x.bounds.sup)-float(hi))) > 1e-15:
            raise ValueError("initial profile mismatch")

    synth, _, concrete = ex.Compare_lax_friedrichs(package)
    expr = checks.update(spec)
    for u in STATES:
        for mode in ("periodic", "dirichlet"):
            got = concrete(list(map(float, u)), 1, dt, dx, [mode])[1]
            expected = step(u, mode == "periodic")
            if list(map(Q, got)) != expected:
                raise ValueError((mode, u, got, expected))
            exact = replay.scalar_step(expr, u, RATIO)
            if mode == "dirichlet":  # adapter replaces the two periodic updates
                exact[0], exact[-1] = u[0], u[-1]
            if exact != expected:
                raise ValueError((mode, u, exact, expected))
    print("Concrete one-step matches in both boundary modes", len(STATES), "states")
    edge, outside = [(-2, 2)], [(-2, 2.125)]
    cfl = ex.first_CFL_violation
    if (cfl([edge, outside], dx, dt, "burgers") != "Safe" or
            cfl([edge, outside, edge], dx, dt, "burgers") != 1):
        raise ValueError("CFL equality or time indexing")
    ramp = [0, 1, 2]
    tv = ex.total_variation_bound([ex.getMixedAffineC(x) for x in ramp])
    if tv.sup != 2 or replay.total_variation(ramp) != 4:
        raise ValueError("TV edge convention")

    rows = synth(u0, n, dt, dx, bc)
    boxes = ex.intervalize(rows)
    if len(rows) != n+1 or any(len(r) != len(u0) for r in rows):
        raise ValueError("incomplete output")
    print("CFL", ex.first_CFL_violation(boxes, dx, dt, package[-1]))
    print("Final TV upper", ex.total_variation_bound(rows[-1]).sup)
    print("Numeric range check", all(TARGET[0] <= a <= b <= TARGET[1]
                                      for r in boxes[1:] for a, b in r))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--smoke"] and len(sys.argv) == 3:
        smoke(Path(sys.argv[2]).resolve())
    else:
        unittest.main()

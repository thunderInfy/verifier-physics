"""Focused stdlib tests. Run as a script from the repository root."""

import json
import unittest
from copy import deepcopy
from fractions import Fraction as Q
from itertools import product

from example import example
from fragment import ROOT, cells, dot, parse, read
from infer import infer
from verify import replay_pair, verify, witness
import replay


def custom(source):
    spec = example("local")
    spec["scheme"]["numerical_flux"] = source
    return spec


class Sharp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.local = example("local")
        cls.cert = json.loads(json.dumps(infer(cls.local)))

    def test_domain_and_fragment(self):
        paper = read(ROOT / "papers/sclit-2027/local.json")
        with self.assertRaisesRegex(ValueError, "delete"):
            infer(paper)
        del paper["claims"]["monotone_cfl"]
        self.assertEqual(self.local, paper)
        for change in ({"claims": {"monotone_cfl": None}}, {"pde": {"flux": "u^2"}},
                       {"claims": {"interval": "[0,1]"}}, {"domain": "nonnegative"},
                       {"params": {}}, {"named_claims": []},
                       {"scheme": dict(self.local["scheme"], update="u0")}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify({**paper, **change}, self.cert)
        for bad in ("uL", "uL^3", "uR^-2", "uL^2/0", "uL^2/uL*uL", "0*(1/uL)",
                    "sqrt(uL)", "abs(uL^2)", "max(uL^2,uR^2)", "sin(uL)*uL",
                    "lam*uL", "uLL^2", "uL^2+1", "(uL+1)^2", "uR^2+uL", "",
                    "uL*(" + "+".join(f"abs(uL-{k}*uR)" for k in range(1, 6)) + ")"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                infer(custom(bad))

    def check_family(self, spec, cert, radius):
        for c, lam in ((radius + Q(1, 10**60), Q(17, 31)), (radius + 1, Q(1)),
                       (radius + 10**6, Q(10**4))):
            pair = witness(spec, cert, c, lam)
            replay_pair(spec, json.loads(json.dumps(pair)), c, lam)
            self.assertEqual(sum(x != y for x, y in zip(pair["u"], pair["v"])), 1)
        with self.assertRaises(ValueError):
            witness(spec, cert, radius, Q(1))

    def test_calibration_and_scaling(self):
        result = verify(self.local, self.cert)
        self.assertEqual((result.full, result.thin, result.radius), (32, 0, Q(1, 3)))
        self.assertEqual(result.ranges, ((0, 2), (-3, 0), (0, 2)))
        x, y, z = result.anchor.point
        self.assertEqual(abs(x), abs(y))
        self.assertEqual(abs(z), abs(y))
        self.check_family(self.local, self.cert, result.radius)
        for lam in (Q(1), Q(2), Q(1, 7)):
            pair = witness(self.local, self.cert, Q(1, 2), lam)
            self.assertEqual([lam * Q(t) for t in pair["H"]], [Q(-133, 1600), Q(-153, 1600)])

    def test_closed_cover_and_agreement_on_grid(self):
        for name in ("local", "engquist-osher", "godunov"):
            spec = example(name)
            flux = parse(spec)
            records = infer(spec)["cells"] if name != "local" else self.cert["cells"]
            full = [cell for mask, cell in cells(flux) if "inside" in records[mask]]
            for p in product((-1, Q(-1, 3), 0, Q(1, 3), 1), repeat=3):
                hits = [cell for cell in full if all(dot(r, (*p, 1)) >= 0 for r in cell.rows)]
                self.assertTrue(hits)
                x, y, z = p
                expected = (replay.value(flux, {"uL": x, "uR": y})
                            - replay.value(flux, {"uL": y, "uR": z}))
                for cell in hits:
                    self.assertEqual(dot(p, [dot(r, p) for r in cell.partials]), 2 * expected)

    def test_other_fluxes(self):
        for name, full, thin in (("engquist-osher", 8, 0), ("godunov", 12, 12)):
            spec = example(name)
            cert = infer(spec)
            result = verify(spec, cert)
            self.assertEqual((result.full, result.thin, result.radius), (full, thin, 1))
            self.check_family(spec, cert, result.radius)
        spec = custom("(uL^2+uR^2)/4-11/14*max(abs(uL),abs(uR))*(uR-uL)")
        cert = infer(spec)
        self.assertEqual(verify(spec, cert).radius, Q(7, 33))
        self.check_family(spec, cert, Q(7, 33))

    def test_bad_outer_signs(self):
        for flux, axis in (("uL^2/2", 0), ("uR^2/2", 2), ("(uL^2+uR^2)/4", 0)):
            spec = custom(flux)
            cert = infer(spec)
            r = verify(spec, cert)
            self.assertEqual((r.radius, r.anchor.axis), (0, axis))
            self.check_family(spec, cert, Q(0))

    def test_oblique_tie(self):
        spec = custom("(uL^2+uR^2)/4-max(abs(uL),2*abs(uR))*(uR-uL)/2")
        cert = infer(spec)
        result = verify(spec, cert)
        self.assertEqual((result.radius, result.ranges[2][0]), (0, Q(-1, 4)))
        _, y, z = result.anchor.point
        self.assertEqual(abs(y), 2 * abs(z))
        self.check_family(spec, cert, Q(0))

    def test_thin_derivative_is_spurious(self):
        spec = custom("(abs(uL)-abs(-uL))*uR")
        cert = infer(spec)
        r = verify(spec, cert)
        self.assertEqual((r.full, r.thin, r.radius), (4, 12, None))
        self.assertEqual(r.ranges, ((0, 0),) * 3)
        p = (0, 1, 0)
        self.assertTrue(any("thin" in cert["cells"][mask]
                            and all(dot(row, (*p, 1)) >= 0 for row in cell.rows)
                            and dot(cell.partials[0], p) < 0
                            for mask, cell in cells(parse(spec))))
        with self.assertRaises(ValueError):
            witness(spec, cert, Q(10), Q(1))
        thin = next(row for row in cert["cells"].values() if "thin" in row)
        thin["thin"] = {"0": "1"}
        with self.assertRaises(ValueError):
            verify(spec, cert)
        for zero in ("0", "abs(uL-uL)*uR"):
            spec = custom(zero)
            self.assertIsNone(verify(spec, infer(spec)).radius)

    def test_certificate_mutations(self):
        with self.assertRaises(ValueError):
            verify(custom(self.cert["flux"] + "+0"), self.cert)
        changed = "2*(" + self.cert["flux"] + ")"
        with self.assertRaisesRegex(ValueError, "dual identity"):
            verify(custom(changed), {**self.cert, "flux": changed})
        # Changing a name has no mathematical effect.
        verify({**self.local, "name": "other"}, self.cert)
        mask = next(iter(self.cert["cells"]))
        def infeasible(c):
            c["cells"][mask]["bounds"][0][0][0] = "2"

        for mutate in (infeasible,
                       lambda c: c.update(radius="1/2"),
                       lambda c: c["cells"].pop(mask),
                       lambda c: c["cells"][mask].update(inside=["0"] * 3),
                       lambda c: c["cells"][mask].update(thin={}),
                       lambda c: c["cells"][mask]["bounds"].pop(),
                       lambda c: c["cells"][mask]["bounds"][0][0].pop(),
                       lambda c: c["cells"][mask]["bounds"][1][1].clear(),
                       lambda c: c["cells"][mask]["bounds"][1][1].update({"0": "-1"})):
            cert = deepcopy(self.cert)
            mutate(cert)
            with self.assertRaises(ValueError):
                verify(self.local, cert)

    def test_pair_mutations(self):
        c, lam = Q(1, 2), Q(2)
        pair = witness(self.local, self.cert, c, lam)
        for change in ({"v": pair["u"]}, {"v": ["1"] * 3}, {"lambda": "0"}, {"c": "1"},
                       {"u": pair["v"], "v": pair["u"]}, {"H": ["1", "0"]}):
            with self.assertRaises(ValueError):
                replay_pair(self.local, {**pair, **change}, c, lam)
        with self.assertRaises(ValueError):
            replay_pair(custom("0"), pair, c, lam)
        for bad in (Q(0), Q(-1), 0.5):
            with self.assertRaises(ValueError):
                witness(self.local, self.cert, c, bad)


if __name__ == "__main__":
    unittest.main()

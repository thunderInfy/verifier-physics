#!/usr/bin/env -S python3 -B -S
"""Focused offline regression and mutation tests."""
import unittest
from fractions import Fraction as Q
from types import SimpleNamespace

import replay as r


class ReplayTests(unittest.TestCase):
    def test_join(self):
        rows = [{'id': 'x'}, {'id': 'y'}]
        expected = r.index(rows)
        self.assertEqual(r.index(reversed(rows), expected), expected)
        for bad in (rows[:1], rows + rows, [rows[0], {'id': 'z'}]):
            with self.assertRaises(ValueError):
                r.index(bad, expected)

    def test_byte_drift(self):
        for name in r.PINS:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'SHA-256'):
                r.verified(name, b'changed\n')

    def test_reject_changed_source_before_execution(self):
        for name in ('gen', 'check_cases'):
            path = SimpleNamespace(stem=name, name=name + '.py',
                                   read_bytes=lambda: b'raise AssertionError("executed")')
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                r.module(path)

    def test_sentence_and_label_drift(self):
        row = dict(id='x', kind='k', variant={}, purpose='compare', checker='UNKNOWN',
                   comparison='not compared', outcome='fails', relation='equivalent',
                   well_formed={'well_formed': 'yes'}, sentence='example')
        checker = dict(row, original='UNKNOWN', orig={'verdict': 'UNKNOWN'})
        solvers = dict(row, well_formed='yes', comparison_original='not compared',
                       sentence_sha256=r.sha256(b'example').hexdigest())
        r.check_history(row, checker, solvers)
        for change in (dict(sentence='example '), dict(relation='sufficient'),
                       dict(checker='VERIFIED'), dict(outcome='holds')):
            with self.assertRaises(ValueError):
                r.check_history(row | change, checker, solvers)

    def test_sector_corruption(self):
        spec = dict(pde=dict(flux='u^2/2'), params={'b': '1/3'},
                    scheme=dict(numerical_flux='(uL^2+uR^2)/4-b*(uR-uL)/(2*lam)'),
                    claims=dict(entropy_stability=dict(eta='u^4/4', q='u^5/5', cfl='1')))
        evidence = r.exact.decide(spec)
        r.sectors(spec, evidence)
        with self.assertRaisesRegex(ValueError, 'certificate'):
            r.sectors(dict(spec, params={'b': '1/2'}), evidence)
        with self.assertRaisesRegex(ValueError, 'coefficient'):
            r.sectors(dict(spec, params={'b': '-1/3'}), evidence)
        regions = evidence['residual_by_L_R']
        regions[next(iter(regions))] += ' + 1*x^5'
        with self.assertRaisesRegex(ValueError, 'certificate'):
            r.sectors(spec, evidence)

    def test_positivity_domain_and_witness(self):
        spec = dict(pde=dict(flux='a*u'), params={'a': '2'},
                    scheme=dict(numerical_flux='a*uL+0/lam'),
                    claims=dict(positive_cfl=['-1', '2']))
        m = dict(lam='1', nu='2', w='3', um1='0', u0='1', up1='0')
        self.assertEqual(r.sat_model(spec, m)['update'], -1)
        for bad in (dict(nu='1'), dict(nu='3', lam='3/2'), dict(up1='-1'),
                    dict(um1='1'), dict(nu='1', lam='1/2')):
            with self.assertRaises(ValueError):
                r.sat_model(spec, m | bad)
        with self.assertRaises(ZeroDivisionError):
            r.evaluate(spec, dict(m, lam='0', nu='0'))
        spec['scheme']['numerical_flux'] = 'a*uL'
        for step, nu in [('0', '0'), ('-1/2', '-1')]:
            r.evaluate(spec, dict(m, lam=step, nu=nu))

    def test_step_independent_entropy_flux(self):
        spec = dict(pde=dict(flux='u'), params={}, scheme=dict(numerical_flux='uR'),
                    claims=dict(entropy_stability=dict(eta='u^2/2', q='u^2/2', cfl='1')))
        m = dict(lam='1', w='0', uL='-1', uR='1')
        self.assertEqual(r.sat_model(spec, m)['residual'], -2)
        for bad in (dict(lam='0'), dict(lam='-1'), dict(uL='-2'), dict(uR='2'),
                    dict(uR='-1')):
            with self.assertRaises(ValueError):
                r.sat_model(spec, m | bad)

    def test_global_and_local_violations(self):
        report = r.index(r.replay())
        for key, jump in [('g475', Q(-3, 2)), ('g479', Q(-5, 24))]:
            row = report[key + '-entropy_stable_tadmor']
            self.assertEqual(row['evidence']['reason'], 'compatibility')
            z3, cvc5 = row['models']['z3'], row['models']['cvc5']
            self.assertEqual(z3['model']['w'], 0)
            self.assertEqual(z3['residual'], jump)
            self.assertEqual(z3['violated'], ['jump'])
            self.assertEqual(cvc5['violated'], ['compatibility', 'jump'])


if __name__ == '__main__':
    unittest.main()

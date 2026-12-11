"""EXPLORATORY execution-extraction spike: probe arithmetic and the committed results file (no network, no clones)."""
import glob
import json
import os
from fractions import Fraction

import numpy as np

from benchmark.artifact_harvest.exec_spike.probe import Probe, exact

ROOT = os.path.join(os.path.dirname(__file__), '..', 'benchmark', 'artifact_harvest')


def _ssprk3_shu_osher(u, f, dt):
    u1 = u + dt * f(u, 0)
    u2 = (3 * u + u1 + dt * f(u1, dt)) / 4
    return (u + 2 * u2 + 2 * dt * f(u2, dt / 2)) / 3


def test_probe_reads_shu_osher_and_butcher_exactly():
    p = Probe()
    r = p.read(_ssprk3_shu_osher(p.U0, p.rhs, p.dt))
    so, bu = r['shu_osher'], r['butcher']
    assert r['stages'] == 3
    assert so['alpha[2][0]'] == Fraction(3, 4) and so['alpha[2][1]'] == Fraction(1, 4)
    assert so['beta[2][1]'] == Fraction(1, 4) and 'beta[2][0]' not in so
    assert so['alpha[3][2]'] == Fraction(2, 3) and so['beta[3][2]'] == Fraction(2, 3)
    assert bu['A[2][1]'] == 1 and bu['A[3][1]'] == Fraction(1, 4) and bu['A[3][2]'] == Fraction(1, 4)
    assert (bu['b[1]'], bu['b[2]'], bu['b[3]']) == (Fraction(1, 6), Fraction(1, 6), Fraction(2, 3))
    assert bu['c[2]'] == 1 and bu['c[3]'] == Fraction(1, 2)
    assert not any(k.startswith('u0coef') for k in bu)


def test_probe_keeps_float_literals_as_binary_values():
    p = Probe()
    k1 = p.rhs(p.U0)
    k2 = p.rhs(p.U0 + p.dt * k1)
    out = p.U0 + 1. / 6. * p.dt * (np.float64(2.0) * k1 + k2)
    bu = p.read(out)['butcher']
    assert isinstance(bu['b[1]'], float) and bu['b[1]'] == (1. / 6.) * 2.0
    assert exact(bu['b[2]'])['value'] == '%d/%d' % Fraction(1. / 6.).as_integer_ratio()
    assert exact(bu['b[2]'])['float'] is True


def test_results_json_population():
    path = os.path.join(ROOT, 'exec_spike', 'results.json')
    assert os.path.exists(path), "exec_spike/results.json is committed on main"
    with open(path) as fh:
        first = fh.readline()
        assert 'EXPLORATORY' in first
    data = json.load(open(path))
    assert data['note'].startswith('EXPLORATORY')
    pop = set()
    for f in glob.glob(os.path.join(ROOT, 'extracted', '*', 'adjudicated.json')):
        d = json.load(open(f))
        for r in d['regions']:
            for a in r.get('artifacts') or []:
                if a.get('type_T'):
                    pop.add((d['repository'], a['artifact_id']))
    assert len(pop) == 74
    keys = [(a['repository'], a['artifact_id']) for a in data['artifacts']]
    assert len(keys) == len(set(keys)) == 74
    assert set(keys) == pop


def test_adapter_hashes_match_committed_adapters():
    import hashlib
    repo_root = os.path.join(ROOT, '..', '..')
    for f in glob.glob(os.path.join(ROOT, 'exec_spike', 'out', '*.json')):
        d = json.load(open(f))
        with open(os.path.join(repo_root, d['adapter']), 'rb') as fh:
            assert hashlib.sha256(fh.read()).hexdigest() == d['adapter_sha256'], d['adapter']

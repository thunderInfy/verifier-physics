"""Route (b), round 2 adapter: moose SSPRK gold-value script (ACCEPTING adapter: SSPRK.solveStep runs with only its
right-hand side argument replaced by the tagging probe). The three artifacts carry a G1 (schema) cause under both
loaders, so they cannot qualify (AMENDMENT route (b) (6)); they are run for the EXPLORATORY probe row (AMENDMENT (3)).
Copied from exec_spike/adapters/idaholab__moose.py; changes: t_old is the probe's t0 leaf (was 0), the output fields
of exec_r2/run_adapter.py.

Source: git archive of idaholab/moose at the record's commit, only the directory
test/tests/time_integrators/explicit_ssp_runge_kutta/ (the script imports only numpy and math).

Call path (test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py at the commit):
- Importing the script runs it: class SSPRK at 17, the three tables ssprk11 / ssprk22 / ssprk33 built at 61, 62,
  63-68, and the float gold-value loop at 70ff (prints numbers; harmless).
- Tagging: SSPRK.solveStep(u_old, f, dt, t_old) at 35-45 is called on each table object with u_old = U0,
  f = the tagging probe, dt = symbol, t_old = t0. solve() (25-33) is not called: its while loop over t would never
  end with a symbolic step.
- Table read (cross-check, not a position source): a, b, c stored by SSPRK.__init__ (18-23), floats converted exactly.

What is replaced: only the right-hand side `f` (an argument of solveStep). Nothing in the script is edited.
Positions: the probe's Shu-Osher reading of the code's own stage values. c: from the time argument of each f call.
"""
import importlib.util
import os

from probe import Probe

REPOSITORY = 'idaholab/moose'
COMMIT = '3ecc5d2d590b53bdb3087a2c599fed762e918e66'
FILE = 'test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py'

ARTIFACTS = [('T0030.1', 'ssprk11', '61'), ('T0030.2', 'ssprk22', '62'), ('T0030.3', 'ssprk33', '63-68')]


def extract(src):
    spec = importlib.util.spec_from_file_location('compute_gold_values', os.path.join(src, FILE))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = []
    for aid, name, line in ARTIFACTS:
        tab = getattr(mod, name)
        p = Probe()
        final = tab.solveStep(p.U0, p.rhs, p.dt, p.t0)
        table = {}
        for r, row in enumerate(tab.a):
            for k, v in enumerate(row):
                table['a[%d][%d]' % (r, k)] = float(v)
        for r, v in enumerate(tab.b):
            table['b[%d]' % r] = float(v)
        for r, v in enumerate(tab.c):
            table['c[%d]' % r] = float(v)
        reading = p.read(final)
        reading['table_as_stored'] = table
        out.append({'artifact_id': aid, 'status': 'ACCEPTING', 'method': 'tagging probe (step code)',
                    'calls': ['%s:%s' % (FILE, x) for x in ['17 SSPRK', '18-23 __init__', line + ' ' + name,
                                                            '35-45 solveStep']],
                    'replaced': 'f, the right-hand side argument of solveStep',
                    'form': 'shu_osher', 'positions_from': 'code', 'c_source': 'time argument',
                    'reading': reading})
    return out

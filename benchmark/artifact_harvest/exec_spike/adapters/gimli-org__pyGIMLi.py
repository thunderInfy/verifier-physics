"""EXPLORATORY adapter (execution-extraction spike, not a round-2 result): pyGIMLi RungeKutta.step.

Source: git archive of gimli-org/pyGIMLi at the record's commit; `pygimli` is imported from that tree, its compiled
core from the PyPI wheel `pgcore` (no build).

Call path (pygimli/solver/solver.py at the commit):
- class RungeKutta at 2709; __init__(solver) at 2727 stores `solver`; the branch is chosen by `self.order` (set to 5
  at 2731; the adapter sets it to 1, 3 or 4 on the instance).
- step() at 2763 reads self.time, self.dt, self.tMax (2765-2766), self.u, and calls
  self.solver.explicitRHS(u, t) (2770, 2775/2778/2781, 2787/2789/2791/2793).
- start() (2748) is not called: it computes int(np.ceil(tMax/dt)) at 2750, which needs a number dt. The adapter sets
  the four attributes start() would set and step() reads (time = 0, dt = symbol, tMax = 1, u = U0) on the instance.

What is replaced: only the right-hand side. `solver` is a bare object whose explicitRHS is the tagging probe
(probe.Probe.rhs). Nothing in pygimli is edited or patched.
"""
import types

from probe import Probe

REPOSITORY = 'gimli-org/pyGIMLi'
COMMIT = '70fbea8fa9422657524123203b232416d6af2627'
FILE = 'pygimli/solver/solver.py'

ARTIFACTS = [
    ('T0002.1', 1, ['2763 step', '2768-2772 order == 1']),
    ('T0002.2', 3, ['2763 step', '2774-2783 order == 3']),
    ('T0002.3', 4, ['2763 step', '2785-2795 order == 4']),
]


def extract(src):
    from pygimli.solver.solver import RungeKutta
    out = []
    for aid, order, lines in ARTIFACTS:
        p = Probe()
        solver = types.SimpleNamespace(explicitRHS=p.rhs)
        rk = RungeKutta(solver)
        rk.order = order
        rk.time, rk.dt, rk.tMax, rk.u = 0, p.dt, 1, p.U0
        rk.step()
        out.append({'artifact_id': aid, 'executable': True, 'method': 'tagging',
                    'calls': ['%s:%s' % (FILE, x) for x in ['2709 RungeKutta', '2727 __init__'] + lines],
                    'replaced': 'solver.explicitRHS (the RHS) on a bare solver object; attributes order, time, dt, '
                                'tMax, u set on the instance',
                    'reading': p.read(rk.u)})
    return out

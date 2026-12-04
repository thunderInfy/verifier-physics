"""Route (b), round 2 adapter: pyGIMLi RungeKutta.step (ACCEPTING: the step function runs with only its right-hand
side replaced by the tagging probe). Copied from exec_spike/adapters/gimli-org__pyGIMLi.py; changes: the step's start
time is the probe's t0 leaf (was the number 0), the output fields of exec_r2/run_adapter.py.

Source: git archive of gimli-org/pyGIMLi at the record's commit; `pygimli` is imported from that tree, its compiled
core from the PyPI wheel `pgcore` 1.6.0 (no build).

Call path (pygimli/solver/solver.py at the commit):
- class RungeKutta at 2709; __init__(solver) at 2727 stores `solver` (2729); the branch is chosen by `self.order`
  (set to 5 at 2731; the adapter sets it to 1, 3 or 4 on the instance).
- step() at 2763 compares self.time + self.dt with self.tMax (2765), then calls self.solver.explicitRHS(u, t)
  (order 1: 2770-2771; order 3: 2775, 2778, 2781; order 4: 2787-2794) and combines the stages (2772; 2776, 2779,
  2783; 2795).
- start() (2748) is not called: it computes int(np.ceil(tMax/dt)) at 2750, which needs a number dt. The adapter sets
  the four attributes start() would set and step() reads (time = t0, dt = symbol, tMax = 1, u = U0) on the instance.

What is replaced: only the right-hand side. `solver` is a bare object whose explicitRHS is the tagging probe
(probe.Probe.rhs). Nothing in pygimli is edited or patched. Positions: the probe's Shu-Osher reading of the code's
own stage values (positions from the code). c: from the time argument of each explicitRHS call.
"""
import types

from probe import Probe

REPOSITORY = 'gimli-org/pyGIMLi'
COMMIT = '70fbea8fa9422657524123203b232416d6af2627'
FILE = 'pygimli/solver/solver.py'

ARTIFACTS = [
    ('T0002.1', 1, ['2765 tMax check', '2768-2772 order == 1: explicitRHS 2770-2771, update 2772']),
    ('T0002.2', 3, ['2765 tMax check', '2774-2783 order == 3: explicitRHS 2775, 2778, 2781; stages 2776, 2779, 2783']),
    ('T0002.3', 4, ['2765 tMax check', '2785-2795 order == 4: explicitRHS 2787-2794 (time arguments 2788, 2790, 2792, 2794); update 2795']),
]


def extract(src):
    from pygimli.solver.solver import RungeKutta
    out = []
    for aid, order, lines in ARTIFACTS:
        p = Probe()
        solver = types.SimpleNamespace(explicitRHS=p.rhs)
        rk = RungeKutta(solver)
        rk.order = order
        rk.time, rk.dt, rk.tMax, rk.u = p.t0, p.dt, 1, p.U0
        rk.step()
        out.append({'artifact_id': aid, 'status': 'ACCEPTING', 'method': 'tagging probe (step code)',
                    'calls': ['%s:%s' % (FILE, x) for x in ['2709 RungeKutta', '2727 __init__', '2763 step'] + lines],
                    'replaced': 'solver.explicitRHS (the right-hand side) on a bare solver object; attributes order, '
                                'time, dt, tMax, u set on the instance',
                    'form': 'shu_osher', 'positions_from': 'code', 'c_source': 'time argument',
                    'reading': p.read(rk.u)})
    return out

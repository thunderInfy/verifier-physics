"""Round-3 adapter: pyGIMLi RungeKutta.step as a step map step(t, y, h, f) (benchmark/ARTIFACT_PREREG.md s13.1).

Source: gimli-org/pyGIMLi at 70fbea8fa9422657524123203b232416d6af2627 (the round-1/2 record commit), file
pygimli/solver/solver.py (sha256 74eada56517239d8ed3a5a2ed2091d404489bc366d2ecb2ab00811fd54477113), imported from a
git archive of that commit with the PyPI wheel pgcore 1.6.0 for the compiled core (the route (b) venv recipe,
benchmark/artifact_harvest/exec_r2/scripts/install.sh). Nothing in pygimli is edited.

Call path: RungeKutta(solver) (2709, __init__ 2727), the attributes start() would set (time, dt, tMax, u; resU for
order 5) set on the instance as in the route (b) adapter, then step() (2763). The right-hand side solver.explicitRHS(u,
t) is the probe's f with its arguments swapped (this file is glue: no raise site is placed here). Contract: 'state'
(step() returns self.u, the new state). tMax = 1 >= t + h at every probed pair, so the dt clamp at 2765 does not fire.
"""
import os
import types

GLUE = (os.path.abspath(__file__),)
CONTRACT = "state"
SHAPE = None


def maps(src):
    import sys
    sys.path.insert(0, src)
    from pygimli.solver.solver import RungeKutta

    def make(order):
        def step(t, y, h, f):
            rk = RungeKutta(types.SimpleNamespace(explicitRHS=lambda u, tt: f(tt, u)))
            rk.order = order
            rk.time, rk.dt, rk.tMax, rk.u, rk.resU = t, h, 1, y, 0
            return rk.step()
        return step

    return {f"pyGIMLi RungeKutta.step order={o}": make(o) for o in (1, 3, 4, 5)}

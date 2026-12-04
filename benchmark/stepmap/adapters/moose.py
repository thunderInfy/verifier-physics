"""Round-3 adapter: moose SSPRK.solveStep (the SSP Runge-Kutta gold-value script) as a step map step(t, y, h, f).

Source: idaholab/moose at 3ecc5d2d590b53bdb3087a2c599fed762e918e66, file
test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py (sha256
f5e3c20785274d50bc329e2cbfdd04bcea8c09fad91350ef45db5cf30dd8fc7d); it imports only numpy and math. Importing it runs
its float gold-value loop (harmless). Call path: SSPRK (17), the tables ssprk11 / ssprk22 / ssprk33 (61-68),
solveStep(u_old, f, dt, t_old) (35-45) with f the probe's f (its own argument order f(u, t), swapped here: glue).
Contract: 'state'. Nothing in the script is edited.
"""
import importlib.util
import os

GLUE = (os.path.abspath(__file__),)
CONTRACT = "state"
SHAPE = None
FILE = "test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py"


def load(path, name="compute_gold_values"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def table_maps(mod, label="moose"):
    def make(tab):
        def step(t, y, h, f):
            return tab.solveStep(y, lambda u, tt: f(tt, u), h, t)
        return step
    return {f"{label} SSPRK.solveStep {n}": make(getattr(mod, n)) for n in ("ssprk11", "ssprk22", "ssprk33")}


def maps(src):
    return table_maps(load(os.path.join(src, FILE)))

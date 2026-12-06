"""Round 5 adapter (Python). Read CONTRACT.md first. Replace every <...>; keep every name defined below.

Function string (FUNCTION.txt, verbatim): HalfStepHeun
Step site (path:line of the code that executes one step): halfheun/integrators.py:15 (HalfStepHeun.step)
Call path, one line per hop from the function string to the step site, each with path:line:
  halfheun/__init__.py:1 (HalfStepHeun exported from .integrators)
  halfheun/integrators.py:5 (class HalfStepHeun)
  halfheun/integrators.py:8 (__init__(rhs, t0, u0, dt))
  halfheun/integrators.py:14 (def step(self))
  halfheun/integrators.py:15 (self.u = two_half_steps(self.t, self.u, self.dt, self.rhs))
Non-forced choices (each also in resolution.json 'choices'): resolution (HalfStepHeun.step vs solve / two_half_steps);
  state shape SHAPE = None (scalar).
"""
import os

GLUE = (os.path.abspath(__file__),)   # this file is glue: no raise site in it is a repository site
CONTRACT = "state"                    # HalfStepHeun.step returns the new state self.u
SHAPE = None                          # scalar state (a choice: recorded)
LABEL = "HalfStepHeun.step"
CONSTRUCTION_LOG = "adapter_construction_errors.txt"


def _construction_failed(e):
    """Call from an `except Exception as e:` around building the repository's objects (not around the step call)."""
    msg = (str(e).splitlines() or [type(e).__name__])[0]
    with open(CONSTRUCTION_LOG, "a") as fh:
        fh.write(f"{type(e).__name__}: {msg}\n")
    raise RuntimeError(f"AdapterConstructionFailed: {type(e).__name__}: {msg}") from e


def maps(src):
    """src: the root of the repository's source at its record commit. Returns exactly one entry {LABEL: step}."""
    import sys
    sys.path.insert(0, src)
    from halfheun.integrators import HalfStepHeun

    def step(t, y, h, f):
        """One HalfStepHeun step from (t, y) with step size h; f(t, y) is passed directly as rhs(t, u)."""
        try:
            integrator = HalfStepHeun(f, t, y, h)
        except Exception as e:
            _construction_failed(e)
        y_next = integrator.step()
        return y_next

    return {LABEL: step}

"""Round 5 adapter (Python). DEV ONLY: our reference answer for the dry run (benchmark/adapters_r5/dry_run.md),
written by us from the dev input folder benchmark/adapters_r5/dev/inputs/halfheun; the clean-room session never
sees it.

Function string (FUNCTION.txt, verbatim): HalfStepHeun
Step site (path:line of the code that executes one step): halfheun/integrators.py:15
Call path: halfheun/__init__.py:1 (exported) -> halfheun/integrators.py:5 (class HalfStepHeun) ->
  halfheun/integrators.py:14 (HalfStepHeun.step) -> halfheun/integrators.py:15 (two_half_steps call)
Non-forced choices: SHAPE None (the code accepts any state supporting + and *).
"""
import os

GLUE = (os.path.abspath(__file__),)
CONTRACT = "state"
SHAPE = None
LABEL = "HalfStepHeun.step"
CONSTRUCTION_LOG = "adapter_construction_errors.txt"


def _construction_failed(e):
    msg = (str(e).splitlines() or [type(e).__name__])[0]
    with open(CONSTRUCTION_LOG, "a") as fh:
        fh.write(f"{type(e).__name__}: {msg}\n")
    raise RuntimeError(f"AdapterConstructionFailed: {type(e).__name__}: {msg}") from e


def maps(src):
    import sys
    sys.path.insert(0, src)
    from halfheun.integrators import HalfStepHeun

    def step(t, y, h, f):
        try:
            it = HalfStepHeun(f, t, y, h)
        except Exception as e:
            _construction_failed(e)
        return it.step()

    return {LABEL: step}

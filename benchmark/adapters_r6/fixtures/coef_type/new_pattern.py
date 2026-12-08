"""SYNTHETIC FIXTURE (benchmark/adapters_r6/fixtures/coef_type; no repository), Python twin of new_pattern.jl: the
same toy forward Euler step, its coefficient built in COEF_TYPE (round 6 template) and handed to the step."""
import os
from fractions import Fraction

GLUE = (os.path.abspath(__file__),)
CONTRACT = "state"
SHAPE = None
LABEL = "toy euler (new pattern)"
CONSTRUCTION_LOG = "adapter_construction_errors.txt"
COEF_TYPE = Fraction


def _construction_failed(e):
    msg = (str(e).splitlines() or [type(e).__name__])[0]
    with open(CONSTRUCTION_LOG, "a") as fh:
        fh.write(f"{type(e).__name__}: {msg}\n")
    raise RuntimeError(f"AdapterConstructionFailed: {type(e).__name__}: {msg}") from e


def _tableau(rt):           # the toy code's coefficient constructor, in a given number type
    return {"b": rt(1)}


def _step(tab, t, y, h, f):
    return y + (h * tab["b"]) * f(t, y)


def maps(src):
    def step(t, y, h, f):
        try:
            tab = _tableau(COEF_TYPE)
        except Exception as e:
            _construction_failed(e)
        return _step(tab, t, y, h, f)
    return {LABEL: step}

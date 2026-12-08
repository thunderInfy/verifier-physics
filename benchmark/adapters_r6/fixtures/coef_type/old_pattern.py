"""SYNTHETIC FIXTURE (benchmark/adapters_r6/fixtures/coef_type; no repository), Python twin of old_pattern.jl: a toy
forward Euler step whose set-up builds its coefficient in the state's own type. Passes a float smoke call; fails
under the probe's types (LinearForm(1) is not a constructor call the probe's forms accept)."""
import os

GLUE = (os.path.abspath(__file__),)
CONTRACT = "state"
SHAPE = None
LABEL = "toy euler (old pattern)"
CONSTRUCTION_LOG = "adapter_construction_errors.txt"


def _construction_failed(e):
    msg = (str(e).splitlines() or [type(e).__name__])[0]
    with open(CONSTRUCTION_LOG, "a") as fh:
        fh.write(f"{type(e).__name__}: {msg}\n")
    raise RuntimeError(f"AdapterConstructionFailed: {type(e).__name__}: {msg}") from e


def _setup(y):              # the toy code's own set-up: coefficient in the state's type
    return {"b": type(y)(1)}


def _step(tab, t, y, h, f):
    return y + (h * tab["b"]) * f(t, y)


def maps(src):
    def step(t, y, h, f):
        try:
            tab = _setup(y)
        except Exception as e:
            _construction_failed(e)
        return _step(tab, t, y, h, f)
    return {LABEL: step}

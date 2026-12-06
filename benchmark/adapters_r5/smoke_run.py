"""Round 5 smoke check, inner runner (Python adapters). Run by smoke.py under benchmark/stepmap/sb.sh with the
repository's environment Python:  python -I smoke_run.py ADAPTER.py SRC OUT.json

Loads the adapter, calls maps(SRC) (exactly one entry), builds the state (Float64: 1.0 for SHAPE None, else
numpy.ones(SHAPE)), and makes ONE call step(0.0, y, 0.125, f) with the zero right-hand side f(t, u) = 0 of u's
shape. Writes {stage, ok, constructs, called, returned, shape_ok, finite, contract_declared, traceback} and no
value of the state, the output or anything else numeric (s15 CLARIFICATION, ADAPTER BLINDNESS: the smoke check
reveals the contract only). The traceback lists frames as file, line and function, without source text, so a
rewrite that sees it never sees the failing adapter's code.  # S15-OPEN: traceback without source lines
"""
import importlib.util
import json
import math
import sys
import traceback

T0, DT = 0.0, 0.125  # S15-OPEN: the smoke harness values (t0, dt, a state of ones) are ours; s15 names none
MAX_TB = 20000


def _format(e, seen=None):
    seen = seen or set()
    seen.add(id(e))
    out = []
    if e.__cause__ is not None and id(e.__cause__) not in seen:
        out += _format(e.__cause__, seen)
        out.append("\nThe above exception was the direct cause of the following exception:\n")
    elif e.__context__ is not None and not e.__suppress_context__ and id(e.__context__) not in seen:
        out += _format(e.__context__, seen)
        out.append("\nDuring handling of the above exception, another exception occurred:\n")
    out.append("Traceback (most recent call last):")
    for fr in traceback.extract_tb(e.__traceback__):
        out.append(f'  File "{fr.filename}", line {fr.lineno}, in {fr.name}')
    out += [x.rstrip("\n") for x in traceback.format_exception_only(type(e), e)]
    return out


def tb_text(e):
    s = "\n".join(_format(e)) + "\n"
    return s if len(s) <= MAX_TB else s[:MAX_TB // 2] + "\n[... cut ...]\n" + s[-MAX_TB // 2:]


def run(adapter, src):
    res = {"stage": "load", "ok": False, "constructs": False, "called": False, "returned": None, "shape_ok": None,
           "finite": None, "contract_declared": None, "traceback": None}
    try:
        spec = importlib.util.spec_from_file_location("adapter_r5_smoke", adapter)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        res["contract_declared"] = getattr(mod, "CONTRACT", None)
        shape = mod.SHAPE
        res["stage"] = "maps"
        m = mod.maps(src)
        if not isinstance(m, dict) or len(m) != 1:
            raise TypeError(f"maps(src) must return a dict with exactly one entry, got {type(m).__name__} "
                            f"of length {len(m) if hasattr(m, '__len__') else '?'}")
        step = next(iter(m.values()))
        res["stage"] = "state"
        if shape is None:
            y = 1.0

            def f(t, u):
                return 0.0
        else:
            import numpy as np
            y = np.ones(tuple(shape))

            def f(t, u):
                return np.zeros(np.shape(u))
        res["constructs"] = True
        res["stage"] = "call"
        out = step(T0, y, DT, f)
        res["called"] = True
        res["stage"] = "check"
        if shape is None:
            res["returned"] = "scalar" if isinstance(out, (int, float)) or type(out).__name__.startswith("float") \
                else type(out).__name__
            res["shape_ok"] = res["returned"] == "scalar"
            res["finite"] = bool(res["shape_ok"] and math.isfinite(float(out)))
        else:
            import numpy as np
            res["returned"] = type(out).__name__
            res["shape_ok"] = tuple(np.shape(out)) == tuple(shape)
            try:
                res["finite"] = bool(res["shape_ok"] and np.all(np.isfinite(np.asarray(out, dtype=float))))
            except (TypeError, ValueError):
                res["finite"] = False
        res["ok"] = bool(res["shape_ok"] and res["finite"])
        if not res["ok"]:
            res["traceback"] = (f"smoke check: output {'not shape-correct' if not res['shape_ok'] else 'not finite'}"
                                f" (returned {res['returned']}, SHAPE {shape!r})\n")
    except BaseException as e:  # noqa: BLE001 (every failure is the result)
        res["traceback"] = tb_text(e)
    return res


def main(argv):
    adapter, src, out = argv
    res = run(adapter, src)
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

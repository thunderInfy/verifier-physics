"""Round 6 probe-typed smoke call, inner runner (Python adapters). Run by smoke_r6.py under benchmark/stepmap/sb.sh
with the repository's environment Python:  python -I smoke_typed_run.py ADAPTER.py SRC OUT.json

Loads the adapter, calls maps(SRC) (exactly one entry) and makes ONE probed call, physverify.stepmap.probe.probe_once,
at the probe's first (t, h) pair: the state, f, t and h are the probe's (LinearForm or a ProbeArray of them; exact t
and h, or floats if the adapter sets AS_FLOAT = True). FAIL iff the call ends in an error that is not the probe's own
stop (ProbeRaise, budget), or the template's construction log gained a line. Writes {stage, ok, called,
probe_stopped, construction_logged, traceback} and nothing numeric; the traceback has no source lines (smoke_run.py's
format, reused).
"""
import importlib.util
import os
import json
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CONSTRUCTION_LOG = "adapter_construction_errors.txt"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _nlog():
    if not os.path.exists(CONSTRUCTION_LOG):
        return 0
    with open(CONSTRUCTION_LOG, errors="replace") as fh:
        return sum(1 for x in fh.read().splitlines() if x)


def run(adapter, src):
    SR = _load("smoke_run_r5_for_r6", os.path.join(ROOT, "benchmark", "adapters_r5", "smoke_run.py"))
    res = {"stage": "load", "ok": False, "called": False, "probe_stopped": None, "construction_logged": None,
           "traceback": None}
    try:
        sys.path.insert(0, ROOT)
        from physverify.stepmap.forms import Budget, ProbeRaise
        from physverify.stepmap.probe import probe_once
        from physverify.stepmap.recognise import PAIRS
        sys.path.remove(ROOT)
        mod = _load("adapter_r6_smoke_typed", adapter)
        shape = mod.SHAPE
        as_float = bool(getattr(mod, "AS_FLOAT", False))
        res["stage"] = "maps"
        m = mod.maps(src)
        if not isinstance(m, dict) or len(m) != 1:
            raise TypeError("maps(src) must return a dict with exactly one entry")
        step = next(iter(m.values()))
        tb = []

        def wrapped(t, y, h, f):
            try:
                return step(t, y, h, f)
            except (ProbeRaise, Budget):
                raise
            except Exception as e:  # noqa: BLE001 - recorded, then re-raised for the probe
                tb.append(SR.tb_text(e))
                raise

        before = _nlog()
        res["stage"] = "call"
        t, h = PAIRS[0]
        r = probe_once(wrapped, float(t) if as_float else t, float(h) if as_float else h, shape)
        res["called"] = True
        res["stage"] = "check"
        res["probe_stopped"] = bool(r["raise"] is not None or r["budget"])
        res["construction_logged"] = _nlog() > before
        if r["error"] is not None:
            res["traceback"] = tb[0] if tb else r["error"] + "\n"
        elif res["construction_logged"]:
            with open(CONSTRUCTION_LOG, errors="replace") as fh:
                last = [x for x in fh.read().splitlines() if x][-1]
            res["traceback"] = f"construction failed under the probe's types: {last}\n"
        else:
            res["ok"] = True
    except BaseException as e:  # noqa: BLE001 (every failure is the result)
        res["traceback"] = SR.tb_text(e)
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

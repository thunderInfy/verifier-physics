"""One request per interpreter. No manifest lookup in measurement or replay."""

import sys
from pathlib import Path
from time import perf_counter_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
from protocol import ARCHIVE, decode, encode, estimate, require


def mark(name):
    global phase
    phase = name
    print(encode([name, perf_counter_ns()]).decode(), flush=True)


def prepare(pilot, data, side):
    if side == "point":
        return pilot.prepare(data)
    A = [list(map(pilot.rational, row)) for row in data["A"]]
    b = list(map(pilot.rational, data["b"]))
    if side == "nodepy":
        node = pilot.rk.ExplicitRungeKuttaMethod(A=pilot.np.array(A, object),
                                                b=pilot.np.array(b, object))
        for native, source in ((node.A, A), (node.b, b)):
            require(all(x.is_Rational for x in native.flat) and native.tolist() == source,
                    "NodePy mismatch")
        return None, node
    method = {"butcher": data}
    require(pilot.ssp.method_K(method)[0] == [row + [0] for row in A + [b]], "NumSpec mismatch")
    return method, None


def execute(side, data=None, settings=None, evidence=None):
    if side == "replay":
        import evidence as checker
        require("nodepy" not in sys.modules and "physverify" not in sys.modules, "replay imports")
        mark("replay")
        return checker.check(data, evidence)
    if side == "preflight":
        import preflight
        mark("pins")
        pins = preflight.verify()
        mark("imports")
    sys.path.insert(1, str(ARCHIVE))
    import pilot
    if side == "preflight":
        mark("prepare")
        return preflight.inspect_inputs(pilot, pins)
    if side in ("point", "generation"):
        import diagnostics
    mark("prepare")
    method, node = prepare(pilot, data, side)
    if side in ("nodepy", "numspec"):
        call = node.absolute_monotonicity_radius if node is not None else pilot.numspec_radius
        args = () if node is not None else (method,)
        mark("native")
        begin = perf_counter_ns()
        try:
            raw = call(*args, **(settings or {}))
        finally:
            end = perf_counter_ns()
            print(encode(["format", end, begin]).decode(), flush=True)
        return estimate(raw, settings["rmax"]) if node is not None else raw
    mark(side)
    if side == "generation":
        return diagnostics.generate(pilot, method)
    return diagnostics.point(pilot, data, method, node, pilot.rational(settings["r"]))


if __name__ == "__main__":
    mark("imports")
    request = decode(sys.stdin.buffer.read())
    try:
        result = execute(**request)
        mark("serialize")
        payload = encode({"status": "ok", "result": result})
    except Exception as exc:
        kind = type(exc).__name__
        status = "exception"
        if request["side"] == "replay":
            status = "rejected"
        elif kind in ("Unsupported", "NotImplementedError"):
            status = "unsupported"
        elif isinstance(exc, ValueError) and phase == "prepare":
            status = "input-mismatch"
        payload = encode(dict(status=status, error=kind))
    print(payload.decode(), flush=True)
    if phase == "serialize":
        mark("shutdown")

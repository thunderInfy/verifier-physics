"""Five-update adapters. Native imports occur only in the sandbox."""
import time

start = time.perf_counter(), time.process_time()

import json
import runpy
import sys
from contextlib import redirect_stdout
from fractions import Fraction as Q
from pathlib import Path
from unittest.mock import patch

ROOT = Path("/src")
RATIO = Q(1, 2)
PAD = Q(1, 10**8)


def stored(x):
    """Lossless for Python floats and finite mpmath mpf, including subnormals."""
    if hasattr(x, "_mpf_"):
        sign, man, exponent, bits = x._mpf_
        if bits < 0:
            raise ValueError("nonfinite mpf")
        return Q(-int(man) if sign else int(man)) * Q(2)**int(exponent)
    if type(x) in (int, Q) or isinstance(x, float):
        return Q(x)
    raise ValueError("unsupported endpoint")


def validate_rows(rows, width, mode, exact, steps=5):
    if mode not in ("dirichlet", "periodic") or len(rows) != steps + 1 or width < 3:
        raise ValueError("mode or horizon")
    for row in rows:
        if len(row) != width:
            raise ValueError("grid width")
        if mode == "dirichlet" and (row[0], row[-1]) != (rows[0][0], rows[0][-1]):
            raise ValueError("boundary copy")
        for a, b in row:
            if type(a) is not Q or type(b) is not Q or a > b:
                raise ValueError("invalid bounds")
            if exact and not -2 <= a <= b <= 2:
                raise ValueError("order argument outside CFL box")


def invariant(a, b, mode):
    if not -1/RATIO <= a <= b <= 1/RATIO:
        raise ValueError("unsupported induction interval")
    # H is increasing in both neighbors on this box. Its extrema
    # occur at constant pairs. Also check the copied endpoint image.
    image = [x/2 + RATIO*x*x/4 + x/2 - RATIO*x*x/4 for x in (a, b)]
    if mode == "dirichlet":
        image.extend([a, b])
    elif mode != "periodic":
        raise ValueError(mode)
    if min(image) < a or max(image) > b:
        raise ValueError("induction failed")


def evaluate(rows, mode, queries, exact):
    answers = {}
    for name, (k, targets) in queries.items():
        if k not in (1, 5):
            raise ValueError("unexpected row")
        limits = [tuple(map(Q, cell)) for cell in targets]
        if name != "envelope":
            (interval,) = limits
            invariant(*interval, mode)
            limits *= len(rows[k])
        elif k != 5:
            raise ValueError("unexpected envelope row")
        misses = []
        for i, ((a, b), (l, h)) in enumerate(zip(rows[k], limits, strict=True)):
            if l > h:
                raise ValueError("empty target")
            if a < l or b > h:
                misses.append((i, 0 if a < l else 1))
        if not exact:
            answer = {"status": "unknown" if misses else "numeric"}
        elif misses:
            i, j = misses[0]
            answer = dict(status="violation", site=i, row=k, value=str(rows[k][i][j]),
                          initial=[str(cell[j]) for cell in rows[0]])
        else:
            answer = {"status": "inclusion"}
        answers[name] = answer
    return answers


def slack(row, padded):
    result = []
    for (a, b), (l, h) in zip(row, padded, strict=True):
        lower, upper = Q(l)+PAD-a, b-(Q(h)-PAD)
        result.append(dict(lower=lower, upper=upper, under=min(lower, upper) < 0,
                           outside=max(lower, upper) > PAD))
    return result


def capture(ex):
    with patch.object(ex, "Driver") as driver:
        runpy.run_path(str(ROOT / "Phocus/run_burgers.py"))
        driver.assert_called_once()
        package, (u,), (bc,), (dt,), (dx,), (n,), _ = driver.call_args.args
    if (package[-1], bc, dt, dx, n, len(u)) != ("burgers", ["dirichlet"], 1, 2, 25, 20):
        raise ValueError("example changed")
    return package, u, dt, dx


def bounds(raw):
    return [[(stored(x.bounds.inf), stored(x.bounds.sup)) for x in row] for row in raw]


def phocus(ex, mode, mark):
    package, u, dt, dx = capture(ex)
    mark("input")
    synth, _, _ = ex.Compare_lax_friedrichs(package)
    mark("adapter")
    raw = synth(u, 5, dt, dx, [mode])
    mark("solve")
    rows = bounds(raw)
    diag = dict(cfl=ex.first_CFL_violation(ex.intervalize(raw), dx, dt, package[-1]),
                tv_upper=stored(ex.total_variation_bound(raw[-1]).sup))
    return rows, diag


def num_step(replay, expr, u, mode):
    v = replay.scalar_step(expr, u, RATIO)
    if mode == "dirichlet":
        v[0], v[-1] = u[0], u[-1]
    return v


def numspec(native, box, mode, mark):
    checks, load, replay = native
    spec = load(ROOT / "schemes/burgers-lax-friedrichs.json")
    if Q(spec["claims"]["monotone_cfl"]) != 1:
        raise ValueError("CFL changed")
    mark("input")
    expr = checks.update(spec)
    mark("adapter")
    proofs = [checks.consistency(spec), checks.monotonicity(spec)]
    if any(p["status"] != checks.VERIFIED for p in proofs):
        raise NotImplementedError("order or consistency unverified", proofs)
    mark("proof")
    rows = [box]
    for _ in range(5):
        lo, hi = zip(*rows[-1])
        rows.append(list(zip(num_step(replay, expr, lo, mode),
                             num_step(replay, expr, hi, mode), strict=True)))
    mark("solve")
    return rows, {"proofs": proofs}


def imports(side):
    sys.path[:0] = ["/src", "/src/Phocus"]
    if side == "phocus":
        import experiment
        return experiment
    if side == "numspec":
        from physverify.schemes import checks, load, replay
        return checks, load, replay
    raise ValueError(side)


def batch(side, mode, mark, queries=None):
    native = imports(side)
    import pilot
    mark("imports")
    box = list(zip(pilot.initial(-1), pilot.initial(1), strict=True))
    exact = side == "numspec"
    rows, diag = (numspec(native, box, mode, mark) if exact else phocus(native, mode, mark))
    validate_rows(rows, len(box), mode, exact)
    errors = [[a-l, b-h] for (a, b), (l, h) in zip(rows[0], box, strict=True)]
    if any(abs(x) > (0 if exact else Q(1, 10**15)) for pair in errors for x in pair):
        raise ValueError("initial translation")
    if queries is None:
        queries = json.load(sys.stdin)
    answers = evaluate(rows, mode, queries, exact)
    margins = slack(rows[5], queries["envelope"][1]) if "envelope" in queries else []
    mark("checking")
    return dict(rows=rows, diagnostics=diag, profile_errors=errors, answers=answers,
                envelope_slack=margins)


def main(side, mode):
    last = start

    def mark(phase):
        nonlocal last
        now = time.perf_counter(), time.process_time()
        print(json.dumps({phase: [x-y for x, y in zip(now, last)]}), file=sys.stderr)
        last = now

    try:
        with redirect_stdout(sys.stderr):
            data = batch(side, mode, mark)
        print(json.dumps(data, default=str, allow_nan=False), flush=True)
        mark("output")
    except MemoryError:
        sys.exit(70)
    except NotImplementedError:
        import traceback
        traceback.print_exc()
        sys.exit(71)
    except ValueError:
        import traceback
        traceback.print_exc()
        sys.exit(72)


if __name__ == "__main__":
    sys.path.insert(0, "/src")
    main(*sys.argv[1:])

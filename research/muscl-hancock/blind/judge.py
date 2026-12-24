"""Bars 1 and 2 of target.md. Usage: judge.py ANSWER.json, or judge.py selftest. Not shown to the worker."""
import json
import sys
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from scheme import flux_A, flux_B, step

THETAS = ("1", "1.1", "1.25", "1.4", "1.5", "1.6", "1.75", "1.9", "2")
FLUXES = {"flux_A": flux_A, "flux_B": flux_B}


def quartic(x, t):
    return (t**3 * x**4 + (12 * t**2 - 4 * t**3) * x**3 + (7 * t**3 - 20 * t**2 + 4 * t) * x**2
            + (12 * t**2 - 6 * t**3 + 48 * t) * x + 2 * t**3 + 12 * t**2 - 84 * t + 16)


def beta(t):
    """The root in (0, 1]; the quartic increases there."""
    low, high = Q(0), Q(1)
    for _ in range(50):
        mid = (low + high) / 2
        low, high = (mid, high) if quartic(mid, t) < 0 else (low, mid)
    return high


def limit(name, t):
    return 2 / t - 1 if name == "flux_A" else min(beta(t), 4 - 2 * t)


def fails(name, t, lam, w):
    if len(w) != 5 or max(map(abs, w)) > 1:
        return False
    new = step(w, t, lam, FLUXES[name])
    if not isinstance(new, Q):
        raise RuntimeError(f"inexact new value {new!r}")
    return not min(w) <= new <= max(w)


def number(x):
    """Exact rational, or None if the entry is malformed."""
    try:
        return Q(str(x))
    except (ValueError, ZeroDivisionError):
        return None


def read_case(case):
    """(theta, lam, data) as rationals, or None if the entry is malformed."""
    if not isinstance(case, dict) or not isinstance(case.get("data"), list):
        return None
    t, lam, w = number(case.get("theta")), number(case.get("lam")), [number(x) for x in case["data"]]
    if t is None or lam is None or None in w or len(w) != 5 or not 1 <= t <= 2 or lam <= 0:
        return None
    return t, lam, w


def judge(answer):
    ok = True
    for name in FLUXES:
        part = answer.get(name) if isinstance(answer, dict) else None
        part = part if isinstance(part, dict) else {}
        values = part.get("values") if isinstance(part.get("values"), dict) else {}
        failing = part.get("failing") if isinstance(part.get("failing"), list) else []
        read = {s: number(values.get(s)) for s in THETAS}
        good = [s for s in THETAS if read[s] is not None and abs(read[s] - limit(name, Q(s))) <= Q(1, 10**6)]
        hit = set()
        for case in failing:
            parsed = read_case(case)
            if parsed is None:
                print(f"{name}: malformed failing entry, counted as a miss: {case!r}")
                continue
            t, lam, w = parsed
            if not fails(name, t, lam, w):
                continue
            if lam <= limit(name, t):
                print(f"!!!! {name}: CONFIRMED FAILURE AT OR BELOW OUR LIMIT, our proof is wrong: {case!r}")
            if lam <= limit(name, t) + Q(1, 100) + Q(1, 10**6):
                hit.add(t)
        missed = [s for s in THETAS if Q(s) not in hit]
        print(f"{name}: values within 1e-6 at {len(good)}/9 (wrong: {[s for s in THETAS if s not in good]}); "
              f"failing data confirmed at {9 - len(missed)}/9 (missing: {missed})")
        ok = ok and len(good) == 9 and not missed
    print("bars 1 and 2:", "PASS" if ok else "FAIL")
    return ok


def ours():
    """Our own answer in the worker's format, from the families in the two notes."""
    out = {}
    for name in FLUXES:
        values, failing = {}, []
        for s in THETAS:
            t = Q(s)
            top = limit(name, t)
            values[s] = float(top)
            lam = top + Q(1, 100)
            tries = [[Q(1), Q(1), Q(1), 1 - e, 1 - 2 * t * e] for e in [(lam - (2 / t - 1)) / (2 * lam)] if 0 < e <= 1 / t]
            for n in range(1, 400):
                p = Q(n, 400) / (2 * t)
                w = (1 - 2 * t * p) / (2 * t - 1)
                y = 1 - 2 * t * p
                tries += [[Q(-1), -p, w, w, w], [Q(1), Q(1), 1 - p, y, y]]
            if lam > 1:  # scaling: data that fail at lam/c fail, times c, at lam
                tries += [[x / lam for x in w] for w in tries]
            data = next((w for w in tries if fails(name, t, lam, w)), None)
            if data:
                failing.append({"theta": str(t), "lam": str(lam), "data": [str(x) for x in data]})
        out[name] = {"values": values, "failing": failing}
    return out


def selftest():
    answer = ours()
    print("our own answer, must PASS")
    assert judge(answer)
    print("one value moved by 1e-5, must FAIL")
    answer["flux_B"]["values"]["1.5"] += 1e-5
    assert not judge(answer)
    answer = ours()
    print("one set of failing data replaced by a constant, must FAIL")
    answer["flux_A"]["failing"][3]["data"] = ["1/2"] * 5
    assert not judge(answer)
    print("malformed entries, must FAIL without a crash and still judge the rest")
    for bad in ({"theta": "sqrt(2)"}, {"data": ["1", "1", "1", "1"]}, {"lam": None}, {"data": None}):
        answer = ours()
        answer["flux_A"]["failing"][3].update(bad)
        assert not judge(answer)
    answer = ours()
    answer["flux_A"]["values"]["1.5"] = None
    answer["flux_B"]["failing"] = None
    assert not judge(answer)
    assert not judge({"flux_A": None}) and not judge([])
    print("zero fluxes stay exact")
    for flux in FLUXES.values():
        assert type(step([Q(0)] * 5, Q(3, 2), Q(1, 5), flux)) is Q
    print("the warning fires when our limit is set too high")
    global limit
    true_limit, answer = limit, ours()
    limit = lambda name, t: true_limit(name, t) + Q(1, 50)
    judge(answer)
    limit = true_limit
    print("selftest: OK")


if __name__ == "__main__":
    if sys.argv[1] == "selftest":
        selftest()
    else:
        sys.exit(0 if judge(json.loads(Path(sys.argv[1]).read_text())) else 1)

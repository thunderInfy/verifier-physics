"""Untimed relative to primary pairs. These calls have their own budget."""

from fractions import Fraction as Q
from time import perf_counter_ns

from probes import canonical, nonnegative
from protocol import TOLS, digest, encode


def generate(pilot, method):
    times = {}

    def instrument(name):
        original = getattr(pilot.ssp, name)

        def measured(*args):
            start = perf_counter_ns()
            try:
                return original(*args)
            finally:
                times.setdefault(name, []).append(perf_counter_ns()-start)

        setattr(pilot.ssp, name, measured)
        return original

    names = ("shu_osher_certificate", "class_witness")
    originals = {name: instrument(name) for name in names}
    try:
        result = pilot.numspec_radius(method)
    finally:
        for name in names:
            setattr(pilot.ssp, name, originals[name])
    return dict(generation_ns=times, result_sha256=digest(encode(result)))


def describe(data, r):
    v, B, P = canonical(data, r)
    rows = []
    for i, x in enumerate(v):
        role = "input" if i == 0 else "output" if i == len(v)-1 else "internal"
        row = dict(i=i, role=role, v=x)
        for key, values in (("B", B[i]), ("P", P[i])):
            low = min(values)
            row[key] = dict(values=values, minimum=low,
                            columns=[j for j, a in enumerate(values) if a == low],
                            signs="".join("+" if a > 0 else "-" if a < 0 else "0" for a in values))
        rows.append(row)
    return dict(rows=rows, vP=nonnegative(v, P), vB=nonnegative(v, B)), (v, P)


def compare(expected, pair, symbolic):
    errors, mixed = [], []
    for key, ref, actual in zip(("v", "P"), expected, pair, strict=True):
        for i, (a, b) in enumerate(zip(ref, actual, strict=True)):
            entries = [(a, b)] if key == "v" else zip(a, b, strict=True)
            for j, (x, y) in enumerate(entries):
                index = [key, i] if key == "v" else [key, i, j]
                if symbolic and not getattr(y, "is_Rational", False):
                    mixed.append([index, type(y).__name__, str(y)])
                elif Q(y) != x:
                    errors.append([index, str(y)])
    return dict(mixed=mixed, mismatches=errors)


def point(pilot, data, method, node, r):
    from sympy import Rational

    exact, ref = describe(data, r)
    K = pilot.ssp.method_K(method)[0]
    numspec = compare(ref, pilot.ssp.am_at(K, r), False)
    aux = node.canonical_shu_osher_form(Rational(r.numerator, r.denominator))
    nodepy = compare(ref, aux, True)
    cast = Q.from_float(float(r))
    rounded = {"A": [[Q.from_float(x) for x in row] for row in node.A.astype(float).tolist()],
               "b": list(map(Q.from_float, node.b.astype(float).tolist()))}
    binary, _ = describe(rounded, cast)
    native = [dict(tol=t, accepted=bool(node._is_absolutely_monotonic(float(r), t))) for t in TOLS]
    return dict(r=r, origin=r == 0, cast_error=cast-r, exact=exact, rounded=binary,
                numspec=numspec, nodepy_aux=nodepy, native=native)

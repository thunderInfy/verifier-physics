"""Sharp interface dissipation for even power entropies.

Run with Python 3.12
    python3 entropy_discovery.py
    python3 entropy_discovery.py --p 6 --r 1/5
    python3 entropy_discovery.py --r=-1
    python3 entropy_discovery.py | python3 entropy_discovery.py --check
    python3 entropy_discovery.py --self-test

Default output is a deterministic JSON array of certificates for 2,4,6.
--p selects one even integer. --r adds a rational parameter test, including
an exact counterexample when it fails. Use integers, fractions or finite
decimals. --check reads a nonempty certificate array from standard input
and checks each entry for its stated exponent and optional parameter.
All polynomial lists start at degree zero. Rational strings are exact,
including decimal interval endpoints. A root specified by a polynomial
and interval, together with a rational function of that root, is our
exact real algebraic representation. The decimal bounds are auxiliary.

Results of the default run (unused by the algorithm)
    p=2    1/3 at (-1,1)
    p=4    1/5 at (-1,1)
    p=6    -h(a) in [0.244970250756981, 0.244970250757151] at (1,a)
Here a is the unique positive zero in (0,1) of the emitted W for p=6,
in [0.259721745275101, 0.259721745275329]. Symmetries are given below.

Derivation
----------
Write M=max(|L|,|R|), d=R-L and Delta g=g(R)-g(L). From eta=u^p/p,
v=u^(p-1), f=u^2/2 and q=u^(p+1)/(p+1) we get
psi=v*f-q=(p-1)u^(p+1)/(2(p+1)). The required residual is
    Delta psi - Delta v * ((L^2+R^2)/4 - r*M*d/2).
Equal states give zero identically, including the only M=0 case.
Otherwise v is strictly increasing (odd power), so the residual is
    M*d*Delta v/2 * (r - T),     coefficient strictly positive,
    T = ((L^2+R^2)/2 - 2*Delta psi/Delta v)/(M*d).
Thus every pair imposes a lower bound. Positive scaling preserves T.
Swapping states negates T. Negating both also negates T since psi and
v are odd. Their composition (L,R) -> (-R,-L) preserves T.

For increasing states either R=M or L=-M, including ties. In the latter
case apply the composition. Divide by M to get (x,1), -1 <= x < 1.
This includes a zero at x=0, opposite signs, and both positive states.
The symmetries recover both negative states, either zero location and
all decreasing pairs. In particular both T=h(x) and T=-h(x) occur.
With S_k=1+x+...+x^(k-1), substitution gives
    h(x) = ((p+1)(1+x^2) S_(p-1) - 2(p-1) S_(p+1))
           / (2(p+1)(1-x) S_(p-1)) = N(x)/D(x).
Cancel one factor 1-x from the numerator and denominator. S_(p-1)
is positive by (1-x^(p-1))/(1-x) for x<1 and by summation at 1.
The code checks the cancellation and N(1)=0 (also follows by symmetry
of the original numerator coefficients about degree p/2 and sum zero).
Hence h extends to zero at 1. The added point cannot win since h(-1)>0.
We need precisely max |h| on this compact interval.

Certificate argument
--------------------
W=N'D-ND' has the sign of h'. On (-1,0) substitute x=-t/(1+t)
and multiply W by (1+t)^deg(W). The certificate gives the coefficients
of this polynomial, all nonpositive with negative constant. Check W
also at -1 and 0. On (0,1) test W directly. Either all coefficients
are nonpositive with negative constant, or their nonzero signs run
from minus to plus once and W(1)>0. In the latter case divide by x^j
where j is the first positive index. Negative terms have negative
exponents and positive terms have nonnegative exponents. The derivative
of the quotient is strictly positive for x>0, so the sign bracket
isolates the unique simple root a in (0,1). These finite sign tests
are required for each run. No assumption about untested p is needed.

Thus h decreases throughout, or decreases to h(a) and then increases
to zero. In the second case h(a)<0. The only possible winners are
h(-1) and -h(a). On [lo,hi] inside [0,1] enclose -N and D term by
term using monotonicity of powers, then take the extreme corner ratios
(D has positive constant and nonnegative coefficients). Refine until
strict separation and adequate precision. For a possible rational tie,
a common polynomial divisor of W and N+rD vanishes at a exactly when
the greatest common divisor changes sign across the bracket. Indeed
it divides W, whose only root there is simple. This also decides exact
equality for a rational parameter. Otherwise interval bounds converge
and strict comparisons terminate. A tied run retains both winners.

In JSON a winning x with orientation increasing denotes (x,1), decreasing
denotes (1,x). Include all positive multiples and simultaneous reversal
and negation. These are all distinct-state maximizers by strict monotonicity.
Every real r at least the winning value works by the positive coefficient
above. Every smaller real r fails at a maximizer. For rational r below
the maximum use the endpoint if possible, otherwise bisect around a
until a rational sample gives strictly negative original residual.
Continuity guarantees success. Replay computes v*f-q and the numerical
flux directly, independently of the reduced expression.

Trust and limits
----------------
This is a mathematical argument with executable arithmetic checks, not
a formal proof. Trust the derivation and elementary calculus above,
the implementation (including shared polynomial and interval routines),
and standard Python integer, fraction and JSON semantics. The checker
reconstructs the polynomial identities and sign data, verifies root
brackets, enclosures, winner comparisons and any parameter replay.
It does not need to trust the discovery bisection history. Output widths
are checked with exact fractions. No floating point decision is used.
The sign patterns are sufficient tests only. Unsupported patterns raise
an error. Large degrees or very long inputs may exhaust resources.
Use trusted local input. Only the stated two-state inequality is covered.
"""

import argparse
from fractions import Fraction as Q
import json
from math import comb
import sys


WIDTH = Q(1, 10**12)
DEFAULT = (2, 4, 6)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def trim(c):
    while len(c) > 1 and c[-1] == 0:
        c.pop()
    return c


def mul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            c[i+j] += u*v
    return trim(c)


def add(a, b, factor=1):
    c = a + [0] * max(0, len(b) - len(a))
    for i, v in enumerate(b):
        c[i] += factor*v
    return trim(c)


def derivative(c):
    return [i*c[i] for i in range(1, len(c))] or [0]


def value(c, x):
    y = 0
    for u in reversed(c):
        y = y*x + u
    return y


def common_root(w, f, lo, hi):
    """The bracket contains exactly one simple root of w, strictly inside."""
    a, b = w, f
    while b != [0]:
        while a != [0] and len(a) >= len(b):
            shifted = [0]*(len(a)-len(b)) + b
            a = add(a, shifted, -Q(a[-1], b[-1]))
        a, b = b, a
    return value(a, lo)*value(a, hi) < 0


def derive(p):
    require(type(p) is int and p >= 2 and p % 2 == 0, "need even p >= 2")
    s = [1]*(p-1)
    raw = add(mul([p+1, 0, p+1], s), [1]*(p+1), -2*(p-1))
    n = []
    total = 0
    for u in raw[:-1]:
        total += u
        n.append(total)
    d = mul([2*(p+1)], s)
    require(mul(n, [1, -1]) == raw and value(n, 1) == 0, "cancellation")
    require(d[0] > 0 and min(d) >= 0, "denominator coefficients")
    w = add(mul(derivative(n), d), mul(n, derivative(d)), -1)
    degree = len(w)-1
    transformed = [
        sum((-1)**i * w[i] * comb(degree-i, k-i) for i in range(k+1))
        for k in range(degree+1)
    ]
    require(value(w, -1) < 0 and w[0] < 0 and max(transformed) <= 0,
            "unsupported negative half")
    j = next((i for i, u in enumerate(w) if u > 0), None)
    if j is not None:
        require(min(w[j:]) >= 0 and value(w, 1) > 0, "unsupported positive half")
    endpoint = Q(value(n, -1), value(d, -1))
    require(endpoint > 0, "endpoint sign")
    return dict(p=p, N=n, D=d, W=w, negative_transform=transformed,
                first_positive_index=j, endpoint=str(endpoint))


def bounds(c, lo, hi):
    low = high = Q(0)
    for i, u in enumerate(c):
        a, b = u*lo**i, u*hi**i
        low += min(a, b)
        high += max(a, b)
    return low, high


def interior_range(data, lo, hi):
    numer = bounds([-u for u in data["N"]], lo, hi)
    denom = bounds(data["D"], lo, hi)
    ratios = [u/v for u in numer for v in denom]
    return min(ratios), max(ratios)


def refine(w, lo, hi):
    mid = (lo+hi)/2
    y = value(w, mid)
    if y == 0:  # Keep a strict bracket even for a rational zero.
        return (lo+mid)/2, (mid+hi)/2
    return (mid, hi) if y < 0 else (lo, mid)


def equal_at_root(data, r, lo, hi):
    return common_root(data["W"], add(data["N"], data["D"], r), lo, hi)


def decimal_bounds(low, high):
    scale = 10**15
    def render(k):
        return f"{k//scale}.{k%scale:015d}"
    require(0 <= low <= high, "nonnegative range expected")
    return [render(low*scale//1), render(-((-high*scale)//1))]


def isolate(data):
    endpoint = Q(data["endpoint"])
    lo, hi = Q(0), Q(1)
    tie = equal_at_root(data, endpoint, lo, hi)
    while True:
        lo, hi = refine(data["W"], lo, hi)
        low, high = interior_range(data, lo, hi)
        if (hi-lo <= WIDTH/4 and high-low <= WIDTH/4 and low > 0
                and (tie or high < endpoint or low > endpoint)):
            return [str(lo), str(hi)]


def conclude(data, bracket):
    """Check supplied isolation evidence and deduce all maximizers."""
    endpoint = Q(data["endpoint"])
    winners = [dict(x="-1", orientation="increasing", threshold="h(-1)")]
    best = (endpoint, endpoint)
    result = {}
    if data["first_positive_index"] is not None:
        lo, hi = map(Q, bracket)
        w = data["W"]
        require(0 <= lo < hi <= 1 and hi-lo <= WIDTH, "root width")
        require(value(w, lo) < 0 < value(w, hi), "root signs")
        low, high = interior_range(data, lo, hi)
        require(0 < low <= high and high-low <= WIDTH, "interior range")
        result.update(a_bracket=bracket, a_decimal=decimal_bounds(lo, hi),
                      interior_decimal=decimal_bounds(low, high))
        interior = dict(x="a", orientation="decreasing", threshold="-h(a)")
        if low > endpoint:
            winners = [interior]
            best = low, high
        elif high >= endpoint:
            require(equal_at_root(data, endpoint, lo, hi), "unresolved comparison")
            winners.append(interior)
    else:
        require(bracket is None, "unexpected root")
    result.update(winners=winners, least_r_decimal=decimal_bounds(*best))
    for key, interval in result.items():
        if key.endswith("_decimal"):
            left, right = map(Q, interval)
            require(0 <= right-left <= WIDTH, "decimal width")
    return result


def residual(p, left, right, r):
    left, right, r = map(Q, (left, right, r))
    def v(u):
        return u**(p-1)
    def psi(u):
        return v(u)*(u**2/2) - u**(p+1)/(p+1)
    flux = (left**2 + right**2)/4 - r/2*max(abs(left), abs(right))*(right-left)
    return psi(right)-psi(left) - (v(right)-v(left))*flux


def test_parameter(data, r):
    p = data["p"]
    def failure(left, right):
        y = residual(p, left, right, r)
        require(y < 0, "replay did not violate")
        return dict(r=str(r), satisfies=False, L=str(left), R=str(right),
                    residual=str(y))

    if r < Q(data["endpoint"]):
        return failure(-1, 1)
    success = dict(r=str(r), satisfies=True)
    if data["winners"][0]["x"] == "-1":
        return success
    lo, hi = map(Q, data["a_bracket"])
    if equal_at_root(data, r, lo, hi):
        return success
    while True:
        mid = (lo+hi)/2
        if residual(p, 1, mid, r) < 0:
            return failure(1, mid)
        if interior_range(data, lo, hi)[1] <= r:
            return success
        lo, hi = refine(data["W"], lo, hi)


def discover(p, r=None):
    data = derive(p)
    bracket = None if data["first_positive_index"] is None else isolate(data)
    data.update(conclude(data, bracket))
    if r is not None:
        data["parameter"] = test_parameter(data, Q(r))
    return data


def check(record):
    data = derive(record["p"])
    data.update(conclude(data, record.get("a_bracket")))
    if "parameter" in record:
        query = record["parameter"]
        r = Q(query["r"])
        if query["satisfies"] is False:
            left, right = Q(query["L"]), Q(query["R"])
            y = residual(data["p"], left, right, r)
            require(y < 0, "invalid violation")
            data["parameter"] = dict(r=str(r), satisfies=False, L=str(left),
                                     R=str(right), residual=str(y))
        else:
            data["parameter"] = test_parameter(data, r)
    require(json.dumps(data, sort_keys=True) == json.dumps(record, sort_keys=True),
            "certificate mismatch")


def self_test():
    for p in DEFAULT:
        data = discover(p)
        check(data)
        low, high = map(Q, data["least_r_decimal"])
        for r, expected in [(low-WIDTH, False), (high, True), (Q(-1), False)]:
            trial = dict(data, parameter=test_parameter(data, r))
            check(trial)
            require(trial["parameter"]["satisfies"] is expected, "threshold test")
        if data["winners"][0]["x"] == "a":
            lo, hi = map(Q, data["a_bracket"])
            for _ in range(80):
                lo, hi = refine(data["W"], lo, hi)
            lower, upper = interior_range(data, lo, hi)
            require(not test_parameter(data, lower-WIDTH**4)["satisfies"], "near miss")
            require(test_parameter(data, upper)["satisfies"], "near success")
        for left in map(Q, range(-3, 4)):
            for right in map(Q, range(-3, 4)):
                require(residual(p, left, right, high) >= 0, "grid")
                if left == right:
                    require(residual(p, left, right, -1) == 0, "equal states")
                    continue
                m = max(abs(left), abs(right))
                x = min(left, right)/m if max(left, right) == m else -max(left, right)/m
                t = value(data["N"], x)/value(data["D"], x)
                require(residual(p, left, right, t if left < right else -t) == 0,
                        "normalization")
        for bad in [dict(data, W=[0]), dict(data, winners=[]),
                    dict(data, least_r_decimal=["0", "0"])]:
            try:
                check(bad)
            except ValueError:
                continue
            raise ValueError("corrupt certificate accepted")
    require(common_root([-1, 0, 2], [-1, -1, 2, 2], Q(0), Q(1)), "shared root")
    require(not common_root([-1, 0, 2], [-1, 2], Q(0), Q(1)), "distinct roots")


def main():
    parser = argparse.ArgumentParser(description="Certify even-power interface bounds")
    parser.add_argument("--p", type=int)
    parser.add_argument("--r", type=Q)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if (args.check or args.self_test) and (args.p is not None or args.r is not None):
        parser.error("use --p and --r only in discovery mode")
    if args.check:
        records = json.load(sys.stdin)
        require(isinstance(records, list) and records, "expected nonempty array")
        for record in records:
            check(record)
        output = dict(verified=[record["p"] for record in records])
    elif args.self_test:
        self_test()
        output = dict(self_test="passed", exponents=DEFAULT)
    else:
        output = [discover(p, args.r) for p in (DEFAULT if args.p is None else [args.p])]
        for record in output:
            check(record)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    sys.set_int_max_str_digits(0)  # Allow large rational replays on trusted input.
    try:
        main()
    except (ValueError, TypeError, KeyError, ZeroDivisionError, AttributeError) as error:
        sys.exit(f"error {error}")

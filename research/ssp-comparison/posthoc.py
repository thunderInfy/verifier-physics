"""Post hoc SSP(12,2) deduction from sealed returns, without a native trace."""

from fractions import Fraction as Q
from math import isfinite

import offline
from probes import canonical, nonnegative
from protocol import ACCS, decode, inputs, require

TOL = 3e-16
H = Q(200, 2**21)
MID = 115343 * H
NEAR = 11 - Q(1, 10**12)


def sealed_case():
    summary = offline.reconstruct(offline.load())["summary.json"]
    return decode(summary)["cases"]["ssp_12_2"]


def check_returns(pairs):
    require([p["rep"] for p in pairs] == list(range(4)), "repetitions")
    for pair in pairs:
        cells = [pair["primary"], *pair["sensitivity"]]
        strict = [c for c in cells if c["settings"]["tol"] == TOL]
        require(tuple(c["settings"]["acc"] for c in strict) == ACCS, "accuracies")
        for cell in strict:
            cfg = cell["settings"]
            require(cfg["rmax"] == 200 and 0 < cfg["acc"] < H, "search bounds")
            require(cell["status"] == "estimate", "censored or failed search")
            raw = float(cell["raw"])
            require(isfinite(raw) and raw < 200 - cfg["acc"], "finite lower return")
            lo = Q(cell["binary"])
            require(lo == Q.from_float(raw), "binary return")
            # The unique containing cell has the odd (new) grid point as its upper end.
            require(115342 * H < lo < MID, "level-21 interior")


def predicates(data, r, rounded):
    cast = offline.binary if rounded else Q
    table = dict(A=[list(map(cast, row)) for row in data["A"]], b=list(map(cast, data["b"])))
    r = cast(r)
    v, B, P = canonical(table, r)
    a, b = table["A"][1][0], table["b"][0]
    d = 1 - r*a
    require(0 < b < a, "weights")
    require(v == [d**i for i in range(12)] + [1 - b/a*(1 - d**12)], "v formula")
    for i in range(13):
        weight = a if i < 12 else b
        require(B[i] == [weight*d**(i-1-j) if j < i else 0 for j in range(13)], "B formula")
        require(P[i] == [r*x for x in B[i]], "P formula")
    if r == 11:
        require(v[1] == (-Q(1, 2**55) if rounded else 0), "endpoint v[1]")
    else:
        require(0 < d < 1, "interior d")
    result = [nonnegative(v, P), nonnegative(v, B)]
    require(result == [not (rounded and r == 11)]*2, "feasibility")
    return result


def check_points(points):
    require(MID == 11 - Q(9, 2**18) < offline.binary(NEAR) < 11, "radius order")
    data = inputs()["ssp_12_2"]
    for r in (MID, NEAR, Q(11)):
        checks = dict(exact=predicates(data, r, False), rounded=predicates(data, r, True))
        if r == MID:
            continue  # No recorded point decision at the inferred midpoint.
        matches = [p for p in points if Q(p["r"]) == r]
        require(len(matches) == 1 and matches[0]["status"] == "ok", "point record")
        point = matches[0]
        require(point["predicates"] == checks, "recorded predicates")
        native = [x["accepted"] for x in point["native"] if x["tol"] == TOL]
        require(len(native) == 1 and native[0] is True, "strict native acceptance")


if __name__ == "__main__":
    case = sealed_case()
    check_returns(case["pairs"])
    check_points(case["points"])
    print(f"Post hoc inference from 8 returns gives rejection at halving 21, r = {MID}.")
    print(f"A separate process recorded acceptance at {offline.binary(NEAR)} > {MID}.")
    print("v,B and v,P pass on both inputs at both radii. At 11 only the original passes.")

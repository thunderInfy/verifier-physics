"""Independent rational reconstruction. No adapter or package imports."""
from fractions import Fraction as Q

PAD = Q(1, 10**8)


def product():
    return [(Q(m - 10, 200), Q(m + 10, 200))
            for x in range(0, 40, 2) for m in [3*x*max(0, 15-x)]]


def advance(u, mode):
    def flux(a, b):
        return (a*a + b*b)/4 - (b-a)  # 2 lambda = 1

    faces = [flux(a, b) for a, b in zip(u, u[1:] + u[:1])]
    out = [x - (faces[i] - faces[i-1])/2 for i, x in enumerate(u)]
    if mode == "dirichlet":
        out[0], out[-1] = u[0], u[-1]
    elif mode != "periodic":
        raise ValueError(mode)
    return out


def invariant(a, b, mode, width):
    # Minimum partials on the whole product. Center cancels, copies
    # have derivative one in their own input. Check both constant grids.
    if a > b or (2+a)/4 < 0 or (2-b)/4 < 0:
        raise ValueError("outside monotonicity domain")
    for x in a, b:
        if advance([x]*width, mode) != [x]*width:
            raise ValueError("constant changed")


def corners(box, mode):
    if len(box) < 3:
        raise ValueError("grid too short")
    invariant(Q(-2), Q(2), mode, len(box))
    rows = [box]
    for n in range(6):
        row = rows[n]
        if any(type(x) is not Q for cell in row for x in cell):
            raise ValueError("expected exact input")
        if any(not -2 <= a <= b <= 2 for a, b in row):
            raise ValueError("corner order or domain")
        if mode == "dirichlet" and (row[0], row[-1]) != (box[0], box[-1]):
            raise ValueError("changed boundary")
        if n < 5:
            lo, hi = zip(*row)
            rows.append(list(zip(advance(lo, mode), advance(hi, mode), strict=True)))
    return rows


def targets(rows, mode):
    """Wire values only. A singleton interval applies at every site."""
    out = {}

    def window(name, k, upper):
        out[name] = [k, [["-1/16", str(upper)]]]

    if mode == "dirichlet":
        window("J", 1, Q(7, 8))
    for k in 1, 5:
        peak = max(b for _, b in rows[k])
        for label, delta in (("below", -PAD), ("equal", 0), ("above", PAD)):
            window(f"{k}-{label}", k, peak + delta)
    out["envelope"] = [5, [[str(a-PAD), str(b+PAD)] for a, b in rows[5]]]
    return out


def evidence(rows, mode, query):
    k, bounds = query
    limits = [tuple(map(Q, pair)) for pair in bounds]
    if len(limits) == 1:
        invariant(*limits[0], mode, len(rows[k]))
        limits *= len(rows[k])
    for i, ((lo, hi), (a, b)) in enumerate(zip(rows[k], limits, strict=True)):
        if lo < a or hi > b:
            j = int(lo >= a)
            return {"status": "violation", "site": i, "row": k,
                    "value": str(rows[k][i][j]), "initial": [str(c[j]) for c in rows[0]]}
    return {"status": "inclusion"}


def validate(data, mode, side, queries, box=None):
    """Replay separately after each attempt. Keep numerical discrepancies visible."""
    rows = corners(product() if box is None else box, mode)
    if targets(rows, mode) != queries:
        raise ValueError("target mismatch")
    truth = {name: evidence(rows, mode, q) for name, q in queries.items()}
    numeric = side == "phocus"
    answers = data["answers"]
    if answers.keys() != truth.keys():
        raise ValueError("missing or extra answer")
    discrepancies = []
    undercoverage = []
    for n, (got, ref) in enumerate(zip(data["rows"], rows, strict=True)):
        for i, (cell, (l, h)) in enumerate(zip(got, ref, strict=True)):
            a, b = map(Q, cell)
            if n == 0:
                if list(map(Q, data["profile_errors"][i])) != [a-l, b-h]:
                    discrepancies.append(["profile", i])
            if n == 5:
                margin = data["envelope_slack"][i]
                if (Q(margin["lower"]) != l-a or Q(margin["upper"]) != b-h or
                        margin["under"] != (a > l or b < h) or
                        margin["outside"] != (a < l-PAD or b > h+PAD)):
                    discrepancies.append(["slack", i])
            if a > b:
                raise ValueError("inverted interval")
            if a > l or b < h:
                undercoverage.append([n, i, str(l-a), str(b-h)])
            if not numeric and (a, b) != (l, h):
                discrepancies.append(["corner", n, i])
    for name, expected in truth.items():
        ans = answers[name]
        if numeric:
            k, limits = queries[name]
            row = data["rows"][k]
            if len(limits) == 1:
                limits = limits * len(row)
            inside = all(Q(x) <= Q(a) <= Q(b) <= Q(y)
                         for (a, b), (x, y) in zip(row, limits, strict=True))
            if ans != {"status": "numeric" if inside else "unknown"}:
                discrepancies.append(["evaluation", name])
            if inside and expected["status"] == "violation":
                discrepancies.append(["numeric conflict", name])
        elif ans != expected:  # includes the full strict corner witness
            discrepancies.append(["evidence", name])
    return {"truth": truth, "discrepancies": discrepancies,
            "undercoverage": undercoverage, "exact_rows": rows}

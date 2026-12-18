"""Independent rational checks. Only the standard library and frozen point solve."""

from fractions import Fraction as Q
import re

from probes import canonical, nonnegative


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def rational(x):
    require(type(x) is str and str(Q(x)) == x, "rational")
    return Q(x)


def expansion(K, L):
    """Solve (I+rK)[v|B] = [e|K] for r=L-x, low coefficients first."""
    rows = []
    for i, row in enumerate(K):
        current = [[Q(1), Q(0)]] + [[a, Q(0)] for a in row]
        for j, a in enumerate(row[:i]):
            if a:
                for dest, src in zip(current, rows[j], strict=True):
                    dest.extend([Q(0)] * (len(src) + 1 - len(dest)))
                    for k, value in enumerate(src):
                        dest[k] -= L*a*value
                        dest[k+1] += a*value
        rows.append(current)
        for j, p in enumerate(current[:i+1]):
            yield (f"v_{i}" if j == 0 else f"P_{i}{j-1}"), p


def bounds(data, K, lo, hi, exact, binding):
    entries = list(expansion(K, lo))
    # Keep P=(lo-x)B factored on 0 <= x <= lo. Even P=r has a
    # negative linear coefficient in x, while B=1 is manifestly positive.
    if lo:
        require(all(p[0] >= 0 for _, p in entries), "infeasible lower endpoint")
    lower = lo == 0 or all(min(p) >= 0 for _, p in entries)
    require(type(binding) is list and binding and len(set(binding)) == len(binding) and
            set(binding) <= {label for label, p in entries if label != "v_0" and any(p)}, "binding")
    v, _, P = canonical(data, hi)
    failed_hi = not nonnegative(v, P)
    if hi > lo:
        require(failed_hi, "feasible upper sample")
    if not exact:
        return dict(lower=lower, upper=failed_hi, kind="enclosure", width=hi-lo)
    # Substitute x = -h. One negative leading term suffices for all small h > 0.
    negative = []
    for label, p in entries:
        for degree, a in enumerate(p):
            if a:
                # At lo+h multiply B's leading term by lo, or by h at zero.
                if (-1)**degree * a < 0:
                    if label.startswith("P"):
                        if lo:
                            a *= lo
                        else:
                            degree += 1
                    negative.append(dict(entry=label, degree=degree, leading=-abs(a)))
                break
    if negative:
        require({x["entry"] for x in negative} <= set(binding), "binding omitted")
    return dict(lower=lower, upper=bool(negative), kind="exact", immediate=negative)


def certificate(data, K, r, cert):
    require(set(cert) == {"r", "alpha", "beta", "ratio"} and
            rational(cert["r"]) == r > 0, "certificate radius")
    v, B, P = canonical(data, r)
    require(nonnegative(v, P), "certificate point")
    ratios = []
    for i, (a, b, row) in enumerate(zip(cert["alpha"], cert["beta"], K[1:], strict=True), 1):
        require(type(a) is list and type(b) is list and len(a) == len(b) == i, "shape")
        alpha, beta = list(map(rational, a)), list(map(rational, b))
        require(min(alpha + beta) >= 0 and sum(alpha) == 1, "convexity")
        require(alpha == [v[i]+P[i][0]] + P[i][1:i] and beta == B[i][:i], "canonical form")
        for k, (x, y) in enumerate(zip(alpha, beta)):
            if y:
                require(x >= r*y, "ratio")
                ratios.append(x/y)
            require(y + sum(alpha[j]*K[j][k] for j in range(i)) == row[k], "reconstruction")
    require(ratios and min(ratios) == rational(cert["ratio"]), "minimum ratio")
    return dict(r=r, ratio=min(ratios))


def witness(data, K, hi, w):
    fields = {"dt/tau", "u0", "F at the stage points", "F elsewhere", "stages",
              "negative stage", "is the new step", "entry"}
    pushed = "pushed" in w
    require(set(w) == fields | ({"pushed"} if pushed else set()), "witness fields")
    dt, u = rational(w["dt/tau"]), rational(w["u0"])
    require(dt > 0 and (not hi or dt == hi) and u >= 0, "witness step")
    table = {rational(x): rational(f) for x, f in w["F at the stage points"].items()}
    require(w["F elsewhere"] == "F(x) = -x" and
            all(x < 0 or x+f >= 0 for x, f in table.items()), "forward Euler")
    Y = []
    for row in K:
        Y.append(u + dt * sum(row[j]*table[x] for j, x in enumerate(Y)))
    require(set(table) == set(Y[:-1]) and type(w["stages"]) is list and
            list(map(rational, w["stages"])) == Y, "stages")
    i = w["negative stage"]
    s = len(Y)-1
    require(type(i) is int and 0 < i <= s and (pushed or Y[i] < 0) and
            w["is the new step"] is (pushed or i == s), "negative stage")
    v, _, P = canonical(data, dt)
    entries = {f"v_{i}": v[i], **{f"P_{i}{j}": P[i][j] for j in range(i)}}
    require(entries[w["entry"]] < 0, "entry sign")
    if pushed:
        # Reconstruct the pre-push function. All forward Euler images
        # are zero except possibly one, determined by the cited P entry.
        match = re.fullmatch(r"F\(([^)]+)\) lowered by (10{0,39}) \(x = \1 < 0 is outside S\)",
                             w["pushed"])
        require(i < s and Y[-1] < 0 and match, "pushed output")
        x, change = map(rational, match.groups())
        images = {}
        for j in range(i):
            if w["entry"] == f"P_{i}{j}":
                images[v[j]*u] = (x-v[i]*u)/P[i][j]
        original = []
        for row in K:
            original.append(u + dt*sum(row[j]*(images.get(y, 0)-y) for j, y in enumerate(original)))
        require(original[i] == x < 0 and all(a >= 0 for a in images.values()) and x in table
                and all(f == images.get(y, 0)-y-(change if y == x else 0)
                        for y, f in table.items()), "push")
    return dict(dt=dt, stage=i, internal=[j for j in range(1, s) if Y[j] < 0],
                negative_output=Y[-1] < 0, pushed=pushed)


def check(data, result):
    A, b = data["A"], data["b"]
    K = [list(map(rational, row)) + [Q(0)] for row in A + [b]]
    require(len(A) == len(b) and any(map(any, K)) and
            all(len(row) == len(K) and not any(row[i:]) for i, row in enumerate(K)), "K")
    C = None if result["C"] is None else rational(result["C"])
    lo, hi, r = (rational(result[k]) for k in ("lo", "hi", "r"))
    fields = {"method", "stages", "C", "lo", "hi", "r", "binding", "witness"}
    require(set(result) == fields | ({"reason"} if C == 0 else {"certificate"}) and
            result["method"] == "the method" and type(result["stages"]) is int and
            result["stages"] == len(b), "return shape")
    if C is None:
        require(0 < r < lo < hi and hi-lo < Q(1, 2**64), "enclosure")
    elif C == 0:
        require(r == lo == hi == 0 and type(result["reason"]) is str and result["reason"], "zero")
    else:
        require(0 < r == C == lo < hi, "exact")
    proof = bounds(data, K, lo, hi, C is not None, result["binding"])
    cert = certificate(data, K, r, result["certificate"]) if r else None
    w = result["witness"]
    return dict(proof=proof, status="proved" if proof["lower"] and proof["upper"] else "unproved",
                certificate=cert, witness=None if w is None else witness(data, K, hi, w))

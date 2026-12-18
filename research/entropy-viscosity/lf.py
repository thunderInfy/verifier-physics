"""Exact quartic interface and periodic LF checks at lambda = 1."""

import json
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

# Git blob contents at d95dd93238ca7dce9dbd975f4f0ad31a95df5534.
RESULTS = Path("benchmark/differential/results_full.json")
SHA256 = "b479b6d0bde0ad4cae40934d86c523a3c89ecab901e523e9e1ea2fb201fcf0e3"
CASES = (("g441-entropy_stable_tadmor", "1/2", "3/2"),
         ("g450-entropy_stable_tadmor", "3/4", "909/400"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def records(data):
    check(sha256(data).hexdigest() == SHA256, "benchmark SHA256 mismatch")
    cases = json.loads(data, parse_float=str)["cases"]
    for name, q, c in CASES:
        (row,) = [r for r in cases if r["id"] == name]
        expected = {
            "kind": "entropy_stable_tadmor",
            "axes": {"family": "burgers-lax-friedrichs", "param": q,
                     "perturbation": "none", "form": "flux", "a": None,
                     "spelling": "max", "pair": "u4", "cfl": c},
            "pde_flux": "u^2/2",
            "params": {"q": q},
            "scheme": "numerical_flux: (uL^2 + uR^2)/4 - q*(uR - uL)/(2*lam)",
            "claim": "entropy_stability " + json.dumps(
                {"eta": "u^4/4", "q": "u^5/5", "cfl": c}),
            "outcome": "holds",
        }
        for key, value in expected.items():
            check(row[key] == value, f"{name} mismatch in {key}")


def step(u, q, c):
    u = list(map(Q, u))
    check(len(u) == 4 and max(map(abs, u)) <= c, "inadmissible input")
    edges = list(zip(u, u[1:] + u[:1]))
    flux = [(left**2 + right**2)/4 - q*(right - left)/2
            for left, right in edges]
    updated = [x - (flux[i] - flux[i-1]) for i, x in enumerate(u)]
    check(sum(updated) == sum(u), "mass changed")

    def psi(x):
        return x**3 * (x**2/2) - x**5/5

    residuals = [psi(right) - psi(left) - (right**3 - left**3)*f
                 for (left, right), f in zip(edges, flux)]
    check(min(residuals) >= 0, "negative interface residual")
    change = sum(y**4 - x**4 for x, y in zip(u, updated))/4
    return updated, residuals, change


def main():
    data = RESULTS.read_bytes()
    records(data)
    try:
        records(data + b"\n")
    except ValueError:
        print("Tampered bytes rejected")
    else:
        raise ValueError("tampered bytes accepted")

    u = [Q(3, 2), Q(3, 2), 1, 1]
    for name, q, c in CASES:
        updated, residuals, change = step(u, Q(q), Q(c))
        check(change > 0, name + " missing strict growth")
        print(name, "q =", q, "c =", c)
        print("  updated:", *updated)
        print("  residuals:", *residuals)
        print("  change in sum(u^4/4):", change)

    alternating = [1, -1] * 2
    updated, _, change = step(alternating, Q(1), Q(1))
    check(updated == alternating[::-1] and change == 0, "boundary swap")
    for c in (Q(1), Q(101, 100), Q(3, 2), Q(2)):
        a, d = (1+c)/2, (c-1)/2
        updated, _, change = step([a+d, a+d, a-d, a-d], Q(1), c)
        check(updated == [a-a*d, a+a*d, a+a*d, a-a*d], "LF row mismatch")
        check(change == 0 if c == 1 else change > 0, "LF entropy change")
        print("q = 1, c =", c, "change in sum(u^4/4):", change)


if __name__ == "__main__":
    main()

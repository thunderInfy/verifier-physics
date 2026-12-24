"""Judge the blind answer against target.md: 16 limits, and every counterexample run through scheme.py exactly.
Usage: judge.py answer.json"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scheme import step

a = json.load(open(sys.argv[1]))
LIMS = ("minmod", "superbee", "vanleer", "mc")
want = dict(((p, l, e), F(7, 8) if l == "minmod" else F(3, 4)) for p in "RT" for l in LIMS for e in (True, False))
got = dict(((x["property"], x["limiter"], x["efix"]), F(x["L"])) for x in a["limits"])
print("limits agree:", got == want, len(a["limits"]), "| statuses:", set(x["status"] for x in a["limits"]))


def tv(u):
    return sum(abs(u[i] - u[i - 1]) for i in range(len(u)))


seen, ok = set(), 0
for x in a["counterexamples"]:
    key = (x["property"], x["limiter"], x["efix"])
    u, nu = [F(c) for c in x["cells"]], F(x["nu"])
    n, lam, v = len(u), nu * max(map(abs, u)), step(u, nu, x["limiter"], x["efix"])
    if x["property"] == "T":
        bad = tv(v) > tv(u)
    else:
        near = [[u[(i + d) % n] for d in range(-2, 3)] for i in range(n)]
        bad = any(not min(w) <= v[i] <= max(w) for i, w in enumerate(near))
    good = bad and n >= 5 and lam <= want[key] + F(1, 100)
    ok += good
    seen.add(key)
    print(key, "cells", n, "lam", lam, "breaks" if good else "NOT CONFIRMED")
print("confirmed", ok, "of", len(a["counterexamples"]), "| all 16 covered:", seen == set(want))
print("unproved:", a["unproved"])
for i, s in enumerate(a["proof"], 1):
    print(f"\n[{i}] {s}")

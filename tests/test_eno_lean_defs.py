"""The ENO interpolants of lean/PhysVerify/Recon.lean (`plus2`, `minus2`, `plus3`, `minus3`, under which
`PhysVerify.Eno.eno_sign_meaning` is proven) are those physverify/eno.py checks: the Lean definitions, read
from the file and evaluated here, give eno.eno_values on random rational data (ties included), both tie
rules. Fast: no Lean."""

import random
import re
from fractions import Fraction as F
from pathlib import Path

from physverify import eno

LEAN = Path(__file__).resolve().parent.parent / "lean" / "PhysVerify" / "Recon.lean"


def _defs() -> dict:
    """name -> (parameter names, body text) of the ENO definitions."""
    out = {}
    for m in re.finditer(r"^def (plus2|minus2|plus3|minus3) \(t : Bool\) \(([\w ]+) : α\) : α :=\n((?:  .*\n)+)",
                         LEAN.read_text(), re.M):
        out[m[1]] = (m[2].split(), " ".join(m[3].split()))
    return out


def _group(s: str, i: int) -> int:
    """The index just past the parenthesised group that starts at s[i] == "("."""
    depth = 0
    for j in range(i, len(s)):
        depth += {"(": 1, ")": -1}.get(s[j], 0)
        if depth == 0:
            return j + 1
    raise ValueError(s)


def _ev(s: str, env: dict, tie_left: bool) -> F:
    s = s.strip()
    while s.startswith("(") and _group(s, 0) == len(s):
        s = s[1:-1].strip()
    if not s.startswith("if left t "):
        return eval(s, {"__builtins__": {}}, env)          # Lean's arithmetic here is Python's
    i = len("if left t ")
    j = _group(s, i)
    k = _group(s, j + 1)
    A, B = _ev(s[i:j], env, tie_left), _ev(s[j + 1:k], env, tie_left)
    rest = s[k:].strip()
    assert rest.startswith("then ")
    depth, cut = 0, None
    for n, ch in enumerate(rest):
        depth += {"(": 1, ")": -1}.get(ch, 0)
        if depth == 0 and rest.startswith(" else ", n):
            cut = n
            break
    yes, no = rest[5:cut], rest[cut + 6:]
    pick = abs(A) <= abs(B) if tie_left else abs(A) < abs(B)
    return _ev(yes if pick else no, env, tie_left)


def test_lean_eno_definitions_are_the_checkers():
    defs = _defs()
    assert set(defs) == {"plus2", "minus2", "plus3", "minus3"}
    rnd = random.Random(0)
    vals = [F(x) for x in (-2, -1, 0, 1, 2, 3)] + [F(1, 2), F(-3, 4)]
    names = {-2: "wm2", -1: "wm1", 0: "w0", 1: "w1", 2: "w2", 3: "w3"}
    for _ in range(800):
        w = {j: rnd.choice(vals) for j in range(-2, 4)}
        env = {names[j]: v for j, v in w.items()}
        for tie in ("left", "right"):
            for k in (2, 3):
                plus, minus = eno.eno_values(w, k, "eno", tie)
                (pp, pb), (mp, mb) = defs[f"plus{k}"], defs[f"minus{k}"]
                assert _ev(pb, {p: env[p] for p in pp}, tie == "left") == plus, (w, tie, k)
                assert _ev(mb, {p: env[p] for p in mp}, tie == "left") == minus, (w, tie, k)

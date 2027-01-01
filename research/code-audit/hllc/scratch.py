"""Parameters with the role "scratch": the second check of PROPERTIES.md, "Scratch arguments and further outputs" (S2), and
what the record says of them. The first check (S1) is the reading itself: creader.py, and pieces.not_set for cut calls.

S2 alone proves nothing: it is a few states, and a compiler may remove a use. It is there against a mistake in the reader."""
import math
import os
import struct
from fractions import Fraction as Q

import ieee
import wiring
from branches import make_inputs
from cvalues import Refused
from mapping import axis_of, integers
from reading import inputs

FILLINGS = (math.nan, 1.0, -7.25)           # exact in a float
DRAWN = 60                                  # inputs of a piece that are drawn, beside the ties of its comparisons
CASES = [((1, 0, 0, 1), (Q(1, 8), 0, 0, Q(1, 10))), ((1, Q(3, 4), 0, 1), (Q(1, 8), 0, 0, Q(1, 10)))]


def parameters(m):
    """[(what, mapping of the function)] of the functions with a scratch parameter."""
    return [(n, F) for n, F in (("entry", m["entry"]), *m["pieces"].items()) if F["scratch"]]


def bits(x):
    return "NaN" if math.isnan(x) else struct.pack("d", x)


def differs(code, fn, env):
    """What changes with the filling in a call at env, or ""."""
    runs = [code.filled(fn, env, x) for x in FILLINGS]
    for name in runs[0][0]:
        got = [rest[name] for rest, _ in runs]
        if len(set(map(bits, got))) > 1:
            return f"{name} is {', '.join(map(str, got))}"
    for name in runs[0][1]:
        got = [mine[name] for _, mine in runs]
        if len(set(map(bits, got))) > 1 and list(map(bits, got)) != list(map(bits, FILLINGS)):
            return f"what is left in {name} is {', '.join(map(str, got))}"
    return ""


def _states(m, F, axis):
    """Inputs of the entry function: pairs of states with and without a vacuum between them."""
    return [inputs(F, WL, WR, axis, m["g"], Q(0), {"other": Q(wiring.OTHER)}) for WL, WR in wiring.some_states(CASES)]


def _drawn(m, F, raw, floats):
    signs = {n: "pos" for n, x in F["inputs"].items() if x.split(".")[-1] in ("rho", "p", "E")}
    return make_inputs(m["cfile"].table, raw["paths"], raw["names"], signs, DRAWN, floats=floats)


def check(m, S, folder):
    """S2 for one direction: {function: number of inputs}. Raises Refused where the compiled function depends on the filling,
    or cannot be called. S: the reading of the direction; a piece that it refuses is left out, nothing of it is used."""
    done, axis = {}, axis_of(m, S["d"])
    for what, F in parameters(m):
        if what != "entry" and what not in S["raw"]:
            continue
        fn, raw = F["function"], S["raw"][what]
        where = os.path.join(folder, "scratch", what)
        try:
            first = wiring.compiled(m, fn, integers(F, axis) or None, os.path.join(where, "first"), raw["paths"][0].out_names, raw["outputs"])
            audited = wiring.audited_flags(m)
            builds = [(n, wiring.rebuilt(first, os.path.join(where, n), flags)[0])
                      for n, flags in (("audited", audited), ("IEEE", ieee.ieee_flags(audited)))]
        except Exception as e:
            raise Refused(f"{fn} has a scratch parameter and cannot be called alone, so the compiled function is not checked: {e}"[:300]) from e
        envs = _states(m, F, axis) if what == "entry" else _drawn(m, F, raw, first.floats[fn])
        envs = [wiring.narrowed(F, first.floats[fn], env) for env in envs]
        for env in envs:
            for name, code in builds:
                if how := differs(code, fn, {n: float(x) for n, x in env.items()}):
                    raise Refused(f"{fn} depends on what is in its scratch parameter before the call ({name} build): with "
                                  f"{', '.join(map(str, FILLINGS))} there, {how}; at {({n: float(x) for n, x in env.items()})}")
        done[fn] = len(envs)
    return done


def notes(m, done):
    """What the record says of each scratch parameter."""
    out = []
    for what, F in parameters(m):
        fn, names = F["function"], ", ".join(F["scratch"])
        tried = f" The compiled function gave the same at {done[fn]} inputs for {len(FILLINGS)} fillings." if fn in done else ""
        if what == "entry":
            out.append(f"scratch of the entry function {fn}: {names}. No value from before the call is used. What is left there is no output "
                       f"and is NOT JUDGED.{tried} Assumed, not checked: it overlaps no input and no output")
        else:
            out.append(f"scratch of {what} ({fn}): {names}. No value from before the call is used. What it writes there is carried on to where the "
                       f"caller uses it, and compared with no formula: a mistake in it that the flux does not show is NOT JUDGED.{tried}")
    return out

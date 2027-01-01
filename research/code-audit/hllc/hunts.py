"""The search for witnesses of `judge.py`: states with exact float inputs, the exact value of the code's formula there, and
what the compiled C returns through the entry function. A witness counts only by rule 6 (`witness.py`).

Each hunt yields (path, detail) for the witnesses that count. Finding none proves nothing: those paths are TESTED.
A result of `at` is a dict: WL, WR, C (the four floats), f (four enclosures, None if the formula is undefined there), path,
est (path of the estimator), route, SL, S*, SR (exact), CS (the same from the compiled estimator), S (sizes, rule 6).
"""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as Q
from itertools import combinations
from math import isfinite, ulp
from random import Random
from types import SimpleNamespace

import sympy as sp

import misrouted
import proofs
import stored
import surds
import witness as w
import zeros
from branches import NotFinite, classify, follow, make_inputs, numbers
from cvalues import Irrational, Refused, bounds, exact_view, narrow
from evaluate import Compiled
from gate import Gate, whole
from mapping import integers
from reading import _given, _names, inputs
from textbook import Dual, Irrational as NoRoot, T, V, diagonalizable, from_cons, good, mirror, star_pressure

# smooth: a star flux returned for S_R <= 0 shows a wrong derivative (H10) at only 3 states of 100
SIZE = {"any": 700, "equal": 160, "contact": 160, "vacuum": 400, "smooth": 160}
WIDE = Q(1, 2**90)
ULPS = 4                       # the vacuum test alone: how far an input moves to see whether rounding decides
COPY_INPUTS = 200              # drawn inputs on which a copy with added lines must give the bits of the original
OPS = {"<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b,
       "==": lambda a, b: a == b, "!=": lambda a, b: a != b}


class Skip(Exception):
    """This state cannot be used: an input is not a float, or a side is not decided."""


def lab(S, build):
    """The compiled entry function and estimator, and the pools of states."""
    F, L = S["map"]["entry"], {"seen": {}, "pools": {}, "est": None, "note": None}
    alone = None

    def fixed(F):
        return integers(F, S["axis"]) or None
    L["entry"] = Compiled(S["cfile"], [F["function"]], [], f"{build}/entry", (), S["names"], fixed(F), F["outputs"])
    F = S["map"]["pieces"]["estimator"]
    if "estimator" in S["pieces"]:
        try:
            L["names"] = _names(S, "estimator")
            L["est"] = Compiled(S["cfile"], [F["function"]], [], f"{build}/estimator", (), L["names"], fixed(F), F["outputs"])
            L["est gate"] = Gate(S["map"], F, S["raw"]["estimator"], f"{build}/estimator_gate", S["table"],
                                 S["raw"]["estimator"]["paths"], names=L["names"])
        except Exception as e:
            L["est"], alone = None, e
    pieces = {F["function"]: [S["raw"]["estimator"]]} if "estimator" in S["raw"] else {}
    F, raw = S["map"]["entry"], S["raw"]["entry"]
    L["gate"] = Gate(S["map"], F, raw, f"{build}/entry_gate", S["table"], *whole(S["table"], raw, pieces), names=S["names"])
    if alone:
        _stored_speeds(S, L, f"{build}/stored", alone)
    return L


def _stored_speeds(S, L, folder, why):
    """The speeds of an estimator that cannot be called alone, from a copy of the source with added lines (stored.py)."""
    F, raw = S["map"]["entry"], S["raw"]["entry"]
    signs = {n: "pos" for n, x in F["inputs"].items() if x.split(".")[-1] in ("rho", "p", "E")}
    try:
        if L["gate"].paths is None:
            raise Refused(f"{F['function']} was not read whole, so there are no inputs for each of its paths")
        envs = make_inputs(S["table"], L["gate"].paths, raw["names"], signs, COPY_INPUTS, floats=L["entry"].floats[F["function"]])
        L["est gate"] = stored.estimator(S, L, folder, envs)
        fn = S["map"]["pieces"]["estimator"]["function"]
        L["est"] = SimpleNamespace(floats={fn: stored.float_inputs(S["cfile"], fn)})
        L["note"] = ("the estimator was not compiled alone; the speeds of the C for H8, H9 and H14 come from a copy of the source with "
                     f"added lines only: {why}")
    except Exception as e:
        L["est"], L["est gate"] = None, None
        L["note"] = f"the estimator was not compiled alone, so H8, H9 and H14 have no witness: {why}; nor through a copy with added lines: {e}"


def vacuum_roles(S, L, build, seen=None):
    """Messages if the vacuum test, called with the roles in the mapping, does not say which route the entry function takes.
    No verdict uses these roles, so nothing else would show a mistake in them. Raises if it cannot be called alone. seen: a
    Counter of the states and of those that disagree, which the caller still has after a stop, see `wrong_roles`."""
    P, axis = S["map"]["pieces"], S["axis"]
    if "vacuum_test" not in P:
        return []
    F = P["vacuum_test"]
    home = next(x for x in S["cfile"].defined if F["function"] in x)
    G = next((G for G in (S["map"]["entry"], *P.values()) if G["function"] in home and G["outputs"]), None)
    if not G:
        raise Refused("no function with an output is in its source file")
    fixed = {x: 0 for x in integers(G, axis)} | integers(F, axis)       # G is only built, never called
    test = Compiled(S["cfile"], [G["function"]], [F["function"]], f"{build}/test", (), None,
                    fixed, G["outputs"])
    seen = Counter() if seen is None else seen
    for r in (r for kind in ("any", "equal", "vacuum") for r in pool(S, L, kind)):
        full = 2 * (sound(r["WL"], S["g"]) + sound(r["WR"], S["g"])) / (S["g"] - 1)
        if r["route"] and abs(r["WR"][1] - r["WL"][1] - full) > full / 2**10:       # at the border rounding decides
            env = {k: float(x) for k, x in inputs(F, r["WL"], r["WR"], axis, S["g"], Q(0)).items()}
            says = test.check(F["function"], env)
            wrong = (says == F["one_is_vacuum"]) != (r["route"] == "vacuum")
            rounded = wrong and tips(test, F["function"], env, says)        # the code may have its border elsewhere than the right one
            seen["states"] += 1
            seen["rounded"] += rounded
            seen["wrong"] += wrong and not rounded
    return wrong_roles(seen)


def tips(test, fn, env, says):
    """Does the compiled test give the other answer if one of its inputs changes by up to ULPS units in the last place of its type?
    Then the state is at the border of this test, where rounding decides."""
    for n, x in env.items():
        unit = max(ulp(x) * 2.0**29, 2.0**-149) if n in test.floats[fn] else ulp(x)
        if any(test.check(fn, env | {n: x + k * unit}) != says for k in range(-ULPS, ULPS + 1)):
            return True
    return False


def wrong_roles(seen):
    return [f"vacuum_test: with the roles in the mapping it does not give the route of the entry function at {seen['wrong']} of "
            f"{seen['states']} states"] if seen["wrong"] else []


# ---------------------------------------------------------------- one state

def side(S, c, env, val):
    """Does the condition c = (op, a, b, ...) hold? By the enclosures; where they overlap, by the sums of square roots."""
    try:
        a, b = bounds(S["table"], c[1:3], env, val)
        if a[0] == a[1] and b[0] == b[1] or a[0] > b[1] or b[0] > a[1]:
            return OPS[c[0]](a[0], b[0])
    except Irrational:                                           # the enclosure of a divisor contains 0
        pass
    try:
        return surds.holds(S["table"], [c], env, {})             # a speed after the estimator is no input: never decided here
    except (Irrational, ValueError, OverflowError):
        raise Skip("the side of a condition is not decided") from None


def chosen(S, paths, env, val, at=None):
    """The path whose conditions hold; at: only so many of its first conditions."""
    for p in paths:
        if all(side(S, c, env, val) for c in p["conds"][:at(p) if at else None]):
            return p
    raise Skip("no path")


def gone(S, n, env):
    """Is this divisor exactly 0, by the sums of square roots? False also where they do not decide."""
    try:
        return surds.values(S["table"], [n], env, {}) == [{}]
    except (Irrational, ValueError, OverflowError):
        return False


def broken(S, needs, env, val):
    """The first operation without a value, or None."""
    for kind, n in needs:
        lo, hi = bounds(S["table"], [n], env, val)[0]
        if kind == "nonzero" and lo <= 0 <= hi and (lo == hi or gone(S, n, env)):
            return "a divisor is 0"
        if kind == "nonneg" and hi < 0 or kind == "positive" and hi <= 0:
            return f"a value under a root or power is not {kind}"
    return None


def middle(x):
    if x[1] - x[0] > WIDE * max(abs(x[0]), abs(x[1]), 1):
        raise Skip("a speed is not known well enough")
    return (x[0] + x[1]) / 2


def speeds_at(S, L, e, env, val):
    """(path, {SL, S*, SR}, the same from the C) of one reading of the estimator. If something is undefined, its text is under
    "undefined", and a speed without a value is None."""
    q = chosen(S, e["paths"], env, val)
    exact, C, why = {}, None, broken(S, q["needs"], env, val)
    for role, x in q["role"].items():
        try:
            exact[role] = middle(bounds(S["table"], [x], env, val)[0])
        except (ZeroDivisionError, Irrational, ValueError):
            if not why:
                raise
            exact[role] = None
    if why:
        exact["undefined"] = why
    if L["est"]:
        entry = S["map"]["entry"]["function"]
        whole = {n: as_float(L["entry"], entry, n, x) for n, x in env.items()}
        given = {n: bounds(S["table"], [x], env, val)[0] for n, x in e["before"].items()}
        try:
            F = S["map"]["pieces"]["estimator"]
            given = {n: as_float(L["est"], F["function"], n, x) for n, x in given.items()}
            seen = L["est gate"].see(whole, given) if isinstance(L["est gate"], stored.Stored) else L["est gate"].see(given)
            if seen.counts:
                C = {F["out"][n]: x for n, x in zip(L["names"], seen.C)}
        except (Skip, ValueError, KeyError):
            pass
    return q, exact, C


def as_float(C, fn, name, x):
    a, b = w.ends(x)
    if a != b or Q(float(a)) != a or (name in C.floats[fn] and narrow(float(a)) != float(a)):
        raise Skip(f"{name} is not a float")
    return float(a)


def at(S, L, WL, WR):
    key = WL, WR
    if key not in L["seen"]:
        try:
            L["seen"][key] = _at(S, L, WL, WR)
        except (Skip, Irrational) as e:
            L["seen"][key] = Skip(str(e))
    if isinstance(L["seen"][key], Skip):
        raise L["seen"][key]
    return L["seen"][key]


def _at(S, L, WL, WR):
    F, g = S["map"]["entry"], S["g"]
    env = inputs(F, WL, WR, S["axis"], g, Q(0))
    given = {n: as_float(L["entry"], F["function"], n, x) for n, x in env.items()}
    r = {"WL": WL, "WR": WR, "C": None, "f": None, "path": None, "est": None, "route": None, "SL": None, "S*": None,
         "SR": None, "CS": None, "undefined": None, "g": g}
    seen = L["gate"].see(given)
    if not seen.counts:                 # no hunt gets this state. The gate keeps it for the report, or blocks the audit
        raise Skip(seen.reason)
    r["C"], r["changed"], r["seen"], r["gate"] = seen.C, seen.changed, seen, L["gate"]
    r["inputs"] = given
    try:
        _follow(S, L, env, r)
    except ZeroDivisionError:
        r["undefined"], r["f"] = "a divisor is 0", None
    r["S"] = w.sizes(WL, WR, g, [x for x in (r["SL"], r["SR"]) if x is not None])
    return r


def _follow(S, L, env, r):
    val, seen = {}, {}
    for p in S["paths"]:
        if not all(side(S, c, env, val) for c in p["conds"][:p["at"]]):
            continue
        mine = val
        if p["route"] == "hllc":
            if p["est"] not in seen:
                e, mine = S["est"][p["est"]], dict(val)
                r["route"] = "hllc"
                if e["paths"] is None:
                    raise Skip("the estimator was not read")
                q, exact, C = speeds_at(S, L, e, env, mine)
                r["est"] = f"{p['est']}.{q['k']}"
                if "undefined" in exact:
                    r["undefined"], r["ends"] = exact["undefined"], {"SL": exact["SL"], "SR": exact["SR"], "CS": C}
                    return
                r["CS"] = C
                r.update({k: exact.get(k) for k in ("SL", "S*", "SR")})
                for role, x in p["symbols"].items():
                    mine[x] = (exact[role],) * 2
                seen[p["est"]] = mine
            mine = seen[p["est"]]
        if not all(side(S, c, env, mine) for c in p["conds"][p["at"]:]):
            continue
        r["path"], r["route"] = p["k"], p["route"]
        if why := broken(S, p["needs"], env, mine):
            r["undefined"] = why
            return
        r["f"] = bounds(S["table"], p["out"], env, mine)
        return
    raise Skip("no path")


# ---------------------------------------------------------------- the states

def sound(W, g):
    return T.sound(W, g) if W[0] else Q(0)


def gas(g, rnd, scale, a=None, u=None):
    """Float density and pressure whose sound speed is exact: rho = n m, p = d m a^2 for g = n/d."""
    m = Q(rnd.randint(1, 48), 16) * scale
    a = Q(rnd.randint(2, 48), 16) if a is None else a
    u = Q(rnd.randint(-64, 64), 16) if u is None else u
    return g.numerator * m, u, Q(rnd.randint(-32, 32), 16), g.denominator * m * a * a


def pair(kind, g, rnd):
    def scale():
        return rnd.choice((1, 1, 1, 1, Q(1, 2**17), 2**10))
    if kind == "smooth":
        a = Q(rnd.randint(8, 32), 16)
        slow = rnd.choice((-1, 1)) * a / 8                       # a wrong derivative may show only where |u| is small
        W = gas(g, rnd, rnd.choice((1, 1, 1, Q(1, 2**17))), a, rnd.choice((Q(rnd.randint(-48, 48), 16),) * 2 + (slow,)))
        return W, W
    one = scale()
    WL = gas(g, rnd, one)
    if kind == "equal":
        return WL, WL
    aL = sound(WL, g)
    if kind == "contact":                                        # same u and p: rho a^2 is the same, a changes by 2^k
        c = Q(2) ** rnd.choice((-2, -1, 1, 2))
        return WL, (WL[0] / c**2, WL[1], Q(rnd.randint(-32, 32), 16), WL[3])
    WR = gas(g, rnd, rnd.choice((one, scale())))
    aR = sound(WR, g)
    if kind == "vacuum":
        room = 2 * (aL + aR) / (g - 1)
        more = rnd.choice((0, 0, Q(1, 4), Q(1, 2), 1, 2)) * room
        uL = rnd.choice((WL[1], aL, -2 * aL / (g - 1), -(room + more) / 2, -Q(rnd.randint(0, 32), 16) * (room + more) / 16))
        return (WL[0], uL, *WL[2:]), (WR[0], uL + room + more, *WR[2:])
    if rnd.random() < 0.3:                                       # two of the simple speeds agree, or one is 0
        x = rnd.choice((WL[1] - aL, WL[1], WL[1] + aL, 0)) + rnd.choice((-aR, 0, aR))
        WR = (WR[0], Q(x), *WR[2:])
    if rnd.random() < 0.15:
        WR = (*WL[:1], WR[1], WR[2], WL[3])
    return WL, WR


def acts(S, *states):
    """A declared floor changes one of the states."""
    f = S["floors"]
    return any(W[k] < f[n] for W in states for n, k in (("rho", 0), ("p", 3)) if n in f) or any(
        abs(u) < f["u"] for W in states for u in W[1:3] if "u" in f)


def pool(S, L, kind, low=False):
    """The results at the states of one kind. low: only states where a declared floor acts, otherwise none of these.
    Every hunt goes on in the same list, so a state that a limit interrupts is drawn again by the next one."""
    have = L["pools"].setdefault((kind, low), {"rnd": Random(f"{kind} {low}"), "out": [], "tried": 0})
    size = SIZE[kind] // (2 if low else 1)
    k = 0
    while True:
        if k < len(have["out"]):
            yield have["out"][k]
            k += 1
        elif len(have["out"]) >= size or have["tried"] >= 30 * size:
            return
        else:
            before = have["rnd"].getstate(), have["tried"], len(have["out"])
            try:
                have["tried"] += 1
                WL, WR = pair(kind, S["g"], have["rnd"])
                if low:
                    WL, WR = lower(S, WL, have["rnd"]), lower(S, WR, have["rnd"]) if kind != "equal" else None
                    WR = WR or WL
                if acts(S, WL, WR) != low:
                    continue
                aL, aR = sound(WL, S["g"]), sound(WR, S["g"])
                if V.forms(WL, WR, S["g"], aL, aR) != (kind == "vacuum"):
                    continue
                have["out"].append(at(S, L, WL, WR))
            except (Skip, NoRoot):
                continue
            except BaseException:
                if len(have["out"]) == before[2]:
                    have["rnd"].setstate(before[0])
                    have["tried"] = before[1]
                raise


def lower(S, W, rnd):
    f = S["floors"]
    c = Q(1)
    for n, k in (("rho", 0), ("p", 3)):
        while n in f and rnd.random() < 0.8 and W[k] * c >= f[n]:
            c /= 2
    u = W[1] / 2**20 if "u" in f else W[1]
    return W[0] * c, u, W[2], W[3] * c


def tested(S, L, kinds):
    """{path: how many states of these pools}"""
    out = {}
    for kind in kinds:
        for r in L["pools"].get((kind, False), {"out": []})["out"]:
            out[r["path"]] = out.get(r["path"], 0) + 1
    return out


def joined(S, L, bad=None, hit=None):
    """Rule 2 (ii): the rounded view of the estimator and of the rest, joined, against the compiled entry function, bit
    for bit. ({path of the entry or "n.k": times hit}, [states that differ], how many were compared). bad, hit: a list for
    those states and a dictionary for the counts, which the caller still has after a stop."""
    t, raw, names = S["table"], S["raw"], S["names"]
    hit, bad, n = {} if hit is None else hit, [] if bad is None else bad, 0
    if "estimator" not in raw:
        return hit, bad, n
    est, F = raw["estimator"], S["map"]["pieces"]["estimator"]
    paths = raw["entry"]["paths"]
    for r in (r for kind in ("any", "equal", "contact", "vacuum") for r in pool(S, L, kind)):
        try:
            env = {k: float(x) for k, x in inputs(S["map"]["entry"], r["WL"], r["WR"], S["axis"], S["g"], Q(0)).items()}
            memo, seen = {}, {}
            for k, p in enumerate(paths):
                calls = [c for c in p.calls if c.function == F["function"]]
                conds = p.conditions[:calls[0].at] if calls else p.conditions
                if not follow(t, replace(p, conditions=conds), env, memo)[1]:
                    continue
                now, val, q = env, memo, None
                if len(calls) > 1:
                    raise NotFinite
                if calls:
                    given = {m: x for a in calls[0].arguments for m, x in _given(a) if x is not None}
                    before = dict(zip(given, numbers(t, list(given.values()), env, memo)))
                    key = tuple(before.items())
                    if key not in seen:
                        before = {m: narrow(x) if L["est"] and m in L["est"].floats[F["function"]] else x
                                  for m, x in before.items()}
                        (q, *_), known = classify(t, est["paths"], before)
                        seen[key] = q, dict(zip(est["out_names"], numbers(t, est["paths"][q].out, before, known)))
                    q, out = seen[key]
                    now = {**env, **{t.nodes[x][1]: out[m] for a in calls[0].arguments for m, x in a.after.items() if m in out}}
                    val = {}
                    if not follow(t, p, now, val)[1]:
                        continue
                order = {m: j for j, m in enumerate(p.out_names)}
                mine = numbers(t, [p.out[order[m]] for m in names], now, val)
                n += 1
                hit[k] = hit.get(k, 0) + 1
                if q is not None:
                    e = f"{S['paths'][k]['est']}.{q}"
                    hit[e] = hit.get(e, 0) + 1
                if list(mine) != list(r["C"]):
                    bad.append(told(r, reading=[float(x) for x in mine], path=k))
                break
            else:
                bad.append(told(r, reading="no path"))
        except NotFinite:
            L["skipped"] = L.get("skipped", 0) + 1
            continue
    return hit, bad, n


# ---------------------------------------------------------------- what a witness says

def book(r, g):
    """[(region, flux)]: the textbook with the code's SL and SR. At a tie of the regions, both."""
    if r["SL"] is None:
        return []
    WL, WR, SL, SR = r["WL"], r["WR"], r["SL"], r["SR"]
    try:
        Ss = T.sstar(WL, WR, SL, SR)
        names = (["L"] if SL >= 0 else []) + (["R"] if SL <= 0 and SR <= 0 else []) + (
            [n for n, x in (("L*", Ss), ("R*", -Ss)) if x >= 0] if SL <= 0 <= SR else [])
        return [(n, T.path(n, WL, WR, SL, SR, g)) for n in names]
    except ZeroDivisionError:
        return []


def in_G(r):
    try:
        return r["SL"] is not None and good(r["WL"], r["WR"], r["SL"], r["SR"])
    except ZeroDivisionError:
        return False


def number(x):
    if x is None or isinstance(x, float):
        return None if x is None else repr(x)
    a, b = w.ends(x)
    return str(a) if a == b and len(str(a)) < 40 else f"{float((a + b) / 2)!r}{'' if a == b else ' (irrational)'}"


def told(r, want=None, **more):
    """A witness. Calling the compiled function with its `inputs` gives its `C`."""
    out = {"WL": [number(x) for x in r["WL"]], "WR": [number(x) for x in r["WR"]], "SL": number(r["SL"]),
           "S*": number(r["S*"]), "SR": number(r["SR"]), "C": [repr(x) for x in r["C"]],
           "formula": [number(x) for x in r["f"]] if r["f"] else f"undefined: {r['undefined']}"}
    if not r["f"] or not all(map(isfinite, r["C"])):
        out |= r["seen"].said()
    if want:
        out["expected"] = [number(x) for x in want]
        if r["f"]:
            out["rows"] = [{"D": float(x.D), "R": None if x.R is None else float(x.R), "counts": x.counts}
                           for x in w.rows(r["C"], r["f"], want, r["S"])]
    return out | more | {"inputs": r["inputs"]}


def off(r, wants):
    """The C shows a flux that is none of wants (exact)."""
    return bool(wants) and r["f"] is not None and all(w.counts(r["C"], r["f"], x, r["S"]) for x in wants)


def nothing(r, want=None):
    """The formula has no value and the C shows it, in both builds and with its exception flags."""
    return r["f"] is None and r["gate"].undefined(r["seen"], want, r["S"])[0] == "FAULT"


def classed(S, *states):
    """The class and the text of a witness that counts, taken at its state without a value. {} if it has none. If the formula has
    no value at two states, one of them may not count: then rule 6 is asked for each."""
    at = [r for r in states if r["f"] is None]
    if not at:
        return {}
    at = [(zeros.class_of(S.get("matched"), r["WL"], r["WR"], S["g"]), r) for r in at if len(at) == 1 or nothing(r)]
    name, r = min(at, key=lambda x: w.ORDER.index(x[0]))
    return {"class": name, "textbook": zeros.of_the_textbook(S.get("matched"), r["WL"], r["WR"], S["g"])}


def apart(r1, r2, change):
    """The flux at r2 is not the changed flux of r1, and the C shows it in both."""
    if r1["f"] is None or r2["f"] is None:
        return any(r["f"] is None and nothing(r) for r in (r1, r2))
    lo, hi = change([x[0] for x in r1["f"]]), change([x[1] for x in r1["f"]])
    f1 = [(min(x), max(x)) for x in zip(lo, hi)]
    if not all(isfinite(x) for x in r1["C"]):
        return False
    C1 = [float(x) for x in change([Q(x) for x in r1["C"]])]
    return any(a.counts and b.counts for a, b in zip(w.rows(r2["C"], r2["f"], f1, r2["S"]),
                                                     w.rows(C1, f1, r2["f"], r2["S"])))


# ---------------------------------------------------------------- H1 to H15
# A search that ends before its pool does returns why: a text, or {path: text}.

def h1(S, L, low=False):
    for r in pool(S, L, "equal", low):
        want = T.flux(r["WL"], S["g"])
        if r["SL"] is not None and (r["SL"] > 0 or r["SR"] < 0) and off(r, [want]):
            yield r["path"], told(r, want)


def h2(S, L, low=False):
    for r in pool(S, L, "equal", low):
        want = T.flux(r["WL"], S["g"])
        if r["SL"] is not None and (r["SL"] > 0 or r["SR"] < 0):
            continue
        if off(r, [want]) or nothing(r, want):
            yield r["path"], told(r, want)


def h3(S, L, low=False, inside=True):
    for kind in ("any", "contact"):
        for r in pool(S, L, kind, low):
            yield from h3_at(S, L, r, inside)
    if inside and not low:
        for r in wrong_route(S, L, False):
            yield from h3_at(S, L, r, inside)


def h3_at(S, L, r, inside):
    r = borrowed(S, L, r) if r["route"] == "vacuum" else r
    wants = book(r, S["g"])
    if in_G(r) == inside and off(r, [x for _, x in wants]) and not rounded_border(S, L, r, wants[0][1]):
        yield r["path"], told(r, wants[0][1], textbook_region=wants[0][0])


def borrowed(S, L, r):
    """A state without vacuum on the vacuum route has no SL and SR: take what the estimator gives there."""
    env, r = inputs(S["map"]["entry"], r["WL"], r["WR"], S["axis"], S["g"], Q(0)), dict(r)
    try:
        for e in S["est"]:
            if e["paths"]:
                exact = speeds_at(S, L, e, env, {})[1]
                if "undefined" not in exact:
                    r["SL"], r["SR"] = exact["SL"], exact["SR"]
                    r["S"] = w.sizes(r["WL"], r["WR"], S["g"], [r["SL"], r["SR"]])
                    return r
    except (Skip, Irrational, ZeroDivisionError):
        pass
    return r


def h4(S, L, low=False):
    """Of the witnesses of H3 on a star path: no other formula of the code completes the jump conditions."""
    g, left = S["g"], {}
    for r in pool(S, L, "any", low):
        k = r["path"]
        if (r["route"] != "hllc" or not in_G(r) or r["S*"] is None or not r["SL"] < 0 < r["SR"] or left.get(k, 0) > 25
                or not off(r, [x for _, x in book(r, g)])):
            continue
        left[k] = left.get(k, 0) + 1
        UL, FL, UR, FR = (f(W, g) for W in (r["WL"], r["WR"]) for f in (T.cons, T.flux))
        SL, Ss, SR, fits = r["SL"], r["S*"], r["SR"], False
        size = [w.ends(x)[1] * (1 + abs(Ss) / min(-SL, SR)) for x in r["S"]]
        mine, smallest = [middle(x) for x in r["f"]], None
        for other in formulas(S, r):
            for A, B in ((mine, other), (other, mine)):
                rest = [b - a - Ss * (uR + (b - fR) / SR - uL - (a - fL) / SL)
                        for a, b, uL, fL, uR, fR in zip(A, B, UL, FL, UR, FR)]
                most = max((abs(x) / s if s else abs(x)) for x, s in zip(rest, size))
                smallest = most if smallest is None else min(most, smallest)
                fits |= most < w.FACTOR * w.ULP
        if smallest is not None and not fits:
            yield k, told(r, book(r, g)[0][1], residual_of_the_contact=float(smallest))
    return {k: "the search tries the first 26 states of a path that fail H3" for k, n in left.items() if n > 25}


def formulas(S, r):
    """What the other HLLC paths of the code would give at this state."""
    env = inputs(S["map"]["entry"], r["WL"], r["WR"], S["axis"], S["g"], Q(0))
    for p in S["paths"]:
        if p["route"] == "hllc" and p["k"] != r["path"] and p["est"] == int(r["est"].split(".")[0]):
            try:
                yield [middle(x) for x in bounds(S["table"], p["out"], env, {x: (r[k],) * 2 for k, x in p["symbols"].items()})]
            except (ZeroDivisionError, Irrational, Skip):
                continue


def h5(S, L, low=False, ties=True):
    """Move uL between two states until the path changes between two neighbouring floats."""
    done = 0
    for r in pool(S, L, "any", low):
        if r["route"] != "hllc" or not in_G(r) or r["f"] is None:
            continue
        for step in (Q(1, 2), Q(-1, 2), 2, -2):
            try:
                q = at(S, L, (r["WL"][0], r["WL"][1] + step, *r["WL"][2:]), r["WR"])
            except Skip:
                continue
            if q["path"] == r["path"] or q["route"] != "hllc" or q["f"] is None or not in_G(q):
                continue
            if found := tie(S, L, r, q, ties):
                yield found
            done += 1
            break
        if done > 40:
            return "the search ends after 41 pairs of states"


def tie(S, L, r, q, ties):
    lo, hi = r, q
    unit = Q(1, 2**22)
    n = (hi["WL"][1] - lo["WL"][1]) / unit
    base, sign, n = lo["WL"][1], 1 if n > 0 else -1, int(abs(n))

    def there(k):
        return at(S, L, (r["WL"][0], base + sign * k * unit, *r["WL"][2:]), r["WR"])
    a, b = 0, n
    try:
        while b - a > 1:
            m = (a + b) // 2
            x = there(m)
            if x["path"] == lo["path"]:
                a = m
            else:
                b, hi = m, x
    except Skip:
        return None
    for j in range(8):                     # the closest pair for which the exact path and the path of the C are the same
        try:
            x, y = there(max(a - 2**j + 1, 0)), there(min(b + 2**j - 1, n))
        except Skip:
            continue
        if x["path"] != lo["path"] or y["path"] == x["path"] or not (in_G(x) and in_G(y)) or not (x["f"] and y["f"]):
            continue
        near = (y["SR"] - y["SL"]) / 2**10     # a speed that jumps over 0 is a jump of the estimate, not a tie
        crossed = [k for k in ("SL", "S*", "SR") if x[k] is not None and abs(x[k] - y[k]) < near
                   and (x[k] == 0 or y[k] == 0 or (x[k] < 0) != (y[k] < 0))]
        if bool(crossed) != ties:
            continue
        A1, B0 = formula(S, x["path"], y), formula(S, y["path"], x)
        if A1 and B0 and any(w.jump(x["C"][i], y["C"][i], x["f"][i], A1[i], B0[i], y["f"][i], x["S"][i], y["S"][i])
                             for i in range(4)):
            return x["path"], told(x, other_side=told(y), changes_sign=crossed, other_path=y["path"])
    return None


def formula(S, k, r):
    """The formula of path k at the state of r."""
    p = next(p for p in S["paths"] if p["k"] == k)
    env = inputs(S["map"]["entry"], r["WL"], r["WR"], S["axis"], S["g"], Q(0))
    try:
        return bounds(S["table"], p["out"], env, {x: (r[role],) * 2 for role, x in p["symbols"].items()})
    except (ZeroDivisionError, Irrational):
        return None


def h6(S, L, low=False):
    for r in pool(S, L, "contact", low):
        u = r["WL"][1]
        wants = [T.flux(W, S["g"]) for W, x in ((r["WL"], u), (r["WR"], -u)) if x >= 0]
        if r["SL"] is not None and not r["SL"] < u < r["SR"]:
            continue
        if off(r, wants) or nothing(r, wants[0]):
            yield r["path"], told(r, wants[0])


def flip(F):
    return [-F[0], F[1], -F[2], -F[3]]


def h7(S, L, low=False):
    for r in pool(S, L, "any", low):
        if not in_G(r) or r["route"] != "hllc":
            continue
        try:
            q = at(S, L, mirror(r["WR"]), mirror(r["WL"]))
        except Skip:
            continue
        if q["SL"] is None or (q["SL"], q["SR"]) != (-r["SR"], -r["SL"]) or r["S*"] == 0 or q["S*"] == 0:
            continue
        if apart(r, q, flip):
            yield r["path"], told(r, mirrored=told(q))


def margins(S, r, rows, star=lambda SL, SR: 0):
    """rows: [(name, terms(SL, SR, S*))], each sum of terms >= 0. The names that fail, by rule 6. SL and SR are those that the
    sampler gets; star gives S* from those of the estimator, or from the clipped ones if S* is computed after the clip."""
    def of(SL, SR):
        ends = proofs.clipped_speeds(S, SL, SR)
        return *ends, star(*(ends if r["S*"] is None else (SL, SR)))
    out = []
    for name, terms in rows:
        exact = terms(*of(r["SL"], r["SR"]))
        C = terms(*of(Q(r["CS"]["SL"]), Q(r["CS"]["SR"])))
        if w.inequality(float(sum(C)), exact).counts:
            out.append((name, float(sum(exact)), float(sum(C))))
    return out


def has_speeds(r):
    return r["SL"] is not None and r["CS"] and all(isfinite(x) for x in r["CS"].values())


def with_ends(r):
    """H8 is about SL and SR alone, which may have values where S* has none."""
    x = r.get("ends")
    if not x or not x["CS"] or None in (x["SL"], x["SR"]):
        return r
    return {**r, **x, "CS": {k: x["CS"][k] for k in ("SL", "SR")}}


def h8(S, L, low=False):
    for r in map(with_ends, pool(S, L, "equal", low)):
        u, a = r["WL"][1], sound(r["WL"], S["g"])
        if has_speeds(r):
            for name, x, c in margins(S, r, [("u - a - SL", lambda SL, SR, _: (u, -a, -SL)), ("SR - u - a", lambda SL, SR, _: (SR, -u, -a))]):
                yield r["est"], told(r, violated=name, exact=x, from_C=c)


def h8_unequal(S, L):
    for r in pool(S, L, "any"):
        (_, uL, *_), (_, uR, *_) = r["WL"], r["WR"]
        aL, aR = sound(r["WL"], S["g"]), sound(r["WR"], S["g"])
        if has_speeds(r):
            for name, x, c in margins(S, r, [("uL - aL - SL", lambda SL, SR, _: (uL, -aL, -SL)),
                                             ("SR - uR - aR", lambda SL, SR, _: (SR, -uR, -aR))]):
                yield r["est"], told(r, violated=name, exact=x, from_C=c)


def h8_exact(S, L):
    """States whose exact solution is one shock of Mach number M (no other wave but the contact), so its speed is exact."""
    g, rnd = S["g"], Random("shock")
    n = (g + 1).numerator
    for _ in range(300):
        M, m = rnd.choice((2, 4)), Q(rnd.randint(1, 8), 4)
        aL = Q(n * rnd.randint(1, 16), 32)
        rL, pL = g.numerator * n * m, g.denominator * n * m * aL**2
        u = Q(rnd.randint(-32, 32), 8)
        p = pL * (2 * g * M**2 - (g - 1)) / (g + 1)
        WL, WR = (rL, u, Q(0), pL), (rL * rnd.choice((1, 4, 32, 256)), u - 2 * aL * (M**2 - 1) / ((g + 1) * M), Q(0), p)
        for left in (True, False):
            x = u - aL * M if left else -(u - aL * M)
            try:
                r = at(S, L, WL, WR) if left else at(S, L, mirror(WR), mirror(WL))
            except Skip:
                continue
            if has_speeds(r):
                row = ("left shock - SL", lambda SL, SR, _: (x, -SL)) if left else ("SR - right shock", lambda SL, SR, _: (SR, -x))
                for name, y, c in margins(S, r, [row]):
                    yield r["est"], told(r, violated=name, exact=y, from_C=c, shock=number(x))


def h9(S, L, what):
    """what: density, energy or pressure of the star state that the flux of the code implies: U*K = UK + (F*K - FK)/SK.
    From the C: its flux and its own SK and S*, which the gate of the estimator has compared with our reading."""
    g = S["g"]
    for r in pool(S, L, "any"):
        if r["f"] is None or r["SL"] is None or r["S*"] is None or not r["SL"] < 0 < r["SR"] or not all(map(isfinite, r["C"])):
            continue
        if r["route"] != "hllc":
            continue
        if not has_speeds(r):
            continue
        K = "SL" if r["S*"] >= 0 else "SR"
        W, X = r["W" + K[1]], r[K]
        XC = Q(r["CS"][K])
        if XC == 0:
            continue
        U, F = T.cons(W, g), T.flux(W, g)
        star = [[u + (Q(f) - x) / speed for u, f, x in zip(U, f4, F)] for f4, speed in (([middle(x) for x in r["f"]], X), (r["C"], XC))]
        if star[0][0] == 0 or star[1][0] == 0 or what != "density" and star[0][0] < 0:
            continue
        if what == "density":
            terms = [(W[0], s[0] - W[0]) for s in star]
        elif what == "energy":
            terms = [(s[3], -(s[1]**2 + s[2]**2) / (2 * s[0])) for s in star]
        else:
            if "S*" not in r["CS"]:
                continue
            terms = [(W[3], star_pressure(W, x, s) - W[3]) for x, s in ((X, r["S*"]), (XC, Q(r["CS"]["S*"])))]
        if w.inequality(float(sum(terms[1])), terms[0]).counts:
            yield r["path"], told(r, violated=what, exact=float(sum(terms[0])), from_C=float(sum(terms[1])))


def scaled(k, s):
    return (lambda W: (k * W[0], s * W[1], s * W[2], k * s * s * W[3]),
            lambda F: [k * s * F[0], k * s**2 * F[1], k * s**2 * F[2], k * s**3 * F[3]])


def shifted(s):
    return (lambda W: (W[0], W[1], W[2] + s, W[3]),
            lambda F: [F[0], F[1], F[2] + s * F[0], F[3] + s * F[2] + s * s * F[0] / 2])


def at_zeros(S, L, low):
    """The exact zeros of a divisor (zeros.py) at which rule 6 says that the compiled function gives no value."""
    for WL, WR in zeros.states(S):
        try:
            r = at(S, L, WL, WR)
        except Skip:
            continue
        if acts(S, WL, WR) == low and r["f"] is None and nothing(r):
            yield r


def changed(S, L, changes, low=False):
    for kind in ("any", "equal"):
        for n, r in enumerate(pool(S, L, kind, low)):
            state, flux = changes[n % len(changes)]
            try:
                q = at(S, L, state(r["WL"]), state(r["WR"]))
            except Skip:
                continue
            if acts(S, q["WL"], q["WR"]) == low and apart(r, q, flux):
                yield r["path"], told(r, changed=told(q), **classed(S, r, q))
    for r in at_zeros(S, L, low):
        for state, flux in changes:
            try:
                q = at(S, L, state(r["WL"]), state(r["WR"]))
            except Skip:
                continue
            if acts(S, q["WL"], q["WR"]) == low and apart(r, q, flux):
                yield r["path"], told(r, changed=told(q), estimator_path=r["est"], note="the flux has no value at the first state, and "
                                      "that is the failure: not that the change is not followed", **classed(S, r, q))
                break


def h12(S, L, low=False):
    return changed(S, L, [scaled(Q(1, 2**12), 1), scaled(1, 4), scaled(1, Q(1, 4)), scaled(2**8, 1)], low)


def h15(S, L, low=False):
    return changed(S, L, [shifted(Q(5, 2)), shifted(Q(-3))], low)


def with_book(r):
    """If only S* has no value, SL and SR still have one, and the textbook flux with them is what a finite (for example a
    clipped) output is compared with."""
    x = r.get("ends")
    if r["SL"] is not None or not x or None in (x["SL"], x["SR"]):
        return r
    SL, SR = x["SL"], x["SR"]
    return {**r, "SL": SL, "SR": SR, "S": w.sizes(r["WL"], r["WR"], r["g"], [SL, SR])}


def h13(S, L, low=False):
    for kind in ("equal", "any", "contact"):
        for r in map(with_book, pool(S, L, kind, low)):
            wants = [x for _, x in book(r, S["g"])]
            shown = r["f"] is None and (all(nothing(r, x) for x in wants) if wants else nothing(r))
            if why := r["undefined"] if shown else stored_power(S, r):
                yield r["path"], told(r, wants[0] if wants else None, undefined=why, estimator_path=r["est"], **classed(S, r))
    for r in at_zeros(S, L, low):
        yield r["path"], told(r, undefined=r["undefined"], estimator_path=r["est"], **classed(S, r))


def h14(S, L, low=False):
    for kind in ("any", "equal"):
        for r in pool(S, L, kind, low):
            if not has_speeds(r):
                continue
            WL, WR = r["WL"], r["WR"]

            def Ss(SL, SR):
                return T.sstar(WL, WR, SL, SR)
            try:
                rows = margins(S, r, [("uL - SL", lambda SL, SR, _: (WL[1], -SL)), ("SR - uR", lambda SL, SR, _: (SR, -WR[1])),
                                      ("S* - SL", lambda SL, SR, M: (M, -SL)), ("SR - S*", lambda SL, SR, M: (SR, -M))], Ss)
            except ZeroDivisionError:
                continue
            for name, x, c in rows:
                yield r["est"], told(r, violated=name, exact=x, from_C=c)


# ---------------------------------------------------------------- H10 and H11: exact derivatives of the code's formula

def root(x):
    return Q(T.sound((1, 0, 0, x), 1))


def dual(S, roots, env, val, right):
    """Exact values and derivatives of nodes. right: at a tie of fmin or fmax, take the second argument."""
    t = S["table"]
    for i in t.reach(roots):
        if i in val:
            continue
        op, *a = t.nodes[i]
        if op in ("num", "var"):
            val[i] = Dual(Q(0), [Q(0)] * 8)._of(a[0] if op == "num" else env[a[0]])
            continue
        x, y = val[a[0]], val[a[-1]]
        if op == "sqrt":
            r = root(x.x)
            val[i] = Dual(r, [d / (2 * r) for d in x.d])
        elif op == "fabs":
            val[i] = -x if x.x < 0 else x
        elif op in ("fmin", "fmax"):
            val[i] = y if right and x.x == y.x or (x.x > y.x) == (op == "fmin") and x.x != y.x else x
        elif op == "neg":
            val[i] = -x
        elif op == "pow":
            raise NoRoot("a power")
        else:
            val[i] = {"+": lambda: x + y, "-": lambda: x - y, "*": lambda: x * y, "/": lambda: x / y}[op]()
    return [val[r] for r in roots]


def derivatives(S, r, right):
    """(A_L, A_R) of the formula of the code at equal states, 4 x 4 fractions, in the conserved variables."""
    g, W = S["g"], r["WL"]
    n, k = map(int, r["est"].split("."))
    p, q = next(p for p in S["paths"] if p["k"] == r["path"]), next(q for q in S["est"][n]["paths"] if q["k"] == k)
    U = T.cons(W, g)
    a, b = (from_cons([Dual(x, [Q(j == i + m) for j in range(8)]) for i, x in enumerate(U)], g) for m in (0, 4))
    env, val = inputs(S["map"]["entry"], a, b, S["axis"], g, Q(0)), {}
    used = set(S["table"].reach(p["out"]))                       # an irrational speed does not matter where it is not used
    role = {n: x for n, x in q["role"].items() if p["symbols"].get(n) in used}
    out = dual(S, list(role.values()), env, val, right)
    val.update({p["symbols"][n]: x for n, x in zip(role, out)})
    rows = dual(S, p["out"], env, val, right)
    return [[x.d[:4] for x in rows], [x.d[4:] for x in rows]]


def measured(S, L, r):
    """The same from the compiled C, by differences over 2^-7: only to see that the C behaves like its formula."""
    W, g, out = r["WL"], S["g"], []
    h = [W[0] / 2**7, Q(1, 2**7), Q(1, 2**7), W[3] / 2**7]
    for side_ in (0, 1):
        cols = []
        for j in range(4):
            ends = []
            for s in (1, -1):
                X = tuple(x + s * h[j] * (i == j) for i, x in enumerate(W))
                q = at(S, L, *((X, W) if side_ == 0 else (W, X)))
                if q["path"] != r["path"] or not all(map(isfinite, q["C"])):
                    raise Skip("another path is too near")
                ends.append([Q(x) for x in q["C"]])
            cols.append([(x - y) / (2 * h[j]) for x, y in zip(*ends)])
        rho, u, v, _ = W                                         # from (rho, u, v, p) to the conserved variables
        back = [[1, 0, 0, 0], [-u / rho, 1 / rho, 0, 0], [-v / rho, 0, 1 / rho, 0],
                [(g - 1) * (u * u + v * v) / 2, -(g - 1) * u, -(g - 1) * v, g - 1]]
        out.append([[sum(cols[j][i] * back[j][k] for j in range(4)) for k in range(4)] for i in range(4)])
    return out


def true_jacobian(W, g):
    U = T.cons(W, g)
    return [x.d for x in T.flux(from_cons([Dual(x, [Q(i == j) for j in range(4)]) for i, x in enumerate(U)], g), g)]


def times(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def minors(A, positive):
    """All eigenvalues of A are real (and >= 0) exactly when these numbers are all >= 0: the principal minors of the
    matrices of the sums of powers of the eigenvalues, s_(i+j) (and s_(i+j+1))."""
    power, s = [[Q(i == j) for j in range(4)] for i in range(4)], []
    for _ in range(8):
        s.append(sum(power[i][i] for i in range(4)))
        power = times(power, A)
    return [det([[s[i + j + m] for j in rows] for i in rows]) for m in ((0, 1) if positive else (0,))
            for n in range(1, 5) for rows in combinations(range(4), n)]


def det(M):
    if len(M) == 1:
        return M[0][0]
    return sum((-1) ** j * M[0][j] * det([row[:j] + row[j + 1:] for row in M[1:]]) for j in range(len(M)) if M[0][j])


def shows(exact, C):
    """A number that must not be negative is, and the C gives it within 1/100 of its size."""
    return any(x < 0 and -x >= w.FACTOR * abs(c - x) for x, c in zip(exact, C, strict=True))


def flat(A):
    return [x for row in A for x in row]


def h10(S, L):
    g, cut = S["g"], None
    for r in pool(S, L, "equal"):
        if nothing(r, T.flux(r["WL"], g)):
            yield r["path"], told(r, T.flux(r["WL"], g), what="no value at equal states")
            cut = "the search ends at the first state without a value at equal states"
            break
    for r in pool(S, L, "smooth"):
        if r["f"] is None or r["route"] != "hllc" or r["SL"] is None:
            continue
        try:
            C, true, bad = measured(S, L, r), true_jacobian(r["WL"], g), []
            for right in (False, True):
                E = derivatives(S, r, right)
                both, bothC = ([[a + b for a, b in zip(*x)] for x in zip(*M)] for M in (E, C))
                part, partC = ([[a - b for a, b in zip(*x)] for x in zip(*M)] for M in (E, C))
                if any(abs(x - y) > 0 and abs(x - y) >= w.FACTOR * abs(c - x)
                       for x, y, c in zip(flat(both), flat(true), flat(bothC))):
                    bad.append("A_L + A_R is not A")
                elif shows(minors(part, True), minors(partC, True)):
                    bad.append("A_L - A_R has an eigenvalue that is not real and >= 0")
            if len(bad) == 2:
                yield r["path"], told(r, what=bad[0], eigenvalues=eigenvalues(part))
        except (Skip, NoRoot, ZeroDivisionError):
            continue
    return cut


def eigenvalues(A):
    import numpy as np
    return [str(complex(round(x.real, 6), round(x.imag, 6))) for x in np.linalg.eigvals([[float(x) for x in r] for r in A])]


def h11(S, L):
    for r in pool(S, L, "smooth"):
        if r["f"] is None or r["SL"] is None or r["SL"] < 0 < r["SR"] or r["route"] != "hllc":
            continue
        try:
            E, C = derivatives(S, r, False), measured(S, L, r)
        except (Skip, NoRoot, ZeroDivisionError):
            continue
        A, B = ([[a + b for a, b in zip(*x)] for x in zip(*M)] for M in (E, C))
        what = None
        if shows(minors(A, False), minors(B, False)):
            what = "an eigenvalue is not real"
        else:
            M, N = (sp.Matrix(4, 4, [sp.Rational(x.numerator, x.denominator) for x in flat(X)]) for X in (A, B))
            if not diagonalizable(M):
                x, y = (flat_sum(M, X) for X in (M, N))
                if any(a != 0 and abs(a) >= w.FACTOR * abs(b - a) for a, b in zip(x, y)):
                    what = "no full set of eigenvectors"
        if what:
            yield r["path"], told(r, what=what, eigenvalues=eigenvalues(A))


def flat_sum(M, X):
    """The square-free part of the characteristic polynomial of M, at X: zero for X = M exactly if M is diagonalizable."""
    x, P = sp.Symbol("x"), sp.eye(4)
    for f, _ in M.charpoly(x).as_poly(x).sqf_list()[1]:
        value = sp.zeros(4)
        for a in f.all_coeffs():
            value = value * X + a * sp.eye(4)
        P = P * value
    return list(P)


# ---------------------------------------------------------------- vacuum

def wrong_route(S, L, vacuum):
    """The results at the states that `misrouted.select` chose in double. The exact condition and `at` decide here what they are."""
    for WL, WR in misrouted.select(S, L, vacuum, lambda *states: not acts(S, *states)):
        WL, WR = (tuple(map(Q, W)) for W in (WL, WR))
        try:
            if V.forms(WL, WR, S["g"], sound(WL, S["g"]), sound(WR, S["g"])) == vacuum:
                yield at(S, L, WL, WR)
        except (Skip, NoRoot):
            continue


BORDER = Q(1, 2**20)           # so close, relative to their terms, but not equal: a constant rounded on its own may have decided


def rounded_border(S, L, r, want):
    """Did only the rounding of a stored constant send this state to the wrong route? The state is at the border of vacuum or close
    to it (within 4 BORDER of the sum of the terms), and the code would take the other route if sides closer than BORDER, but not equal,
    counted the other way. Such a state is no witness but a remark: L["border"] has the first one, with the flux `want` expected
    there, and how many there were."""
    (_, uL, *_), (_, uR, *_), g = r["WL"], r["WR"], S["g"]
    full = 2 * (sound(r["WL"], g) + sound(r["WR"], g)) / (g - 1)
    right = "vacuum" if uR - uL >= full else "hllc"
    if r["route"] in (right, None) or abs(uR - uL - full) > 4 * BORDER * (abs(uL) + abs(uR) + full):
        return False
    env, val = inputs(S["map"]["entry"], r["WL"], r["WR"], S["axis"], g, Q(0)), {}
    for p in S["paths"]:
        if p["route"] == right:
            try:
                if all(side(S, c, env, val) or near_tie(S, c, env, val) for c in p["conds"][:p["at"] if right == "hllc" else None]):
                    have = L.setdefault("border", {"states": 0, "first": told(r, want)})
                    have["states"] += 1
                    return True
            except (Skip, Irrational, ZeroDivisionError):
                continue
    return False


def near_tie(S, c, env, val):
    """The sides of the condition differ, by less than BORDER of their largest term."""
    if side(S, ("==", *c[1:]), env, val):
        return False
    a, b = bounds(S["table"], c[1:3], env, val)
    return max(abs(a[1] - b[0]), abs(b[1] - a[0])) <= BORDER * max(term(S["table"], x, env, val) for x in c[1:3])


def term(t, root, env, val):
    """The size of the largest term of a sum, through products and quotients; a part without an input has the size of its value."""
    bounds(t, [root], env, val)
    (root,), size = exact_view(t, [root]), {}
    for i in t.reach([root]):
        op, *a = t.nodes[i]
        value = max(map(abs, val[i]))
        if op in ("num", "var", "sqrt", "pow") or not t.variables([i]):
            size[i] = value
        elif op == "*":
            size[i] = size[a[0]] * size[a[1]]
        elif op == "/":
            size[i] = size[a[0]] / min(map(abs, val[a[1]]))
        else:
            size[i] = max(size[x] for x in a)
    return size[root]

def exact_vacuum(S, r):
    """(exact flux, sizes by rule 6)"""
    g, WL, WR = S["g"], r["WL"], r["WR"]
    aL, aR = sound(WL, g), sound(WR, g)
    speeds = w.vacuum_speeds(WL, WR, g, aL, aR) + [x for x in (r["SL"], r["SR"]) if x is not None]
    return V.F(WL, WR, g, aL, aR), w.sizes(WL, WR, g, speeds)


def vacuum_states(S, L, low):
    yield from with_flux(S, pool(S, L, "vacuum", low))


def with_flux(S, states):
    for r in states:
        try:
            want, size = exact_vacuum(S, r)
        except NoRoot:
            continue
        yield {**r, "S": size}, want


def v1(S, L, low=False):
    for r, want in vacuum_states(S, L, low):
        yield from v1_at(S, L, r, want)
    if not low:
        for r, want in with_flux(S, wrong_route(S, L, True)):
            yield from v1_at(S, L, r, want)


def v1_at(S, L, r, want):
    if off(r, [want]):
        more = {}
    elif why := no_value(S, r, want):
        more = {"undefined": why}
    else:
        return
    if not rounded_border(S, L, r, want):
        yield r["path"], told(r, want, route=r["route"], **({"in_G": in_G(r)} if r["route"] == "hllc" else {}), **more)


def v1_empty(S, L, seen=None):
    """Inputs with rho = 0 on one side: (states, those with a wrong flux, first witness). seen: a list whose last item is this
    triple, which the caller still has after a stop."""
    rnd, seen = Random("empty"), [] if seen is None else seen
    n, bad, first = 0, 0, None
    for _ in range(120):
        W = gas(S["g"], rnd, 1)
        E = (Q(0),) * 4
        for WL, WR in ((W, E), (E, W), (E, E)):
            try:
                r = at(S, L, WL, WR)
                want, r = exact_vacuum(S, r)[0], {**r, "S": exact_vacuum(S, r)[1]}
            except (Skip, NoRoot, ZeroDivisionError):
                continue
            n += 1
            if off(r, [want]) or nothing(r, want):
                bad, first = bad + 1, first or told(r, want)
            seen[:] = [(n, bad, first)]
    return n, bad, first


def v2(S, L, low=False):
    for r, _ in vacuum_states(S, L, low):
        try:
            q = at(S, L, mirror(r["WR"]), mirror(r["WL"]))
        except Skip:
            continue
        if r["route"] == q["route"] == "vacuum" and r["f"] and q["f"] and apart(r, {**q, "S": r["S"]}, flip):
            yield r["path"], told(r, mirrored=told(q))


def v3(S, L, low=False):
    for r, want in vacuum_states(S, L, low):
        if why := no_value(S, r, want):
            yield r["path"], told(r, want, undefined=why)


def no_value(S, r, want):
    """What is undefined at a state with vacuum, if the C shows it."""
    return r["undefined"] if nothing(r, want) else stored_power(S, r)


def stored_power(S, r):
    """On the vacuum route, with vacuum (V3) or without (H13): the formula has a value, but the C has none, since it takes a power
    of a negative number with the rounded exponent it stores."""
    if r["f"] and r["route"] == "vacuum" and not all(map(isfinite, r["C"])) and negative_power(S, r) and (
            r["gate"].undefined(r["seen"])[0] == "FAULT"):
        return "a power of a negative number whose stored exponent is not whole"
    return None


def negative_power(S, r):
    """The C reading has a power of a negative number on this path (the exact exponent is whole, so the formula has a value)."""
    env = inputs(S["map"]["entry"], r["WL"], r["WR"], S["axis"], S["g"], Q(0))
    for x in next(p for p in S["paths"] if p["k"] == r["path"]).get("bases", ()):
        try:
            if bounds(S["table"], [x], env, {})[0][1] < 0:
                return True
        except (ZeroDivisionError, Irrational):
            continue
    return False


def v4(S, L, best=None):
    """How far the flux moves across the border of vacuum: the largest jump over the sizes of rule 6, from the C.
    best: a dictionary for it, which the caller still has after a stop."""
    best, unit = {} if best is None else best, Q(1, 2**12)
    for r, _ in vacuum_states(S, L, False):
        (rR, uR, vR, pR), g = r["WR"], S["g"]
        room = uR - r["WL"][1] - 2 * (sound(r["WL"], g) + sound(r["WR"], g)) / (g - 1)
        if room != 0:
            continue
        try:
            a, b = (at(S, L, r["WL"], (rR, uR + s * unit, vR, pR)) for s in (-1, 1))
        except Skip:
            continue
        if a["route"] == b["route"] or not all(map(isfinite, a["C"] + b["C"])):
            continue
        size = max(float(abs(Q(x) - Q(y)) / s) for x, y, s in zip(a["C"], b["C"], r["S"]) if s)
        if not best or size > best["jump_over_size"]:
            best.update({"jump_over_size": size, "before": told(a), "after": told(b)})
    return best


def v5(S, L, low=False):
    """States on the other route than the exact condition. Each has the flux of the C and, where there is one, the expected flux."""
    for kind, route in (("any", "hllc"), ("vacuum", "vacuum")):
        for r in pool(S, L, kind, low):
            if r["route"] != route and r["route"] is not None:
                r, want = expected(S, L, r, kind == "vacuum")
                room = r["WR"][1] - r["WL"][1]
                full = 2 * (sound(r["WL"], S["g"]) + sound(r["WR"], S["g"])) / (S["g"] - 1)
                yield r["path"], told(r, want, route=r["route"], exact=f"vacuum {'forms' if kind == 'vacuum' else 'does not form'}",
                                      uR_minus_uL_over_border=float(room / full) if full else None)


def expected(S, L, r, forms):
    """(r with the sizes of rule 6, the flux the textbook has at a state that V5 reports, or None)."""
    if forms:
        try:
            want, size = exact_vacuum(S, r)
            return {**r, "S": size}, want
        except NoRoot:
            return r, None
    r = borrowed(S, L, r)
    return r, next((x for _, x in book(r, S["g"])), None)

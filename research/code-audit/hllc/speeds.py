"""Judge part B: the speeds of the estimator. (ii-c), (ii-d), H13 at the speeds and the swaps planted in the estimator.

Two tools. Numbers: the exact view of the C at sample states, against formulas of the textbook. They choose what to prove,
and they give the states of a FAULT. Proofs (`symbolic.py`): for all states of one path. Only they give VERIFIED.
"""
import math
import time
from fractions import Fraction as Q

import clock
import ieee
import proofs
import reals as R
import surds
import symbolic
import textbook
import wiring as w
import witness
import zeros
from pieces import text
from reading import inputs
from textbook import ACCEPTED, VARIANTS, Adaptive, Estimate, Rarefactions, Shocks, T, crossed, estimate

EACH = 12                     # sample states per path of the estimator
ZEROS = clock.SEARCH          # seconds for the search for exact zeros
CLOSE = Q(1, 10**30)          # two values with 60 digits are the same number
SPEEDS = ("SL", "S*", "SR")
OTHER_SSTAR = "(uL+uR)/2 - (pR-pL)/(2 r c), r and c the means of rho and a (not the textbook S*)"


clock.DROP.append(surds.split.cache_clear)


class Late(BaseException):
    """The limit of one path, in time or memory. Not an Exception, so nothing on the way swallows it."""


def timed(J, what, f, seconds):
    """(result, None) or (None, reason), a `wiring.Reason` with its cause. The time goes into J["times"]."""
    start, mine = time.time(), type("Mine", (Late,), {})           # a limit around this one is not caught here
    try:
        with clock.limit(seconds, mine):
            return f(), None
    except mine as e:
        full = clock.stopped(e)
        return None, w.Reason(full or e, w.MEMORY if full else w.LIMIT)
    except proofs.Late:
        raise
    except Exception as e:  # noqa: BLE001  one path that cannot be judged does not stop the others
        full = clock.stopped(e)
        return None, w.Reason(full or f"{type(e).__name__}: {e}"[:200], w.MEMORY if full else w.ERROR)
    finally:
        J.setdefault("times", {})[what] = round(time.time() - start, 1)


# numbers --------------------------------------------------------------------------------------------------------------
class NegativeRoot(ZeroDivisionError):
    """No value either, but not a division by zero: inf or NaN from the C is no evidence for it."""


def value(t, nodes, env, memo):
    """The exact view on fractions, roots to 60 digits. ZeroDivisionError where a formula divides by an exact zero,
    NegativeRoot where it takes a root or a power of a negative number."""
    for i in t.reach(nodes):
        if i in memo:
            continue
        op, *a = t.nodes[i]
        if op in ("num", "decimal"):
            memo[i] = Q(a[0])
            continue
        if op == "var":
            memo[i] = Q(env[a[0]])
            continue
        x = [memo[j] for j in a]
        if op in ("sqrt", "pow"):
            e = Q(1, 2) if op == "sqrt" else x[1]
            if x[0] < 0:
                raise NegativeRoot(f"{op} of {float(x[0])}")
            if x[0] == 0 and e < 0:
                raise ZeroDivisionError(f"0 to the power {float(e)}")
            memo[i] = Q(1) if e == 0 else textbook.root(x[0], e.numerator, e.denominator)
        else:
            memo[i] = {"float": lambda y: y, "+": lambda y, z: y + z, "-": lambda y, z: y - z, "*": lambda y, z: y * z,
                       "/": lambda y, z: y / z, "neg": lambda y: -y, "fabs": abs, "fmin": min, "fmax": max}[op](*x)
    return [memo[i] for i in nodes]


TRUE = {">": lambda x: x > 0, ">=": lambda x: x >= 0, "<": lambda x: x < 0, "<=": lambda x: x <= 0,
        "==": lambda x: x == 0, "!=": lambda x: x != 0}


def follows(t, conds, env, memo):
    for c in conds:
        x, y = value(t, c[1:3], env, memo)
        if not TRUE[c[0]](x - y):
            return False
    return True


def close(a, b):
    return all(abs(x - y) <= CLOSE * (1 + abs(y)) for x, y in zip(a, b))


def side(W, g):
    return W[0], W[1], W[3], textbook.root(g * W[3] / W[0], 1, 2)


def paths_of(S):
    return {(n, q["k"]): (e, q) for n, e in enumerate(S["est"]) for q in e["paths"]}


def entry_env(S, WL, WR):
    """The entry inputs in the exact view. They are floats already, or the state is only used for a formula."""
    return inputs(S["map"]["entry"], WL, WR, S["axis"], S["g"], Q(0), {"other": Q(w.OTHER)})


def read_at(S, env, WL, WR, paths=None, swap=None):
    """The three speeds of the exact view at a state, or None if the path in use does not call the estimator.

    paths: another reading of the estimator, {(n, k): (e, q)}. swap: inputs given to it in place of env."""
    t, before = S["table"], {}
    est = env if swap is None else swap
    memo = before if swap is None else {}
    for (n, k), (e, q) in (paths or paths_of(S)).items():
        if follows(t, e["pre"], env, before) and follows(t, q["conds"], est, memo):
            SL, SR = value(t, [q["role"]["SL"], q["role"]["SR"]], est, memo)
            fl, g = S["floors"], S["g"]
            LR = [(max(W[0], fl.get("rho", W[0])), W[1], W[2], max(W[3], fl.get("p", W[3]))) for W in (WL, WR)]
            Ss = value(t, [q["role"]["S*"]], est, memo)[0] if q["role"].get("S*") is not None else T.sstar(*LR, SL, SR)
            return {"id": (n, k), "env": env, "WL": WL, "WR": WR, "SL": SL, "S*": Ss, "SR": SR, "floored": LR,
                    "acts": LR != [WL, WR], "L": side(LR[0], g), "R": side(LR[1], g)}
    return None


def floor_states(S):
    """States at which each floor acts, on one side and on both."""
    out, fl = [], S["floors"]
    for name, k in (("rho", 0), ("p", 3)):
        if name in fl:
            low = [Q(1), Q(1, 4), Q(3, 8), Q(1)]
            low[k] = fl[name] / 4
            for u in (Q(-1, 4), Q(1, 2)):
                other = (Q(1, 2), u, Q(-5, 8), Q(3, 4))
                out += [(tuple(low), other), (other, tuple(low)), (tuple(low), (*low[:1], u, *low[2:]))]
    return out


def floor_remarks(S, C, out=None):
    """For each floor of the mapping on rho or p that the compiled entry function C is not seen to use as one: the first of
    floor_states where the state and the state raised to that floor give different bits. Not a verdict. Nothing is said
    about a floor on u, nor about a threshold whose result is the same at both states (`<=` and then a fixed result).
    out: a list for the remarks, which the caller still has after a stop."""
    F, out = S["map"]["entry"], [] if out is None else out
    fn = F["function"]
    conserved = any(r.endswith(".E") for r in F["inputs"].values())

    def run(*states):
        env = w.narrowed(F, C.floats[fn], inputs(F, *states, S["axis"], S["g"], Q(0), {"other": Q(w.OTHER)}))
        return C.call(fn, {**dict.fromkeys(C.slots[fn][0], math.nan), **env})

    def alike(x, y):
        return x == y or (math.isnan(x) and math.isnan(y))
    for name, k in (("rho", 0), ("p", 3)):
        if name not in S["floors"]:
            continue
        f = S["floors"][name]
        for low in floor_states({**S, "floors": {name: f}}):
            x, y = run(*low), run(*((*W[:k], max(W[k], f), *W[k + 1:]) for W in low))
            if len(x) != len(y) or not all(map(alike, x, y)):
                at = "; ".join(f"{side} rho, un, ut, p = " + ", ".join(f"{float(v):g}" for v in W)
                               for side, W in zip(("left", "right"), low))
                out.append(f"floors.{name} = {float(f):g} is not seen to act as a floor: {fn} gives another result when {name} is "
                           f"raised to it. At {at}: {[float(f'{v:.6g}') for v in x]}, raised: {[float(f'{v:.6g}') for v in y]}. "
                           "If the code only compares with this number, it is a threshold and belongs in notes: as a floor it "
                           "hides the states below it" + (". The inputs hold an energy, so rounding alone can do this" if conserved else ""))
                break
    return out


def extra_states(g):
    """States near a vacuum, where some averages leave SL < uL, two equal gases that collide, where S* = 0, and unequal ones."""
    out, p = [], Q(5, 8)
    a = Q(round(float(g * p) ** 0.5 * 4096), 4096)
    for share in (Q(3, 4), Q(7, 8), Q(15, 16)):
        u = Q(round(share * 2 * a / (g - 1) * 256), 256)
        out.append(((Q(1), -u, Q(3, 8), p), (Q(1), u, Q(3, 8), p)))
    for u in (Q(3, 2), Q(5, 2), Q(4)):
        out.append(((Q(1), u, Q(3, 8), p), (Q(1), -u, Q(-5, 8), p)))
    for u in (Q(64), Q(256)):  # so strong that uL - aL qL > 0 > uR + aR qR: only then SL and SR exchanged leave S* in use
        for left, right in ((Q(1), Q(2)), (Q(2), Q(1))):
            out.append(((left, u, Q(3, 8), p), (right, -u, Q(-5, 8), Q(3, 4))))
    for u in (Q(-3), Q(-1, 2), Q(1, 2), Q(3)):
        out.append(((Q(1), u, Q(3, 8), p),) * 2)
    return out


def readings(J, S, given):
    """The exact speeds at up to EACH states per path, in use at position 0. "zero": states where a formula has no value,
    with the error."""
    given = [*w.inputs_for(J, extra_states(S["g"]) + floor_states(S)), *given]
    out, zero, count, seen, paths = [], [], {}, set(), paths_of(S)
    for env, WL, WR in given:
        if (WL, WR) in seen or not (WL[3] > 0 and WR[3] > 0):
            continue
        seen.add((WL, WR))
        env = {n: Q(0) if S["map"]["entry"]["inputs"].get(n) == "position" else x for n, x in env.items()}
        try:
            r = read_at(S, env, WL, WR, paths)
        except ZeroDivisionError as e:
            zero.append((env, WL, WR, e))
            continue
        if r and count.get((r["id"], r["acts"], WL == WR), 0) < EACH:
            count[r["id"], r["acts"], WL == WR] = count.get((r["id"], r["acts"], WL == WR), 0) + 1
            out.append(r)
    S["given"] = given
    return out, zero


def others(S, rs):
    """The states given to `readings` that are not samples: (inputs at position 0, WL, WR)."""
    seen = {(r["WL"], r["WR"]) for r in rs}
    for env, WL, WR in S.get("given", ()):
        if (WL, WR) not in seen and WL[3] > 0 and WR[3] > 0:
            seen.add((WL, WR))
            yield {n: Q(0) if S["map"]["entry"]["inputs"].get(n) == "position" else x for n, x in env.items()}, WL, WR


def further(S, rs, ids, pair):
    """The states given to `readings` that are not samples, on these paths, where the speeds are pair(L, R, g). For witnesses only."""
    for env, WL, WR in others(S, rs):
        try:
            r = read_at(S, env, WL, WR)
        except ZeroDivisionError:
            continue
        if r and r["id"] in ids and agrees(S, r, pair):
            yield r


def flux_at(S, r, speeds=None):
    """The exact flux of the code at position 0 with these three speeds: the formula C of rule 6."""
    t, now = S["table"], speeds or r
    for p in S["paths"]:
        if p["route"] == "hllc" and p["est"] == r["id"][0]:
            env = {**r["env"], **{t.nodes[x][1]: now[role] for role, x in p["symbols"].items()}}
            memo = {}
            if follows(t, p["conds"], env, memo):
                return value(t, p["out"], env, memo)
    raise ValueError("no path of the entry function is taken")


def all_witnesses(J, rs, shows):
    """What the row of a FAULT gets from the states at which shows(J, r) gives a witness, or None if none does.

    The first one decides. The states after it are only looked at for more witnesses, so they go to copies of the gates: they
    can neither block the audit nor change what is counted in it. One that our reading misreads is said in the row."""
    found, mine = witness.Found(), J
    for r in rs:
        try:
            x = shows(mine, r)
        except Exception as e:  # noqa: BLE001  after the first witness nothing here may change the verdict
            if not found.seen:
                raise
            found.cut = f"the search stopped by {type(e).__name__}: {e}"
            break
        if x:
            found.add(x)
            if mine is J:
                mine = {**J, "cache": dict(J["cache"]), **{k: J[k].aside() for k in ("gate", "est gate") if J.get(k)}}
    if not found.seen:
        return None
    misread = sum(mine[k].number_blocked - J[k].number_blocked for k in ("gate", "est gate") if J.get(k))
    return found.row() | ({"states after the first witness where our reading is not the C": misread} if misread else {})


def find_witness(J, S, rs, wanted):
    """The states at which the compiled entry function is off by rule 6, as `all_witnesses` gives them. wanted(r): the
    textbook flux."""
    def shows(J, r):
        if r["acts"]:
            return None
        try:
            right, formula = wanted(r), flux_at(S, r)
            seen = J["gate"].see({n: float(x) for n, x in r["env"].items()})
        except (ZeroDivisionError, ValueError):
            return None
        if not seen.counts:
            return None
        C = seen.C
        size = witness.sizes(r["WL"], r["WR"], S["g"], [r[x] for x in SPEEDS])
        if len(C) == len(right) and witness.counts(C, formula, right, size):
            return {"inputs": {n: float(x) for n, x in r["env"].items()}, "WL": r["WL"], "WR": r["WR"], "C": C,
                    "formula": [float(x) for x in formula], "textbook": [float(x) for x in right],
                    "speeds": {x: float(r[x]) for x in SPEEDS}}
        return None
    return all_witnesses(J, rs, shows)


# formulas -------------------------------------------------------------------------------------------------------------
def star(L, R_, SL, SR):
    return T.sstar((L[0], L[1], 0, L[2]), (R_[0], R_[1], 0, R_[2]), SL, SR)


def toro(L, R_):
    return (L[1] + R_[1]) / 2 - (R_[2] - L[2]) / (2 * ((L[0] + R_[0]) / 2) * ((L[3] + R_[3]) / 2))


def clip(f):
    def pair(L, R_, g):
        SL, SR = f(L, R_, g)
        return min(SL, Q(0)), max(SR, Q(0))
    return pair


def wrong_clip(f):
    def pair(L, R_, g):
        SL, SR = f(L, R_, g)
        return max(SL, Q(0)), min(SR, Q(0))
    return pair


def after_clip(f):
    """[(name, pair)]: two outputs exchanged behind the clip. S* is that of the speeds before it, or behind it."""
    cut = clip(f)
    return [("outputs SL and SR", lambda L, R_, g: cut(L, R_, g)[::-1]),
            ("outputs S* and SR", lambda L, R_, g: (cut(L, R_, g)[0], star(L, R_, *f(L, R_, g)))),
            ("outputs S* and SL", lambda L, R_, g: (star(L, R_, *f(L, R_, g)), cut(L, R_, g)[1])),
            ("outputs S* and SR", lambda L, R_, g: (cut(L, R_, g)[0], star(L, R_, *cut(L, R_, g)))),
            ("outputs S* and SL", lambda L, R_, g: (star(L, R_, *cut(L, R_, g)), cut(L, R_, g)[1]))]


# One swap in the speeds: PROPERTIES.md, (ii-d). A place is a part of a formula in which a quantity stands once for the left
# side and once for the right. There the two are exchanged, or one side uses the other side's value.
LETTERS = {0: ("rhoL", "rhoR"), 1: ("uL", "uR"), 2: ("pL", "pR"), 3: ("aL", "aR"), "q": ("qL", "qR"),
           "w": ("the left weight", "the right weight"), "state": ("the left state", "the right state")}
BOTH, LEFT, RIGHT = "both", "left", "right"
ONE_SIDE, ALL_SIDES = (LEFT, RIGHT), (BOTH, LEFT, RIGHT)


def named(i, side, place):
    left, right = LETTERS[i]
    if side == BOTH:
        return f"{'left and right state' if i == 'state' else f'{left} and {right}'} in {place}"
    return f"{right} in place of {left} in {place}" if side == LEFT else f"{left} in place of {right} in {place}"


def sided(L, R_, i, side):
    """The two sides as a place with this swap sees them. i: an entry, the last one for "q" and "w", or the whole side.
    side: "both" exchanges, "left": the left side has the right side's value, "right": the other way round."""
    X, Y = (R_, L) if i == "state" else crossed(L, R_, len(L) - 1 if i in ("q", "w") else i)
    return X if side != RIGHT else L, Y if side != LEFT else R_


class _Places:
    """A pressure estimate in which each place asks `see` for the two sides. Goes before the class of the estimate."""
    swap = {}                                     # {place: (letter, side)}
    kind = Estimate

    def see(self, place, L, R_):
        return sided(L, R_, *self.swap[place]) if place in self.swap else (L, R_)

    def outer(self, L, R_, g):
        qL, qR = self.factors(L, R_, g)
        L, R_ = self.see("SL, SR", (*L, qL), (*R_, qR))
        return L[1] - L[3] * L[4], R_[1] + R_[3] * R_[4]

    def factors(self, L, R_, g):
        p = self.pressure(L, R_, g)
        return tuple(Q(1) if p <= t[2] else self.root(1 + (g + 1) / (2 * g) * (p / r[2] - 1))
                     for t, r in zip(self.see("the test of q only", L, R_), self.see("the ratio of q only", L, R_), strict=True))

    def linear(self, L, R_):
        return self.kind.linear(self, *self.see("the linearised pressure", L, R_))

    def branch(self, L, R_):
        if "the choice of the branch" not in self.swap:
            return self.kind.branch(self, L, R_)
        p = self.linear(L, R_)
        return estimate("", self.kind, linear=lambda *_: p).branch(*self.see("the choice of the branch", L, R_))

    def pressure(self, L, R_, g):
        L, R_ = self.see("the pressure", L, R_)
        if self.swap.keys() & RAREFACTION_PLACES.keys():
            z = (g - 1) / (2 * g)
            m, k = z.numerator, z.denominator
            A, B = self.see("the numerator of the pressure", L, R_)
            C, D = self.see("the denominator of the pressure", L, R_)
            top = A[3] + B[3] - (g - 1) / 2 * (B[1] - A[1])
            return self.root(top / (C[3] / self.root(C[2], m, k) + D[3] / self.root(D[2], m, k)), k, m) if top > 0 else Q(0)
        if self.swap.keys() & SHOCK_PLACES.keys():
            p = max(self.linear(L, R_), self.floor)
            a, b = (self.weight(K, p, g) for K in self.see("the weights", L, R_))
            A, B = self.see("the weighted sum", (*L, a), (*R_, b))
            C, D = self.see("the sum of the weights", (*L, a), (*R_, b))
            return max((A[4] * A[2] + B[4] * B[2] - (R_[1] - L[1])) / (C[4] + D[4]), Q(0))
        return self.kind.pressure(self, L, R_, g)


def with_swap(kind, place, i, side, **methods):
    """The estimate of this class with one swap."""
    return type("Estimate", (_Places, kind), {"name": "", "kind": kind, "swap": {place: (i, side)}, **methods})()


# {place: {letter: sides}}. What is left out equals an entry that is there, or is no swap of one side: PROPERTIES.md, (ii-d).
SPEED_PLACES = {"SL, SR": {"state": ALL_SIDES, 1: ALL_SIDES, 3: ALL_SIDES, "q": ONE_SIDE},
                "the test of q only": {2: ALL_SIDES}, "the ratio of q only": {2: ALL_SIDES}}
MEANS = {0: ONE_SIDE, 2: ONE_SIDE, 3: ONE_SIDE, "state": ONE_SIDE}
PRESSURE = {"the pressure": {0: ALL_SIDES, 1: (BOTH,), 2: ALL_SIDES, 3: ALL_SIDES, "state": ONE_SIDE}}
RAREFACTION_PLACES = {"the numerator of the pressure": {3: ONE_SIDE},
                      "the denominator of the pressure": {3: ONE_SIDE, "state": ONE_SIDE}}
SHOCK_PLACES = {"the weights": {0: ALL_SIDES, 2: ALL_SIDES, "state": ONE_SIDE},
                "the weighted sum": {2: ALL_SIDES, "w": ONE_SIDE}, "the sum of the weights": {"w": ONE_SIDE}}


OF_THE_OUTPUTS = "SL, SR", "SL", "SR", "the estimate", "the one-sided terms"


def _pressures(kind):
    """[(name, estimate)]: one swap inside the pressure of an estimate of this class."""
    places = {**PRESSURE}
    if kind.pressure is Rarefactions.pressure:                # no rho in it, and p stands in the denominator only
        places |= RAREFACTION_PLACES | {"the pressure": {1: (BOTH,), 2: ALL_SIDES, 3: ALL_SIDES, "state": ONE_SIDE}}
    elif kind.pressure is Shocks.pressure:
        places |= SHOCK_PLACES | {"the linearised pressure": {1: (BOTH,), **MEANS}}
    elif issubclass(kind, Adaptive):
        places |= {"the linearised pressure": {1: (BOTH,), **MEANS}, "the choice of the branch": {2: ONE_SIDE}}
    return [(named(i, side, place), with_swap(kind, place, i, side))
            for place, letters in places.items() for i, which in letters.items() for side in which]


def _adaptive():
    """[(name, estimate)]: the swaps of the two branches of the adaptive estimate."""
    a, b = Adaptive.parts
    out = [("the rarefaction branch and the shock branch", estimate("", Adaptive, parts=(b, a)))]
    for i, which in {1: (BOTH,), **MEANS}.items():            # most codes compute the linearised pressure once and use it as p0
        out += [(named(i, side, "the linearised pressure and in p0 of the shock branch"), with_swap(
            Adaptive, "the linearised pressure", i, side, parts=(a, with_swap(Shocks, "the linearised pressure", i, side))))
                for side in which]
    out += [(f"{name}, in the rarefaction branch", estimate("", Adaptive, parts=(x, b))) for name, x in _pressures(Rarefactions)]
    return out + [(f"{name}, in the shock branch", estimate("", Adaptive, parts=(a, x))) for name, x in _pressures(Shocks)]


def _roe_with(see, L, R_, g, einfeldt=False):
    """The Roe average (u, a), or Einfeldt's (u, d), in which the places ask `see` for the two sides."""
    x = textbook.root(L[0] / R_[0])
    wL, wR = x / (1 + x), 1 / (1 + x)
    A, B = see("the mean velocity", (*L, wL), (*R_, wR))
    u = A[4] * A[1] + B[4] * B[1]
    if einfeldt:
        A, B = see("the mean of a^2", (*L, wL), (*R_, wR))
        y = A[4] * (A[3] * A[3]) + B[4] * (B[3] * B[3]) + wL * wR * ((R_[1] - L[1]) * (R_[1] - L[1])) / 2
    else:
        A, B = see("the mean enthalpy", L, R_)
        H = sum(w * (K[3] * K[3] / (g - 1) + K[1] * K[1] / 2) for w, K in ((wL, A), (wR, B)))
        y = (g - 1) * (H - u * u / 2 + wL * wR * (symbolic.ACROSS[-1] * symbolic.ACROSS[-1]) / 2)
    if isinstance(y, Q) and y < 0:
        raise NegativeRoot("the formula with the swap takes the root of a negative number")
    return u, textbook.root(y)


def _min_max(see, L, R_, g):
    (A, B), (C, D) = see("SL", L, R_), see("SR", L, R_)
    return min(A[1] - A[3], B[1] - B[3]), max(C[1] + C[3], D[1] + D[3])


def _average(einfeldt):
    def outer(see, L, R_, g):
        u, a = _roe_with(see, L, R_, g, einfeldt)
        return u - a, u + a
    return outer


def _one_sided_and_roe(see, L, R_, g):
    u, a = _roe_with(see, L, R_, g)
    A, B = see("the one-sided terms", L, R_)
    return min(A[1] - A[3], u - a), max(B[1] + B[3], u + a)


VELOCITY = {"the mean velocity": {1: ALL_SIDES, "w": ONE_SIDE}}
ROE = {**VELOCITY, "the mean enthalpy": {1: ALL_SIDES, 3: ONE_SIDE}}
PLAIN = {  # name: (the formula by places, {place: {letter: sides}}, the same for the whole estimate)
    "one-sided": (None, {}, {1: ONE_SIDE, 3: ONE_SIDE, "state": ONE_SIDE}),
    "min/max": (_min_max, {"SL": {1: ALL_SIDES, 3: ALL_SIDES, "state": (LEFT,)},      # the other state left alone: a bound
                           "SR": {1: ALL_SIDES, 3: ALL_SIDES, "state": (RIGHT,)}},    # of another accepted estimate
                {1: ONE_SIDE, 3: ONE_SIDE}),
    "Roe average": (_average(False), ROE, {1: ONE_SIDE}),
    "Einfeldt": (_average(True), {**VELOCITY, "the mean of a^2": {3: ONE_SIDE, "w": ONE_SIDE}}, {}),
    "one-sided and Roe": (_one_sided_and_roe, {**ROE, "the one-sided terms": {1: ALL_SIDES, 3: ALL_SIDES, "state": ALL_SIDES}},
                          {1: ONE_SIDE, 3: ONE_SIDE}),
    "one wave": (None, {}, {1: ONE_SIDE, 3: ONE_SIDE, "state": ONE_SIDE}),
}


def _plain_swaps(e):
    """[(name, pair)] for an estimate that is not built on a pressure."""
    # an estimate made from the numbers of the code (`parameters`) has no name: only the exchanges in the whole of it
    f, (by_place, places, whole) = e.outer, PLAIN[e.name] if e.name else (None, {}, {})
    out = [(named(i, BOTH, "the estimate"), lambda L, R_, g, i=i: f(*crossed(L, R_, i), g)) for i in range(4)]
    out += [(named(i, side, "the estimate"), lambda L, R_, g, i=i, side=side: f(*sided(L, R_, i, side), g))
            for i, which in whole.items() for side in which]

    def at(place, i, side):
        def see(here, L, R_):
            return sided(L, R_, i, side) if here == place else (L, R_)
        return lambda L, R_, g: by_place(see, L, R_, g)
    return out + [(named(i, side, place), at(place, i, side))
                  for place, letters in places.items() for i, which in letters.items() for side in which]


def swaps(e):
    """[(name, pair)]: one swap in the accepted estimate e, as a function of the two sides (rho, u, p, a) and g."""
    f = e.outer
    out = [("outputs SL and SR", lambda L, R_, g: f(L, R_, g)[::-1]),
           ("outputs S* and SR", lambda L, R_, g: (f(L, R_, g)[0], star(L, R_, *f(L, R_, g)))),
           ("outputs S* and SL", lambda L, R_, g: (star(L, R_, *f(L, R_, g)), f(L, R_, g)[1])),
           ("left and right state at the entry of the estimator", lambda L, R_, g: f(R_, L, g))]
    if not e.name.startswith("pressure"):
        return out + _plain_swaps(e)
    kind = type(e)
    out.append(("qL and qR", estimate("", kind, factors=lambda self, L, R_, g: Estimate.factors(self, L, R_, g)[::-1]).outer))
    out += [(named(i, side, place), with_swap(kind, place, i, side).outer)
            for place, letters in SPEED_PLACES.items() for i, which in letters.items() for side in which]
    return out + [(name, x.outer) for name, x in _pressures(kind) + (_adaptive() if kind is Adaptive else [])]


def constants(S):
    """The numbers that occur in the estimator."""
    t = S["table"]
    roots = [x for _, q in paths_of(S).values() for x in (*q["role"].values(), *(y for c in q["conds"] for y in c[1:3]))]
    return sorted({Q(t.nodes[i][1]) for i in t.reach([x for x in roots if x is not None]) if t.nodes[i][0] in ("num", "decimal")})


def parameters(S):
    """[(name, estimate, kind)] for the numbers in the code: another limit of the adaptive estimate, floors of p0 and p*."""
    numbers, out = constants(S), []
    for c in numbers:
        for q in {c, 1 / c if c > 0 else c}:
            if 1 < q <= 1000 and q != 2:
                out.append((f"pressure, adaptive, limit {q} in place of 2", estimate("", Adaptive, branch=lambda self, L, R_, q=q: (
                    lambda p, lo, hi: "linearised" if hi <= q * lo and lo <= p <= hi else "rarefactions" if p < lo else "shocks")(
                        self.linear(L, R_), min(L[2], R_[2]), max(L[2], R_[2]))), "variant"))
    for f in numbers:
        if 0 < f < Q(1, 10):
            two = estimate("", Shocks, floor=f)
            out += [(f"pressure, two shocks|p0 is at least {f}", two, "floor of p0"),
                    (f"pressure, adaptive|p0 is at least {f}", estimate("", Adaptive, parts=(Adaptive.parts[0], two)), "floor of p0")]
            out += [(f"{e.name}|p* is at least {f}", estimate(
                "", type(e), pressure=lambda self, L, R_, g, e=e, f=f: max(type(e).pressure(self, L, R_, g), f)), "floor of p*")
                    for e in ACCEPTED[:4] + VARIANTS]
    return out


# which formula the numbers follow --------------------------------------------------------------------------------------
def tie(r):
    p, lo, hi = ACCEPTED[0].linear(r["L"], r["R"]), min(r["L"][2], r["R"][2]), max(r["L"][2], r["R"][2])
    return hi == 2 * lo or p in (lo, hi)


def agrees(S, r, pair):
    try:
        with symbolic.across(r["WR"][2] - r["WL"][2]):
            return close((r["SL"], r["SR"]), pair(r["L"], r["R"], S["g"]))
    except ZeroDivisionError:
        return False


def fits(S, rs, pair):
    """Are the outputs these at every sample? Stops at the first where they are not."""
    return all(agrees(S, r, pair) or tie(r) for r in rs)


def matched(S, rs, pair):
    """(paths where the outputs are these at every sample, paths where they are not). Ties are left to the proof."""
    bad = set()
    for r in rs:
        if r["id"] not in bad and not agrees(S, r, pair) and not tie(r):
            bad.add(r["id"])
    return {r["id"] for r in rs} - bad, bad


def candidates():
    """The accepted estimates and the known variants, also clipped at zero: [(name, pair, base, kind, clipped)]."""
    known = [(e, "accepted") for e in ACCEPTED] + [(e, "variant") for e in VARIANTS]
    return [(e.name + (", clipped at zero" if cut else ""), clip(e.outer) if cut else e.outer, e, "variant" if cut else kind, cut)
            for cut in (False, True) for e, kind in known]


# proofs ---------------------------------------------------------------------------------------------------------------
def seen_as(S, e, q, out, kind="any"):
    s = proofs.setting(S, kind)
    return proofs.view(S, {"conds": e["pre"] + q["conds"], "needs": [], "out": list(out)}, s, s["novac"])


def view_of(J, S, key, seconds):
    """The parts of a path with SL and SR as formulas: ([(ctx, values, facts)], None) or (None, reason)."""
    made = S.setdefault("speed views", {})
    if key not in made:
        e, q = paths_of(S)[key]
        made[key] = timed(J, f"path {key[1]}: reading", lambda: seen_as(S, e, q, (q["role"]["SL"], q["role"]["SR"])), seconds)
    return made[key]


def sides(s):
    X = symbolic.X
    return tuple(tuple(map(X, (W[0], W[1], W[3], a))) for W, a in ((s["WL"], s["aL"]), (s["WR"], s["aR"])))


def proved(S, what, f):
    """f(), kept in S["proved"], if there, for the other direction: what is shown over the reals of the formulas of the estimator
    holds for every direction with the same formulas (`signature`). Only for that: never for a state, a witness, or a row."""
    kept = S.get("proved", {})
    if what not in kept:
        kept[what] = f()
    return kept[what]


def prove_pair(J, S, key, name, pair, seconds):
    """"equal", "empty" or a reason: SL and SR of this path are pair(L, R, g) at every state. name: of this formula alone."""
    return proved(S, ("(ii-d)", key, name), lambda: _prove_pair(J, S, key, pair, seconds))


def _prove_pair(J, S, key, pair, seconds):
    views, why = view_of(J, S, key, seconds)
    if why:
        return why
    if not views:
        return "empty"
    _, q = paths_of(S)[key]
    s = proofs.setting(S)
    L, R_ = sides(s)

    def go():
        with symbolic.across(symbolic.X(s["WR"][2] - s["WL"][2])):
            return all(symbolic.same_values(ctx, f, lambda: pair(L, R_, S["g"]), (v[q["role"]["SL"]], v[q["role"]["SR"]])) is None
                       for ctx, v, f in views)
    good, why = timed(J, f"path {key[1]}: (ii-d)", go, seconds)
    return why or ("equal" if good else "not shown equal")


def prove_all(J, S, name, pair, seconds):
    """(paths proved, {path: reason} of the others)."""
    got = {key: prove_pair(J, S, key, name, pair, seconds) for key in paths_of(S)}
    return [k for k, x in got.items() if x in ("equal", "empty")], {k[1]: x for k, x in got.items() if x not in ("equal", "empty")}


# (ii-c)(1) -------------------------------------------------------------------------------------------------------------
def _zero(t, i):
    return t.nodes[i][0] in ("num", "decimal") and t.nodes[i][1] == 0


def before_clip(t, q, role):
    """The nodes that can be this speed before a clip at zero: the other argument of a minimum or maximum with 0, or what
    a condition of the path compares with 0."""
    x = q["role"][role]
    if t.nodes[x][0] in ("fmin", "fmax"):
        a = [i for i in t.nodes[x][1:] if not _zero(t, i)]
        if len(a) == 1:
            return a
    return [i for c in q["conds"] for i, j in (c[1:3], c[2:0:-1]) if _zero(t, j) and not _zero(t, i)] if _zero(t, x) else []


def _sstar_path(S, e, q):
    """"textbook", "before the clip", "other" or "no identity" for one path."""
    t, s, M = S["table"], proofs.setting(S), q["role"]["S*"]
    L, X = q["role"]["SL"], q["role"]["SR"]
    pairs = [("textbook", L, X)]
    pairs += [("before the clip", a, c) for a in [*before_clip(t, q, "SL"), L] for c in [*before_clip(t, q, "SR"), X] if (a, c) != (L, X)]
    want = T.sstar(s["WL"], s["WR"], s["SL"], s["SR"])
    for name, a, c in pairs:                                     # with the two speeds as free letters
        if a != c and not (_zero(t, a) or _zero(t, c)):
            try:
                if all(v[M] == want for v, _ in R.cases(R.context(), t, [M], s["env"], s["novac"], {a: s["SL"], c: s["SR"]})):
                    return name
            except (R.Unproved, R.Undefined):
                pass
    views = seen_as(S, e, q, {L, X, M, *(x for _, a, c in pairs for x in (a, c))})
    if not views:
        return "empty"

    def same(f):
        for ctx, v, facts in views:
            now = {"ctx": ctx, "facts": facts}
            if not symbolic.equal(now, [symbolic.X(f(v))], [v[M]]):
                return False
        return True
    for name, a, c in pairs:
        if same(lambda v: T.sstar(s["WL"], s["WR"], v[a], v[c])):
            return name
    A, B = ((W[0], W[1], W[3], a) for W, a in ((s["WL"], s["aL"]), (s["WR"], s["aR"])))
    return "other" if same(lambda v: toro(A, B)) else "no identity"


def sstar_paths(S, seconds=60, J=None):
    """{path: "textbook" | "before the clip" | "other" | "no identity" | "empty" | reason}, by proof. Kept in S."""
    if "sstar paths" not in S:
        S["sstar paths"] = proved(S, "(ii-c)(1)", lambda: _sstar_paths(S, seconds, J))
    return S["sstar paths"]


def _sstar_paths(S, seconds, J):
    out, same = {}, {}
    for key, (e, q) in paths_of(S).items():
        sig = q["role"]["S*"], q["role"]["SL"], q["role"]["SR"], tuple(before_clip(S["table"], q, "SL")), tuple(before_clip(S["table"], q, "SR"))
        if same.get(sig) == "textbook":                            # the same three formulas: the identity needs no facts
            out[key] = "textbook"
            continue
        got, why = timed({} if J is None else J, f"path {key[1]}: (ii-c)(1)", lambda: _sstar_path(S, e, q), seconds)
        out[key] = same[sig] = got or why
    return out


def sstar_status(S, seconds=60):
    """(True, how): S* is the textbook S* of the SL and SR outputs, or of the speeds before a clip at zero.
    (False, how): it is another S*, named. (None, how): undecided. For part A."""
    if any(e["paths"] is None for e in S["est"]) or not S["est"]:
        return None, "undecided: the estimator was not read"
    if any(q["role"].get("S*") is None for _, q in paths_of(S).values()):
        return None, "undecided: S* is not an output of the estimator, so it has to be compared where it is used"
    got = sstar_paths(S, seconds)
    kinds = set(got.values()) - {"empty"}
    if kinds <= {"textbook"}:
        return True, "textbook: S* of the SL and SR outputs, an identity on every path of the estimator"
    if kinds <= {"textbook", "before the clip"}:
        return True, "textbook of the speeds before the clip: an identity on every path of the estimator"
    if "other" in kinds and kinds <= {"textbook", "other", "before the clip"}:
        return False, f"other S*: {OTHER_SSTAR}, on paths {sorted(k[1] for k, x in got.items() if x == 'other')}"
    return None, "undecided: " + "; ".join(f"path {k[1]}: {x}" for k, x in got.items() if x not in ("textbook", "before the clip", "other", "empty"))


def judge_sstar(J, S, rs, seconds=60):
    """(1) of (ii-c)."""
    good, how = sstar_status(S, seconds)
    if good is None and "compared where it is used" in how:
        return {"verdict": "UNKNOWN", "reason": how}
    floor = {}
    bent = [r for r in rs if r["acts"] and not close([r["S*"]], [_star_raw(r)])]
    if S["floors"]:
        floor = {"where no floor acts": "VERIFIED" if good else None}
    if good:
        if bent:
            return {"verdict": "REFUTED", "reason": f"only where a floor acts ({floors_text(S)}): S* is then that of the floored "
                    f"state. Where no floor acts: VERIFIED over the reals, {how}; {witness.OVERLOOKED}", "state": _state(bent[0]), **floor}
        return {"verdict": "VERIFIED", "reason": how + (f". States where a floor acts are left out ({floors_text(S)})" if S["floors"] else "")}
    if good is False:
        return {"verdict": "FACT", "reason": how}
    got = sstar_paths(S)
    open_ = {k for k, x in got.items() if x not in ("textbook", "before the clip", "other", "empty")}
    wrong = [r for r in rs if r["id"] in open_ and not r["acts"] and not close([r["S*"]], [star(r["L"], r["R"], r["SL"], r["SR"])])]
    if not wrong:
        return {"verdict": "UNKNOWN", "reason": f"{how}. It is the textbook S* at all {sum(r['id'] in open_ for r in rs)} states tried on "
                "these paths (TESTED), but this is not proved"}
    names = [name for name, f in (("the output S* is the output SL", lambda r: r["SL"]), ("the output S* is the output SR", lambda r: r["SR"]),
                                  ("S* is the textbook S* of (SR, SL)", lambda r: star(r["L"], r["R"], r["SR"], r["SL"])),
                                  ("S* is the textbook S* of the exchanged states", lambda r: star(r["R"], r["L"], r["SL"], r["SR"])))
             if all(_same(r, f) for r in wrong)]
    at = f"S* is not the textbook S* of SL and SR on paths {sorted({r['id'][1] for r in wrong})}" + (f"; {names[0]}" if names else "")
    found = find_witness(J, S, wrong, lambda r: T.F(r["WL"], r["WR"], r["SL"], r["SR"], S["g"]))
    if found:
        return {"verdict": "FAULT", "reason": f"H3/H4: {at}", **found}
    return {"verdict": "UNKNOWN", "reason": f"{at}, but no state shows it in the compiled flux by rule 6", "state": _state(wrong[0])}


def _same(r, f):
    try:
        return close([r["S*"]], [f(r)])
    except ZeroDivisionError:
        return False


def _star_raw(r):
    return T.sstar(r["WL"], r["WR"], r["SL"], r["SR"])


def _state(r):
    return {"WL": r["WL"], "WR": r["WR"], **{x: float(r[x]) for x in SPEEDS}, "inputs": {n: float(x) for n, x in r["env"].items()}}


def floors_text(S):
    return ", ".join(f"{n} below {x}" for n, x in S["floors"].items())


# (ii-c)(2) -------------------------------------------------------------------------------------------------------------
def _outside(S, key, kind, views=None):
    e, q = paths_of(S)[key]
    SL, SR, s = q["role"]["SL"], q["role"]["SR"], proofs.setting(S, kind)
    views = seen_as(S, e, q, (SL, SR), kind) if views is None else views
    return all(R.impossible(ctx, f, [(v[SL] - s["WL"][1], ">=")]) and R.impossible(ctx, f, [(s["WR"][1] - v[SR], ">=")])
               for ctx, v, f in views)


def _ends(S, r):
    """r with the SL and SR that the sampler gets, which the entry function may have clipped at zero."""
    SL, SR = proofs.clipped_speeds(S, r["SL"], r["SR"])
    return {**r, "SL": SL, "SR": SR}


def _not_outside(J, S, r):
    """A witness that SL < u < SR fails at equal states in the speeds of the C, or None."""
    if r["WL"] != r["WR"]:
        return None
    u = r["WL"][1]
    terms = [u, -r["SL"]] if r["SL"] >= u else [r["SR"], -u]
    try:
        env = {n: float(x) for n, x in r["env"].items()}
        near, direct = w.joined(J, env), w.estimator_gate(J)
        if near["est"] is None or direct is None or not (whole := J["gate"].see(env)).counts:
            return None
        seen = direct.see(near["est inputs"])
        if not seen.counts:
            return None
        est = {J["m"]["pieces"]["estimator"]["out"][n]: x for n, x in zip(direct.names, seen.C)}
        est["SL"], est["SR"] = proofs.clipped_speeds(S, est["SL"], est["SR"])
        C = float(u) - est["SL"] if r["SL"] >= u else est["SR"] - float(u)
    except (w.b.NotFinite, w.Refused):
        return None
    return {**_state(r), "C": whole.C, "speeds in C": est} if witness.inequality(C, terms).counts else None


def _shown_outside(J, S, key, kind, seconds):
    """None if SL < uL and SR > uR is proved on this path, or why it is not."""
    views, why = view_of(J, S, key, seconds) if kind == "any" else (None, None)
    if why:
        return why
    what = f"path {key[1]}: (ii-c)(2)" + (", equal states" if kind == "equal" else "")
    good, why = timed(J, what, lambda: _outside(S, key, kind, views), seconds)
    return why or (None if good else "not proved")


def judge_outside(J, S, rs, seconds=60):
    """(2) of (ii-c): SL < uL and SR > uR. A clip in the entry function moves SL down and SR up: the proof is for the speeds
    before it, a state has to fail with the clipped ones."""
    open_ = {}
    for key in paths_of(S):
        if why := proved(S, ("(ii-c)(2)", key, "any"), lambda: _shown_outside(J, S, key, "any", seconds)):
            open_[key] = why
    if not open_:
        note = f", where no floor acts ({floors_text(S)})" if S["floors"] else ""
        return {"verdict": "VERIFIED", "reason": f"SL < uL and SR > uR on every path{note}"}
    bad = [r for r in map(lambda r: _ends(S, r), rs) if not r["acts"] and (r["SL"] >= r["WL"][1] or r["SR"] <= r["WR"][1])]
    if found := all_witnesses(J, bad, lambda J, r: _not_outside(J, S, r)):
        return {"verdict": "FAULT", "reason": "H8: at equal states SL < u < SR fails", **found}
    if any(r["WL"] == r["WR"] for r in bad):
        return {"verdict": "UNKNOWN", "reason": "it fails at equal states, but not by more than rule 6 asks", "state": _state(bad[0])}
    if bad:
        rest = {}
        for key in open_:
            if why := proved(S, ("(ii-c)(2)", key, "equal"), lambda: _shown_outside(J, S, key, "equal", seconds)):
                rest[key[1]] = why
        equal = f"at equal states it is not decided on paths {rest}" if rest else "at equal states it holds (proved over the reals)"
        return {"verdict": "UNKNOWN" if rest else "FACT", "state": _state(bad[0]),
                "reason": f"SL < uL or SR > uR fails at unequal states; {equal}. H13 then needs its own proof or an exact state"}
    return {"verdict": "UNKNOWN", "reason": f"it holds at all {len(rs)} states tried (TESTED); not proved on paths "
            f"{ {k[1]: x for k, x in open_.items()} }. H13 is then undecided too"}


# (ii-d) ----------------------------------------------------------------------------------------------------------------
def textbook_flux(S, pair):
    """r -> the textbook flux of the speeds that the formula `pair` gives, joined to the textbook sampler."""
    def flux(r):
        with symbolic.across(r["WR"][2] - r["WL"][2]):
            SL, SR = pair(r["L"], r["R"], S["g"])
        return T.F(r["WL"], r["WR"], SL, SR, S["g"])
    return flux


def name_estimate(S, rs):
    """The candidates that agree at every sample."""
    return [c for c in candidates() if fits(S, rs, c[1])]


def judge_estimate(J, S, rs, seconds=60):
    """(ii-d). "pair" and "base" in the result: the formula that the speeds follow, for the plants and for H13."""
    paths, some = paths_of(S), {r["id"] for r in rs}
    if not some:
        return {"verdict": "UNKNOWN", "reason": "no state reaches the estimator", "pair": None}
    n, notcovered = f"{len(rs)} states on {len(some)} of {len(paths)} paths", "speed swaps NOT covered"
    for name, pair, base, kind, cut in name_estimate(S, rs):
        good, bad = prove_all(J, S, name, pair, seconds)
        out = {"name": name, "pair": pair, "base": base, "clipped": cut}
        if bad:
            return {**out, "verdict": "UNKNOWN", "swaps covered": False, "reason": f"the speeds are those of \"{name}\" at {n} "
                    f"(TESTED), not proved on paths {bad}; {notcovered} there"}
        floor = ""
        if S["floors"]:
            floor = f" Where no floor acts; at {sum(r['acts'] for r in rs)} states where one acts, that of the floored state (TESTED)."
        if kind == "accepted":
            return {**out, "verdict": "VERIFIED", "swaps covered": True, "reason": f"\"{name}\" on all {len(good)} paths, branch "
                    f"conditions included: a match with the published formula and nothing more.{floor}"}
        what = "clipped at zero" if cut else "a known form of the linearised pressure"
        return {**out, "verdict": "FACT", "swaps covered": True, "reason": f"variant: {what}. \"{name}\" on all {len(good)} paths "
                f"(proved over the reals), no swap.{floor}"}
    for name, e, kind in parameters(S):
        if matched(S, rs, e.outer)[1]:
            continue
        good, bad = prove_all(J, S, name, e.outer, seconds)
        name, _, floor = name.partition("|")
        out = {"name": name, "pair": e.outer, "base": e, "clipped": False}
        if bad:
            return {**out, "verdict": "UNKNOWN", "swaps covered": False, "reason": f"the speeds are those of \"{name}\" {floor} at {n} "
                    f"(TESTED), not proved on paths {bad}; {notcovered} there"}
        if kind == "variant":
            return {**out, "verdict": "FACT", "swaps covered": True, "reason": f"variant: \"{name}\" on all paths (proved over the reals), no swap"}
        return {**out, "verdict": "REFUTED", "where no floor acts": "VERIFIED", "swaps covered": True, "reason": f"only where the floor "
                f"acts ({floor}, and the pressure it bounds is below that). Where no floor acts: VERIFIED over the reals, \"{name}\" on all paths; {witness.OVERLOOKED}"}
    return _one_swap(J, S, rs, seconds) or other_speeds(S, rs, n)


def one_swap(S, rs):
    """[(name, pair, base, clipped, pair without the swap, paths with the swap, its place in the list)] that fit at every sample."""
    out = []
    for known, pair, base, _, cut in candidates():
        good, bad = matched(S, rs, pair)
        rest = sorted((r for r in rs if r["id"] in bad), key=lambda r: r["WL"] == r["WR"])    # equal states fit most
        choices = [(name, clip(f) if cut else f) for name, f in swaps(base)]
        if cut:
            choices += [("the two bounds of the clip", wrong_clip(base.outer)), *after_clip(base.outer)]
        out += [(name, f, base, cut, pair, bad, (known, i)) for i, (name, f) in enumerate(choices) if fits(S, rest, f)]
    return sorted(elsewhere(S, rs, out), key=lambda x: len(x[5]))


def inside(S, r, pair):
    """Are the speeds of the code at least as far out as pair(L, R, g)?"""
    try:
        with symbolic.across(r["WR"][2] - r["WL"][2]):
            SL, SR = pair(r["L"], r["R"], S["g"])
    except ZeroDivisionError:
        return False
    return r["SL"] <= SL + CLOSE * (1 + abs(SL)) and r["SR"] >= SR - CLOSE * (1 + abs(SR))


def outer_bounds(S, states, x):
    """Is the code the outer one of the formula without the swap and the formula with it, at every state? Then the branch picks
    a minimum and a maximum over more bounds, `if (uR - aR < SL) SL = uR - aR;`, and nothing is exchanged."""
    _, swapped, _, _, plain, bad, _ = x
    return x[0].rpartition(" in ")[2] in OF_THE_OUTPUTS and all(
        inside(S, r, plain) if r["id"] in bad else inside(S, r, swapped) for r in states)


def elsewhere(S, rs, found):
    """Those of `found` that also fit at the states given to `readings` that are not samples, and are no `outer_bounds`. A path
    keeps few samples, and the list is long: a formula must not be named because it happens to fit at the few that are kept."""
    if not found:
        return found
    more = []
    for env, WL, WR in others(S, rs):
        try:
            r = read_at(S, env, WL, WR)
        except ZeroDivisionError:
            continue
        if r:
            more.append(r)
    return [x for x in found if fits(S, [r for r in more if r["id"] in x[5]], x[1]) and not outer_bounds(S, [*rs, *more], x)]


def _one_swap(J, S, rs, seconds):
    found = one_swap(S, rs)
    if not found:
        return None
    where = {k for x in found for k in x[5]}
    same = [x for x in found if fits(S, [r for r in rs if r["id"] in where], x[1])]          # equal wherever one of them is a swap
    if found[0] in same:                          # then the estimate named is an accepted one, if there is one, not a variant of it
        found = [min(same, key=lambda x: (x[2] in VARIANTS, same.index(x)))]
        same.remove(found[0])
    else:
        same = [x for x in found[1:] if len(x[5]) == len(found[0][5])]
    name, f, base, cut, right, bad, place = found[0]

    def equal(k, swapped):
        return prove_pair(J, S, k, place if swapped else place[0], f if swapped else right, seconds)
    missing = [k for k in paths_of(S) if k not in {r["id"] for r in rs}]
    shown = {k: equal(k, True) for k in bad} | {
        k: "equal" if "equal" in (equal(k, True), equal(k, False)) else "open" for k in missing}
    done = sum(x in ("equal", "empty") for x in shown.values())
    also = [f"{x[0]} in \"{x[2].name}{', clipped at zero' if x[3] else ''}\"" for x in same]
    said = (f"one swap: {name}, in \"{base.name}{', clipped at zero' if cut else ''}\", on paths {sorted(k[1] for k in bad)} "
            f"(the formula with the swap fits at every state tried; proved over the reals on {done} of {len(shown)} paths)"
            + (f". The same numbers: {'; '.join(also)}" if also else ""))
    out = {"name": name, "pair": right, "base": base, "clipped": cut, "swaps covered": True}
    found = find_witness(J, S, [r for r in rs if r["id"] in bad], textbook_flux(S, right))
    if not found:                                    # a path keeps few samples, and the flux need not change at any of them
        found = find_witness(J, S, further(S, rs, bad, f), textbook_flux(S, right))
    if found:
        return {**out, "verdict": "FAULT", "reason": said, **found}
    return {**out, "verdict": "UNKNOWN", "reason": said + "; no state shows it in the compiled flux by rule 6"}


def other_speeds(S, rs, n):
    """Not on the list: the nearest accepted estimate and the first path where it differs, with the code's formulas."""
    counts = [(len(matched(S, rs, c[1])[1]), k) for k, c in enumerate(candidates())]
    _, k = min(counts)
    name, pair, *_ = candidates()[k]
    r = next(r for r in rs if not agrees(S, r, pair) and not tie(r))
    q, t = paths_of(S)[r["id"]][1], S["table"]
    with symbolic.across(r["WR"][2] - r["WL"][2]):
        want = pair(r["L"], r["R"], S["g"])
    role = "SL" if not close([r["SL"]], [want[0]]) else "SR"
    code = text(t, q["role"][role])
    return {"verdict": "FACT", "name": None, "pair": None, "base": None, "clipped": False, "swaps covered": False, "state": _state(r),
            "reason": f"other speeds: not an accepted estimate, and not one swap in one ({n}). Speed swaps NOT covered. Nearest: \"{name}\"; "
            f"on path {r['id'][1]} the code has {role} = {code[:400]}{' ...' if len(code) > 400 else ''}, which is {float(r[role]):.6g} where the "
            f"formula gives {float(want[role == 'SR']):.6g}"}


# H13 -------------------------------------------------------------------------------------------------------------------
def _without_value(J, S, states):
    return [({**inputs(J["m"]["entry"], WL, WR, S["axis"], S["g"], Q(0))}, WL, WR, ZeroDivisionError("an exact zero found by solving"))
            for WL, WR in states]


def exact_zeros(J, S):
    """The states of zeros.py as `readings` lists a state without a value. After a stop: those found before it."""
    return _without_value(J, S, zeros.states(S))


def judge_division(J, S, rs, zero, found):
    """H13 for the speeds in use: states tried at which a formula of the path in use divides by an exact zero."""
    states = [(r, None) for r in rs] + [(None, z) for z in zero]
    hits, roots, pair = 0, 0, found.get("pair")
    if pair and found.get("clipped"):
        pair = found["base"].outer
    first = None
    for r, z in states:
        try:
            if r:
                flux_at(S, r)
                continue
        except ZeroDivisionError as e:
            z = r["env"], r["WL"], r["WR"], e
        except ValueError:
            continue
        env, WL, WR, e = z
        root = isinstance(e, NegativeRoot)
        hits, roots = hits + (not root), roots + root
        right = size = None
        if pair and (root or zeros.gap(found, WL, WR, S["g"]) is False):
            try:
                q = r or {"WL": WL, "WR": WR, "L": side(WL, S["g"]), "R": side(WR, S["g"])}
                right = textbook_flux(S, pair)(q)
                size = witness.sizes(WL, WR, S["g"], pair(q["L"], q["R"], S["g"]))
            except ZeroDivisionError:
                right = size = None
        shown = w.shown_division(J, {n: float(x) for n, x in env.items()}, right, size)
        what = "takes the root of a negative number" if root else "divides by an exact zero"
        shown["reason"] = f"H13: the path in use {what}, and {shown['reason']}"
        if not root:
            shown["reason"] += f". At this state: {zeros.of_the_textbook(found, WL, WR, S['g'])}"
        if shown["verdict"] == "FAULT":
            return shown
        if first is None or first[0] > root:             # a zero denominator is shown before a root
            first = root, shown
    if first:
        return {**first[1], "reason": f"{hits} states with a division by an exact zero, {roots} with the root of a negative number. {first[1]['reason']}"}
    return {"verdict": "TESTED", "reason": f"no division by an exact zero at the {len(rs)} states tried"}


def division(J, S, rs, zero, found, judged=None):
    """`judged` with the states of `exact_zeros`, a search with its own limits. If it is stopped, the states found before that
    are judged with the others, and the row says so."""
    more, why = w.limited(J, "H13 at the speeds: search for exact zeros", lambda: exact_zeros(J, S), ZEROS)
    if why:
        for name, x in zip(zeros.KEPT, ([], 0, 0, None)):
            S.setdefault(name, x)
        S["zeros stopped"] = str(why)
        more = _without_value(J, S, zeros.states(S))
    row = (judged or judge_division)(J, S, rs, [*zero, *more], found)
    row["exact zeros"] = {"found": len(more), "stopped": w.halted(why)}
    if why:
        row["reason"] += f". {zeros.stopped(S)}"
    return row


# (iii) -----------------------------------------------------------------------------------------------------------------
def _located(S, rs, paths):
    """{path: {quantity: its nodes}}: the parts of the formulas that have the value of a named quantity at each sample."""
    t, out = S["table"], {}
    for key, (_, q) in paths.items():
        here = [r for r in rs if r["id"] == key and not r["acts"] and r["WL"] != r["WR"]][:4]
        if len(here) < 2:
            continue
        roots = [x for x in (*q["role"].values(), *(y for c in q["conds"] for y in c[1:3])) if x is not None]
        nodes = [i for i in t.reach(roots) if t.nodes[i][0] not in ("num", "decimal")]
        got = {name: set(nodes) for name in ("aL", "aR", "uL", "uR", "qL", "qR", "p")}
        for r in here:
            memo = {}
            value(t, roots, r["env"], memo)
            f = {"aL": r["L"][3], "aR": r["R"][3], "uL": r["L"][1], "uR": r["R"][1]}
            if S.get("q of"):
                e = S["q of"]
                f["qL"], f["qR"] = e.factors(r["L"], r["R"], S["g"])
                f["p"] = e.pressure(r["L"], r["R"], S["g"])
            for name in got:
                got[name] = {i for i in got[name] if name in f and close([memo[i]], [f[name]])}
        out[key] = got
    return out


def _change(S, paths, where, make):
    """The paths with each output and condition rebuilt. make(q, nodes of this path) -> {node: node} for SL and SR, or
    ({...}, {...}): the second for the conditions too."""
    t, out, n = S["table"], {}, 0
    for key, (e, q) in paths.items():
        out[key] = e, q
        if key not in where:
            continue
        speeds, everywhere = make(where[key])
        if not (speeds or everywhere):
            continue
        L, X, M = q["role"]["SL"], q["role"]["SR"], q["role"].get("S*")
        a, c = t.substitute([L, X], speeds or everywhere)
        new = {"SL": a, "SR": c}
        if M is not None:                                         # S* stays the code's formula, of the new speeds
            new["S*"] = t.substitute([M], {L: a, X: c})[0] if L != X else M
        conds = q["conds"]
        if everywhere:
            nodes = iter(t.substitute([y for x in conds for y in x[1:3]], everywhere))
            conds = [(x[0], next(nodes), next(nodes), x[3]) for x in conds]
        n += (a, c) != (L, X) or conds != q["conds"]
        out[key] = e, {**q, "role": new, "conds": conds}
    return out if n else None


def _pairs(one, two, keep=()):
    a, c = sorted(one), sorted(two)
    if not a or not c:
        return {}
    return {**{i: c[0] for i in a}, **{i: a[0] for i in c}, **{i: i for i in keep}}


def _pressure_swap(S, x):
    """The pressure with uL and uR exchanged in it, wherever it is used."""
    t, swap = S["table"], _pairs(x["uL"], x["uR"])
    return {i: t.substitute([i], swap)[0] for i in x["p"]} if swap else {}


def speed_plants(J, S, rs, found):
    """(iii) for the estimator: {plant: {"changes the flux", "seen by", "planted in"}}. The state is one of the samples.

    A plant is made in the formulas we read, if its quantities are found there, else in the formula the speeds follow. If the
    code has a swap itself, all plants are made in that formula without the swap: a second swap could undo the first.
    If (ii-c)(1) is a FAULT, it cannot see a plant that moves S* alone: a missed plant is then made once more with the
    textbook S* put in for the code's, before the plant."""
    t, paths, base, out, every = S["table"], paths_of(S), found.get("base"), {}, rs
    S["q of"] = base if base is not None and base.name.startswith("pressure") else None
    good = found.get("pair") is not None and not any(not agrees(S, r, found["pair"]) and not tie(r) for r in rs)
    where = _located(S, rs, paths) if good else {}
    rs = [r for r in rs if not r["acts"]]
    if base is not None and not good:
        rs = [x for x in (_as_formula(S, r, found["pair"]) for r in rs) if x]
    left = {n: r for n, r in S["map"]["entry"]["inputs"].items() if r.split(".")[0] in ("left", "right")}
    other = {r: n for n, r in left.items()}

    def exchanged(r):
        flip = {"left": "right", "right": "left"}
        return {n: r["env"][other[".".join((flip[left[n].split(".")[0]], left[n].split(".")[1]))]] if n in left else x
                for n, x in r["env"].items()}

    def moved(f):
        return lambda r: dict(zip(SPEEDS, f(r["SL"], r["S*"], r["SR"])))

    def in_code(new, swap=None):
        return lambda r: read_at(S, r["env"], r["WL"], r["WR"], new, swap(r) if swap else None)

    def before(r):
        M = paths[r["id"]][1]["role"].get("S*")
        return {"SL": r["SR"], "SR": r["SL"], "S*": star(r["L"], r["R"], r["SR"], r["SL"]) if M is not None else r["S*"]}
    made = {"outputs SL and SR, after S*": ("the pieces", moved(lambda a, m, c: (c, m, a))),
            "outputs SL and SR, before S*": ("the pieces", before),
            "outputs S* and SR": ("the pieces", moved(lambda a, m, c: (a, c, m))),
            "outputs S* and SL": ("the pieces", moved(lambda a, m, c: (m, a, c)))}
    if good or base is None:
        made[ENTRY] = "the pieces", in_code(paths, exchanged)
    else:
        made = {n: ("the formula", f) for n, (_, f) in made.items()}
    if base is not None:
        plans = {"aL and aR in SL, SR": lambda x: (_pairs(x["aL"], x["aR"], x["qL"] | x["qR"]), None),
                 "uL and uR in SL, SR": lambda x: (_pairs(x["uL"], x["uR"], x["qL"] | x["qR"]), None)}
        if S["q of"]:
            plans["uL and uR in the pressure"] = lambda x: (None, _pressure_swap(S, x))
            plans["qL and qR"] = lambda x: (_pairs(x["qL"], x["qR"]), None)
        for name, make in plans.items():
            new = _change(S, paths, where, make)
            if new:
                made[name] = "the pieces", in_code(new)
        for name, f in [*swaps(base), ("the two bounds of the clip", None)]:
            if name in made or name.startswith("outputs") or (f is None and not found["clipped"]):
                continue
            g = wrong_clip(base.outer) if f is None else clip(f) if found["clipped"] else f

            def formula(r, g=g):
                try:
                    with symbolic.across(r["WR"][2] - r["WL"][2]):
                        a, c = g(r["L"], r["R"], S["g"])
                except NegativeRoot:                    # the formula with the swap has no value here: nothing is planted
                    return None
                if close((a, c), (r["SL"], r["SR"])):   # no change of the speeds: the code's S* stays, whatever it is
                    return {x: r[x] for x in SPEEDS}
                return {"SL": a, "SR": c, "S*": star(r["L"], r["R"], a, c)}
            made[name] = "the formula", formula
    fault = None
    for name, (place, plant) in made.items():
        out[name] = {"planted in": place, **_seen(S, rs, plant, found)}
        if missed(out[name]):
            fault = _sstar_at_fault(J, S, every) if fault is None else fault
            sides = ("R", "L") if name == ENTRY else ("L", "R")
            if fault and _seen_with_right_star(rs, plant if place == "the formula" or name.startswith("outputs") else _starred(plant, sides)):
                out[name] |= {"planted in": f"{place}, {REPAIRED}", "seen by": ["(ii-c)(1)"], "S* put in": True}
    return out


ENTRY = "left and right state at the entry of the estimator"
REPAIRED = "with the textbook S* put in for the code's"


def missed(x):
    return x["changes the flux"] and not x["seen by"] and not x.get("undoes")


def _sstar_at_fault(J, S, rs):
    """Is (ii-c)(1) a FAULT? Asked here, so that (iii) does not depend on the order of the rows."""
    try:
        return judge_sstar(J, S, rs)["verdict"] == "FAULT"
    except Exception:  # noqa: BLE001  its own row says so; the plant stays missed
        return False


def _starred(plant, sides):
    """The plant in the estimator with the textbook S*: that of the planted speeds and of the states it is given."""
    def new(r):
        x = plant(r)
        return x and {**x, "S*": star(r[sides[0]], r[sides[1]], x["SL"], x["SR"])}
    return new


def _seen_with_right_star(rs, plant):
    """Does (ii-c)(1) hold at a sample with the textbook S* in place of the code's, and fail once the plant is made there?"""
    for r in rs:
        try:
            r = {**r, "S*": star(r["L"], r["R"], r["SL"], r["SR"])}
            x = plant(r)
        except ZeroDivisionError:
            continue
        if x and textbook_star(r) and not textbook_star({**r, **{k: x[k] for k in SPEEDS}}):
            return True
    return False


def textbook_star(r):
    """(ii-c)(1) at one sample."""
    return _same(r, lambda r: star(r["L"], r["R"], r["SL"], r["SR"]))


def _as_formula(S, r, pair):
    try:
        with symbolic.across(r["WR"][2] - r["WL"][2]):
            a, c = pair(r["L"], r["R"], S["g"])
        return {**r, "SL": a, "SR": c, "S*": star(r["L"], r["R"], a, c)}
    except ZeroDivisionError:
        return None


def _seen(S, rs, plant, found):
    """Does the plant change the exact flux at a sample, and which checks see it at the samples."""
    def outside(r):
        r = _ends(S, r)
        return r["SL"] < r["WL"][1] and r["SR"] > r["WR"][1]
    seen, state, new = set(), None, []
    for r in rs:
        try:
            x = plant(r)
            if x is None:
                continue
            x = {**r, **{k: x[k] for k in SPEEDS}}
        except ZeroDivisionError:
            seen.add("(ii-c)(2)")
            continue
        new.append(x)
        try:                      # at the same speeds nothing changes, also where the code's own flux is 0/0
            if state is None and not close([x[k] for k in SPEEDS], [r[k] for k in SPEEDS]) and not close(flux_at(S, r, x), flux_at(S, r)):
                state = _state(x)
        except ZeroDivisionError:
            state = state or _state(x)
        except ValueError:
            continue
        if not textbook_star(x) and textbook_star(r):
            seen.add("(ii-c)(1)")
        if outside(r) and not outside(x):
            seen.add("(ii-c)(2)")
    if found.get("pair") and new and not name_estimate(S, new):
        seen.add("(ii-d)")
    # the code has a fault itself and the plant takes it away: every sample is then right, so there is nothing to see
    undoes = not seen and bool(new) and all(map(textbook_star, new)) and not all(map(textbook_star, rs))
    return {"changes the flux": state is not None, "seen by": sorted(seen), "state": state, **({"undoes": True} if undoes else {})}


def judge_plants(plants, found):
    """(iii): a plant that changes the flux and that no check sees blocks the audit, except where (ii-d) covers no swaps."""
    unseen = [n for n, x in plants.items() if missed(x)]
    undone = [n for n, x in plants.items() if x.get("undoes")]
    put_in = [n for n, x in plants.items() if x.get("S* put in")]
    active = sum(x["changes the flux"] for x in plants.values())
    only = f"; {put_in} only {REPAIRED}: (ii-c)(1) is a FAULT here and cannot see this in the code as it is" if put_in else ""
    if unseen and found.get("swaps covered", True):
        return {"verdict": "BLOCKED", "kind": ieee.PLANT_MISSED,
                "reason": f"these plants change the flux and no check sees them: {unseen}" + (f". Seen{only[1:]}" if only else "")}
    said = f"{active} of {len(plants)} plants change the flux"
    if not found.get("swaps covered", True):
        return {"verdict": "TESTED", "reason": f"{said}. Gap: speed swaps are NOT covered on paths whose speeds are not identified"
                + (f"; not seen: {unseen}" if unseen else "") + (f"; seen{only[1:]}" if only else "")}
    return {"verdict": "TESTED", "reason": f"{said}, and each of these is seen"
            + (f", except {undone}: the code has this swap itself, and the plant takes it away" if undone else "") + only}


# one direction like the other --------------------------------------------------------------------------------------------
def signature(S, known):
    """A number for each formula of the estimator, with the inputs named by role along the normal. known: shared between
    directions, so that the same list means the same formulas, on paths of the same names."""
    t, axis, memo = S["table"], S["axis"], {}

    def role(n):
        r = S["map"]["entry"]["inputs"].get(n, n)
        return r[:-1] + ("n" if int(r[-1]) == axis else "t") if r[-1] in "01" and "." in r else r
    roots = [x for e, q in paths_of(S).values() for x in (*(y for c in (*e["pre"], *q["conds"]) for y in c[1:3]),
                                                           *(q["role"].get(s) for s in SPEEDS)) if x is not None]
    for i in t.reach(roots):
        op, *a = t.nodes[i]
        key = (op, role(a[0])) if op == "var" else (op, *a) if op in ("num", "decimal") else (op, *(memo[j] for j in a))
        memo[i] = known.setdefault(key, len(known))
    return [memo[x] for x in roots], [(k, *(c[0] for c in (*e["pre"], *q["conds"]))) for k, (e, q) in paths_of(S).items()]

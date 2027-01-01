"""How the pieces of a flux are joined: checks (i), (ii-a), (ii-b) of PROPERTIES.md, the two builds, and what counts as
evidence for a division by zero (H13). `judge_join.py` calls this.

A piece is run on numbers in the rounded view, so its result is what the C computes, bit for bit. `joined` runs the entry
function piece by piece: as the file joins them, or with every argument that is not what its role says replaced.
"""
import copy
import ctypes
import math
import os
import random
import subprocess
import sys
from dataclasses import replace
from fractions import Fraction as Q
from itertools import chain, combinations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]

import branches as b  # noqa: E402
import clock  # noqa: E402
import double  # noqa: E402
import empties  # noqa: E402
import gate  # noqa: E402
import ieee  # noqa: E402
import order  # noqa: E402
import pieces as pc  # noqa: E402
import proofs  # noqa: E402
import reals as R  # noqa: E402
import scan  # noqa: E402
import sides  # noqa: E402
import tiny  # noqa: E402
import witness  # noqa: E402
from cvalues import Refused, exact_path, exact_view, nearest, place  # noqa: E402
from evaluate import FLAGS, Compiled  # noqa: E402
from gate import division_by_zero  # noqa: E402,F401
from mapping import axis_of, integers  # noqa: E402
from reading import _composed, _given, along, component, inputs, nodes_of, on_speeds, plain  # noqa: E402

NAN = float("nan")
SPEEDS = ("SL", "S*", "SR")
OTHER = 0.75                                    # the value of an input with the role "other"
NOT_FOUND = "a proof that no state reaches it was not found"
ORDER, SEARCH = 60, 300                         # seconds, for proofs: the conditions of one path by order alone; that a path is empty at once
SMALL = clock.SEARCH                            # seconds for the search at small sizes
PROOF = 30                                      # seconds for the proof that one path of the estimator is empty
LIMIT, NO_PROOF, ERROR, MEMORY = "time limit", "no proof found", "error", "memory limit"   # why a path is open: the only causes there are
NEVER_RUN = "never run, empty over the reals"
CLOSE = Q(1, 10**4)                             # relative distance from the vacuum boundary where rounding may decide


# the builds --------------------------------------------------------------------------------------------------------
def gcc_version():
    return subprocess.run(["gcc", "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0]


def audited_flags(m):
    return list(m["build"]) if m["build"] is not None else [*FLAGS, *m["cfile"].cflags]


def rebuilt(code, folder, flags):
    """The wrapper of `code` compiled again with these flags alone: (the new library, the commands)."""
    f = code.cfile
    stem = os.path.splitext(os.path.basename(f.path))[0]
    source = os.path.join(code.folder, stem + "_wrap.c")
    home = next(k for k, x in enumerate(f.sources) if f'#include "{x}"' in open(source).read())
    os.makedirs(folder, exist_ok=True)
    options = ["gcc", *flags, *f.include, *(f"-D{x}" for x in f.defines), "-fPIC", "-w"]
    others = [(x, os.path.join(folder, f"other{k}.o")) for k, x in enumerate(f.sources) if k != home]
    commands = [[*options, "-c", x, "-o", o] for x, o in others]
    commands.append([*options, "-shared", source, *(o for _, o in others), "-o", os.path.join(folder, stem + ".so"), "-lm"])
    for c in commands:
        subprocess.run(c, check=True, capture_output=True, text=True)
    new = copy.copy(code)
    new.folder, new.lib = folder, ctypes.CDLL(os.path.join(folder, stem + ".so"))
    return new, [" ".join(c) for c in commands]


def compiled(m, function, fixed, folder, outputs=None, writes=None, test=False):
    """evaluate.py's build of one function, wherever it is defined."""
    f = copy.copy(m["cfile"])
    home = next(k for k, names in enumerate(f.defined) if function in names)
    order = [home, *(k for k in range(len(f.sources)) if k != home)]
    f.sources, f.defined = [f.sources[k] for k in order], [f.defined[k] for k in order]
    code = Compiled(f, [] if test else [function], [function] if test else [], folder, (), outputs=outputs, fixed=fixed,
                    writes=writes)
    code.folder = folder
    return code


# the reading of one direction ----------------------------------------------------------------------------------------
def reading_of(m, d, folder):
    """The rounded paths of the entry function with its pieces opaque, the pieces, and the builds."""
    f, E, P = m["cfile"], m["entry"], m["pieces"]
    by = {x["function"]: n for n, x in P.items() if n != "vacuum_test"}
    axis = axis_of(m, d)
    entry, uncut = _cut(f, E, integers(E, axis) or None, by)
    J = {"m": m, "uncut": uncut, "d": d, "axis": axis, "table": f.table, "entry": entry, "by": by, "cache": {}, "hits": {}, "folder": folder,
         "names": sorted(entry["out_names"], key=lambda n: ("rho", "n", "t", "E").index(_row(E["out"][n], axis)))}
    try:
        J["pieces"] = pc.read_pieces(f, entry, {x["function"]: x["outputs"] for x in P.values()})
        for piece in P:
            if piece in by.values():
                _at(J, piece, axis)
    except Refused as e:                            # a wrong index often leaves an element of the flux unset
        raise Refused("; ".join([*_wrong_integers(J), str(e)])) from e
    whole = gate.whole(f.table, entry, J["pieces"])
    if f.scratch and (why := pc.not_set(f.table, entry, J["pieces"])) and whole[0] is None:
        raise Refused(f"{why}; and not shown by joining all paths: {whole[1]}")
    where = os.path.join(folder, f"d{d}")
    first = compiled(m, E["function"], entry["fixed"], os.path.join(where, "reading"), entry["paths"][0].out_names,
                     entry["outputs"])
    J["code"] = {"reading": first}
    J["commands"] = {}
    for name, flags in (("audited", audited_flags(m)), ("IEEE", ieee.ieee_flags(audited_flags(m)))):
        J["code"][name], J["commands"][name] = rebuilt(first, os.path.join(where, name), flags)
    J["gate"] = gate.Gate(m, E, entry, os.path.join(where, "gate"), f.table, *whole,
                          names=J["names"], first=first)
    flags = {*m["cfile"].cflags, *(m["build"] or ())}
    used = {f.table.nodes[i][0] for p in entry["paths"] for i in f.table.reach(p.out)}
    used |= {f.table.nodes[i][0] for rs in J["pieces"].values() for r in rs for p in r["paths"] for i in f.table.reach([*p.out, *p.left.values()])}
    J["either zero"] = "-fno-signed-zeros" in flags or bool(used & {"fmin", "fmax", "fminf", "fmaxf"})
    J["test"] = None
    if T := P.get("vacuum_test"):
        J["test"] = compiled(m, T["function"], integers(T, axis) or None, os.path.join(where, "test"),
                             test=True)
    return J


def _wrong_integers(J):
    """What is wrong with the integers at the calls, for a piece that cannot be read with them."""
    out = []
    for c in (c for p in J["entry"]["paths"] for c in p.calls):
        piece = J["by"][c.function]
        F, names = J["m"]["pieces"][piece], [p.name for p in J["m"]["cfile"].params(c.function)]
        got = {n: J["table"].nodes[a.value][1] for n, a in zip(names, c.arguments) if a.value is not None}
        out += [f"{piece}: {n} {_not_the(F, n, got[n], want)}" for n, want in integers(F, J["axis"]).items() if got[n] != want]
    return list(dict.fromkeys(out))


def _not_the(F, name, got, want):
    return f"gets {got} where the {'direction' if name == F['direction'] else 'transverse index'} is {want}"


def _cut(f, E, fixed, by):
    """The entry function with as many pieces opaque as the reader can leave out: (its paths, {piece: why it could not}).
    A piece that is not left out is read as a part of the entry function. `by` keeps the others. A piece whose returned
    number is used is not left out: `joined` has only what a piece writes through its pointers."""
    why, uncut = "", {}
    for n in range(len(by), 0, -1):
        for some in combinations(by, n):
            if "estimator" not in map(by.get, some):
                continue
            try:
                entry = f.extract_paths(E["function"], fixed, E["outputs"], list(some))
                for c in (c for p in entry["paths"] for c in p.calls if c.result is not None):
                    raise Refused(f"{place(c.line, c.file)}: the number that {c.function} returns is used")
            except Refused as e:
                why = why or str(e)
                continue
            uncut = {by[x]: why for x in by if x not in some}
            for x in [x for x in by if x not in some]:
                del by[x]
            return entry, uncut
    raise Refused(why)


def _row(role, axis):
    part = role.split(".")[1]
    return part if part in ("rho", "E") else along(part, axis)


def _at(J, piece, axis):
    """The piece read for a face normal to this axis."""
    F = J["m"]["pieces"][piece]
    want, done = integers(F, axis), J["pieces"].setdefault(F["function"], [])
    for r in done:
        if r["fixed"] == want:
            return r
    done.append(J["m"]["cfile"].extract_paths(F["function"], want or None, F["outputs"], without_return=True))
    return done[-1]


# running it on numbers -------------------------------------------------------------------------------------------------
def narrowed(F, kinds, values):
    return {n: nearest(Q(x), "float" if n in kinds else "double") if not isinstance(x, float) else x for n, x in values.items()}


def entry_input(J, WL, WR, at):
    """The inputs of the entry function for two states (rho, normal, transverse velocity, p), as the C receives them."""
    F, code = J["m"]["entry"], J["code"]["reading"]
    env = inputs(F, WL, WR, J["axis"], J["m"]["g"], at, {"other": Q(OTHER)})
    return narrowed(F, code.floats[F["function"]], env)


def states_of(F, env, axis, g):
    """The exact states that these inputs are: rounding a conserved state gives another state."""
    out = []
    for side in ("left", "right"):
        got = {r.split(".")[1]: Q(env[n]) for n, r in F["inputs"].items() if r.split(".")[0] == side}
        of = {along(x, axis): v if x[0] == "u" else v / got["rho"] for x, v in got.items() if x[0] in "um"}
        u = [of.get(x, Q(0)) for x in "nt"]
        p = got["p"] if "p" in got else (g - 1) * (got["E"] - got["rho"] * (u[0]**2 + u[1]**2) / 2)
        out.append((got["rho"], u[0], u[1], p))
    return out


def full(code, function, env):
    return {**{n: NAN for n in code.slots[function][0]}, **env}


def call(J, which, env):
    """The outputs of the compiled entry function: mass, normal and transverse momentum, energy. More, if it wrote more."""
    code, fn = J["code"][which], J["m"]["entry"]["function"]
    out = code.call(fn, full(code, fn, env))
    order = {n: k for k, n in enumerate(J["entry"]["paths"][0].out_names)}
    return [out[order[n]] for n in J["names"]] + out[len(order):]


def estimator_gate(J):
    """The gate of the estimator called directly: its outputs are the speeds as the C computes them, which the flux does not
    always show. None if it cannot be compiled alone."""
    if "est gate" not in J:
        F, r = J["m"]["pieces"]["estimator"], _at(J, "estimator", J["axis"])
        try:
            J["est gate"] = gate.Gate(J["m"], F, r, os.path.join(J["folder"], f"d{J['d']}", "est_gate"), J["table"], r["paths"])
        except (Refused, ValueError, KeyError, subprocess.CalledProcessError):
            J["est gate"] = None
    return J["est gate"]


def same(J, x, y):
    return len(x) == len(y) and all(b.bits(i) == b.bits(j) or (i == j == 0 and J["either zero"]) for i, j in zip(x, y))


def _piece(J, function, result, values):
    """({output: value}, number of the path taken) of a piece at these inputs. With what it wrote in its scratch parameters."""
    key = function, tuple(result["fixed"].items()), tuple(sorted(values.items()))
    if key not in J["cache"]:
        hit, memo = b.classify(J["table"], result["paths"], values)
        if len(hit) != 1:
            raise Refused(f"{function}: {len(hit)} paths are taken at one input")
        p = result["paths"][hit[0]]
        J["cache"][key] = dict(zip([*p.out_names, *p.left], b.numbers(J["table"], [*p.out, *p.left.values()], values, memo))), hit[0]
    return J["cache"][key]


def _take(J, call):
    """The reading of the piece for the integers this call passes."""
    t, found = J["table"], J["pieces"][call.function]
    given = {n: a.value for a, n in zip(call.arguments, found[0]["parameters"])}
    return next(r for r in found if all(t.nodes[given[k]] == ("num", v) for k, v in r["fixed"].items()))


def joined(J, env, wires=None, route=None, entry=None, seen=None):
    """Run the pieces as the entry function joins them: {"out", "path", "hits": [(piece, path)], "est", "est inputs", "route",
    "got": {(path, call, input): number}}.

    wires: {(path, call, input of the piece): the node it should get}, True for an integer. route: take the
    entry path of this route whatever the conditions before its first call say. Raises NotFinite where C meets inf or NaN.
    seen: a list; gets (piece, fixed, path) for each path taken, also if a number after its conditions is inf or NaN."""
    t, paths = J["table"], (entry or J["entry"])["paths"]

    def unset(x, env):                              # what an output array held before the call: no input
        return t.nodes[x][0] == "var" and t.nodes[x][1] not in env
    for k, p in enumerate(paths):
        given_est = None
        kind = route_of(J, p)
        if route and kind != route:
            continue
        env2, memo, start, hits, est, got = dict(env), b.Known(), 0, [], None, {}
        stop = False
        for n, c in enumerate(p.calls):
            if not (route and n == 0) and not _all(t, p.conditions[start:c.at], env2, memo):
                stop = True
                break
            start, piece, r = c.at, J["by"][c.function], _take(J, c)
            given, after = pc._bind(t, c, r, {})
            for name in given:
                given[name] = (wires or {}).get((k, n, name), given[name])
            if any((k, n, x) in (wires or {}) for x in r["fixed"]):
                r = _at(J, piece, J["axis"])
            values = {name: b.numbers(t, [x], env2, memo)[0] for name, x in given.items() if x is not None and not unset(x, env2)}
            got.update({(k, n, name): x for name, x in values.items()})
            try:
                out, hit = _piece(J, c.function, r, values)
            except b.NotFinite:
                if seen is not None:
                    seen += [(piece, tuple(r["fixed"].items()), i) for i, q in enumerate(r["paths"]) if _followed(t, q, values)]
                raise
            hits.append((piece, tuple(r["fixed"].items()), hit))
            if seen is not None:
                seen.append(hits[-1])
            if piece == "estimator":
                given_est = values
                est = {role: out[x] for x, role in J["m"]["pieces"]["estimator"]["out"].items() if x in out}
            for name, (symbol, before) in after.items():
                if name in out:
                    env2[t.nodes[symbol][1]] = out[name]
                elif before is not None and not unset(before, env2):
                    env2[t.nodes[symbol][1]] = b.numbers(t, [before], env2, memo)[0]
        if stop or not (route and not p.calls) and not _all(t, p.conditions[start:], env2, memo):
            continue
        order = {n: i for i, n in enumerate(p.out_names)}
        if seen is not None:
            seen.append(("entry", (), k))
        out = b.numbers(t, [x for _, x in p.needs] + p.out, env2, memo)[len(p.needs):]
        return {"out": [out[order[n]] for n in J["names"]], "path": k, "hits": hits, "est": est, "est inputs": given_est, "route": kind,
                "got": got}
    raise Refused("no path of the entry function is taken")


def _followed(t, path, values):
    """All conditions of the path hold, and no number on the way to them is inf or NaN."""
    try:
        return b.follow(t, path, values, b.Known())[1]
    except b.NotFinite:
        return False


def _all(t, conditions, env, memo):
    return all((b.side(t, c, env, memo) in b.TRUE[c.op]) == taken for c, taken in conditions)


def route_of(J, p):
    return "hllc" if any(J["by"][c.function] == "estimator" for c in p.calls) else "vacuum"


# the states -----------------------------------------------------------------------------------------------------------
def small(x, lowest=None, grid=64):
    x = Q(round(Q(x) * grid), grid)
    return x if lowest is None else max(x, lowest)


def some_states(cases, count=150, seed=3):
    """Pairs of states with different normal and transverse velocities, exact in a float: the given ones on a coarse grid,
    equal states, strong shocks, vacuum, and random ones."""
    rng, out = random.Random(seed), []
    for WL, WR in cases:
        L, W = ((small(x[0], Q(1, 64)), small(x[1]), small(v), small(x[3], Q(1, 64))) for x, v in ((WL, Q(3, 8)), (WR, Q(-5, 8))))
        out.append((L, W))
    for k in range(count):
        size = rng.choice((1, 1, 4, 12))
        L, W = ((small(rng.uniform(0.1, 4)), small(size * rng.uniform(-1, 1)), small(rng.uniform(-2, 2)),
                 small(rng.uniform(0.05, 5) * rng.choice((1, 1, 20)), Q(1, 64))) for _ in "LR")
        out.append((L, L if k % 10 == 0 else (W[0], W[1], W[2], L[3]) if k % 10 == 1 else W))
    for (r, p), (n, q) in (((1, 1), (Q(1, 2), 3)), ((4, Q(1, 2)), (1, 2)), ((Q(1, 8), 6), (2, 1))):
        a, c = math.sqrt(1.4 * p / r), math.sqrt(1.4 * q / n)
        for left in (2, -2, -8):                    # a vacuum between the states, and x = 0 in each part of its solution
            u = small(left * a)
            for gap in (6, 14):
                w = u + small(gap * (a + c))
                out += [((Q(r), u, Q(3, 8), Q(p)), (Q(n), w, Q(-5, 8), Q(q))),
                        ((Q(n), -w, Q(3, 8), Q(q)), (Q(r), -u, Q(-5, 8), Q(p)))]
    return out


def colliding(g, count=4, seed=7):
    """Pairs of gases that collide so fast that common estimates cross zero, without vacuum: uL - aL > 0 > uR + aR for all;
    for the first two thirds also uL - aL fL > 0 > uR + aR fR with the shock factors fL, fR of the linearised pressure; not
    for the others. Each with its mirror image. Exact in a float. Chosen from these formulas, not from the file."""
    def ends(L, W):
        (r, u, _, p), (n, v, _, q) = [[float(x) for x in side] for side in (L, W)]
        a, c = math.sqrt(g * p / r), math.sqrt(g * q / n)
        mid = (p + q) / 2 - (v - u) * (r + n) * (a + c) / 8
        fl, fr = (math.sqrt(1 + (g + 1) / (2 * g) * max(mid / x - 1, 0)) for x in (p, q))
        return min(u - a, -v - c) > 0.01, min(u - a * fl, -v - c * fr)
    rng, g, found = random.Random(seed), float(g), {True: [], False: []}
    while min(len(found[True]) - count, len(found[False])) < count:
        L, W = ((Q(rng.randint(8, 384), 64), sign * Q(rng.randint(32, 768), 64), v, Q(rng.randint(8, 384), 64))
                for sign, v in ((1, Q(3, 8)), (-1, Q(-5, 8))))
        plain_, least = ends(L, W)
        kind = found[least > 0]
        if plain_ and abs(least) > 0.01 and len(kind) < (2 * count if least > 0 else count):
            kind.append((L, W))
    fixed = [((Q(5), Q(6), Q(3, 8), Q(3)), (Q(5), Q(-6), Q(-5, 8), Q(3)))]
    return [x for L, W in fixed + found[True] + found[False] for x in ((L, W), ((W[0], -W[1], *W[2:]), (L[0], -L[1], *L[2:])))]


def aimed(J, samples=150, each=2):
    """States for the paths of the estimator, ties of its conditions and states just beside them among these."""
    F, t, axis = J["m"]["pieces"]["estimator"], J["table"], J["axis"]
    r, names = _at(J, "estimator", axis), list(F["inputs"])
    signs = {n: "pos" for n, x in F["inputs"].items() if x.split(".")[-1] in ("rho", "p", "E")}
    kinds = {t.nodes[i][1]: t.nodes[i][-1] for p in r["paths"] for i in t.reach(p.out) if t.nodes[i][0] == "var"}
    floats, hit = {n for n in names if kinds.get(n) == "float"}, {}
    for env in b.make_inputs(t, r["paths"], names, signs, samples, floats=floats):
        try:
            k, _ = b.classify(t, r["paths"], env)
        except b.NotFinite:
            continue
        if len(k) == 1 and len(hit.setdefault(k[0], [])) < each:
            WL, WR = states_of(F, env, axis, J["m"]["g"])
            if all(W[0] > 0 and W[3] > 0 for W in (WL, WR)):
                hit[k[0]].append(tuple((W[0], W[1], v, W[3]) for W, v in ((WL, Q(3, 8)), (WR, Q(-5, 8)))))
    return [x for some in hit.values() for x in some]


def thresholds(J, most=4):
    """[(0 for rho or 3 for p, constant)]: what conditions of the entry function and of its pieces, but for the estimator,
    compare the rho or the p of an input state with. The first `most` of them. A path that needs another one stays "not hit".
    A bound on something else, such as p*, is not one of these."""
    m, t, found = J["m"], J["table"], []
    L, W = (Q(3, 7), Q(5, 11), Q(2, 13), Q(17, 19)), (Q(23, 29), Q(7, 31), Q(11, 37), Q(41, 43))      # no two parts are equal
    own = [(m["entry"], J["entry"]["paths"])] + [(m["pieces"][J["by"][f]], r["paths"]) for f, rs in J["pieces"].items()
                                                 if J["by"][f] != "estimator" for r in rs]
    for F, paths in own:
        sides = [[R.num(x) for x in state] for state in (L, W)]
        env = inputs(F, *sides, J["axis"], R.num(m["g"]), R.num(Q(1, 47)), {"state": sides[0]})
        for c in dict.fromkeys(tuple(c[1:3]) for p in paths for c in plain(exact_path(t, p))["conds"]):
            for x, y in (c, c[::-1]):
                if t.nodes[y][0] != "num" or t.nodes[y][1] <= 0 or not t.variables([x]):
                    continue
                try:
                    value = R.evaluate(R.context(), t, [x], env)[x]
                except (R.Unproved, R.Undefined, R.Split):
                    continue
                found += [(k, t.nodes[y][1]) for k in (0, 3) if any(value == state[k] for state in sides)]
    return list(dict.fromkeys(found))[:most]


def nearly_empty(J):
    """States with a rho or a p below, equal to and above each of the `thresholds`, in one cell or in both, with equal
    velocities and with a vacuum between the cells; then all of them below at once, also with a small difference of the
    velocities and faster than the sound of the low cell; then the rho of one cell and the p of the other. 18 for each
    constant and 16 more. Exact in a float, and not on the grid of `some_states`."""
    found = J["thresholds"] = thresholds(J)
    g, out = float(J["m"]["g"]), []

    def add(low, apart, both=()):
        for left, right in both or ((low, {}), ({}, low), (low, low)):
            (r, p), (n, q) = (left.get(0, Q(1)), left.get(3, Q(1))), (right.get(0, Q(1)), right.get(3, Q(3, 4)))
            room = 2 * (math.sqrt(g * p / r) + math.sqrt(g * q / n)) / (g - 1)
            for gap in apart:
                u = Q(1, 4) if gap != "vacuum" else -Q(math.ceil(4 * room), 4)
                if gap == "fast":                   # out of the low cell; `positions` may stay inside its fan
                    a, sign = (math.sqrt(g * p / r), 1) if left else (math.sqrt(g * q / n), -1)
                    u = Q(nearest(Q(sign * (math.ceil(a) + 1)), "float"))
                v = {"near": u + Q(1, 8), "vacuum": -u}.get(gap, u)
                out.append(((r, u, Q(3, 8), p), (n, v, Q(-5, 8), q)))
    try:
        for k, x in found:
            for much in (Q(1, 2), 1, 2):
                add({k: Q(nearest(x * much, "float"))}, ("equal", "vacuum"))
        if found:
            low = {k: Q(nearest(min(x for n, x in found if n == k) / 2, "float")) for k, _ in found}
            add(low, ("equal", "near", "vacuum", "fast"))
            if len(low) == 2:
                one, other = ({k: x} for k, x in low.items())
                add(low, ("equal", "vacuum"), ((one, other), (other, one)))
    except OverflowError:                           # a constant that no float comes near
        return []
    return [x for x in out if all(W[k] > 0 for W in x for k in (0, 3))]


def positions(J, env, F):
    """Values of x/t that meet every branch of a sampler: each speed itself, and both sides of it."""
    where = [n for n, r in F["inputs"].items() if r == "position"]
    if not where:
        return []
    try:
        r = joined(J, env)
    except (b.NotFinite, Refused):
        r = None
    speeds = sorted((r["est"] or {}).values()) if r else []
    a = [math.sqrt(1.4 * max(W[3], 0) / W[0]) if W[0] > 0 else 0.0 for W in map(lambda W: tuple(map(float, W)), J["now"])]
    u = [float(W[1]) for W in J["now"]]
    marks = [u[0] - a[0], u[0] + 3 * a[0], u[1] - 3 * a[1], u[1] + a[1], *speeds]
    kind = "float" if where[0] in J["code"]["reading"].floats[F["function"]] else "double"
    more = [*speeds, *((x + y) / 2 for x, y in zip(speeds, speeds[1:])), min(marks) - 1, max(marks) + 1,
            (u[0] - a[0] + u[0] + 3 * a[0]) / 2, (u[1] + a[1] + u[1] - 3 * a[1]) / 2, (u[0] + 3 * a[0] + u[1] - 3 * a[1]) / 2]
    return [nearest(Q(x), kind) for x in more]


def inputs_for(J, states):
    """[(env, WL, WR)] with the exact states of the rounded inputs."""
    F, g, out = J["m"]["entry"], J["m"]["g"], []
    where = [n for n, r in F["inputs"].items() if r == "position"]
    for WL, WR in states:
        env = entry_input(J, WL, WR, Q(0))
        J["now"] = states_of(F, env, J["axis"], g)
        if not all(W[0] > 0 and W[3] >= 0 for W in J["now"]):
            continue
        out.append((env, *J["now"]))
        for x in positions(J, env, F):
            out.append(({**env, where[0]: x}, *J["now"]))
    return out


# (ii-a) ---------------------------------------------------------------------------------------------------------------
class Reason(str):
    """Why a path is not shown empty. cause: LIMIT, MEMORY, NO_PROOF or ERROR, set where the proof stopped and never read from the text."""
    def __new__(cls, text, cause=None):
        """cause: one of the four, or the reason of the proof that this text goes on about; NO_PROOF if that says nothing."""
        self = super().__new__(cls, text)
        self.cause = cause.cause if isinstance(cause, Reason) else cause if cause in (LIMIT, ERROR, MEMORY) else NO_PROOF
        return self


def limited(J, what, f, seconds):
    """(result, None), or (None, reason) if the limit of time or memory stopped it. Any other exception goes on as it is."""
    from speeds import timed                        # speeds imports this module

    def kept():
        try:
            return f(), None
        except Exception as e:  # noqa: BLE001  raised again below
            if isinstance(e, MemoryError) or getattr(e, "full", False):
                raise                                # a limit of memory: `timed` says so
            return None, e
    done, why = timed(J, what, kept, seconds)
    if done is None:
        return None, why
    if done[1] is not None:
        raise done[1]
    return done[0], None


def halted(why):
    """What a record says about a search that a limit stopped, or None."""
    return why and {"cause": why.cause, "text": str(why)}


def as_joined(J, given, S=None, ordered=False):
    """(ii-a): the pieces as the file joins them against both builds, bit for bit, every path hit or shown empty.

    ordered: SL < uL and SR > uR is proved, so an argument that needs it may show a path of the sampler empty. Paths of the
    estimator that `given` misses are looked for by `scan.py`; its states go through the same comparison.

    For a program that reads the result: "open paths", why each path is open; "scans", which scans stopped at a limit and what
    they left out; "counts", the numbers of "paths". See PROPERTIES.md, "Joining the pieces"."""
    skipped, bad, hit, tested, scanned, scans = 0, None, {}, 0, {}, []
    reached, small = {}, {}                          # paths of the states that rule 5 skips; what `_small` did
    J["misread"] = None                              # (why, state), for a check that stops later: judge_join.attempt
    for env, WL, WR in chain(given, _scanned(J, hit, scanned, scans), _small(J, hit, small)):
        seen = []
        try:
            r = joined(J, env, seen=seen)
        except b.NotFinite:
            skipped += 1
            for piece, fixed, k in seen:
                reached.setdefault((piece, fixed), set()).add(k)
            continue
        hit.setdefault("entry", set()).add(r["path"])
        for piece, fixed, k in r["hits"]:
            hit.setdefault((piece, fixed), set()).add(k)
        tested += 1
        for name in ("reading", "audited"):
            got = call(J, name, env)
            if not same(J, got, r["out"]) and bad is None:
                bad = {"build": name, "inputs": env, "C": got, "read": r["out"]}
                J["misread"] = f"the pieces as we read them differ from the {name} build", bad
    J["skipped"] = skipped
    J["not hit"] = []
    wanted = {("entry", ()): J["entry"]["paths"]} | {(J["by"][f], tuple(r["fixed"].items())): r["paths"]
                                                     for f, rs in J["pieces"].items() for r in rs}
    used = {(J["by"][c.function], tuple(_take(J, c)["fixed"].items())) for p in J["entry"]["paths"] for c in p.calls}
    counts, open_paths, unreached, others, causes, numbers = {}, [], [], "", [], []
    for (piece, fixed), paths in wanted.items():
        if piece != "entry" and (piece, fixed) not in used:
            continue
        seen = hit.get("entry" if piece == "entry" else (piece, fixed), set())
        none = [k for k in range(len(paths)) if k not in seen]
        why = {k: _empty(J, S, piece, fixed, k, paths[k], ordered) for k in none}
        counts[piece] = f"{len(seen)} hit, {sum(x is True for x in why.values())} empty, {len(paths)} in all"
        open_paths += [f"{piece} path {k}: {x}{conditions(J, paths[k], piece)}" for k, x in why.items() if x is not True]
        causes += [{"piece": piece, "fixed": dict(fixed), "path": k, "cause": getattr(x, "cause", NO_PROOF), "text": str(x)}
                   for k, x in why.items() if x is not True]
        numbers.append({"piece": piece, "fixed": dict(fixed), "hit": len(seen), NEVER_RUN: sum(x is True for x in why.values()),
                        "open": sum(x is not True for x in why.values()), "in all": len(paths)})
        others += _only_in_floats(J, S, piece, fixed, paths, ordered, small, why, reached.get((piece, fixed), set()))
        by_proof, by_order = _said_by_order(J, piece, fixed, [k for k, x in why.items() if x is True])
        others += by_order
        if piece == "entry":
            unreached = by_proof
        if piece == "estimator":
            J["open"] = {k: [c[3] for c in S["pieces"][piece][k]["conds"]] if S and piece in S["pieces"] else [] for k, x in why.items() if x is not True}
            scanned["empty"] = by_proof
        elif piece != "entry" and by_proof:
            others += f"; {piece} paths {by_proof} {OVER_THE_REALS}"
    said = scanned.get("said", "")
    if scanned.get("empty"):
        who = "no state without vacuum, in real numbers; none with vacuum reaches the estimator" if J.get("no vacuum") else "no state with or without vacuum, in real numbers"
        said += f"; estimator paths {scanned['empty']} {OVER_THE_REALS} ({who})" + _assumed(J, S, scanned["empty"])
    if unreached:
        said += f"; entry paths {unreached} {OVER_THE_REALS}"
        if some := [k for k in unreached if k in J.get("by sides", {})]:
            said += f" (paths {some}: the speeds cannot cross, shown side by side for g = {J['by sides'][some[0]]} only)"
    said += others
    if small:
        said += f"; search at small sizes for {small['wanted']} paths that need a product to be 0: {small['runs']} runs, {len(small['found'])} found"
        said += f", stopped: {small['stopped']}" if small["stopped"] else ", stopped at its limit" if small["runs"] >= tiny.RUNS else ""
    out = {"tested": tested, "skipped": skipped, "paths": counts, "paths of the entry": CUT, "open": J.get("open", {}), "scan": scanned,
           "open paths": causes, "scans": scans, "counts": numbers,
           "small sizes": small and {
               "wanted": small["wanted"], "runs": small["runs"], "stopped": halted(small["stopped"]),
               "found": [{"piece": p, "fixed": dict(f), "path": k} for p, f, k in small["found"]]}}
    if bad:
        return {**out, "verdict": "BLOCKED", "kind": ieee.MISREAD, "reason": f"the pieces as we read them differ from the {bad['build']} build",
                "witness": bad, **({"not hit": open_paths} if open_paths else {})}
    if open_paths:
        return {**out, "not hit": open_paths, "verdict": "UNKNOWN", "kind": ieee.NOT_HIT, "reason": "not hit and not shown empty: " + "; ".join(open_paths) + said}
    return {**out, "verdict": "TESTED", "reason": "bit for bit in both builds, every path hit or shown empty" + said}


def _assumed(J, S, empty):
    """What the proofs for these paths of the estimator take for granted, and which of them split the lower pressure."""
    asked = list(dict.fromkeys(c[3] for e in S["est"] for c in e["pre"]))
    split = [k for k in empty if J.get("split", {}).get(k)]
    at = sorted({c for k in split for c in J["split"][k]})
    return (f", among those for which the entry function calls it [{' and '.join(asked)}]" if asked else ", among all with rho > 0 and p > 0") + (
        f"; for paths {split} the lower pressure is taken below, at and above {', '.join(f'{float(c):g}' for c in at)}" if split else "")


def ran(row):
    """Lines for a report of (ii-a): how many paths of each piece were run, and how many never were but are empty over the reals."""
    lines = []
    for x in row.get("counts", []):
        fixed = ", ".join(f"{n} = {v}" for n, v in x["fixed"].items())
        lines.append(f"{x['piece']}{f' ({fixed})' if fixed else ''}: {x['hit']} hit, {x[NEVER_RUN]} {NEVER_RUN}, {x['open']} open, {x['in all']} in all")
    return lines


OVER_THE_REALS = ("are shown empty over the reals, which does not cover rounding, underflow, overflow, nor states where a formula "
                  "is undefined")
CUT = "entry with its pieces left out"              # which numbers the paths of the entry function have here: see judge.listed


def conditions(J, path, piece):
    """The conditions of a path as C text, beside its number in a reason."""
    text = " and ".join(c[3] for c in plain(exact_path(J["table"], path))["conds"]) or "no condition"
    return f" [{f'{CUT}: ' if piece == 'entry' else ''}{text}]"


def _scanned(J, hit, note, scans=None):
    """States of the scan for the paths of the estimator that are not in `hit` when the other states are done. note: gets
    what was done; scans: one entry for each scan, see `scan.states`. J["shared"], if there: states of the
    direction judged first, which are tried here before the scan's own, and whether a scan met its safety stop there."""
    r = _at(J, "estimator", J["axis"])
    seen = hit.get(("estimator", tuple(r["fixed"].items())), set())
    missing = [k for k in range(len(r["paths"])) if k not in seen]
    if not seen or not missing:                     # none seen: the file calls it for another direction, or not at all
        return
    shared = J.get("shared", {})

    def arrives(state):
        """The paths of this reading of the estimator that count as hit by the state."""
        got = set()
        for env, _, _ in inputs_for(J, [state]):
            try:
                got |= {k for piece, fixed, k in joined(J, env)["hits"] if (piece, fixed) == ("estimator", tuple(r["fixed"].items()))}
            except b.NotFinite:
                continue
        return got
    scans = [] if scans is None else scans
    given, begin = shared.get("scan stopped", False), len(scans)
    found, said = scan.states(J, r, missing, shared.get("states", ()), arrives=arrives, notes=scans)
    if given:
        said += "; it was given the states of a scan that met its safety stop, so its hits may not repeat either"
    for x in scans[begin:]:
        x["given states of a stopped scan"] = given
        if "hits repeat" in x:
            x["hits repeat"] = x["hits repeat"] and not given
    shared["scan stopped"] = given or any(x["stopped at time limit"] for x in scans[begin:])
    shared.setdefault("states", []).extend(x for some in found.values() for x in some)
    note |= {"missing": missing, "hit": sorted(found), "said": f"; scan for {len(missing)} paths of the estimator that the other states miss: {said}"}
    yield from inputs_for(J, [x for some in found.values() for x in some])


def _small(J, hit, note):
    """States at small sizes for the paths of any piece that are not in `hit` when the other states are done, and that need a
    product to be 0: `tiny.py`. note: gets what was done. A path whose conditions contradict each other by order is left out. That is a
    proof with a limit, but the states tried and their order do not depend on it, only when the search may end."""
    t, m, F = J["table"], J["m"], J["m"]["entry"]
    used = {("entry", ()): (J["entry"]["paths"], hit.get("entry", set()))}
    for p in J["entry"]["paths"]:
        for c in p.calls:
            r = _take(J, c)
            key = J["by"][c.function], tuple(r["fixed"].items())
            used[key] = r["paths"], hit.get(key, set())
    wanted = {(*key, k) for key, (paths, seen) in used.items() for k, p in enumerate(paths) if k not in seen
              and any(tiny.product(t, c) is not None for c in plain(exact_path(t, p))["conds"]) and _in_order(J, *key, p)[0] is None}
    if not wanted:
        return
    where = [n for n, r in F["inputs"].items() if r == "position"]
    floats = J["code"]["reading"].floats[F["function"]]
    kind = "float" if any(n in floats for n in (where or F["inputs"])) else "double"

    def build(WL, WR, x):
        """The inputs at the position x: without an input for it, both states move by -x instead. None if they are no states."""
        if not where:
            WL, WR, x = (WL[0], WL[1] - x, *WL[2:]), (WR[0], WR[1] - x, *WR[2:]), Q(0)
        try:
            env = entry_input(J, WL, WR, x)
            return env if all(W[0] > 0 and W[3] > 0 for W in states_of(F, env, J["axis"], m["g"])) else None
        except (OverflowError, ZeroDivisionError):
            return None

    found, left_out, runs = {}, {}, []               # kept here, so that a stopped search keeps what it found

    def run(env):
        seen, finite = [], True
        try:
            joined(J, env, seen=seen)
        except b.NotFinite:
            finite = False
        runs.append(1)
        for k in wanted & set(seen):
            (found if finite else left_out).setdefault(k, env)
        return frozenset(seen), finite
    done, why = limited(J, "(ii-a) search at small sizes", lambda: tiny.states(wanted, kind, m["g"], build, run), SMALL)
    note |= {"wanted": len(wanted), "found": sorted(found), "runs": done[2] if done else len(runs), "stopped": why}
    for env in [*found.values(), *(x for k, x in left_out.items() if k not in found)]:
        yield env, *states_of(F, env, J["axis"], m["g"])


def _only_in_floats(J, S, piece, fixed, paths, ordered, small, why, reached):
    """What (ii-a) says about the paths that `_small` alone hit and that are empty over the reals, and about those that only
    states that rule 5 skips reach."""
    said, uncovered = "", "; a verdict over all states does not cover such states"
    run = [k for p, f, k in small.get("found", []) if (p, f) == (piece, fixed) and _empty(J, S, p, f, k, paths[k], ordered) is True]
    if run:
        said += f"; {piece} paths {run} are run, but empty over the reals: only the arithmetic of floats (rounding, underflow or overflow) reaches them{uncovered}"
    if skipped := sorted(k for k in why if k in reached):
        said += f"; floats reach {piece} paths {skipped}, at states that rule 5 leaves out, where a number is inf or NaN{uncovered}"
    return said


def _anywhere(S):
    """S for a proof that no state at all reaches a path: the position x/t is any number, not 0, and no fact says that the
    declared floors do not act. The proofs of the properties keep both."""
    if S.get("anywhere"):
        return S
    if "everywhere" not in S:
        S["everywhere"] = {**{n: x for n, x in S.items() if n not in ("settings", "nine")}, "floors": {}, "anywhere": True}
    return S["everywhere"]


def _empty(J, S, piece, fixed, k, path, ordered):
    """True, or why the path is not shown empty: a `Reason`, or a text for "no proof found". J["by order"] gets the paths whose
    conditions contradict each other whatever the formulas are, see `_by_order`. If that is stopped, the other proofs are tried."""
    x, stopped = _in_order(J, piece, fixed, path)
    if x is not None:
        J.setdefault("by order", {})[piece, fixed, k] = x
        return True
    why = _empty_by_proof(J, S, piece, fixed, k, path, ordered)
    if why is True or stopped is None:
        return why
    return Reason(f"{why}; the comparison of the conditions by order: {stopped}", why if getattr(why, "cause", None) in (LIMIT, MEMORY) else stopped)


def _in_order(J, piece, fixed, path):
    """(`_by_order`, None), or (None, reason) if a limit stopped it."""
    return limited(J, "(ii-a) order of the conditions of one path", lambda: _by_order(J, piece, fixed, path), ORDER)


def _empty_by_proof(J, S, piece, fixed, k, path, ordered):
    """`_empty` without the comparison by order alone."""
    if S is None:
        return "no proof was tried"
    m, axis, floors, S = J["m"], J["axis"], S["floors"], _anywhere(S)
    try:
        s = proofs.setting(S)
        if piece == "entry":
            p = plain(exact_path(J["table"], path))
            n = path.calls[0].at if path.calls else len(p["conds"])
            empty, why = limited(J, f"entry path {k}: (ii-a) empty at once", lambda: not _view(S, p["conds"][:n], s, [], None), SEARCH)
            if empty:
                return True
            if why:
                return Reason(f"{NOT_FOUND}: {why}", why)
            return _empty_after_estimator(J, S, k, p["conds"], path, s, floors)
        if dict(fixed) != integers(m["pieces"][piece], axis):
            return "read for another direction"
        if piece != "estimator":
            return _empty_as_called(J, S, piece, fixed, k, path, s, ordered and not floors)
        from speeds import timed                    # speeds imports this module
        if not S["est"] or any(sum(J["by"][c.function] == "estimator" for c in p.calls) > 1 for p in J["entry"]["paths"]):
            return NOT_FOUND + ": not every call of the estimator is read"
        if any(x := _unknown(S, e["before"], s) for e in S["est"]):
            return NOT_FOUND + x
        known = J.get("shared", {}).setdefault("proofs", {})
        if k not in known:
            used = set()                            # the constants at which the lower pressure was split
            known[k] = timed(J, f"path {k}: (ii-a) empty", lambda: all(_no_state(S, e, k, s, "novac", used) for e in S["est"]), PROOF)
            if known[k][0]:
                known[k] = True, sorted(used)
        empty, why = known[k]
        used = set(why) if empty else set()
        J.setdefault("split", {})[k] = sorted(used)
        if empty and not no_vacuum(J, S, s):
            empty, why = timed(J, f"path {k}: (ii-a) empty with vacuum", lambda: all(_no_state(S, e, k, s, "vac", used) for e in S["est"]), PROOF)
            J["split"][k] = sorted(used)
            why = Reason(f"no state without vacuum reaches it, but states with vacuum reach the estimator{f' ({why})' if why else ''}", why)
        return True if empty else Reason(NOT_FOUND + (f": {why}" if why else ""), why)
    except (R.Unproved, R.Undefined, KeyError) as e:
        return Reason(f"undecided: {e}", ERROR)


def _by_order(J, piece, fixed, path):
    """None, or ([values that must be numbers], [those of them that take the path as NaN]) if the conditions of this path
    contradict each other by order alone: ([], []) if they do so for every float. No condition is left out, and nothing is known
    about a value but where it is compared. For a piece: at every call, with the conditions of the entry path up to the call.
    An input of the piece that the call does not give keeps a letter of its own, whatever the entry function calls so."""
    t, m = J["table"], J["m"]
    names, inside = {}, {} if piece == "entry" else m["pieces"][piece]["inputs"]

    def bare(x):
        while t.nodes[x][0] in ("float", "double"):
            x = t.nodes[x][1]
        return t.nodes[x]

    def rows(conditions, letter, roles):
        """The conditions with letters for the values; `names` gets what a report calls them."""
        for c, taken in conditions:
            sides = c.text.split(c.op)
            for x, text in zip((c.left, c.right), sides if len(sides) == 2 else [f"a value in ({c.text})"] * 2):
                names.setdefault(letter(x), roles.get(bare(x)[1] if bare(x)[0] == "var" else None) or text.strip())
        return [(c.op, letter(c.left), letter(c.right), taken) for c, taken in conditions]

    def numbers(conds, inputs):
        """The letters that no NaN can be put in for: constants and inputs of the entry function."""
        return {x for c in conds for x in c[1:3] if isinstance(x, int)
                and (bare(x)[0] in ("num", "decimal") or bare(x)[0] == "var" and bare(x)[1] in inputs)}

    def outputs(p):
        return {t.nodes[x][1]: role for c in p.calls if J["by"][c.function] == "estimator" for a in c.arguments
                for n, x in a.after.items() for role in [m["pieces"]["estimator"]["out"].get(n)] if role}
    if piece == "entry":
        ways = [(rows(path.conditions, lambda x: x, outputs(path)), m["entry"]["inputs"])]
    else:
        alone = rows(path.conditions, lambda x: x, inside)
        if order.empty(alone, numbers(alone, ())) == ():
            return [], []
        ways = []
        for p in J["entry"]["paths"]:
            for c in p.calls:
                if J["by"][c.function] != piece or tuple(_take(J, c)["fixed"].items()) != tuple(fixed):
                    continue
                given = {n: x for a in c.arguments for n, x in _given(a) if x is not None}
                put = {i: given[n[1]] for i, n in enumerate(t.nodes) if n[0] == "var" and n[1] in given}

                def passed(x):
                    return t.substitute([x], put)[0] if t.variables([x]) <= set(given) else ("not given", x)
                own = rows(path.conditions, passed, inside)
                ways.append((rows(p.conditions[:c.at], lambda x: x, outputs(p)) + own, m["entry"]["inputs"]))
        ways = ways or [(alone, ())]
    need, nan = [], []
    for conds, given in ways:
        known = numbers(conds, given)
        found = order.empty(conds, known)
        if found is None:
            return None
        need += [names[x] for x in found]
        nan += [names[x] for x in found if order.takes(conds, x, known)]
    return list(dict.fromkeys(need)), list(dict.fromkeys(nan))


def _said_by_order(J, piece, fixed, ks):
    """(the paths among ks that other proofs show empty, what (ii-a) says about those that are empty by order alone)."""
    how = {k: J.get("by order", {}).get((piece, fixed, k)) for k in ks}
    every, groups = [k for k in ks if how[k] is not None and not how[k][0]], {}
    for k in ks:
        if how[k] is not None and how[k][0]:
            groups.setdefault((tuple(how[k][0]), tuple(how[k][1])), []).append(k)
    said = f"; {piece} paths {every} are shown empty for every float, NaN included: their conditions contradict each other" if every else ""
    for (need, nan), some in groups.items():
        said += (f"; {piece} paths {some} are shown empty where {' and '.join(need)} {'is a number' if len(need) == 1 else 'are numbers'}, "
                 + (f"and a NaN for {' or '.join(nan)} takes them by these comparisons" if nan else "and nothing is shown for NaN")
                 + ": such a state belongs to H13")
    return [k for k in ks if how[k] is None], said


def _empty_as_called(J, S, piece, fixed, k, path, s, ordered):
    """`_empty` for a path of the sampler, of the vacuum solution or of its flux: at every call of this reading of the piece in
    the entry function, the conditions of the entry path up to the call and those of the piece, with what the call really
    passes put in for its inputs, contradict each other. No role of an argument is taken for granted, nor which states get to
    the call: the states with and those without vacuum are two cases. A condition on a number that is not known is left out.

    ordered: SL < uL and SR > uR is proved, for all states without vacuum: for those, what the estimator returned is uL - dL,
    S* and uR + dR with positive dL and dR. The S* is the textbook one only if that is proved too. Both proofs are made at the
    position 0, so they are not used where a condition on the position decides about the estimator."""
    from speeds import sstar_status, timed          # speeds imports this module
    t, speeds, floating = J["table"], {"SL": s["SL"], "S*": s["Ss"], "SR": s["SR"]}, "SL < uL and SR > uR is not proved for all states that get there"
    outputs, own, calls = J["m"]["pieces"]["estimator"]["out"], plain(exact_path(t, path))["conds"], []
    var = {n[1]: i for i, n in enumerate(t.nodes) if n[0] == "var"}
    place = {n for n, x in S["map"]["entry"]["inputs"].items() if x == "position"}
    ordered = ordered and not any(t.variables(x[1:3]) & place for e in S["est"] for q in e["paths"] or [] for x in e["pre"] + q["conds"])
    for p in J["entry"]["paths"]:
        before = plain(exact_path(t, p))["conds"]
        for c in p.calls:
            if J["by"][c.function] != piece or tuple(_take(J, c)["fixed"].items()) != tuple(fixed):
                continue
            given = {n: exact_view(t, [x])[0] for a in c.arguments for n, x in _given(a) if x is not None}
            first = [q for q in p.calls if J["by"][q.function] == "estimator"]
            env = {t.nodes[exact_view(t, [x])[0]][1]: speeds[outputs[n]] for q in first for a in q.arguments
                   for n, x in a.after.items() if outputs.get(n) in speeds} if len(first) == 1 and ordered else {}
            put = {var[n]: x for n, x in given.items() if n in var}
            conds = [(x[0], *exact_view(t, t.substitute(list(x[1:3]), put)), x[3]) for x in own if t.variables(x[1:3]) <= set(given)]
            calls.append(([*before[:c.at], *conds], env, bool(first)))
    if not calls:
        return NOT_FOUND
    same = s["same"] if any(env for _, env, _ in calls) and (sstar_status(S)[1] or "").startswith("textbook:") else []

    def none(conds, env):
        for states, more in (("vac", {}), ("novac", env)):
            known = [x for x in conds if t.variables(x[1:3]) <= {*s["env"], *more}]
            if not nobody(known, s[states], more):
                return False
        return True

    def nobody(known, facts, more):
        """No state satisfies the conditions, asked as they are and then factor by factor: `tiny.split`."""
        def seen(conds):
            return proofs.view(S, {"conds": conds, "needs": [], "out": []}, s, facts, more, same)
        stopped = None
        try:
            if not seen(known):
                return True
        except R.Unproved as e:
            stopped = e
        for cases in tiny.split(t, known):
            try:
                if not any(seen(x) for x in cases):
                    return True
            except R.Unproved:
                continue
        if stopped:
            raise stopped
        return False
    for conds, env, loose in calls:
        empty, why = timed(J, f"{piece} path {k}: (ii-a) empty", lambda: none(conds, env), PROOF)
        if not empty:
            return Reason(NOT_FOUND + (f": {why}" if why else f": {floating}" if loose else ""), why)
    return True


def _empty_after_estimator(J, S, k, conds, path, s, floors):
    """`_empty` for a path of the entry function with conditions on the speeds, such as SL > 0 and SR < 0 where it clips both:
    they are read with the formulas of each path of the estimator. Conditions that need the position, or what another
    piece returned, are left out, so the proof covers at least the states that reach the path.

    What the proof takes for granted, in `proofs.view` and in `empties`: rho > 0 and p > 0; no vacuum forms, or it does
    (both are proved, unless no state with vacuum gets as far as the call); what S* stands for (`same`). No order of the
    speeds: SL < SR, or `s["G"]`, is not a premise, as SL = uL - aL and SR = uR + aR cross when gas collides (rho = 5,
    p = 3, u = 6 and -6 with a pressure factor: SL = 3, SR = -3). Only a condition of the C itself says anything about it."""
    from speeds import timed                        # speeds imports this module
    t, E, left = J["table"], J["m"]["entry"], NOT_FOUND
    calls = [c for c in path.calls if J["by"][c.function] == "estimator"]
    if len(calls) != 1:
        return left
    if floors:                                      # the proof would say nothing about states below a floor
        return left + ": floors are declared"
    given = {n: exact_view(t, [x])[0] for a in calls[0].arguments for n, x in _given(a) if x is not None}
    symbols = {role: exact_view(t, [x])[0] for a in calls[0].arguments for n, x in a.after.items()
               for role in [J["m"]["pieces"]["estimator"]["out"].get(n)] if role}
    if not on_speeds(t, conds, symbols):
        return left
    known = {n for n in s["env"] if E["inputs"].get(n) != "position"}
    if x := _unknown(S, given, s):
        return left + x

    def paths():
        read = _composed(S, given)
        if not read:
            raise Refused("the estimator is not read")
        for q in read:
            put = {x: q["role"][role] for role, x in symbols.items()}
            now = [(c[0], *exact_view(t, t.substitute(list(c[1:3]), put)), c[3]) for c in conds]
            yield {"pre": [], "paths": [{"conds": [c for c in [*q["conds"], *now] if t.variables(c[1:3]) <= known]}]}

    for states, what in (("novac", ""), *(() if no_vacuum(J, S, s) else (("vac", " with vacuum"),))):
        empty, why = timed(J, f"entry path {k}: (ii-a) empty{what}", lambda: all(_no_state(S, e, 0, s, states) for e in paths()), PROOF)
        if not empty and states == "novac":         # "Speeds that cannot cross, shown side by side"
            empty, late = timed(J, f"entry path {k}: (ii-a) empty, side by side",
                             lambda: all(sides.no_state(S, e["paths"][0]["conds"]) or _no_state(S, e, 0, s, states) for e in paths()), PROOF)
            if empty:
                J.setdefault("by sides", {})[k] = S["g"]
            elif late:
                why = Reason(f"{f'{why}; ' if why else ''}side by side: {late}", why if getattr(why, "cause", None) in (LIMIT, MEMORY) else late)
        if not empty:
            return Reason(left + (f": {why}" if why else ""), why)
    return True


def _unknown(S, given, s):
    """An input of the estimator that is not in `given` keeps its name, which may be that of another number in the entry
    function: "" or what to say about it."""
    names = S["table"].variables([x for q in S["pieces"].get("estimator", []) for x in nodes_of(q)]) - set(given)
    both = sorted(names & set(s["env"]))
    return f": it is not known what the estimator gets as {', '.join(both)}" if both else ""


def _no_state(S, e, k, s, states, used=None):
    """No state of this kind ("novac", "vac") takes path k of the estimator, in the real numbers."""
    return e["paths"] is not None and (not _view(S, e["pre"] + e["paths"][k]["conds"], s, s[states], None)
                                       or empties.no_state(S, e, k, states, used))


def no_vacuum(J, S, s=None):
    """Is it shown that no state which forms vacuum gets as far as the call of the estimator? Not so if the file has no
    vacuum route, or calls the estimator before its vacuum test."""
    S = _anywhere(S)
    s = proofs.setting(S)
    if "no vacuum" not in J:
        try:
            J["no vacuum"] = bool(S["est"]) and all(not _view(S, e["pre"], s, s["vac"], None) for e in S["est"])
        except (R.Unproved, R.Undefined):
            J["no vacuum"] = False
    return J["no vacuum"]


def _view(S, conds, s, facts, env):
    return proofs.view(S, {"conds": conds, "needs": [], "out": []}, s, facts, env, s["same"])


# (i) and (ii-b) --------------------------------------------------------------------------------------------------------
def arguments(J, S, entry=None):
    """(i): for every call on every path, what each input of a piece receives against the role it has.

    [{"path", "call", "piece", "name", "role", "ok": True, False or None, "node", "wire", "why"}]. An SL or SR that the entry
    function may have clipped at zero has "clip" as well: see `_clips`."""
    m, axis, t = J["m"], J["axis"], J["table"]
    s, E = proofs.setting(S), m["entry"]
    here = R.G["sh"] if "position" in E["inputs"].values() else R.F(0)
    base = inputs(E, s["WL"], s["WR"], axis, s["g"], here, {"other": R.G["c0"]})
    speeds, cache, out = {"SL": s["SL"], "S*": s["Ss"], "SR": s["SR"]}, {}, []

    def value(node, env, sym):
        """The field element of a node, or the reason why there is none."""
        key = node, sym
        if key not in cache:
            try:
                x = exact_view(t, [node])[0]
                got = {v[x] for v, f in R.cases(R.context(), t, [x], env, s["floor"], None, s["same"])
                       if not proofs.floored(S, R.context(), s, f)}
                cache[key] = got.pop() if len(got) == 1 else "it has more than one formula"
            except (R.Unproved, R.Undefined) as e:
                cache[key] = str(e)
        return cache[key]

    def wanted(role):
        if role == "position":
            return here
        if role in speeds:
            return speeds[role]
        side, _, part = role.partition(".")
        return component(part, s["WL" if side == "left" else "WR"], axis, s["g"]) if side in ("left", "right") else None

    def passed_on(role, x, state):
        """(ok, wire, why) of a part of the state that goes from the vacuum solution to its flux. state: {component: symbol} the
        solution wrote. None: another expression, see below."""
        x, part = exact_view(t, [x])[0], normal_form(role)
        from_ = {exact_view(t, [y])[0]: q for q, y in state.items()}
        if x not in from_:
            return None
        return (True, None, "") if from_[x] == part else (False, state.get(part), f"it gets the {from_[x]} of the vacuum solution")

    def normal_form(role):
        part = role.split(".")[1]
        return part[0] + along(part, axis) if part[0] in "um" else part

    for k, p in enumerate((entry or J["entry"])["paths"]):
        state, left = {}, set()                     # left: what the calls so far left in their scratch parameters
        speed, conds = {}, plain(exact_path(t, p))["conds"]
        env, offer, sym = dict(base), [t.var(n, "float" if n in J["code"]["reading"].floats[E["function"]] else "double")
                                       for n in E["inputs"]], ()
        for n, c in enumerate(p.calls):
            piece = J["by"][c.function]
            F, r = m["pieces"][piece], _take(J, c)
            given, after = pc._bind(t, c, r, {})
            rows = [(name, F["inputs"][name], x) for name, x in given.items() if name in F["inputs"] and x is not None]
            mirror = _mirror(J)
            nodes = offer + [x for _, _, x in rows]
            nodes += [y for x in nodes for y in t.substitute([x], mirror) if y != x]
            for name, want in integers(F, axis).items():
                if r["fixed"][name] != want:
                    role = "direction" if name == F["direction"] else "transverse"
                    out.append({"path": k, "call": n, "piece": piece, "name": name, "role": role, "ok": False, "wire": True,
                                "why": "it " + _not_the(F, name, r["fixed"][name], want)})
            for name, role, x in rows:
                if role.startswith("state.") and (found := passed_on(role, x, state)):
                    out.append({"path": k, "call": n, "piece": piece, "name": name, "role": role, "node": x,
                                **dict(zip(("ok", "wire", "why"), found))})
                elif role.startswith("state.") and (used := left & set(t.reach([x]))):
                    out.append({"path": k, "call": n, "piece": piece, "name": name, "role": role, "node": x, "ok": None, "wire": None,
                                "why": ", ".join(sorted(pc.text(t, y) for y in used)) + " has no role"})
                elif role.startswith("state.") and set(state.values()) & set(t.reach([x])):
                    out.append({"path": k, "call": n, "piece": piece, "name": name, "role": role, "node": x, "ok": None, "wire": None,
                                "why": f"{pc.text(t, exact_view(t, [x])[0])} is made from what the vacuum solution wrote, but is not one of its numbers"})
                want = wanted(role)
                if want is None:
                    continue                    # "other", and the state between the vacuum solution and its flux (above)
                now = value(x, env, sym)
                item = {"path": k, "call": n, "piece": piece, "name": name, "role": role, "node": x, "wire": None, "why": ""}
                if isinstance(now, str):
                    item.update(ok=None, why=now)
                elif now == want:
                    item["ok"] = True
                else:
                    item.update(ok=False, wire=next((y for y in nodes if value(y, env, sym) == want), None),
                                why="it gets " + pc.text(t, exact_view(t, [x])[0]))
                if role in ("SL", "SR") and role in speed:
                    item.update(speed=speed[role], exact=exact_view(t, [x])[0], symbols=dict(speed), env=env,
                                conds=on_speeds(t, conds[:c.at], speed))
                out.append(item)
            for name, (symbol, _) in after.items():
                role = F["out"].get(name)
                if role is None:
                    left.add(symbol)
                elif role.startswith("state."):
                    state[normal_form(role)] = symbol
                if piece == "estimator" and role in speeds:
                    env[t.nodes[symbol][1]] = speeds[role]
                    speed[role] = symbol
                    offer.append(symbol)
                    sym = sym + (symbol,)
    return _clips(J, S, out)


def _clips(J, S, found):
    """Decide each SL and SR that the entry function changes and may have clipped at zero, over all the calls of the piece.

    "clip": True: it is min(SL, 0) or max(SR, 0) on every path, proved from the conditions of the path; ok is True.
    "clip": None: that is not proved, and ok is None. (ii-b) then asks for a state where it is neither the speed nor the clipped
    speed, and sets "shown"."""
    groups = {}
    for x in found:
        if "speed" in x:
            groups.setdefault((x["piece"], x["name"]), []).append(x)
    for rows in groups.values():
        if not any(x["ok"] is not True and proofs.may_clip(S, x["exact"], x["conds"]) for x in rows):
            continue
        role = rows[0]["role"]
        ok, why = proofs.clipped_everywhere(role, [proofs.clip(S, role, x["exact"], {r: exact_view(J["table"], [y])[0] for r, y in
                                                                                    x["symbols"].items()}, x["conds"], x["env"]) for x in rows])
        for x in rows:
            gets = "it gets " + pc.text(J["table"], x["exact"])
            x.update(ok=ok, clip=ok, wire=None, gets=gets, why=why and f"{gets}, and {why}")
    return found


def _options(J, found):
    """The wires of (ii-b): one set, and one more for each choice between SL and min(SL, 0), SR and max(SR, 0), where it is
    not proved which one an argument is. A state shows a fault only if the C differs from all of them."""
    w, open_ones = wires(found), [x for x in found if "clip" in x and not x["clip"]]
    names = sorted({(x["piece"], x["name"]) for x in open_ones})
    return [{**w, **{(x["path"], x["call"], x["name"]):
                     J["table"].add("fmin" if x["role"] == "SL" else "fmax", x["speed"], J["table"].num(0)) if (x["piece"], x["name"]) in cut else x["speed"]
                     for x in open_ones}} for n in range(len(names) + 1) for cut in combinations(names, n)]


def _neither(found, r):
    """The arguments that are neither the speed nor the clipped speed in this run of the pieces as the C joins them."""
    out = []
    for x in found:
        if "clip" in x and not x["clip"] and x["path"] == r["path"]:
            now, speed = r["got"][x["path"], x["call"], x["name"]], r["est"][x["role"]]
            if now != speed and now != (min if x["role"] == "SL" else max)(speed, 0):
                out.append(x)
    return out


def _mirror(J):
    """{left input: right input and back}, to find what the other side should get."""
    t, E = J["table"], J["m"]["entry"]
    by, floats = {r: n for n, r in E["inputs"].items()}, J["code"]["reading"].floats[E["function"]]

    def var(n):
        return t.var(n, "float" if n in floats else "double")

    out = {}
    for r, n in by.items():
        side, _, part = r.partition(".")
        if side in ("left", "right"):
            other = by.get({"left": "right", "right": "left"}[side] + "." + part)
            if other:
                out[var(n)] = var(other)
    return out


def wires(found):
    return {(x["path"], x["call"], x["name"]): x["wire"] for x in found if x["ok"] is False and x["wire"] is not None}


def named(found):
    return sorted({f"{x['piece']}: {x['name']} has the role {x['role']}, but {x['gets'] if x.get('shown') else x['why']}"
                   for x in found if x["ok"] is False or x.get("shown")})


def flux_sizes(J, env, WL, WR, est):
    speeds = [Q(x) for x in (est or {}).values()] or [Q(abs(W[1])) + 4 * Q(math.sqrt(2 * W[3] / W[0])) for W in (WL, WR)]
    return witness.sizes(WL, WR, J["m"]["g"], speeds)


def off(got, want, S):
    """Two results of the C differ by more than rounding can explain."""
    if not all(map(math.isfinite, [*got, *want])):
        return False
    return any(abs(Q(x) - Q(y)) >= witness.FACTOR * witness.ULP * z and x != y for x, y, z in zip(got, want, S))


def _double(J):
    """J with every float of our reading made double, for `joined`. The C beside it is `J["gate"].double`."""
    if "in double" not in J:
        def view(r):
            return {**r, "paths": double.double_paths(J["table"], r["paths"])}
        J["in double"] = {**J, "cache": {}, "entry": view(J["entry"]),
                          "pieces": {fn: [view(r) for r in rs] for fn, rs in J["pieces"].items()}}
    return J["in double"]


def read_right(J, env):
    """(ii-a) at one state where (ii-b) differs from the C, in float and in double: (answer, reason, what to show).

    "agrees": the difference is the C's. "blocked": our reading of the pieces is not the C there. "inf or NaN": our reading
    meets one in float or in double, so (ii-a) says nothing. "no copy": there is no copy in double."""
    copied, fn, met = J["gate"].double, J["m"]["entry"]["function"], None
    for build in ("reading", "audited", "double"):
        if build == "double" and isinstance(copied, double.Stopped):
            return ("inf or NaN", met, {}) if met else ("no copy", f"not checked in double: {copied}", {})
        try:
            out = joined(_double(J) if build == "double" else J, env)["out"]
        except b.NotFinite:
            met = met or f"our reading meets inf or NaN there in {'double' if build == 'double' else 'float'}"
            continue
        except Refused as e:                         # finite, but it fits no path or several: a misreading
            return "blocked", f"the pieces as we read them cannot be run ({build} build): {e}", {"build": build}
        if build == "double":
            got, order = list(copied.call(fn, full(copied, fn, env))), {n: k for k, n in enumerate(J["entry"]["paths"][0].out_names)}
            got = [got[order[n]] for n in J["names"]] + got[len(order):]
        else:
            got = call(J, build, env)
        if not same(J, got, out):
            return "blocked", f"the pieces as we read them differ from the {build} build", {"build": build, "C": got, "read": out}
    return ("inf or NaN", met, {}) if met else ("agrees", "", {})


def as_intended(J, given, found):
    """(ii-b): the pieces joined as their roles say, against the same compiled function. A misreading of a piece gives a
    difference too, so a difference is a FAULT only where (ii-a) passes at the same state, and one misreading blocks."""
    misread, open_states = None, []
    J["misread"] = None                              # as in as_joined
    m, w, options = J["m"], wires(found), _options(J, found)
    lost = [x for x in found if x["ok"] is None or (x["ok"] is False and x["wire"] is None)]
    lost += [{"piece": x, "name": "all arguments", "role": "not read", "why": why} for x, why in J["uncut"].items()]
    skipped, tested, unread, small_only, test_open, shows = 0, 0, 0, None, None, []
    for env, WL, WR in given:
        try:
            rs = [joined(J, env, x) for x in options]
            route = _wanted_route(J, WL, WR)
            try:
                rs = [joined(J, env, x, route) if route and route != r["route"] else r for x, r in zip(options, rs)]
            except Refused as e:
                test_open = test_open or {"inputs": env, "why": str(e)}
                continue
        except b.NotFinite:
            skipped += 1
            continue
        tested += 1
        results = {name: call(J, name, env) for name in ("reading", "audited")}
        if any(all(same(J, got, r["out"]) for got in results.values()) for r in rs):
            continue
        answer, why, shown = read_right(J, env)       # our reading comes first
        if answer == "blocked":
            misread = J["misread"] = misread or (why, {"inputs": env, "WL": WL, "WR": WR, **shown})
            continue
        if answer != "agrees":
            open_states.append((why, env))
            continue
        here = []                                     # (size, witness) of each build that shows it
        for name, got in results.items():
            if any(same(J, got, r["out"]) for r in rs):
                continue
            if not J["gate"].see(env).counts:         # it may block the audit too
                unread += 1
                break
            S = flux_sizes(J, env, WL, WR, rs[0]["est"])
            if all(off(got, r["out"], S) for r in rs):
                size, near = min(((max(abs(Q(x) - Q(y)) / z for x, y, z in zip(got, r["out"], S) if z), r["out"]) for r in rs),
                                 key=lambda x: x[0])
                here.append((size, {"build": name, "inputs": env, "WL": WL, "WR": WR, "C": got, "intended": near}))
            else:
                small_only = small_only or {"build": name, "inputs": env, "WL": WL, "WR": WR, "C": got, "intended": rs[0]["out"]}
        if here:
            for x in _neither(found, joined(J, env)):
                x["shown"] = True
            shows.append(max(here, key=lambda x: x[0]))
    out = {"tested": tested, "skipped": skipped, "differences that do not count": len(open_states) + unread}
    if misread:
        return {**out, "verdict": "BLOCKED", "kind": ieee.MISREAD, "witness": misread[1], "reason": "it differs from the C at a state where (ii-a) fails too, so "
                                                                             f"our reading is wrong there: {misread[0]}"}
    if shows:
        best, found_here = max(shows, key=lambda x: x[0]), witness.Found()       # one for each state, the largest first
        for x in (best, *(x for x in shows if x is not best)):
            found_here.add(x[1])
        why = named(found) or ["the vacuum test decides something else than its piece says at the intended arguments"]
        return {**out, "verdict": "FAULT", "reason": "; ".join(why), **found_here.row()}
    if open_states:
        why, env = open_states[0]
        return {**out, "verdict": "UNKNOWN", "reason": f"it differs from the C at {len(open_states)} states where (ii-a) cannot confirm our "
                                                       f"reading: {why}; first state: {env}"}
    if lost:
        return {**out, "verdict": "UNKNOWN", "reason": "agrees, but an argument is not settled: " + "; ".join(sorted(
            {f"{x['piece']} {x['name']} ({x['role']}): {x['why']}" for x in lost}))}
    if unread:
        return {**out, "verdict": "UNKNOWN", "reason": f"it differs at {unread} states, but none of them can count: " + "; ".join(
            x["reason"] for x in (J["gate"].blocked or J["gate"].doubtful)[:1])}
    if test_open:
        return {**out, "verdict": "UNKNOWN", "reason": f"the vacuum route could not be run: {test_open['why']}"}
    if small_only:
        return {**out, "verdict": "UNKNOWN", "reason": "it differs, but not by more than rounding can explain",
                "witness": small_only}
    if w:
        return {**out, "verdict": "UNKNOWN", "reason": "an argument is not what its role says, but no state shows it: "
                                                       + "; ".join(named(found))}
    return {**out, "verdict": "TESTED", "reason": "bit for bit in both builds"}


def _wanted_route(J, WL, WR):
    """The route the vacuum test's piece asks for at the intended arguments. None: no test, or too near the boundary."""
    if J["test"] is None:
        return None
    m, F = J["m"], J["m"]["pieces"]["vacuum_test"]
    aL, aR = (math.sqrt(float(m["g"] * W[3] / W[0])) for W in (WL, WR))
    front, dv = 2 * (aL + aR) / float(m["g"] - 1), float(WR[1] - WL[1])
    if abs(front - dv) <= CLOSE * (abs(front) + abs(dv) + 1):
        return None
    env = narrowed(F, J["test"].floats[F["function"]], inputs(F, WL, WR, J["axis"], m["g"], Q(0), {"other": Q(OTHER)}))
    says = J["test"].check(F["function"], full(J["test"], F["function"], env))
    return "vacuum" if says == F["one_is_vacuum"] else "hllc"


def judge_arguments(found, intended, uncut=(), test=False, entry=""):
    """The verdict of (i). uncut: J["uncut"]; test: the mapping has a vacuum test; entry: the name of the entry function.
    FACT: SL or SR is clipped at zero before the call, and every other argument is what its role says."""
    wrong, open_ones = named(found), sorted({f"{x['piece']} {x['name']}: {x['why']}" for x in found if x["ok"] is None})
    open_ones += [f"{x}: its arguments could not be read apart: {uncut[x]}" for x in uncut]
    open_b = intended["verdict"] == "BLOCKED" or intended.get("differences that do not count")
    if wrong:
        shown = intended["verdict"] == "FAULT"
        why = f"(ii-b) is {intended['verdict']}: {intended['reason']}" if open_b else "no state shows that it changes the flux"
        copied = {k: x for k, x in intended.items() if k.startswith("witness")} if shown else {}
        return {"verdict": "FAULT" if shown else "UNKNOWN", "reason": "; ".join(wrong) + ("" if shown else f" ({why})"),
                **copied, **({"witnesses from": "(ii-b)"} if copied else {})}
    if open_ones:
        return {"verdict": "UNKNOWN", "reason": "; ".join(open_ones)}
    said, clips = f"all {len(found)} arguments are what their roles say", [x for x in found if x.get("clip")]
    if clips:
        which = " and ".join(dict.fromkeys(f"{'min(SL, 0)' if x['role'] == 'SL' else 'max(SR, 0)'} as the {x['role']} of the "
                                           f"{x['piece']}" for x in clips))
        said = (f'variant: clipped at zero. "{entry}", the entry function, passes {which} on all {len({x["path"] for x in clips})} paths '
                f"(proved over the reals); the other {len(found) - len(clips)} arguments are what their roles say")
    if test:                                    # its code is read as part of the entry function, not as a call
        if intended["verdict"] == "FAULT":
            return {"verdict": "UNKNOWN", "reason": f"{said}, but those of the vacuum test are not read, and (ii-b) finds that it "
                                                     "decides something else than at the intended arguments"}
        if open_b:
            return {"verdict": "UNKNOWN", "reason": f"{said}, but those of the vacuum test are not read, and (ii-b) is "
                                                     f"{intended['verdict']}: {intended['reason']}"}
        said += ". Not read, so not in this verdict: the arguments of the vacuum test; (ii-b) compares its decision at the states tried"
    return {"verdict": "FACT" if clips else "VERIFIED", "reason": said}


# (iii) wiring plants ---------------------------------------------------------------------------------------------------
def _new_arguments(J, c, change):
    """The call with other nodes. change: (input name, role, node, {role: node}) -> node."""
    F, r = J["m"]["pieces"][J["by"][c.function]], _take(J, c)
    given, _ = pc._bind(J["table"], c, r, {})
    roles = {F["inputs"][n]: x for n, x in given.items() if n in F["inputs"] and x is not None}

    def new(name, x):
        return change(F["inputs"][name], x, roles) if x is not None and name in F["inputs"] else x

    out = []
    for a, param in zip(c.arguments, r["parameters"]):
        if a.value is not None and param not in r["fixed"]:
            out.append(replace(a, value=new(param, a.value)))
        else:
            out.append(replace(a, before={k: new(param + k[len(a.name):], x) for k, x in a.before.items()}))
    return replace(c, arguments=out)


def swapped(one, two):
    """A change of arguments that exchanges two roles, or two sides ("left", "right")."""
    def change(role, x, roles):
        head, dot, part = role.partition(".")
        other = {one: two, two: one}.get(head)
        return roles.get(other + dot + part, x) if other else x
    return change


def instead(role, by):
    def change(r, x, roles):
        return by(roles) if r == role else x
    return change


def wiring_plants(J):
    """[(name, piece, change)]; change None: the wrong direction."""
    t, out = J["table"], []
    for piece, F in J["m"]["pieces"].items():
        if piece in ("vacuum_test", "state_to_flux") or piece in J["uncut"]:
            continue
        out.append((f"{piece}: left and right state exchanged", piece, swapped("left", "right")))
        if piece == "sampler":
            out.append(("sampler: SL and SR exchanged", piece, swapped("SL", "SR")))
            if "S*" in F["inputs"].values():
                out.append(("sampler: S* in place of SR", piece, instead("SR", lambda roles: roles["S*"])))
        if "position" in F["inputs"].values():
            out.append((f"{piece}: sampling position replaced by 0", piece, instead("position", lambda roles: t.num(0))))
        if F["direction"] and J["m"]["directions"]:
            out.append((f"{piece}: wrong direction", piece, None))
    return out


def planted(J, piece, change):
    """The entry function as we read it, with the calls of one piece changed."""
    F, t, other, paths = J["m"]["pieces"][piece], J["table"], 1 - J["axis"], []
    wrong = integers(F, other)                      # the piece's own values for the other axis
    if change is None:
        _at(J, piece, other)
    for p in J["entry"]["paths"]:
        calls = []
        for c in p.calls:
            if J["by"][c.function] == piece:
                if change is None:
                    names = J["pieces"][c.function][0]["parameters"]
                    c = replace(c, arguments=[replace(a, value=t.num(wrong[n])) if n in wrong else a
                                              for a, n in zip(c.arguments, names)])
                else:
                    c = _new_arguments(J, c, change)
            calls.append(c)
        paths.append(replace(p, calls=calls))
    return {**J["entry"], "paths": paths}


def plants(J, S, given):
    """(iii) for the wiring: {plant: {"changes the flux", "seen by", "state"}}."""
    out, at_fault = {}, any(x["ok"] is False or "clip" in x and not x["clip"] for x in arguments(J, S))
    for name, piece, change in wiring_plants(J):
        entry = planted(J, piece, change)
        found, state, seen = arguments(J, S, entry), None, []
        if any(x["ok"] is False for x in found):
            seen.append("(i)")
        options = _options(J, found)
        for env, WL, WR in given:
            try:
                now, bad = joined(J, env), joined(J, env, entry=entry)
            except b.NotFinite:
                continue
            if off(bad["out"], now["out"], flux_sizes(J, env, WL, WR, now["est"])):
                state = state or env
                try:
                    if all(off(joined(J, env, w, entry=entry)["out"], bad["out"], flux_sizes(J, env, WL, WR, now["est"]))
                           for w in options):
                        seen += ["(i)"] * bool("(i)" not in seen and _neither(found, bad)) + ["(ii-b)"]
                        state = env
                except b.NotFinite:
                    pass
                if len(options) == 1 or "(ii-b)" in seen:
                    break
        out[name] = {"changes the flux": state is not None, "seen by": seen, "state": state}
        if at_fault and all(x["ok"] for x in found):     # the code has this swap itself, and the plant takes it away
            out[name]["undoes"] = True
    return out


# H13 -------------------------------------------------------------------------------------------------------------------
def shown_division(J, env, textbook=None, S=None):
    """What the C shows at these inputs of the entry function, where a formula on the path in use has no value: the gate's
    answer, with both outputs and the exception flags. textbook, S: see `gate.division_by_zero`."""
    seen = J["gate"].see(env)
    verdict, reason = J["gate"].undefined(seen, textbook, S)
    return {"verdict": verdict, "reason": reason, "witness": {"inputs": env, **seen.said()}}

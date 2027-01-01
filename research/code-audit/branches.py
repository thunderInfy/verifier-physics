"""Test the extracted paths against the compiled original, and look at what happens where two paths meet.

    uv run --with pycparser python research/code-audit/branches.py [LIST.json] [-D NAME[=VALUE]] [--plants PLANTS.json]
        [--out FILE]

LIST.json holds [{"file", "function", "positive"?, "nonneg"?, "defines"?, "cflags"?, "name"?}], by default
examples/branches.json. "defines", "cflags" and -D are options for gcc, given to the reader and to the compiled original
alike. The results hold for that one configuration, and only if the parameters listed under "assumes" do not overlap;
all are printed. The path test is a test: it runs on finitely many inputs, in the rounded view of the formulas. The
verdicts on surfaces are for exact real arithmetic (see surfaces.py), in the exact view.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import math
import os
import random
import struct
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from itertools import islice

import surfaces
from algebra import Ring, Unsupported
from creader import CFile, Path, describe
from cvalues import beside, bounds, exact_path, has_float, narrow, place, rounded
from evaluate import Compiled, Irrational, exact
from plants import plant

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = [0.0, 0.25, 0.5, 1.0, 2.0, 2.25, 4.0, 9.0]
TRUE = {"<": (0,), "<=": (0, 1), ">": (2,), ">=": (1, 2), "==": (1,), "!=": (0, 2)}  # sides: less, equal, greater
SIDES = (("<", "less"), ("==", "equal"), (">", "greater"))
SMALL = 1e-6
DUMP = ("void __gcov_reset(void); void __gcov_dump(void);\n"
        "void audit_reset(void) { __gcov_reset(); }\nvoid audit_dump(void) { __gcov_dump(); }\n")


class NotFinite(Exception):
    pass


def bits(x: float) -> bytes:
    return struct.pack("<d", x)


# running paths on numbers ------------------------------------------------------------------------------------------
class Known(dict):
    """{node: value} for one input, which also remembers what `numbers` and `side` need not do again. Only they may write in it.

    finite: how many entries, from the first, were found finite. An entry is never changed and a new one comes last, so
    these stay finite. The count moves only when every entry is finite. So an inf, a NaN, or what was entered before an
    error is looked at again at every later call: once C has met a bad value, each later question about this input raises
    NotFinite, as when all entries are checked each time.
    sides: {(left, right): side} of the comparisons made. The values are entries, so asking again gives the same side. It may
    be given without looking only while all entries are known to be finite."""
    __slots__ = ("finite", "sides")

    def __init__(self):
        super().__init__()
        self.finite, self.sides = 0, {}


def numbers(table, roots, env, memo) -> list[float]:
    """Double arithmetic; memo keeps the nodes known for this input: a `Known`, or a dict, of which every entry is checked
    each time. NotFinite where C would meet inf or NaN."""
    try:
        out = rounded(table, roots, env, memo)
    except (ZeroDivisionError, ValueError, OverflowError):
        raise NotFinite from None
    remembers = type(memo) is Known
    new = len(memo) - memo.finite if remembers else len(memo)
    if new:
        if not all(map(math.isfinite, islice(reversed(memo.values()), new))):
            raise NotFinite
        if remembers:
            memo.finite = len(memo)
    return out


def side(table, c, env, memo) -> int:
    if type(memo) is not Known:
        a, b = numbers(table, [c.left, c.right], env, memo)
        return 0 if a < b else 1 if a == b else 2
    key = c.left, c.right
    if key not in memo.sides or memo.finite != len(memo):
        a, b = numbers(table, key, env, memo)
        memo.sides[key] = 0 if a < b else 1 if a == b else 2
    return memo.sides[key]


def follow(table, path: Path, env, memo):
    """The sides of the path's comparisons up to the first that goes the other way, and whether all agreed."""
    sides = []
    for c, taken in path.conditions:
        sides.append(side(table, c, env, memo))
        if (sides[-1] in TRUE[c.op]) != taken:
            return sides, False
    return sides, True


def classify(table, paths, env):
    """(numbers of the paths whose conditions all hold, the known node values). NotFinite if C meets inf or NaN."""
    memo = Known()                                  # paths share most of their conditions: each comparison is made once
    hit = [k for k, p in enumerate(paths) if follow(table, p, env, memo)[1]]
    for k in hit:
        numbers(table, [n for _, n in paths[k].needs] + paths[k].out, env, memo)
    return hit, memo


def exact_side(table, c, env, memo) -> int | None:
    """The side in the exact view; None if a value does not exist or the two were not separated."""
    try:
        (a0, a1), (b0, b1) = bounds(table, [c.left, c.right], env, memo)
    except (ZeroDivisionError, Irrational):
        return None
    return 0 if a1 < b0 else 2 if a0 > b1 else 1 if a0 == a1 == b0 == b1 else None


def exact_choice(table, real, env) -> int | None:
    """The path taken without rounding. real: the paths in the exact view."""
    memo: dict = {}
    env = {v: Fraction(x) for v, x in env.items()}
    for k, p in enumerate(real):
        for c, taken in p.conditions:
            s = exact_side(table, c, env, memo)
            if s is None:
                return None
            if (s in TRUE[c.op]) != taken:
                break
        else:
            return k
    return None


# inputs ------------------------------------------------------------------------------------------------------------
def draw(rng, names, signs, simple: bool, floats=()) -> dict:
    env = {}
    for v in names:
        x = rng.choice(POOL) if simple else rng.uniform(0, 5)
        if signs.get(v) == "pos" and x == 0:
            x = 1.0
        x = narrow(x) if v in floats else x
        env[v] = x if v in signs or rng.random() < 0.5 else -x
    return env


def allowed(env, signs) -> bool:
    return all(env[v] > 0 if s == "pos" else env[v] >= 0 for v, s in signs.items())


def solve_tie(table, c, env, v, signs, kind="double"):
    """Move one input until both sides of a comparison are the same number. None if the secant steps do not get there."""
    fit = narrow if kind == "float" else float

    def gap(x):
        a, b = numbers(table, [c.left, c.right], {**env, v: x}, {})
        return a - b

    try:
        x0, x1 = env[v], fit(env[v] + 0.5)
        g0, g1 = gap(x0), gap(x1)
        for _ in range(60):
            if g1 == 0 or g1 == g0:
                break
            x0, x1, g0 = x1, fit(x1 - g1 * (x1 - x0) / (g1 - g0)), g1
            g1 = gap(x1)
        near = fit(round(x1 * 2**20) / 2**20)
        for x in (near, x1, beside(x1, True, kind), beside(x1, False, kind)):
            if math.isfinite(x) and gap(x) == 0 and allowed({**env, v: x}, signs):
                return {**env, v: x}
    except (NotFinite, OverflowError):
        pass
    return None


def make_inputs(table, paths, names, signs, samples: int, seed=1, floats=()) -> list[dict]:
    """Simple and random values, ties of every comparison made on purpose, and points just beside the ties.
    floats: the inputs that are floats. For those, beside a tie is the next float."""
    rng = random.Random(seed)
    envs = [draw(rng, names, signs, k % 4 != 0, floats) for k in range(samples)]
    prefixes = {}
    for p in paths:
        for k, (c, _) in enumerate(p.conditions):
            prefixes[tuple((d.file, d.line, d.column, t) for d, t in p.conditions[:k]) + (c,)] = (Path(p.conditions[:k], [], [], []), c)
    for before, c in prefixes.values():
        movable = [v for v in names if v in table.variables([c.left, c.right])]
        made = 0
        for base in rng.sample(envs[:samples], samples) if movable else []:
            try:
                if not follow(table, before, base, {})[1]:
                    continue
            except NotFinite:
                continue
            v = rng.choice(movable)
            tie = solve_tie(table, c, base, v, signs, "float" if v in floats else "double")
            made += 1
            if tie:
                x = tie[v]
                two = [beside(x, up, "float") for up in (True, False)] if v in floats else [x + 2.0**-30, x - 2.0**-30]
                envs += [tie] + [e for y in two if allowed(e := {**tie, v: y}, signs)]
            if made == 24:
                break
    return envs


# the original with counters ----------------------------------------------------------------------------------------
class Counted:
    """The original at -O0 with gcov counters."""

    def __init__(self, cfile: CFile, function: str, build: str, outputs=None, fixed=None, writes=None):
        self.dir, self.function = os.path.abspath(build), function
        files = {f.coord.file for f in cfile.functions.values()}
        self.files = {os.path.realpath(f or cfile.path): f for f in files}  # path: name in the coordinates of the reader
        os.makedirs(self.dir)
        with open(os.path.join(self.dir, "dump.c"), "w") as f:
            f.write(DUMP)
        self.code = Compiled(cfile, [function], [], self.dir, ("-O0", "--coverage", os.path.join(self.dir, "dump.c")),
                             outputs, fixed, writes)

    def counts(self, envs):
        """(outputs, {(file, line): executions}, {(file, line): [(count, count) of every two-way branch]})"""
        for f in glob.glob(os.path.join(self.dir, "*.gcda")):
            os.remove(f)
        self.code.lib.audit_reset()
        out = [self.code.call(self.function, e) for e in envs]
        self.code.lib.audit_dump()
        data = [os.path.basename(f) for f in glob.glob(os.path.join(self.dir, "*.gcda"))]
        subprocess.run(["gcov", "-b", "-c", "--json-format", *data], cwd=self.dir, check=True, capture_output=True)
        lines, pairs = Counter(), {}
        for found in glob.glob(os.path.join(self.dir, "*.gcov.json.gz")):
            with gzip.open(found) as f:
                report = json.load(f)
            for part in report["files"]:
                file = self.files.get(os.path.realpath(os.path.join(self.dir, part["file"])))
                for x in part["lines"] if file is not None else ():
                    at = file, x["line_number"]
                    lines[at] += x["count"]
                    n = [b["count"] for b in x["branches"]]
                    pairs.setdefault(at, []).extend(zip(n[::2], n[1::2], strict=True))
        return out, lines, pairs


def compare_counts(groups: list) -> tuple[int, list[str]]:
    """Predicted against measured counts. groups: (path, number of inputs, lines, pairs), one per path that was hit.

    Which of the two arcs of a branch means "true" is not in gcov's output, so a comparison is an unordered pair of
    count vectors, with one entry per path. A comparison whose value is a number (Path.loose) may have a branch or none:
    without one it is not checked here, only by the outputs."""
    want, plain, busy, have, bad = {}, {}, set(), {}, []
    loose = {((file, line), (column, text)) for path, *_ in groups for file, line, column, text in path.loose}
    for g, (path, n, _, pairs) in enumerate(groups):
        decided = [(c.file, c.line, c.column, c.text, taken) for c, taken in path.conditions] + path.known
        for file, line, column, text, taken in decided:  # the text: in (a > b) == c two of them start at the same column
            v = want.setdefault(((file, line), (column, text)), ([0] * len(groups), [0] * len(groups)))
            v[0 if taken else 1][g] += n
        for file, line, column in path.lines:
            plain.setdefault(((file, line), column), [0] * len(groups))[g] += n
        for line, found in pairs.items():
            for k, two in enumerate(found):
                for a, x in enumerate(two):
                    have.setdefault((line, k), ([0] * len(groups), [0] * len(groups)))[a][g] = x
    checked = 0
    for line in sorted({i for i, _ in want} | {i for i, _ in have}):
        w, may, h = (sorted(tuple(sorted(map(tuple, v))) for at, v in d.items() if at[0] == line and any(map(any, v)))
                     for d in ({k: v for k, v in want.items() if k not in loose},
                               {k: v for k, v in want.items() if k in loose}, have))
        if w or h:
            busy.add(line)
        checked += len(h)
        if Counter(w) - Counter(h) or Counter(h) - Counter(w + may):
            bad.append(f"{place(*line[::-1])}: branch counts {h} in the compiled code, {w} predicted"
                       + (f", and perhaps {may}" if may else ""))
    for line in sorted({i for i, _ in plain} - busy):
        at = [v for (i, _), v in plain.items() if i == line]
        measured = [ls.get(line) for _, _, ls, _ in groups]
        if len(at) == 1 and None not in measured:
            checked += 1
            if measured != at[0]:
                bad.append(f"{place(*line[::-1])}: executed {measured} times in the compiled code, {at[0]} predicted")
    return checked, bad


# the path test -----------------------------------------------------------------------------------------------------
def test_paths(original: CFile, function: str, table, paths, names, signs, samples=1500, fixed=None, writes=None) -> dict:
    """Compare the paths, in the rounded view, with the compiled original on many inputs. Every disagreement is in "bad".

    "exact view": on how many inputs real arithmetic takes another path, and on how many it was not decided (a value that
    does not exist, or a tie of irrational numbers). That is rounding, not a disagreement. "for example": one of them."""
    real = [exact_path(table, p) for p in paths]
    views = {"other path": 0, "undecided": 0, "for example": None}
    groups: list[list] = [[] for _ in paths]
    ties: dict = {}
    skipped, bad = 0, []
    free = "-fno-signed-zeros" in original.cflags  # then, and for fmin and fmax always, C may give either zero
    loose = [free or any(table.nodes[i][0] in ("fmin", "fmax", "fminf", "fmaxf") for i in table.reach(p.out)) for p in paths]
    with tempfile.TemporaryDirectory() as tmp:
        outputs = paths[0].out_names
        fast = Compiled(original, [function], [], os.path.join(tmp, "fast"), (), outputs, fixed, writes)
        slow = Counted(original, function, os.path.join(tmp, "slow"), outputs, fixed, writes)
        envs = make_inputs(table, paths, names, signs, samples, floats=fast.floats[function])
        for env in envs:
            try:
                hit, memo = classify(table, paths, env)
            except NotFinite:
                skipped += 1
                continue
            if len(hit) != 1:
                bad.append(f"{len(hit)} paths have all conditions true at {env}")
                continue
            groups[hit[0]].append((env, [memo[i] for i in paths[hit[0]].out]))
            other = exact_choice(table, real, env)
            if other != hit[0]:
                views["undecided" if other is None else "other path"] += 1
                if other is not None and views["for example"] is None:
                    views["for example"] = {"rounded": hit[0] + 1, "exact": other + 1, "at": env}
            conditions = paths[hit[0]].conditions
            for k, s in enumerate(follow(table, paths[hit[0]], env, memo)[0]):
                key = tuple(t for _, t in conditions[:k])
                ties.setdefault(key, [0, 0, 0])[s] += 1
        measured = []
        for k, group in enumerate(groups):
            if not group:
                continue
            out, lines, pairs = slow.counts([e for e, _ in group])
            measured.append((paths[k], len(group), lines, pairs))
            for (env, mine), theirs in zip(group, out):
                for name, other in (("-O0", theirs), ("-O2", fast.call(function, env))):
                    if len(mine) != len(other) or any(bits(a) != bits(b) and not (loose[k] and a == b == 0)
                                                      for a, b in zip(mine, other)):
                        bad.append(f"path {k + 1}: formula {mine}, compiled at {name} {other}, at {env}")
        checked, wrong = compare_counts(measured)
    return {"inputs": len(envs), "skipped": skipped, "per path": [len(g) for g in groups], "ties": ties,
            "counts checked": checked, "exact view": views, "bad": bad + wrong, "envs": envs}


def named_facts(ring, table, conditions, closed=False) -> list:
    return [(f"{place(c.line, c.file)}: {c.text} is {str(t).lower()}", surfaces.fact(ring, table, c, t, closed))
            for c, t in conditions]


def not_hit(table, paths, signs, report) -> list[dict]:
    """Every path without input and every side of a comparison never seen, with a proof that it is impossible or none.

    The proof is for real arithmetic. Only the first unreachable place is listed, not everything behind it."""
    ring, out, seen = Ring(signs), [], set()
    for k, p in enumerate(exact_path(table, p) for p in paths):
        for j, (c, _) in enumerate(p.conditions):
            key = tuple(t for _, t in p.conditions[:j])
            if key in seen or (j and key not in report["ties"]):
                continue
            seen.add(key)
            for s, (op, word) in enumerate(SIDES):
                if not report["ties"].get(key, [0, 0, 0])[s]:
                    here = type(c)(op, c.left, c.right, c.line, c.column, f"{c.text}, with the left side {word}", c.file)
                    facts = named_facts(ring, table, p.conditions[:j])
                    facts.append((f"{place(c.line, c.file)}: left {word} in {c.text}", surfaces.fact(ring, table, here, True)))
                    why = surfaces.contradiction(ring, facts)
                    out.append({"what": f"{word} in {place(c.line, c.file)}: {c.text}, after: {describe(p.conditions[:j])}",
                                "impossible": why})
        if not report["per path"][k]:
            why = surfaces.contradiction(ring, named_facts(ring, table, p.conditions))
            out.append({"what": f"path {k + 1}", "impossible": why})
    return out


# where paths meet --------------------------------------------------------------------------------------------------
def true_values(table, roots, env) -> list[tuple]:
    """(low, high) around each exact value. A root must be rational; a power need not be, its true value is enclosed."""
    try:
        return [(x, x) for x in exact(table, roots, env)]
    except Irrational:
        if all(table.nodes[i][0] != "pow" for i in table.reach(roots)):
            raise
        return bounds(table, roots, env)


def shown(x: tuple) -> str:
    return str(x[0]) if x[0] == x[1] else f"about {float(x[0])!r}"


def search(table, code, function, paths, real, i, j, k, envs, names, signs):
    """(witness or None, limit or None). Both are exact states on the surface where both outputs are defined and differ,
    seen in the compiled code just beside it. At a witness every condition the paths share is defined and holds, or is
    a tie. At a limit one of them is undefined, or has an irrational root and is not decided exactly.

    A later condition belongs to one path only and may be undefined at a witness: the value of that path is then the
    value of its formula, which the compiled code takes beside the state, not at it. "undefined there" names it.

    real: the paths in the exact view, which decide everything but what the compiled code does beside the state. In code
    with floats each compiled value must be within 1/200 of the jump of its one-sided value, and the jump more than 100
    roundings of the largest value."""
    a, b = real[i], real[j]
    coarse = has_float(table, [n for p in (paths[i], paths[j]) for c, _ in p.conditions for n in (c.left, c.right)] +
                       paths[i].out + paths[j].out)
    c = a.conditions[k][0]
    later = a.conditions[k + 1:] + b.conditions[k + 1:]
    tried, limit = 0, None
    for env in envs:
        try:
            left, right = true_values(table, [c.left, c.right], env)
            if left != right or left[0] != left[1]:
                continue
            shared = [holds(table, d, taken, env) for d, taken in a.conditions[:k]]
            own = [holds(table, d, taken, env) for d, taken in later]
            if False in shared + own or (limit and None in shared):
                continue
            one, two = true_values(table, a.out, env), true_values(table, b.out, env)
        except (ZeroDivisionError, Irrational):
            continue
        jump = max(max(x[0] - y[1], y[0] - x[1], 0) for x, y in zip(one, two))  # from below
        if jump <= (max(1, *(abs(x[0]) for x in one + two)) * Fraction(100, 2**24) if coarse else SMALL):
            continue
        close = float(jump) / 200 if coarse else None
        sides = [near(table, code, function, paths, n, env, [x for x, _ in want], names, signs, close)
                 for n, want in ((i, one), (j, two))]
        if all(sides):
            found = {"state": {v: str(env[v]) for v in names}, "one side": [shown(x) for x in one],
                     "other side": [shown(x) for x in two],
                     "jump": shown((jump, jump if all(x == y for x, y in one + two) else jump + 1)),
                     "compiled": [y for _, y in sides], "compiled at": [x for x, _ in sides]}
            missing = sorted({f"line {d.line}: {d.text}" for d, _ in a.conditions[:k] + later if undefined(table, d, env)})
            if missing:
                found["undefined there"] = missing
            if None not in shared:
                return found, limit
            limit = found
        tried += 1
        if tried == 200:
            break
    return None, limit


def holds(table, c, taken, env) -> bool | None:
    """False if the comparison is decided the other way at env, True if it is decided this way or a tie. None if it is
    undefined there or has an irrational root."""
    try:
        x, y = true_values(table, [c.left, c.right], env)
    except (ZeroDivisionError, Irrational):
        return None
    if x != y and x[0] <= y[1] and y[0] <= x[1] or x == y and x[0] != x[1]:
        return None  # not separated
    return x == y or ((0 if x < y else 2) in TRUE[c.op]) == taken


def undefined(table, c, env) -> bool:
    """True if a side divides by 0, has the root of a negative number or a power of a number that is not positive at env.
    Irrational roots are rounded."""
    memo: dict = {}
    try:
        numbers(table, [c.left, c.right], {v: float(x) for v, x in env.items()}, memo)
    except NotFinite:
        return True
    return any(table.nodes[i][0] == "pow" and memo[table.nodes[i][1]] <= 0 for i in memo)


def near(table, code, function, paths, n, env, want, names, signs, close=None):
    """An input beside env on path n where the compiled code gives the exact one-sided value up to SMALL. close: up to
    this instead, for code with floats. Then a step is 2^-26 or the gap between floats at that value, if it is larger."""
    rng = random.Random(3)
    moves = [{}] + [{v: s} for v in names for s in (1, -1)]
    moves += [{v: rng.choice((-2, -1, 0, 1, 2)) for v in names} for _ in range(60)]
    step = {v: max(2.0**-26, beside(x, True, "float") - x) for v in names for x in [abs(float(env[v]))]}
    for m in moves:
        x = {v: float(env[v]) + m.get(v, 0) * (2.0**-30 if close is None else step[v]) for v in names}
        if close is not None:
            x = {v: narrow(y) for v, y in x.items()}
        try:
            if allowed(x, signs) and classify(table, paths, x)[0] == [n]:
                y = code.call(function, x)
                if all(abs(p - float(q)) <= (close or SMALL * max(1, abs(float(q)))) for p, q in zip(y, want)):
                    return x, y
        except NotFinite:
            continue
    return None


def meet(original: CFile, function, table, paths, names, signs, envs, fixed=None, writes=None) -> list[dict]:
    """One verdict for every pair of paths, about the states where the first comparison they decide differently is
    defined and a tie, inside the closed conditions of both. Paths shown impossible are left out.

    Where another condition is undefined, only what holds at every limit of states with its outcome is used. So the
    proofs (VERIFIED, DO NOT MEET) cover these limits too, and a jump at one contradicts them. REFUTED is stricter: the
    conditions both paths share must be defined at the witness. A jump seen only at a limit is UNKNOWN, with the state."""
    ring, rows, real = Ring(signs), [], [exact_path(table, p) for p in paths]
    simple = {tuple(e[v] for v in names) for e in envs if all(x * 2**20 % 1 == 0 for x in e.values())}
    points = [{v: Fraction(x) for v, x in zip(names, s)} for s in sorted(simple)]
    random.Random(2).shuffle(points)  # sorted points would put all states of one kind first
    with tempfile.TemporaryDirectory() as tmp:
        code = Compiled(original, [function], [], tmp, (), paths[0].out_names, fixed, writes)
        live = [i for i, p in enumerate(real) if not surfaces.contradiction(ring, named_facts(ring, table, p.conditions))]
        for i in live:
            for j in live[live.index(i) + 1:]:
                a, b = real[i], real[j]
                k = next(n for n, (x, y) in enumerate(zip(a.conditions, b.conditions)) if x != y)
                c = a.conditions[k][0]
                named = named_facts(ring, table, a.conditions[:k] + a.conditions[k + 1:] + b.conditions[k + 1:], True)
                parts, why = [], None
                try:
                    parts = surfaces.surface(ring, table, c.left, c.right)
                    reasons = [surfaces.contradiction(ring, named + part) for part in parts]
                    why = sorted({x for r in reasons for x in r}) if all(reasons) else None
                    reason = ""
                except Unsupported as e:
                    reason = f"the surface is outside the algebra: {e}"
                row = {"paths": (i + 1, j + 1), "surface": f"{place(c.line, c.file)}: {c.text}"}
                found, limit = search(table, code, function, paths, real, i, j, k, points, names, signs)
                if (found or limit) and why:
                    raise AssertionError(f"{row}: shown not to meet, but they do at {found or limit}")
                if why:
                    rows.append({**row, "verdict": "DO NOT MEET", "why": why})
                    continue
                reason = reason or surfaces.agree(ring, table, parts, [f for _, f in named if f], list(zip(a.out, b.out)))
                if (found or limit) and not reason:
                    raise AssertionError(f"{row}: shown equal, but they differ at {found or limit}")
                rows.append({**row, "verdict": "REFUTED", "witness": found} if found else
                            {**row, "verdict": "UNKNOWN", "why": reason, **({"jump at a limit": limit} if limit else {})}
                            if reason else {**row, "verdict": "VERIFIED"})
    return rows


# whole cases and planted faults ------------------------------------------------------------------------------------
def load(base: str, case: dict) -> CFile:
    """The files of a case, which are named relative to base."""
    there = [[os.path.join(base, x) for x in case.get(k, ())] for k in ("sources", "include")]
    return CFile(os.path.join(base, case["file"]), None, case.get("defines", ()), *there, case.get("cflags", ()))


def read(base: str, case: dict):
    """(files, result of extract_paths)"""
    f = load(base, case)
    return f, f.extract_paths(case["function"], case.get("fixed"), case.get("outputs"), case.get("opaque", ()))


def run_case(job) -> dict:
    base, case, samples = job
    signs = {**dict.fromkeys(case.get("positive", []), "pos"), **dict.fromkeys(case.get("nonneg", []), "nonneg")}
    f, result = read(base, case)
    given = result["fixed"], result["outputs"]
    paths, names = result["paths"], result["names"]
    r = test_paths(f, case["function"], f.table, paths, names, signs, samples, *given)
    r["not hit"] = not_hit(f.table, paths, signs, r)
    r["meet"] = meet(f, case["function"], f.table, paths, names, signs, r.pop("envs"), *given)
    r["ties"] = [[" ".join(map(str, k)) or "start", *v] for k, v in r["ties"].items()]
    return {"file": case.get("name", case["file"]), "defines": result["defines"], "cflags": result["cflags"], "fixed": result["fixed"],
            "assumes": result["assumes"], "names": [p.name() for p in paths], **r}


def run_plant(job) -> dict:
    """Read formulas from a changed copy of the C file and test them against the unchanged original."""
    base, case, item, samples = job
    signs = {**dict.fromkeys(case.get("positive", []), "pos"), **dict.fromkeys(case.get("nonneg", []), "nonneg")}
    name = item.get("file", case["file"])  # the source file to change
    with open(os.path.join(base, name)) as f:
        text = plant(f.read(), item)
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, os.path.basename(name)), "w") as f:
            f.write(text)
        absolute = {k: [os.path.join(tmp if x == name else base, os.path.basename(x) if x == name else x)
                        for x in case.get(k, ())] for k in ("sources", "include")}
        main = os.path.join(tmp, os.path.basename(name)) if name == case["file"] else os.path.join(base, case["file"])
        absolute["include"].append(os.path.dirname(os.path.join(base, name)))  # for #include "..." in the copy
        changed, result = read("", {**case, **absolute, "file": main})
    bad = test_paths(load(base, case), case["function"], changed.table, result["paths"], result["names"], signs, samples,
                     result["fixed"], result["outputs"])["bad"]
    kinds = {"values": any("formula" in b for b in bad), "partition": any("all conditions" in b for b in bad),
             "counts": any(": branch counts" in b or ": executed" in b for b in bad)}
    return {"name": item["name"], "caught by": [k for k, v in kinds.items() if v], "first": bad[:1]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("list", nargs="?", default=os.path.join(HERE, "examples", "branches.json"))
    ap.add_argument("-D", action="append", default=[], metavar="NAME[=VALUE]", help="option for gcc, for every case")
    ap.add_argument("--plants", help='planted faults; "case" is the name of a case, by default its file')
    ap.add_argument("--samples", type=int, default=1500)
    ap.add_argument("--out")
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(a.list))
    with open(a.list) as f:
        cases = [{**c, "defines": c.get("defines", []) + a.D} for c in json.load(f)]
    items = []
    if a.plants:
        with open(a.plants) as f:
            items = json.load(f)
    by_name = {c.get("name", c["file"]): c for c in cases}
    with ProcessPoolExecutor(2) as pool:
        planted = pool.map(run_plant, [(base, by_name[i.get("case", i["file"])], i, a.samples) for i in items])
        rows, planted = list(pool.map(run_case, [(base, c, a.samples) for c in cases])), list(planted)
    for r in rows:
        print(f"{r['file']}: {r['inputs']} inputs, {r['skipped']} skipped, {len(r['bad'])} disagreements, "
              f"{r['counts checked']} gcov counts checked")
        if r["defines"]:
            print("  only for the options", *(f"-D {d}" for d in r["defines"]))
        if r["cflags"]:
            print("  only for the options", *r["cflags"])
        v = r["exact view"]
        if v["other path"] or v["undecided"]:
            print(f"  exact view: another path on {v['other path']} inputs, not decided on {v['undecided']}")
        if r["fixed"]:
            print("  only for", *(f"{k} = {v}" for k, v in r["fixed"].items()))
        for x in r["assumes"]:
            print("  only if", " and ".join(x["apart"]), "do not overlap:", x["why"])
        for name, n in zip(r["names"], r["per path"]):
            print(f"  {n:>6}  {name}")
        for key, *n in r["ties"]:
            print(f"  less/equal/greater {n} after {key}")
        for x in r["not hit"]:
            print(f"  not hit: {x['what']}: " + ("impossible: " + "; ".join(x["impossible"]) if x["impossible"]
                                                  else "not shown impossible"))
        print("  meetings:", dict(Counter(m["verdict"] for m in r["meet"])))
        for m in r["meet"]:
            if m["verdict"] != "DO NOT MEET":
                print("   ", m)
        for b in r["bad"][:3]:
            print("  BAD", b)
    for p in planted:
        print(f"{p['name']:<50} " + (", ".join(p["caught by"]) or "MISSED"), p["first"])
    if a.out:
        with open(a.out, "w") as f:
            json.dump({"cases": rows, "plants": planted}, f, indent=1)
            f.write("\n")


if __name__ == "__main__":
    main()

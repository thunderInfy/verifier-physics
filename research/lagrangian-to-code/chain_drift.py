"""MEASUREMENTS of the energy of the chain over long runs of the compiled C, near H = 2 and H = 1. Nothing here is a proof.

    uv run python research/lagrangian-to-code/chain_drift.py                                  the small plan, about a minute
    uv run python research/lagrangian-to-code/chain_drift.py --full --state DIR [--write]     the full plan, can be resumed

THE PROGRAM. The C text of `physverify/chain_c.py` for (n, J, sextic), unchanged, compiled with the flags of the pipeline. Only the
`main` around it is ours: it reads starts as doubles, and writes the state as doubles at the steps we ask for. h = 1/8.
THE ENERGY. H of those doubles in exact rationals (`coupled_chain.energy`), so a change of H has no error of its own.
Unit: u = 2^-53. All changes of H are absolute, not divided by H.

THE STARTS. Each is scaled so that H_0 is a little below 2 or 1, by 2^-40 of it; the exact H_0 is checked. f and all other choices
come from a fixed seed. The shape is scaled to the potential energy f H, the momenta to the rest.
* random:       q and p have independent standard normal entries, f uniform in [0, 1].
* one bond:     one bond has stretch -n a, the n others a each (the walls do not move, so the sum is 0). p = 0. For n = 1 that is q = a.
* one particle: q = 0, one particle has all the momentum.
* one mode:     q and p are both the mode sin(pi k (i + 1) / (n + 1)), one k from 1 to n, f uniform in [0, 1].
* uniform:      all q_i are equal and all p_i are equal, f uniform in [0, 1]. Only the two end bonds are stretched.

THE GROWTH. Fixed before the full run. The run is cut into G equal pieces. For a lag of 1, 2, 4, .. G/8 pieces, take the root mean square of
the change of H over that lag, over all places in the run. The slope of its logarithm against that of the lag is the exponent of this
start: 1/2 for a random walk, 1 for a steady drift. The same estimate on simulated random walks gives the range RW that a random walk
stays in (98 of 100). A set of starts is called "sqrt(j)" if at least 9 of 10 exponents are in RW, "j" if at least 9 of 10 are above
0.85, else "not clear". z = (H_end - H_0) / (sqrt(G) times the root mean square change over one piece) is about a standard normal
number for a random walk, and grows like sqrt(G) with a steady drift.

THE TWO SOURCES. `stopping`: the change of H of the same step from the same doubles, with J rounds, in fixed point with 256 bits after
the point. Without rounding a solved step keeps H, so this is the error of stopping after J rounds. `rounding` is the measured change
minus that.
"""
import argparse
import hashlib
import json
import math
import random
import statistics
import struct
import subprocess
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from pathlib import Path

import coupled_chain as cc
from physverify import chain_c, pipeline

HERE = Path(__file__).resolve().parent
RECORD = HERE / "chain_drift.json"
SLOPE, POT, U, SEED, BITS = "sextic", cc.POTENTIALS["sextic"], cc.U, 20261225, 256
KINDS = ("random", "one bond", "one particle", "one mode", "uniform")
LEVELS, ROUNDS, J_LARGE = (2, 1), (35, 20, 8), 80
BELOW = Fraction(1, 2 ** 40)
CURVE = (8, 12, 16, 20, 24, 28, 32, 35, J_LARGE)
WRONG = {"t_d[i + 1] to t_d[i]": ("(t_d[i] - t_d[i + 1])", "(t_d[i] - t_d[i])"),
         "1/8 to 1/9 in the slope": ("(1.0 / 8.0)", "(1.0 / 9.0)")}

# n: (starts of each kind, log2 of the steps, log2 of G, steps at the beginning that are all looked at)
FULL = {1: (4, 22, 10, 1024), 2: (4, 22, 10, 1024), 3: (4, 22, 10, 1024), 32: (4, 20, 10, 256), 1024: (1, 16, 8, 8)}
SMALL = {1: (1, 14, 8, 64), 2: (1, 14, 8, 64), 3: (1, 14, 8, 64), 32: (1, 12, 8, 16)}
# starts of each kind for one step, tries of the two searches
ONE_STEP = {"full": (200, 3000, 1000), "small": (10, 100, 50)}

MAIN = """#include <stdio.h>
#include <stdlib.h>
#include "step.c"

/* stdin: the number of samples, their steps in rising order (long), then starts. stdout: the states at these steps. */
int main(void) {
    static double z[STATE];
    double par[1] = {0.125};
    long count;
    if (fread(&count, sizeof count, 1, stdin) != 1) return 2;
    long *at = malloc(count * sizeof *at);
    if (!at || fread(at, sizeof *at, count, stdin) != (size_t)count) return 2;
    while (fread(z, sizeof *z, STATE, stdin) == STATE) {
        long k = 0;
        for (long c = 0; c < count; c++) {
            for (; k < at[c]; k++) step(z, par);
            if (fwrite(z, sizeof *z, STATE, stdout) != STATE) return 3;
        }
    }
    return 0;
}
"""


class Exceeded(Exception):
    """A measured change is above a proved bound."""


# ---------------------------------------------------------------- the program

def build(text: str, n: int, folder: Path) -> Path:
    (folder / "step.c").write_text(text)
    (folder / "main.c").write_text(MAIN.replace("STATE", str(2 * n)))
    subprocess.run(["cc", *pipeline.CFLAGS, "-o", str(folder / "main"), str(folder / "main.c"), "-lm"], check=True,
                   capture_output=True, text=True)
    return folder / "main"


def run(exe: Path, n: int, starts: list, at: list[int]) -> list[list[tuple]]:
    """For each start (q, p) the states (q, p) after the steps `at`."""
    data = struct.pack(f"={len(at) + 1}q", len(at), *at) + b"".join(struct.pack(f"={2 * n}d", *q, *p) for q, p in starts)
    out = subprocess.run([str(exe)], input=data, capture_output=True, check=True).stdout
    rows = [(row[:n], row[n:]) for row in struct.iter_unpack(f"={2 * n}d", out)]
    if len(rows) != len(starts) * len(at):
        raise AssertionError("the program did not write every state")
    return [rows[k:k + len(at)] for k in range(0, len(rows), len(at))]


def H(state: tuple) -> Fraction:
    q, p = state
    return cc.energy(POT, p, q)


def hexed(state: tuple) -> list[str]:
    return [x.hex() for part in state for x in part]


def unhexed(row: list[str]) -> tuple:
    n = len(row) // 2
    z = [float.fromhex(x) for x in row]
    return z[:n], z[n:]


# ---------------------------------------------------------------- what is proved (lean/CHAIN_BOUND.md)

def bound(n: int, level: int, J: int) -> float | None:
    """The proved bound of |H' - H| in one step, in u. None where no theorem applies: J = 20 at H = 2, and J = 8."""
    a, b, c = {35: (65 / 16, 1841 / 8, 941 / 16), 20: (65 / 32, 745 / 16, 425 / 32)}.get(J, (0, 0, 0))
    return a + b * math.sqrt(n) + c * math.sqrt(n * (n + 1)) if J == 35 or (J == 20 and level == 1) else None


# ---------------------------------------------------------------- the starts

def scaled(q: list, p: list, share: float, level: int) -> tuple:
    """(q, p) with H a little below the level, a share of it potential."""
    total = level * (1 - float(BELOW))
    if not any(p):
        share = 1.0
    elif not any(q):
        share = 0.0
    q = cc.scaled(POT, q, share * total) if share else [0.0] * len(q)
    p = cc.kinetic(p, (1 - share) * total) if share < 1 else [0.0] * len(p)
    below = level - H((q, p))
    if not 0 < below < 2 * level * BELOW:
        raise AssertionError(f"H_0 is not just below {level}")
    return q, p


def starts(kind: str, n: int, level: int, count: int) -> list[tuple]:
    rng, out = random.Random(f"{SEED} {kind} {n} {level}"), []
    for _ in range(count):
        f, zero = rng.random(), [0.0] * n
        if kind == "random":
            q, p = ([rng.gauss(0, 1) for _ in range(n)] for _ in range(2))
        elif kind == "one bond":
            b = rng.randrange(n + 1)
            q, p = [float(i + 1 if i < b else i - n) for i in range(n)], zero
        elif kind == "one particle":
            i, sign = rng.randrange(n), rng.choice((-1.0, 1.0))
            q, p = zero, [sign if j == i else 0.0 for j in range(n)]
        elif kind == "one mode":
            q = p = cc.mode(n, rng.randint(1, n))
        else:
            q, p = [1.0] * n, [rng.choice((-1.0, 1.0))] * n
        out.append(scaled(q, p, f, level))
    return out


# ---------------------------------------------------------------- the error of stopping

def stopping(state: tuple, wanted: tuple) -> list[float]:
    """H after the step minus H before, in u, for each number of rounds in `wanted` (rising), with BITS bits after the point."""
    one = 1 << BITS
    a1, a2, a3 = (int(Fraction(a) * 8) for a in POT)
    Q, P = ([int(Fraction(x) * one) for x in part] for part in state)
    r = cc.stretch(Q)
    r2 = [x * x >> BITS for x in r]

    def whole(q: list, p: list) -> Fraction:
        s2 = [x * x for x in cc.stretch(q)]
        return (Fraction(sum(x * x for x in p), 2) + Fraction(POT[0]) * sum(s2)) / one ** 2 \
            + Fraction(POT[1]) * Fraction(sum(x * x for x in s2), one ** 4) + Fraction(POT[2]) * Fraction(sum(x ** 3 for x in s2), one ** 6)
    before, m, out = whole(Q, P), P, []
    for k in range(1, wanted[-1] + 1):
        D = []
        for x, xx, y in zip(r, r2, cc.stretch([a + (b >> 3) for a, b in zip(Q, m)])):
            yy = y * y >> BITS
            D.append((x + y) * ((a1 << BITS) + a2 * (xx + yy) + a3 * ((xx * (xx + yy) + yy * yy) >> BITS)) >> BITS + 3)
        m = [a - (b - c >> 4) for a, b, c in zip(P, D, D[1:])]
        if k in wanted:
            after = whole([a + (b >> 3) for a, b in zip(Q, m)], [2 * b - a for a, b in zip(P, m)])
            out.append(float((after - before) / U))
    return out


# ---------------------------------------------------------------- how it grows

def fit(xs: list[float], ys: list[float]) -> float:
    return statistics.linear_regression(xs, ys).slope


def growth(H_at: list[float]) -> tuple[float, float]:
    """(exponent, z) of the values of H at G + 1 equally spaced steps."""
    G = len(H_at) - 1
    lags = [1 << k for k in range(G.bit_length() - 3)]
    rms = [math.sqrt(statistics.fmean((b - a) ** 2 for a, b in zip(H_at, H_at[lag:]))) for lag in lags]
    if min(rms) == 0:
        return math.nan, math.nan
    return fit([math.log(x) for x in lags], [math.log(x) for x in rms]), (H_at[-1] - H_at[0]) / (rms[0] * math.sqrt(G))


def random_walk_range(G: int, count: int = 1000) -> list[float]:
    """1 % and 99 % of the exponent of simulated random walks with G normal steps."""
    rng, out = random.Random(f"{SEED} walk {G}"), []
    for _ in range(count):
        walk = [0.0]
        for _ in range(G):
            walk.append(walk[-1] + rng.gauss(0, 1))
        out.append(growth(walk)[0])
    out.sort()
    return [out[count // 100], out[-1 - count // 100]]


def verdict(exponents: list[float], walk: list[float]) -> str:
    enough = 0.9 * len(exponents)
    if sum(walk[0] <= x <= walk[1] for x in exponents) >= enough:
        return "sqrt(j)"
    return "j" if sum(x > 0.85 for x in exponents) >= enough else "not clear"


# ---------------------------------------------------------------- one case: a long run from each start

def sampled(T: int, G: int, first: int) -> list[int]:
    """0 .. first, each power of 2 with the 16 steps after it, each of the G pieces with the step after it."""
    at = {*range(first + 1), *(min(2 ** k + i, T) for k in range(T.bit_length()) for i in range(17))}
    return sorted(at | {k * (T // G) + i for k in range(G) for i in (0, 1)} | {T})


def follow(exe: Path, case: tuple, kind: str, index: int, start: tuple, shape: tuple) -> dict:
    """One long run. Raises `Exceeded` if a change is above the proved bound."""
    (n, level, J), (logT, logG, first) = case, shape
    T, G = 2 ** logT, 2 ** logG
    at = sampled(T, G, first)
    states = dict(zip(at, run(exe, n, [start], at)[0]))
    H0, limit = H(start), bound(*case)
    change = {j: float((H(s) - H0) / U) for j, s in states.items()}         # exact differences, rounded once
    single = {j: change[j + 1] - change[j] for j in at if j + 1 in change}
    worst = max(single, key=lambda j: abs(single[j]))
    ratio = max(abs(x) / j for j, x in change.items() if j)
    if limit is not None and (abs(single[worst]) > limit or ratio > limit):
        raise Exceeded(json.dumps({"case": case, "kind": kind, "index": index, "bound_in_u": limit, "one_step": single[worst],
                                   "at": worst, "per_step": ratio, "start": hexed(start), "state": hexed(states[worst])}))
    looked = [j for j in single if j < min(first, 64) or j & (j - 1) == 0 or j % (8 * T // G) == 0] + [worst]
    stop = {j: stopping(states[j], (J,))[0] for j in looked}
    top = max(stop, key=lambda j: abs(stop[j]))
    exponent, z = growth([change[k * (T // G)] for k in range(G + 1)])
    return {"kind": kind, "index": index, "below": float(level - H0), "one_step": single[worst], "at": worst,
            "one_step_stopping": stop[worst], "stopping": stop[top],
            "rounding": max((single[j] - stop[j] for j in looked), key=abs), "per_step": ratio,
            "largest": max(change.values(), key=abs), "exponent": exponent, "z": z,
            **({"start": hexed(start)} if n <= 3 else {}), "drift": [change[2 ** k] for k in range(logT + 1)]}


def long_run(case: tuple, plan: dict) -> dict:
    n, level, J = case
    count, *shape = plan[n]
    with tempfile.TemporaryDirectory() as tmp:
        exe = build(chain_c.chain(n, J, SLOPE), n, Path(tmp))
        rows = [follow(exe, case, kind, k, s, shape) for kind in KINDS for k, s in enumerate(starts(kind, n, level, count))]
    return {"case": case, "steps": 2 ** shape[0], "pieces": 2 ** shape[1], "bound": bound(*case), "rows": rows}


# ---------------------------------------------------------------- one step from many starts, and the searches

def one_step(case: tuple, mode: str) -> dict:
    n, level, J = case
    count, low_tries, stop_tries = ONE_STEP[mode]
    limit, rng = bound(*case), random.Random(f"{SEED} search {case}")
    with tempfile.TemporaryDirectory() as tmp:
        exe = build(chain_c.chain(n, J, SLOPE), n, Path(tmp))

        def changes(states: list) -> list[float]:
            out = [float((H(new[0]) - H(s)) / U) for s, new in zip(states, run(exe, n, states, [1]))]
            for s, x in zip(states, out):
                if limit is not None and abs(x) > limit:
                    raise Exceeded(json.dumps({"case": case, "bound_in_u": limit, "one_step": x, "start": hexed(s)}))
            return out
        kinds, every = {}, []
        for kind in KINDS:
            states = starts(kind, n, level, count)
            found, stop = changes(states), [stopping(s, CURVE) for s in states]
            here = [x[CURVE.index(J)] for x in stop]
            kinds[kind] = {"change": max(found, key=abs), "stopping": max(here, key=abs),
                           "rounding": max((a - b for a, b in zip(found, here)), key=abs)}
            every += zip(states, found, stop)
        curve = [max(abs(x[2][k]) for x in every) for k in range(len(CURVE))]
        # the low bits of the start with the largest change, moved to make it larger
        best, _, _ = max(every, key=lambda x: abs(x[1]))
        value = changes([best])[0]
        for _ in range(low_tries // 50):
            tries = []
            for _ in range(50):
                z = [*best[0], *best[1]]
                i = rng.randrange(2 * n)
                z[i] += rng.randint(-1000, 1000) * math.ulp(z[i])
                new = z[:n], z[n:]
                if H(new) < level:
                    tries.append(new)
            for s, x in zip(tries, changes(tries)):
                if abs(x) > abs(value):
                    best, value = s, x
        # the start with the largest stopping error, moved on the surface H = level to make it larger
        bad, _, first = max(every, key=lambda x: abs(x[2][CURVE.index(J)]))
        stop = first[CURVE.index(J)]
        for _ in range(stop_tries):
            size = 2.0 ** -rng.uniform(1, 12)
            i, z = rng.randrange(2 * n), [*bad[0], *bad[1]]
            z = [x + size * rng.gauss(0, 1) * (rng.random() < 0.3 or i == k) for k, x in enumerate(z)]
            kin, pot = sum(x * x for x in z[n:]) / 2, cc.potential(POT, cc.stretch(z[:n]))
            new = scaled(z[:n], z[n:], pot / (kin + pot), level)
            x = stopping(new, (J,))[0]
            if abs(x) > abs(stop):
                bad, stop = new, x
        at_bad = changes([bad])[0]
    return {"case": case, "count": count, "bound": limit, "kinds": kinds, "curve": curve,
            "searched": {"change": value, "stopping": stopping(best, (J,))[0], "start": hexed(best)},
            "searched_stopping": {"stopping": stop, "change": at_bad, "start": hexed(bad),
                                  "curve": stopping(bad, CURVE)}}


def wrong_programs(n: int, level: int, J: int = 35) -> dict:
    """MUST BE LARGE: one step of changed C texts, the least and the largest change over 5 starts of each kind but "one bond".
    Those are at rest, and the first wrong program has no force, so nothing would move."""
    states, out = [s for kind in KINDS if kind != "one bond" for s in starts(kind, n, level, 5)], {}
    for what, (old, new) in WRONG.items():
        text = chain_c.chain(n, J, SLOPE)
        if old not in text:
            raise AssertionError(f"{what}: nothing to change")
        with tempfile.TemporaryDirectory() as tmp:
            exe = build(text.replace(old, new), n, Path(tmp))
            found = [abs(float((H(x[0]) - H(s)) / U)) for s, x in zip(states, run(exe, n, states, [1]))]
        out[what] = {"least": min(found), "largest": max(found)}
    return {"case": (n, level, J), "changes": out}


# ---------------------------------------------------------------- the plan, the state on disk, the record

def jobs(mode: str) -> dict:
    """name: (function, arguments), the longest first."""
    plan = FULL if mode == "full" else SMALL
    cases = [(n, level, J) for n in sorted(plan, reverse=True) for level in LEVELS for J in ROUNDS]
    return {**{f"long {c}": (long_run, (c, plan)) for c in cases},
            **{f"one {c}": (one_step, (c, mode)) for c in cases if c[0] <= 32},
            **{f"wrong {n} {level}": (wrong_programs, (n, level)) for n in plan for level in LEVELS if n <= 32}}


def texts() -> dict:
    return {f"{n} {J}": hashlib.sha256(chain_c.chain(n, J, SLOPE).encode()).hexdigest() for n in FULL for J in ROUNDS}


def sources() -> dict:
    """What the numbers depend on. The C texts stand for the printer."""
    return {"files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (Path(__file__).resolve(), HERE / "coupled_chain.py")},
            "texts": texts(), "flags": pipeline.CFLAGS}


def timed(call, args: tuple) -> dict:
    began = time.time()
    return {**call(*args), "seconds": round(time.time() - began, 1)}


def perform(mode: str, state: Path | None, workers: int) -> dict:
    """All jobs. With a state directory, a job that is done for these sources is not done again."""
    done, stamp = {}, hashlib.sha256(json.dumps(sources()).encode()).hexdigest()[:12]
    todo = jobs(mode)

    def place(name: str) -> Path:
        return state / f"{stamp}-{mode}-{name.replace(' ', '').replace(',', '_')}.json"
    if state:
        state.mkdir(parents=True, exist_ok=True)
        done = {name: json.loads(place(name).read_text()) for name in todo if place(name).exists()}
        print(f"{len(done)} of {len(todo)} jobs were done before", flush=True)
    with ProcessPoolExecutor(workers) as pool:
        running = {pool.submit(timed, *todo[name]): name for name in todo if name not in done}
        for job in as_completed(running):
            name = running[job]
            try:
                done[name] = json.loads(json.dumps(job.result()))
            except Exceeded as e:
                pool.shutdown(wait=False, cancel_futures=True)
                (state or Path(tempfile.gettempdir())).joinpath("EXCEEDED.json").write_text(str(e))
                raise
            if state:
                place(name).with_suffix(".part").write_text(json.dumps(done[name]))
                place(name).with_suffix(".part").rename(place(name))
            print(f"{done[name]['seconds']:7.1f} s  {name}", flush=True)
    return {name: done[name] for name in todo}


def summary(found: dict) -> list[dict]:
    """One row for each long case."""
    out, walks = [], {}
    for name, c in found.items():
        if not name.startswith("long"):
            continue
        walk = walks.setdefault(c["pieces"], random_walk_range(c["pieces"]))
        rows, n = c["rows"], c["case"][0]
        single = found.get(f"one {tuple(c['case'])}")
        changes = [abs(r["one_step"]) for r in rows] + ([abs(x["change"]) for x in single["kinds"].values()] if single else [])
        more = [abs(single[k]["change"]) for k in ("searched", "searched_stopping")] if single else []
        stops = [abs(r["stopping"]) for r in rows] + ([abs(x["stopping"]) for x in single["kinds"].values()] if single else [])
        rounds = [abs(r["rounding"]) for r in rows] + ([abs(x["rounding"]) for x in single["kinds"].values()] if single else [])
        exponents, limit = sorted(r["exponent"] for r in rows), c["bound"]
        pooled = [math.sqrt(statistics.fmean(r["drift"][k] ** 2 for r in rows)) for k in range(len(rows[0]["drift"]))]
        out.append({
            "case": c["case"], "starts": len(rows), "steps": c["steps"], "one_step": max(changes), "searched": max(more, default=None),
            "stopping": max(stops), "searched_stopping": abs(single["searched_stopping"]["stopping"]) if single else None,
            "rounding": max(rounds), "largest": max((r["largest"] for r in rows), key=abs),
            "end": sorted(r["drift"][-1] for r in rows),
            "exponent": [exponents[0], statistics.median(exponents), exponents[-1]], "walk": walk, "growth": verdict(exponents, walk),
            "above_0.85": sum(x > 0.85 for x in exponents), "in_walk": sum(walk[0] <= x <= walk[1] for x in exponents),
            "pooled_exponent": fit(list(range(6, len(pooled))), [math.log2(x) for x in pooled[6:]]),
            "largest_z": max(abs(r["z"]) for r in rows), "rms_z": math.sqrt(statistics.fmean(r["z"] ** 2 for r in rows)),
            "ratio_one_step": max(changes + more) / limit if limit else None,
            "ratio_run": max(r["per_step"] for r in rows) / limit if limit else None,
            "ratio_end": max(abs(r["drift"][-1]) for r in rows) / c["steps"] / limit if limit else None,
            "bound": limit, "n": n})
    return out


def show(found: dict, rows: list[dict]) -> None:
    print("\n   n H   J | one step, searched | rounding | stopping, searched | largest |H_j - H_0|, steps | exponent least median largest,"
          " all starts | z rms max | growth | bound, ratio one step, ratio j steps, at the end")
    for r in rows:
        n, level, J = r["case"]
        f = [" - " if r[k] is None else f"{r[k]:.3g}" for k in ("searched", "searched_stopping", "bound", "ratio_one_step", "ratio_run",
                                                              "ratio_end")]
        print(f"{n:4} {level} {J:3} | {r['one_step']:.4g} {f[0]} | {r['rounding']:.4g} | {r['stopping']:.3g} {f[1]} | {abs(r['largest']):.4g} "
              f"{r['steps']} | {' '.join(f'{x:.2f}' for x in r['exponent'])}, {r['pooled_exponent']:.2f} | {r['rms_z']:.1f} "
              f"{r['largest_z']:.1f} | {r['growth']} ({r['in_walk']} in, {r['above_0.85']} above, of {r['starts']}) | {' '.join(f[2:])}")
    print("\nMUST BE LARGE, one step of a changed program, least and largest, in u:")
    for name, c in found.items():
        if name.startswith("wrong"):
            print(name, {k: (f"{x['least']:.2e}", f"{x['largest']:.2e}") for k, x in c["changes"].items()})
    print(f"\nLargest stopping error in u over the starts for one step, rounds {CURVE}:")
    for name, c in found.items():
        if name.startswith("one") and c["case"][2] == 35:
            print(name, " ".join(f"{x:.1e}" for x in c["curve"]))


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(v) for v in value]
    return float(f"{value:.6g}") if isinstance(value, float) else value


def compact(value, depth: int = 4) -> str:
    """JSON with one line for each item of the first `depth` levels, numbers with 6 digits."""
    if depth == 0 or not isinstance(value, (dict, list)) or not value:
        return json.dumps(rounded(value))
    if isinstance(value, dict):
        return "{\n" + ",\n".join(f"{json.dumps(k)}: {compact(v, depth - 1)}" for k, v in value.items()) + "\n}"
    return "[\n" + ",\n".join(compact(v, depth - 1) for v in value) + "\n]"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--full", action="store_true", help="the full plan (the default is the small one)")
    ap.add_argument("--state", type=Path, help="directory for finished jobs, to resume")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--write", action="store_true", help="record both plans in chain_drift.json (needs --full)")
    a = ap.parse_args()
    if a.write and not a.full:
        ap.error("--write needs --full")
    began, before = time.time(), sources()
    small = perform("small", a.state, a.jobs)
    found = perform("full", a.state, a.jobs) if a.full else small
    rows = summary(found)
    show(found, rows)
    print(f"\n{time.time() - began:.0f} s")
    if before != sources():
        raise SystemExit("a source changed during the run")
    if a.write:
        RECORD.write_text(compact({
            "what": "MEASURED, in u = 2^-53; see chain_drift.py", "sources": before, "compiler": pipeline.compiler(), "seed": SEED,
            "curve_rounds": CURVE, "summary": rows, "small": small, "full": found}) + "\n")


if __name__ == "__main__":
    main()

"""MEASUREMENTS of the last rounds of the iteration in the compiled chain, and of what they do to the energy. Nothing here is a proof.

    uv run python research/lagrangian-to-code/chain_iterates.py                                  the small plan, about a minute
    uv run python research/lagrangian-to-code/chain_iterates.py --full --state DIR [--write]     the full plan, can be resumed

THE QUESTION. In long runs H drifts like j, up for J = 20 and down for J = 35 (`CHAIN_DRIFT.md`). Is the cause that the fixed-point
iteration never settles in doubles, but alternates between two values, so that the parity of J picks one? That round-off in an implicit
Runge-Kutta method can make H drift like j, and that the way the iteration is stopped is one cause, is KNOWN: Hairer, McLachlan and
Razakarivony, "Achieving Brouwer's law with implicit Runge-Kutta methods", BIT 48 (2008).

Potential, h = 1/8, starts, seed, levels (H just below 2 and 1), exact energy, exponent and `verdict` are those of `chain_drift.py`.
J = 20 at H = 2 is OUTSIDE what is proved (`lean/CHAIN_BOUND.md`). Unit: u = 2^-53. The iterate is `t_m`, the midpoint momentum;
round 0 is t_m = p. Starts that are mirror images of an earlier one (all signs changed, or the chain read from the other end) give the
same run with the signs or the order changed. They are left out, so that the errors below do not count a run twice.

THE PROGRAMS are the text of `physverify/chain_c.py` with small text replacements (`changed`), compiled with the flags of the pipeline:
* rounds: the number of rounds is a variable, so it can change from step to step.
* record: the same, and t_m is stored after each round.
* rule:   the same, with the rule of 2008. D(k) = max over the particles of |t_m of round k - t_m of round k-1|, calculated in doubles.
          Stop at the first k with D(k) = 0, or k >= 2 and D(k) >= D(k-1). Then t_m of round k-1 goes into q AND into p. After 80 rounds
          without a stop ("cap") t_m of round 80 is used. Our step has one stage and t_m is all that is iterated: the new position is
          q + h t_m, so its increment is h times that of t_m, and D over both would be the same number. In the paper the update uses
          f(Y(k-1)). Read literally that is t_m of round k-1 for q, but of round k for p. We use round k-1 for both, so that q and p get
          the same midpoint momentum. The two readings are the same when D(k) = 0. We have no compensated summation; they do.
CHECKED FIRST (`same_bits`): with a fixed J = 20, 21, 35, 36 (and the rule switched off) each changed program gives the same bits as the
unchanged text after every one of 10^4 steps (n = 32: 10^3; n = 1024: 50), from all starts.

(a) THE LAST ROUNDS. At sampled steps of the orbits of J = 20 and J = 35 the iteration runs on to round 80. A round is a function of the
whole vector t_m, so if the vector of round 80 is bitwise that of an earlier round 80 - P (least P), it repeats for ever with period P.
"fixed" is P = 1. No such P: "not settled". The period of one particle is the least divisor of P with which its t_m repeats. If the
vector is not settled, a particle has the least period d <= 20 seen over rounds 40 to 80, else it is "not settled". "From" is the first
round from which this holds up to round 80. The gap of a cycle is (largest - least t_m of one particle over the last period), as a number
of doubles (1 = neighbours) and in u.

(b) ONE STEP FROM THE SAME STATE. Along the orbit of J, every step is taken with J and with J + 1 from the same doubles. Changes of H are
calculated with 113 bits (`__float128`), and their sum over the run is compared with the exact rational H_end - H_0. `same`: steps where
both give the same doubles, `differ`: the others. For each group the count, the mean change for J and for J + 1, and the share of the
total change of the orbit. Standard errors: the run is cut into blocks of 1024 steps; for a mean S/N over blocks with sums S_b and counts
N_b it is sqrt(B/(B-1) sum (S_b - (S/N) N_b)^2) / N, over all blocks of all starts. The same with blocks of 4096 shows if 1024 is enough.
Since every step is taken, the mean for J IS the drift rate over this window. We compare it with the rate of the longer run in (c).

(c) FOUR RULES from the same starts: J even, J odd (20, 21 and 36, 35), J or J + 1 drawn at random in each step (splitmix64, fixed seed for
each start), and the rule of 2008. Rate = (H_end - H_0) / steps.

PREDICTIONS AND RULES, written before the full run.
P1. If the alternation causes the drift, random parity mostly removes the linear part.
    (i) |mean rate over the starts| is at most 1/5 of the smaller of |mean rate| for the two fixed parities.
    (ii) few exponents, at most 1 in 4 starts, are above 0.85.
    P1 HOLDS if both are true, FAILS if both are false, else NOT CLEAR.
    P1 is weak alone: if one parity drifts by +a and the other by -a for whatever reason, a mix gives about 0. So we also compare the
    random rate with the plain average of the two fixed rates: they AGREE if the mean over the starts of (random - average) is at most
    2 standard errors from 0. The standard error is that of the mean over the starts.
P2, sharper. (i) In the steps where J and J + 1 agree, the mean change of H is within 2 standard errors (blocks of 1024) of 0.
    (ii) The steps where they differ carry at least 80 % of the total.
    P2 HOLDS if both are true, FAILS if both are false, else NOT CLEAR. It is also NOT CLEAR if the total is within 5 standard errors of 0.
    With 16 cases, about one false "(i) is not true" is expected from chance alone.
P3. The rule of 2008: no prediction. It stops at an iterate that depends on the state, and we do not have the compensated summation.
"""
import argparse
import hashlib
import json
import math
import statistics
import struct
import subprocess
import tempfile
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import chain_drift as cd
from physverify import chain_c, pipeline

HERE = Path(__file__).resolve().parent
RECORD = HERE / "chain_iterates.json"
CAP, PAIRS, LEVELS, FIXED = 80, (20, 35), cd.LEVELS, (20, 21, 35, 36)
RULES = {"20": (20, 0), "21": (21, 0), "20 or 21": (20, 1), "36": (36, 0), "35": (35, 0), "35 or 36": (35, 1), "2008": (CAP, 2)}
BLOCK = 1024
BINS = 96                       # final D of the rule: bin 0 is D = 0, bin 1 all others below 2^-38 u, bin b 2^(b-40) <= D/u < 2^(b-39)

# n: (starts of each kind, (a) log2 steps, samples; (b) log2 steps; (c) log2 steps, log2 pieces). None: not done.
FULL = {1: (4, 16, 512, 19, 22, 10), 2: (4, 16, 512, 19, 22, 10), 3: (4, 16, 512, 19, 22, 10), 32: (2, 14, 256, 17, 20, 10),
        1024: (1, 10, 32, None, None, None)}
SMALL = {1: (1, 10, 32, 13, 14, 8), 2: (1, 10, 32, 13, 14, 8), 3: (1, 10, 32, 13, 14, 8), 32: (1, 8, 8, 12, 12, 8)}
CHECK = {1: 10 ** 4, 2: 10 ** 4, 3: 10 ** 4, 32: 10 ** 3, 1024: 50}


# ---------------------------------------------------------------- the changed texts

def replaced(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise AssertionError(f"{old!r} is in the text {text.count(old)} times")
    return text.replace(old, new)


def changed(n: int, what: str) -> str:
    """The text for `what`: rounds, record or rule."""
    text = chain_c.chain(n, CAP, cd.SLOPE)
    head, top, end = "static inline void step(", f"    for (int j = 0; j < {CAP}; j++) {{\n", "\n    }\n"
    each = f"for (int i = 0; i < {n}; i++)"
    text = replaced(text, top, top.replace(str(CAP), "rounds"))
    top = top.replace(str(CAP), "rounds")
    if what == "rounds":
        return replaced(text, head, f"static int rounds;\n\n{head}")
    if what == "record":
        text = replaced(text, head, f"static int rounds;\nstatic double seen[{CAP + 1}][{n}];\n\n{head}")
        text = replaced(text, top, f"    {each} seen[0][i] = t_m[i];\n{top}")
        return replaced(text, end, f"\n        {each} seen[j + 1][i] = t_m[i];{end}")
    if what != "rule":
        raise ValueError(what)
    text = replaced(text, head, f"static int rounds, rule, used, capped;\nstatic double size;\n\n{head}")
    text = replaced(text, top, f"    double t_o[{n}], before = 0.0;\n    capped = rule;\n{top}        {each} t_o[i] = t_m[i];\n")
    return replaced(text, end, f"""
        if (rule) {{
            double D = 0.0;
            {each} if (fabs(t_m[i] - t_o[i]) > D) D = fabs(t_m[i] - t_o[i]);
            used = j + 1;
            size = D;
            if (D == 0.0 || (j > 0 && D >= before)) {{
                {each} t_m[i] = t_o[i];
                capped = 0;
                break;
            }}
            before = D;
        }}{end}""")


# ---------------------------------------------------------------- the programs around them

START = """#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "step.c"

#define GET(x, count) (fread(x, sizeof *(x), count, stdin) == (size_t)(count))
#define PUT(x, count) if (fwrite(x, sizeof *(x), count, stdout) != (size_t)(count)) return 3
static const double par[1] = {0.125};
"""

# stdin: J, kind (0 fixed, 1 random parity, 2 the rule), the number of samples, their steps; then for each start a seed and the state.
# stdout: for each start the states at the samples; for the rule also the counts of the rounds k, the cap, the counts of D, the largest D.
LONG = START + """
int main(void) {
    static double z[STATE];
    int64_t head[3];
    uint64_t seed;
    if (!GET(head, 3)) return 2;
    int64_t *at = malloc(head[2] * sizeof *at);
    if (!at || !GET(at, head[2])) return 2;
    while (GET(&seed, 1)) {
        int64_t k = 0, stats[CAP + 2 + BINS] = {0};
        double top = 0.0;
        if (!GET(z, STATE)) return 2;
        for (int64_t c = 0; c < head[2]; c++) {
            for (; k < at[c]; k++) {
                rounds = head[0];
                if (head[1] == 1) {
                    uint64_t x = seed += 0x9e3779b97f4a7c15u;
                    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9u;
                    x = (x ^ (x >> 27)) * 0x94d049bb133111ebu;
                    rounds += (int)((x ^ (x >> 31)) >> 63);
                }
                RULE
                step(z, par);
                COUNT
            }
            PUT(z, STATE);
        }
        STATS
    }
    return 0;
}
"""
COUNTING = {"RULE": "rule = head[1] == 2;",
            "COUNT": """if (rule) {
                    int b = size == 0.0 ? 0 : ilogb(size) + 53 + 40;
                    if (size != 0.0 && b < 1) b = 1;
                    if (b >= BINS) return 4;
                    stats[used]++;
                    stats[CAP + 1] += capped;
                    stats[CAP + 2 + b]++;
                    if (size > top) top = size;
                }""",
            "STATS": "PUT(stats, CAP + 2 + BINS); PUT(&top, 1);"}

# stdin: states. stdout: t_m after round 0 .. CAP for each.
SEEN = START + """
int main(void) {
    static double z[STATE];
    rounds = CAP;
    while (GET(z, STATE)) { step(z, par); PUT(&seen[0][0], (CAP + 1) * STATE / 2); }
    return 0;
}
"""

# stdin: J, the number of blocks, the steps in a block, then starts. stdout, for each start: for each block (steps where J and J+1 agree,
# sum of the change of H there, where they differ for J, and for J+1) in u; then the last state.
BOTH = START + """
typedef __float128 quad;
static quad V(quad r) { quad s = r * r; return s * (0.5 + s * (0.25 + s * 0.125)); }
static quad energy(const double *z) {
    const int n = STATE / 2;
    quad e = V(z[0]) + V(z[n - 1]);
    for (int i = 1; i < n; i++) e += V((quad)z[i] - z[i - 1]);
    for (int i = n; i < 2 * n; i++) e += (quad)z[i] * z[i] * 0.5;
    return e;
}
int main(void) {
    static double z[STATE], other[STATE];
    const double unit = 0x1p53;
    int64_t head[3];
    if (!GET(head, 3)) return 2;
    while (GET(z, STATE)) {
        quad e = energy(z);
        for (int64_t b = 0; b < head[1]; b++) {
            double out[4];
            int64_t same = 0;
            quad sum[3] = {0};
            for (int64_t k = 0; k < head[2]; k++) {
                memcpy(other, z, sizeof z);
                rounds = head[0];
                step(z, par);
                rounds = head[0] + 1;
                step(other, par);
                quad f = energy(z);
                if (memcmp(z, other, sizeof z) == 0) { same++; sum[0] += f - e; }
                else { sum[1] += f - e; sum[2] += energy(other) - e; }
                e = f;
            }
            out[0] = same;
            for (int i = 0; i < 3; i++) out[i + 1] = sum[i] * unit;
            PUT(out, 4);
        }
        PUT(z, STATE);
    }
    return 0;
}
"""


def build(what: str, main: str, n: int, folder: Path) -> Path:
    """The changed text `what` with one of the programs above around it. `folder` is made."""
    for name, code in COUNTING.items():
        main = main.replace(name, code if what == "rule" else "") if main is not SEEN and main is not BOTH else main
    main = main.replace("STATE", str(2 * n)).replace("CAP", str(CAP)).replace("BINS", str(BINS))
    folder.mkdir()
    (folder / "step.c").write_text(changed(n, what))
    (folder / "main.c").write_text(main)
    subprocess.run(["cc", *pipeline.CFLAGS, "-o", str(folder / "main"), str(folder / "main.c"), "-lm"], check=True, capture_output=True)
    return folder / "main"


def flat(states: list) -> bytes:
    return b"".join(struct.pack(f"={2 * len(q)}d", *q, *p) for q, p in states)


def call(exe: Path, data: bytes) -> bytes:
    return subprocess.run([str(exe)], input=data, capture_output=True, check=True).stdout


def split(n: int, data: bytes) -> list[tuple]:
    return [(row[:n], row[n:]) for row in struct.iter_unpack(f"={2 * n}d", data)]


def long_runs(exe: Path, n: int, rule: tuple, states: list, seeds: list[int], at: list[int]) -> list[tuple]:
    """For each start: the states at the steps `at`, and the counts of the rule (None for the other rules)."""
    data = struct.pack(f"=3q{len(at)}q", *rule, len(at), *at) + b"".join(struct.pack("=Q", s) + flat([x]) for s, x in zip(seeds, states))
    out, body, tail = call(exe, data), 16 * n * len(at), 8 * (CAP + 3 + BINS) if rule[1] == 2 else 0
    if len(out) != len(states) * (body + tail):
        raise AssertionError("the program did not write every state")
    parts = [out[k:k + body + tail] for k in range(0, len(out), body + tail)]
    return [(split(n, x[:body]), struct.unpack(f"={CAP + 2 + BINS}qd", x[body:]) if tail else None) for x in parts]


# ---------------------------------------------------------------- the starts, without mirror images

def distinct(n: int, level: int, count: int) -> list[tuple]:
    """(kind, index, start) of `chain_drift.starts`, without the mirror images of an earlier one."""
    out, met = [], set()
    for kind in cd.KINDS:
        for k, (q, p) in enumerate(cd.starts(kind, n, level, count)):
            forms = {(tuple(s * x for x in q[::d]), tuple(s * x for x in p[::d])) for s in (1, -1) for d in (1, -1)}
            if not forms & met:
                out.append((kind, k, (q, p)))
            met |= forms
    return out


def seed(*what) -> int:
    return int.from_bytes(hashlib.sha256(f"{cd.SEED} parity {what}".encode()).digest()[:8], "little")


# ---------------------------------------------------------------- the check that comes first

def same_bits(n: int, steps: int) -> dict:
    """Raises if a changed program gives another double than the unchanged text, after any step, from any start."""
    states = [s for level in LEVELS for _, _, s in distinct(n, level, 4 if n <= 32 else 1)]
    at, compared = list(range(1, steps + 1)), 0
    with tempfile.TemporaryDirectory() as tmp:
        plain = {}
        exes = {what: build(what, LONG, n, Path(tmp) / what) for what in ("rounds", "record", "rule")}
        for J in FIXED:
            (Path(tmp) / str(J)).mkdir()
            plain[J] = cd.build(chain_c.chain(n, J, cd.SLOPE), n, Path(tmp) / str(J))
            head, tail = struct.pack(f"={len(at) + 1}q", len(at), *at), struct.pack(f"=3q{len(at)}q", J, 0, len(at), *at)
            for s in states:
                want = call(plain[J], head + flat([s]))
                for what, exe in exes.items():
                    # the program of the rule also writes its counts, all 0 here
                    got = call(exe, tail + bytes(8) + flat([s]))
                    if len(want) != 16 * n * steps or got[:len(want)] != want or any(got[len(want):]):
                        raise AssertionError(f"{what}, n = {n}, J = {J}: not the bits of the unchanged text")
                    compared += 1
    return {"case": [n], "steps": steps, "starts": len(states), "J": FIXED, "programs": list(exes), "runs_compared": compared,
            "same": True}


# ---------------------------------------------------------------- (a) the last rounds

def order(bits: int) -> int:
    """The place of a double among all doubles, from its bits read as a signed integer."""
    return bits if bits >= 0 else -(bits + (1 << 63))


def least_from(col: tuple, d: int) -> int:
    """The first round from which col repeats with period d up to its end."""
    k = len(col) - d
    while k > 0 and col[k - 1] == col[k - 1 + d]:
        k -= 1
    return k


def classify(rows: list[tuple]) -> tuple[tuple, list[tuple]]:
    """From the bits of t_m after each round: (period or None, from) of the vector, and for each particle."""
    last = len(rows) - 1
    P = next((d for d in range(1, last + 1) if rows[last - d] == rows[last]), None)
    whole, each = (P, least_from(rows, P) if P else None), []
    for col in zip(*rows):
        if P:
            d = next(d for d in range(1, P + 1) if P % d == 0 and col[last - P:last - d + 1] == col[last - P + d:])
        else:
            d = next((d for d in range(1, last // 4 + 1) if col[last // 2:last - d + 1] == col[last // 2 + d:]), None)
        each.append((d, least_from(col, d) if d else None))
    return whole, each


def spread(values: list) -> list | None:
    """Least, median, 99 %, largest."""
    values = sorted(values)
    return [values[0], values[len(values) // 2], values[len(values) * 99 // 100], values[-1]] if values else None


def last_rounds(n: int, level: int, J: int, count: int, logT: int, samples: int) -> dict:
    T, whole, each, gaps, froms = 2 ** logT, Counter(), Counter(), [], {"whole": [], "particle": []}
    at, neighbours = [k * (T // samples) for k in range(samples)], 0
    with tempfile.TemporaryDirectory() as tmp:
        orbit, seen = build("rounds", LONG, n, Path(tmp) / "orbit"), build("record", SEEN, n, Path(tmp) / "seen")
        every, kinds = distinct(n, level, count), {}
        for kind, _, start in every:
            states, _ = long_runs(orbit, n, (J, 0), [start], [0], at)[0]
            out, size, here = call(seen, flat(states)), 8 * n * (CAP + 1), kinds.setdefault(kind, Counter())
            for k in range(0, len(out), size):
                rows = list(struct.iter_unpack(f"={n}q", out[k:k + size]))
                (P, first), parts = classify(rows)
                whole[P] += 1
                here[P] += 1
                if P:
                    froms["whole"].append(first)
                for i, (d, begins) in enumerate(parts):
                    each[d] += 1
                    if d:
                        froms["particle"].append(begins)
                    if d and d > 1:
                        cycle = [order(row[i]) for row in rows[-d:]]
                        low, high = (struct.unpack("=d", struct.pack("=q", row[i]))[0] for row in
                                     (min(rows[-d:], key=lambda r: order(r[i])), max(rows[-d:], key=lambda r: order(r[i]))))
                        gaps.append((max(cycle) - min(cycle), (high - low) * 2 ** 53))
                        neighbours += gaps[-1][0] == 1

    def named(c: Counter) -> dict:
        return {"not settled" if d is None else str(d): c[d] for d in sorted(c, key=lambda d: (d is None, d))}
    return {"case": [n, level, J], "steps": T, "starts": len(every), "states": sum(whole.values()), "whole": named(whole),
            "particle": named(each), "whole_by_kind": {k: named(c) for k, c in kinds.items()},
            "whole_from": spread(froms["whole"]), "particle_from": spread(froms["particle"]),
            "whole_after_20": sum(x > 20 for x in froms["whole"]), "particle_after_20": sum(x > 20 for x in froms["particle"]),
            "whole_after_35": sum(x > 35 for x in froms["whole"]),
            "cycles": len(gaps), "gap_doubles": spread([g[0] for g in gaps]), "gap_u": spread([g[1] for g in gaps]),
            "gap_one_double": neighbours}


# ---------------------------------------------------------------- (b) J and J + 1 from the same state

def mean_error(blocks: list[tuple]) -> tuple[float, float]:
    """The mean S/N and its standard error, from (N_b, S_b)."""
    N, S, B = sum(b[0] for b in blocks), sum(b[1] for b in blocks), len(blocks)
    if not N:
        return math.nan, math.nan
    return S / N, math.sqrt(B / (B - 1) * sum((s - S / N * k) ** 2 for k, s in blocks)) / N


def groups(blocks: list[tuple], size: int) -> dict:
    """The split, from the rows (steps that agree, sum there, sum where they differ for J, for J + 1) of blocks of `size` steps."""
    total = sum(b[1] + b[2] for b in blocks)
    parts = {"J": [(size, b[1] + b[2]) for b in blocks], "J+1": [(size, b[1] + b[3]) for b in blocks],
             "same": [(b[0], b[1]) for b in blocks], "differ J": [(size - b[0], b[2]) for b in blocks],
             "differ J+1": [(size - b[0], b[3]) for b in blocks]}
    # the share of `same`, a ratio of two sums over the same blocks
    share = sum(b[1] for b in blocks) / total
    error = math.sqrt(len(blocks) / (len(blocks) - 1) * sum((b[1] - share * (b[1] + b[2])) ** 2 for b in blocks)) / abs(total)
    return {"steps": size * len(blocks), "steps_differ": sum(size - b[0] for b in blocks),
            **{k: mean_error(x) for k, x in parts.items()}, "share_same": [share, error], "share_differ": 1 - share}


def merged(blocks: list[tuple], by: int) -> list[tuple]:
    return [tuple(map(sum, zip(*blocks[k:k + by]))) for k in range(0, len(blocks), by)]


def both(n: int, level: int, J: int, count: int, logT: int) -> dict:
    B, rows, every, worst = 2 ** logT // BLOCK, [], [], 0.0
    with tempfile.TemporaryDirectory() as tmp:
        exe = build("rounds", BOTH, n, Path(tmp) / "both")
        for kind, index, start in distinct(n, level, count):
            out = call(exe, struct.pack("=3q", J, B, BLOCK) + flat([start]))
            blocks = list(struct.iter_unpack("=4d", out[:32 * B]))
            exact = float((cd.H(split(n, out[32 * B:])[0]) - cd.H(start)) / cd.U)
            worst = max(worst, abs(sum(b[1] + b[2] for b in blocks) - exact))
            every += blocks
            rows.append({"kind": kind, "index": index, "exact": exact, **groups(blocks, BLOCK)})
    if worst > 1e-6:
        raise AssertionError(f"the changes do not add up to the exact one, by {worst} u")
    return {"case": [n, level, J], "steps": 2 ** logT, "starts": len(rows), "sum_minus_exact": worst, "all": groups(every, BLOCK),
            "all_blocks_4096": groups(merged(every, 4), 4 * BLOCK), "rows": rows}


# ---------------------------------------------------------------- (c) long runs under one rule

def follow(exe: Path, n: int, level: int, name: str, kind: str, index: int, start: tuple, logT: int, logG: int) -> dict:
    T, G = 2 ** logT, 2 ** logG
    at = sorted({k * (T // G) for k in range(G + 1)} | {2 ** k for k in range(logT + 1)})
    states, stats = long_runs(exe, n, RULES[name], [start], [seed(n, level, name, kind, index)], at)[0]
    H0 = cd.H(start)
    change = {j: float((cd.H(s) - H0) / cd.U) for j, s in zip(at, states)}
    exponent, z = cd.growth([change[k * (T // G)] for k in range(G + 1)])
    row = {"kind": kind, "index": index, "rate": change[T] / T, "exponent": exponent, "z": z, "drift": [change[2 ** k] for k in range(logT + 1)]}
    if stats:
        bins = stats[CAP + 2:-1]
        row |= {"rounds": {str(k): x for k, x in enumerate(stats[:CAP + 1]) if x}, "cap": stats[CAP + 1],
                "D": {"0" if b == 0 else "below 2^-38" if b == 1 else f"2^{b - 40}": x for b, x in enumerate(bins) if x}, "largest_D": stats[-1] * 2 ** 53}
    return row


def drift(n: int, level: int, name: str, count: int, logT: int, logG: int) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        exe = build("rule" if name == "2008" else "rounds", LONG, n, Path(tmp) / "long")
        rows = [follow(exe, n, level, name, *x, logT, logG) | ({"start": cd.hexed(x[2])} if n <= 3 else {})
                for x in distinct(n, level, count)]
    return {"case": [n, level, name], "steps": 2 ** logT, "pieces": 2 ** logG, "rows": rows}


# ---------------------------------------------------------------- the summary and the verdicts

def average(xs: list[float]) -> list[float]:
    return [statistics.fmean(xs), statistics.stdev(xs) / math.sqrt(len(xs))]


def judge(first: bool, second: bool) -> str:
    return "holds" if first and second else "not clear" if first or second else "fails"


def summary(found: dict) -> dict:
    rates, table, walks, p1, p2 = {}, [], {}, [], []
    for c in (c for name, c in found.items() if name.startswith("drift")):
        rows, walk = c["rows"], walks.setdefault(c["pieces"], cd.random_walk_range(c["pieces"]))
        rate, exponents = [r["rate"] for r in rows], sorted(r["exponent"] for r in rows)
        rates[tuple(c["case"])] = rate
        row = {"case": c["case"], "starts": len(rows), "steps": c["steps"], "rate": average(rate), "least": min(rate), "most": max(rate),
               "up": sum(x > 0 for x in rate), "exponent": [exponents[0], statistics.median(exponents), exponents[-1]],
               "above_0.85": sum(x > 0.85 for x in exponents), "in_walk": sum(walk[0] <= x <= walk[1] for x in exponents),
               "growth": cd.verdict(exponents, walk)}
        if c["case"][2] == "2008":
            rounds, D = Counter(), Counter()
            for r in rows:
                rounds.update({int(k): x for k, x in r["rounds"].items()})
                D.update(r["D"])
            row |= {"rounds": {str(k): rounds[k] for k in sorted(rounds)}, "cap": sum(r["cap"] for r in rows),
                    "D": {k: D[k] for k in sorted(D, key=lambda k: (k != "0", k[0] != "b", int(k.split("^")[-1])))},
                    "largest_D": max(r["largest_D"] for r in rows)}
        table.append(row)
    by_case = {tuple(r["case"]): r for r in table}
    for n, level in dict.fromkeys(k[:2] for k in rates):
        for J in PAIRS:
            a, b, mix = (rates[n, level, name] for name in (str(J), str(J + 1), f"{J} or {J + 1}"))
            size, small = abs(statistics.fmean(mix)), min(abs(statistics.fmean(a)), abs(statistics.fmean(b)))
            row = by_case[n, level, f"{J} or {J + 1}"]
            off = average([z - (x + y) / 2 for x, y, z in zip(a, b, mix)])
            first, second = size <= small / 5, row["above_0.85"] <= row["starts"] / 4
            p1.append({"case": [n, level, J], "ratio": size / small, "small_enough": first, "few_exponents": second,
                       "average": average([(x + y) / 2 for x, y in zip(a, b)]), "random": row["rate"], "random_minus_average": off,
                       "agrees_with_average": abs(off[0]) <= 2 * off[1], "P1": judge(first, second)})
    for c in (c for name, c in found.items() if name.startswith("both")):
        g, long = c["all"], rates.get((*c["case"][:2], str(c["case"][2])))
        first, second = abs(g["same"][0]) <= 2 * g["same"][1], g["share_differ"] >= 0.8
        clear = abs(g["J"][0]) > 5 * g["J"][1]
        p2.append({"case": c["case"], "same_mean_in_errors": g["same"][0] / g["same"][1], "same_is_zero": first,
                   "share_differ": g["share_differ"], "differ_carry_80": second, "total_in_errors": g["J"][0] / g["J"][1],
                   "long_run_rate": statistics.fmean(long), "P2": judge(first, second) if clear else "not clear"})
    return {"drift": table, "P1": p1, "P2": p2}


# ---------------------------------------------------------------- the plan, the state on disk, the record

def jobs(mode: str) -> dict:
    """name: (function, arguments). The check comes first, then the longest."""
    plan, out = FULL if mode == "full" else SMALL, {}
    for n in sorted(plan, reverse=True):
        out[f"check {n}"] = (same_bits, (n, CHECK[n] if mode == "full" else CHECK[n] // 10))
    for n in sorted(plan, reverse=True):
        count, *a, b, T, G = plan[n]
        for level in LEVELS:
            if T:
                out |= {f"drift {n} {level} {name}": (drift, (n, level, name, count, T, G)) for name in RULES}
            for J in PAIRS:
                if b:
                    out[f"both {n} {level} {J}"] = (both, (n, level, J, count, b))
                out[f"last {n} {level} {J}"] = (last_rounds, (n, level, J, count, *a))
    return out


def sources() -> dict:
    """What the numbers depend on. The C texts stand for the printer."""
    files = [Path(__file__).resolve(), HERE / "chain_drift.py", HERE / "coupled_chain.py"]
    return {"files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
            "texts": {f"{n} {what}": hashlib.sha256(changed(n, what).encode()).hexdigest() for n in FULL for what in ("rounds", "record", "rule")},
            "flags": pipeline.CFLAGS}


def perform(mode: str, state: Path | None, workers: int) -> dict:
    """All jobs, the check before anything else. With a state directory, a job that is done for these sources is not done again."""
    todo, done = jobs(mode), {}
    stamp = hashlib.sha256(json.dumps(sources()).encode()).hexdigest()[:12]

    def place(name: str) -> Path:
        return state / f"{stamp}-{mode}-{name.replace(' ', '_')}.json"
    if state:
        state.mkdir(parents=True, exist_ok=True)
        done = {name: json.loads(place(name).read_text()) for name in todo if place(name).exists()}
        print(f"{len(done)} of {len(todo)} jobs were done before", flush=True)
    for check in (True, False):
        with ProcessPoolExecutor(workers) as pool:
            running = {pool.submit(cd.timed, *todo[name]): name for name in todo if name not in done and name.startswith("check") == check}
            for job in as_completed(running):
                name = running[job]
                try:
                    done[name] = json.loads(json.dumps(job.result()))
                except BaseException:
                    pool.shutdown(wait=False, cancel_futures=True)
                    raise
                if state:
                    place(name).with_suffix(".part").write_text(json.dumps(done[name]))
                    place(name).with_suffix(".part").rename(place(name))
                print(f"{done[name]['seconds']:7.1f} s  {name}", flush=True)
    return {name: done[name] for name in todo}


def show(found: dict, s: dict) -> None:
    def f(x) -> str:
        return " ".join(f"{y:.3g}" for y in x) if isinstance(x, list) else f"{x:.3g}"
    print("\nsame bits:", {name: c["runs_compared"] for name, c in found.items() if name.startswith("check")})
    print("\n(a) n H J | states | period of the vector: count | period of a particle: count | from round, vector, particle (least median 99% "
          "most), vector after 20, 35 | gap in doubles, in u")
    for name, c in found.items():
        if name.startswith("last"):
            print(*c["case"], "|", c["states"], "|", c["whole"], "|", c["particle"], "|", c["whole_from"], c["particle_from"],
                  c["whole_after_20"], c["whole_after_35"], "|", c["gap_doubles"], c["gap_u"] and f(c["gap_u"]))
    print("\n(b) n H J | share of steps that differ | mean for J, J+1 | same | differ J, J+1 | share of the total in differ, error | "
          "long-run rate | P2")
    for r in s["P2"]:
        g = found["both " + " ".join(map(str, r["case"]))]["all"]
        print(*r["case"], "|", f(g["steps_differ"] / g["steps"]), "|", f(g["J"]), ",", f(g["J+1"]), "|", f(g["same"]), "|", f(g["differ J"]), ",",
              f(g["differ J+1"]), "|", f(r["share_differ"]), f(g["share_same"][1]), "|", f(r["long_run_rate"]), "|", r["P2"])
    print("\n(c) n H rule | mean rate, error | least, most | up of | exponent least median most, above 0.85 | growth")
    for r in s["drift"]:
        print(*r["case"], "|", f(r["rate"]), "|", f(r["least"]), f(r["most"]), "|", r["up"], r["starts"], "|", f(r["exponent"]),
              r["above_0.85"], "|", r["growth"], *(["| cap", r["cap"], "rounds", r["rounds"], "D", r["D"], "largest", f(r["largest_D"])]
                                                   if "cap" in r else []))
    print("\nP1 n H J | |random| / least fixed | few exponents | average of the fixed ones | random | random - average | agrees | P1")
    for r in s["P1"]:
        print(*r["case"], "|", f(r["ratio"]), "|", r["few_exponents"], "|", f(r["average"]), "|", f(r["random"]), "|",
              f(r["random_minus_average"]), "|", r["agrees_with_average"], "|", r["P1"])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--full", action="store_true", help="the full plan (the default is the small one)")
    ap.add_argument("--state", type=Path, help="directory for finished jobs, to resume")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--write", action="store_true", help="record both plans in chain_iterates.json (needs --full)")
    a = ap.parse_args()
    if a.write and not a.full:
        ap.error("--write needs --full")
    began, before = time.time(), sources()
    small = perform("small", a.state, a.jobs)
    found = perform("full", a.state, a.jobs) if a.full else small
    s = summary(found)
    show(found, s)
    print(f"\n{time.time() - began:.0f} s")
    if before != sources():
        raise SystemExit("a source changed during the run")
    if a.write:
        RECORD.write_text(cd.compact({
            "what": "MEASURED, in u = 2^-53; see chain_iterates.py", "sources": before, "compiler": pipeline.compiler(), "seed": cd.SEED,
            "summary": s, "small": small, "full": found}) + "\n")


if __name__ == "__main__":
    main()

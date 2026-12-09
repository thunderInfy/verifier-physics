"""Pre-run checks of reading (b), addendum (b) item (7) (benchmark/prereg/20261209T160644Z-imex-s2-addendum-b.md),
run once and committed before (b) reads any stage 2 table. Writes benchmark/imex_s2/out/B_PRERUN.json and .md.

    uv run python benchmark/imex_s2/b_prerun.py [--state /tmp/state.jsonl]

KNOWN ANSWERS. The stage 1 constant g3 (benchmark/imex_s1/run_ladder.py CONSTANTS: "g3 = root of 6x^3 - 18x^2 +
9x - 1 in [43/100, 11/25]", the SDIRK / ARS343 gamma, 0.43586652150845899941...; the cubic has two roots in (0, 1),
this is the one stage 1 uses) printed to 16 significant digits must be identified as that cubic; the same root to
10 significant digits must be UNKNOWN with no admissible candidate. Printing: the root is enclosed exactly to
2^-200 by bisection and rounded to nearest (it is irrational: no tie).

CHANCE-MATCH CONTROL. 1000 literals at 16 significant digits, then 1000 at 12, from one random.Random(SEED) stream
(SEED fixed here before the first run; not to be rerun with another seed). Each literal: an integer N uniform in
[-(10^30 - 1), 10^30 - 1] \\ {0}, x = N / 10^30, rounded half-even to D significant digits (decimal module) and
printed plainly with its trailing zeros; a draw that rounds to |x| >= 1 or repeats an earlier literal is redrawn
(none is expected). The identification count at each length is reported beside the heuristic label of item (3).
More than 5 at either length: STOP ((b) is not run on stage 2; the bound is not tuned).

--state: a JSONL file of finished literals (resume after a crash; the literals come from the seed, so a resumed
run reads the same population).
"""
from __future__ import annotations

import json
import sys
import time
from decimal import Context, Decimal, ROUND_HALF_EVEN, getcontext
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))

from physverify import identify as I  # noqa: E402

ENTRY = "benchmark/prereg/20261209T160644Z-imex-s2-addendum-b.md"
OUT_JSON = HERE / "out" / "B_PRERUN.json"
OUT_MD = HERE / "out" / "B_PRERUN.md"
SEED = 20261209
N_EACH = 1000
LENGTHS = (16, 12)
HEURISTIC = "heuristic, predicts about 0.1"
STOP_ABOVE = 5
G3 = ([-1, 9, -18, 6], Fraction(43, 100), Fraction(11, 25))


def g3_printed(D: int) -> str:
    coeffs, lo, hi = G3
    a, b = I._refine_root(coeffs, lo, hi, 200)
    getcontext().prec = 80
    x = Decimal(a.numerator) / Decimal(a.denominator)        # within 2^-200 of the root
    return format(Context(prec=D, rounding=ROUND_HALF_EVEN).plus(x), "f")


def control_literals() -> dict:
    import random
    rng = random.Random(SEED)
    out = {}
    for D in LENGTHS:
        ctx, lits, seen = Context(prec=D, rounding=ROUND_HALF_EVEN), [], set()
        while len(lits) < N_EACH:
            n = rng.randrange(-(10 ** 30 - 1), 10 ** 30)
            if n == 0:
                continue
            s = format(ctx.plus(Decimal(n).scaleb(-30)), "f")
            if abs(Fraction(s)) >= 1 or s in seen or I.significant_digits(s) != D:
                continue
            seen.add(s)
            lits.append(s)
        out[str(D)] = lits
    return out


def main(argv):
    state_path = Path(argv[argv.index("--state") + 1]) if "--state" in argv else None
    done = {}
    if state_path and state_path.exists():
        for line in state_path.read_text().splitlines():
            r = json.loads(line)
            done[r["literal"]] = r
    t0 = time.perf_counter()
    kat = {"16": I.identify_literal(g3_printed(16)), "10": I.identify_literal(g3_printed(10))}
    kat_pass = (kat["16"]["status"] == "identified" and kat["16"]["coeffs"] == G3[0]
                and kat["10"]["status"] == I.UNKNOWN and kat["10"]["count"] == 0)
    control = {}
    for D, lits in control_literals().items():
        hits, secs, near = [], [], 0
        for k, s in enumerate(lits):
            r = done.get(s)
            if r is None:
                r = I.identify_literal(s)
                r = {"literal": s, "status": r["status"], "count": r["count"], "seconds": r["seconds"],
                     **{k2: r[k2] for k2 in ("polynomial", "coeffs", "root_index") if k2 in r}}
                if state_path:
                    with state_path.open("a") as f:
                        f.write(json.dumps(r) + "\n")
            secs.append(r["seconds"])
            near += r["status"] != "identified" and r["count"] > 0
            if r["status"] == "identified":
                hits.append({k2: r[k2] for k2 in ("literal", "polynomial", "coeffs", "root_index")})
            if k % 100 == 99:
                print(f"D={D}: {k + 1}/{len(lits)}, {len(hits)} identified", flush=True)
        control[D] = {"literals": lits, "identified": len(hits), "hits": hits, "heuristic": HEURISTIC,
                      "unknown_with_candidates": near,
                      "seconds_per_literal": {"mean": round(sum(secs) / len(secs), 4), "max": max(secs)}}
    stop = any(control[D]["identified"] > STOP_ABOVE for D in control)
    out = {"entry": ENTRY, "item": "(7) pre-run checks", "seed": SEED, "n_each": N_EACH,
           "generator": "random.Random(SEED): N uniform in [-(10^30-1), 10^30-1] minus 0, N/10^30 rounded half-even "
                        "to D significant digits; 16 digits first, then 12, one stream",
           "kat": kat, "kat_pass": kat_pass, "control": control, "stop_above": STOP_ABOVE, "stop": stop,
           "pass": kat_pass and not stop, "seconds": round(time.perf_counter() - t0, 1)}
    OUT_JSON.write_text(json.dumps(out, indent=1) + "\n")
    OUT_MD.write_text(render_md(out))
    print(render_md(out))


def render_md(out) -> str:
    k16, k10 = out["kat"]["16"], out["kat"]["10"]
    c = out["control"]
    lines = [
        "# Reading (b) pre-run checks (addendum (b) item (7))", "",
        f"Entry: `{out['entry']}`. Script: `benchmark/imex_s2/b_prerun.py`. Seed {out['seed']} (fixed before the "
        f"first run). Wall time {out['seconds']} s on the 2-CPU VM.", "",
        "## Known answers (stage 1 g3, the root of 6x^3 - 18x^2 + 9x - 1 in [43/100, 11/25])", "",
        f"- 16 digits `{k16['literal']}`: {k16['status']}"
        + (f" as {k16['polynomial']}, root index {k16['root_index']} of {k16['real_roots']} real roots, "
           f"D = {k16['D']}, H_max = {k16['H_max']}" if k16["status"] == "identified" else
           f" ({k16.get('reason')})"),
        f"- 10 digits `{k10['literal']}`: {k10['status']} ({k10.get('reason')}, count {k10['count']}), "
        f"D = {k10['D']}, H_max = {k10['H_max']}",
        f"- known answers {'PASS' if out['kat_pass'] else 'FAIL'}", "",
        "## Chance-match control", "",
        "| significant digits | literals | identified | heuristic | UNKNOWN with candidates | seconds per literal "
        "(mean / max) |",
        "|---|---|---|---|---|---|",
    ]
    for D in ("16", "12"):
        s = c[D]["seconds_per_literal"]
        lines.append(f"| {D} | {len(c[D]['literals'])} | {c[D]['identified']} | {c[D]['heuristic']} | "
                     f"{c[D]['unknown_with_candidates']} | {s['mean']} / {s['max']} |")
    lines.append("")
    for D in ("16", "12"):
        for h in c[D]["hits"]:
            lines.append(f"- hit at {D} digits: `{h['literal']}` = root {h['root_index']} of {h['polynomial']}")
    lines += ["", f"Stop rule: more than {out['stop_above']} identifications at either length. "
                  f"{'STOP: (b) is not run on stage 2; the bound is not tuned.' if out['stop'] else 'Not triggered.'}",
              "", f"Overall: {'PASS' if out['pass'] else 'FAIL'}.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    main(sys.argv[1:])

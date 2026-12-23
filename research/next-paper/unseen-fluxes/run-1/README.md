# Run 1, set B and set I

The preregistered run (`benchmark/prereg/20261223T171921Z-burgers-unseen-fluxes.md`) on 220 generated strings: set B, 200, and
set I, 20. Set A is not in this file.

- Tool, generator, third reader and judge: commit `92f44e8b02090fe0551cce28d4ca24882ab9cc3a`, no difference in these files.
- Seed: the same 40 characters. The generator ran once, with its default counts. `B.json` was committed before judging.
- Date: 23 December 2026, 17:49 to 18:19 UTC. Restarts: none.
- Load average (4 CPUs): 2.0 at the start, just after the build; 1.4 seven minutes in; 2.2 at the end. This includes the run
  itself. We started nothing heavy beside it. Two short model sessions of ours, which name the fluxes of set A, ran beside the
  judge's checking from about 18:15 to 18:17. The tool had answered all 220 strings by 18:15:41, so its times are not affected.

Commands, with D for this folder and PACKAGES for a `.lake/packages` directory with a built Mathlib:

    uv run python tools/sharp_bound.py build --lean-packages=PACKAGES
    uv run python research/next-paper/unseen-fluxes/generate.py --seed 92f44e8b02090fe0551cce28d4ca24882ab9cc3a --out D/B.json
    uv run python research/next-paper/unseen-fluxes/judge.py run D/B.json --set B --out D/B --lean-packages=PACKAGES
    uv run python research/next-paper/unseen-fluxes/judge.py summary D/B.json --set B --out D/B

## Result

Headline of `B/summary.txt`: **NO CONTRADICTION FOUND**

| prediction | number | outcome |
|---|---|---|
| P1. No FAIL | 0 contradictions in 220 strings | held |
| P6. M and S: at least 95% certified with R > 0, the rest no answer | 120 of 120 (M 75 of 75, S 45 of 45) | held |
| P7. F: 60 to 95% no answer | 66 of 80 (82.5%) | held |
| P8. R > 0: both halves by exact Python in 60 to 90% | 89 of 120 (74.2%) | held |
| P10. No crash of the tool or of exact Python | 0 of 220 strings | held |

P9 is about set A. The cost on B, for information only: median 4.6 s per string, largest 14.7 s (with set I: median 4.5 s).
No timeout of the command in 220 strings, and none of exact Python.

All 66 strings without an answer are of kind F, with one reason: the solver does not support this form of the flux. All 20
strings of set I were called inconsistent, each with a u where F(u, u) != u^2/2. The three readings agree at all 55 states
for all 220 strings.

**R > 0: 120 strings.** Who showed each half, besides Lean:

| half | exact Python | only the pair search | nobody |
|---|---|---|---|
| (a) monotone at R | 120 | cannot show it | 0 |
| (b) a decreasing pair just above R | 89: 61 at 101/100 R, 28 at 11/10 R | 31, at 101/100 R | 0 |

In the 28 the pair search has a pair at 101/100 R. In the 31 exact Python is undecided at 101/100 R and at 11/10 R.

**R = 0: 14 strings**, all of kind F, 14 distinct functions (tested equal). Exact Python shows a decreasing pair at 1/100 in
all 14. There is no half (a) here.

The answer rate, 154 of 220, is no evidence of coverage: we wrote the generator.

## Check of the numbers

The counts in the tables, the outcomes, the crashes, timeouts and times were counted again from `B.json` and `B/results/`
by a separate script that imports nothing from the judge. No difference from the summary. The number of distinct functions is
from the summary alone. `judge.py summary` gave the same bytes as the summary written by the run.

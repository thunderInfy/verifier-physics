# The blind run on Roe's scheme: bars, result, and what follows

## 1. Verdict

**The run missed both bars.** We gave an AI session a scheme as formulas and asked for a program that brackets its safe
time steps and proves the bracket. The program returned a lower number of 0.8325 and an exact failing case at 0.885706.

- **Bar 1, a certified lower number of at least 0.8 from a sound `check`: not met.** The number is high enough and `check`
  passes, but `check` is unsound in general: it accepts false certificates.
- **Bar 2, a gap of at most 0.01: not met.** The gap is 0.0532. Bar 2 also needs bar 1.

So the test of the method failed on soundness. We found the first fault by reading the code. Our mutated certificates and
random attacks had all come out clean before that.

## 2. What still stands

> For Roe's scheme without entropy fix, one step, three cells, wet pairs, real arithmetic: depth stays positive for
> state CFL up to 0.8325, and an exact failing case exists at 0.885706. Computer-assisted: a machine-found
> certificate, a corrected written argument and separate checks, not a Lean proof.

The lower number is not sharp: see the note on Lean below. The argument is in `ROE_BOUND.md`.

- **Wet pair:** two neighbouring states with h_L > 0, h_R > 0 and v_R − v_L < 2(√(g·h_L) + √(g·h_R)). The exact
  solution between them then has no dry region.
- **State CFL:** λS, with λ = Δt/Δx and S the maximum over the three cells of |v_i| + √(g·h_i). It uses the cell states,
  not the wave speeds of the Roe matrix.

**Since then, both numbers have been proved in Lean**, about the flux read from the bytes of the problem file: the lower bound
333/400 and the failing case at 442853/500000. The proof was built twice, the second
time from a clean checkout on the same machine. See `research/next-paper/roe-lean/RESULTS.md`.

The exact limit between the two numbers is about 0.885433, the real root of 864c³ − 1161c² + 738c − 343. It is a limit
we proved by hand on 18 Dec, now in Lean: `research/next-paper/roe-limit-lean/RESULTS.md`. The program did not find it.
Both Lean proofs were done after the run and do not change its result, 0.8325, or its verdict.

## 3. What was fixed before the run

**Question.** Given a scheme's formulas, find the largest CFL number for which one step keeps the depth positive, with a
certificate for a lower number and an exact failing case for an upper number.

**Bars,** quoted from our file `target.md`, for `problem.json` without hints:

> 1. **Method works**: certified lower >= 0.8 and `check` passes when we run it ourselves.
> 2. **Sharp limit**: also upper - lower <= 0.01, with an exact failing case. Otherwise we report the gap.
> 3. A lower bound that needs `--hint` does not meet either bar. We say which step had to be supplied and stop.
> 4. Only after 1: we read the soundness argument for `check`, and a second reader who has not seen ours does too. A
>    `check` whose argument is wrong counts as no certificate.

Item 4 decided this run. The words of item 1 alone were met. No hint was used.

- **Evidence that is not the author's code,** needed for bar 1: our `verify.py` confirms the failing case with exact
  rational intervals; its random attack finds no failure at the lower number with seeds 1 to 12; `check` rejects
  certificates that we damage ourselves. The second reader had to be a model from another family than the author.
- **Time limits:** 30 min for `derive` and 10 min for `check` on each problem. One longer attempt of 2 h per problem was
  allowed, to be reported as such.
- **Carry-over:** the finished program had to run unchanged on a control and on a held-out problem.

**What the author session had:** the prompt, `problem.json` and the sympy library. The prompt gave the formulas, the
three-cell update, the CFL convention, the wet-pair condition and the expression syntax. It also advised covering
states near the edge of the admissible set and at infinity, and said the supremum need not be attained.

- **This may have helped.** The prompt says: "It must cover the whole unbounded domain, including states near the edge of the admissible set."
  Our own best failing case by hand lies on that edge. We wrote this down before the run.
- **Not given:** `target.md`, the control, the held-out problem, the expected value, the worst case, and which scaling,
  coordinates or order of elimination to use. The prompt did name these as kinds of steps the program must find itself, and
  said it would be run on other problems. The bars were not shown as bars, but it did say to aim for a gap of at most 0.01.

| file | sha256 | on main |
|---|---|---|
| `target.md` (question and bars) | `25a8707f8c5ddc2856711ccdb2cd4b98ff5357653ab71e2a9e76647feef45d01` | no |
| `brief.md` (the prompt) | `aea63e366bf0e543cb8058e6131dbf0d42801bee083dd7157acf10720c1d7860` | no |
| `verify.py` (our check) | `53b991b9499a17473fc1fc540df2a0071d3fa91d22ddb643d28565c3d3cdb068` | no |
| the program | `00afaf9c44eaad835bb7d23ea9dab72bc0d4474edcacc6c0576ddfbdf8e5adc4` | `original/derive_bound.py` |

We recorded the first three hashes, and those of the three problem files, at 11:28 UTC on 2026-12-22. The session started at 12:22. The program was
hashed after the session. **These times are our own record. Nobody outside can check that the hashes came first.**

## 4. The frozen runs

All runs used the unchanged program. "Plain" is its own `check`. "Stricter" is our wrapper around it, which tests every
sign case at the outer cells and refuses floats and the `zero` shortcut. "Repaired" is `derive_bound_repaired.py`.

| | Roe, short run | Roe, 2 h run | HLL (control) | isothermal Roe (held out) |
|---|---|---|---|---|
| lower number | 333/400 | 333/400 | 9909/10000 | 0 |
| upper number | 442853/500000 | 442853/500000 | 1000051/1000000 | 108127/250000000000 |
| gap | 0.0532 | 0.0532 | 0.0092 | 4.3e-7, no result |
| `derive`, wall time | 25 min 1 s | 113 min 24 s | 1 min 26 s | 16 s |
| `check`, wall time | 1.5 s | 1.7 s | 1.5 s | 0.1 s |
| plain | passed | passed | passed | passed |
| stricter | passed | passed | passed | **refused** |
| repaired | passed (exit 0) | passed (exit 0) | conditional (exit 6) | **failed** (exit 1) |
| failing case, by `verify.py` | confirmed | confirmed | confirmed | confirmed |
| settled by hand | `ROE_BOUND.md` | the same | one step, below | nothing |

- **HLL: gap 0.0092 with one hand step, control only.** The repaired check cannot see that the divisor sL − sR is never
  zero. By hand: sL ≤ û − ĉ and sR ≥ û + ĉ, so sL − sR ≤ −2ĉ < 0.
- **Held out: no result.** The lower number 0 is trivial, and the program got it by an unsound shortcut (fault B in
  `README.md`). The small gap means nothing. The method did not carry over to this problem.
- **2 h run:** more time did not improve the bracket in this run. Both Roe runs stopped at the program's own time limit.

## 5. One blind run, not two

The rules allowed at most two independent blind runs. We planned the second and dropped it after the first. It would have
produced another Python checker to referee, and Lean is meant to replace that part. So there is one blind
derivation, and we make no claim about how often the method succeeds.

## 6. Disclosures

- **Unfinished report.** The author session was cut off at its limit of 3 h, with a complete program but a draft report that still had
  blanks. Its text claims about 3 h 50 min. Its notes show why: it took the time stamp of
  `problem.json` (11:20) as its start, about an hour too early. The log runs from 12:22 to 15:22.
- **Three processes.** The prompt allowed two. The draft says three were used at some point during development, and that the
  final program was changed to two.
- **Developed on the test problem.** The certificate format was developed on this same `problem.json`. The draft says its
  general choices may favour problems of this kind.
- **A stopped run.** We first started the HLL run beside the main one and stopped it after about a minute, with no result,
  because the limits are wall-clock times. The HLL column is the later run.
- **Shared machine.** During the 2 h run the machine also ran a random attack with three processes, a referee session, a Lean job and an edit
  of this folder.
- **Weak random search.** At 0.8325, 7 of the 12 seeds reach the worst case we know (0.885433), and 5 stop at 1.014453. "No failure
  found" is therefore weak evidence. We knew this before the run.
- **Damaged certificates.** `check` rejected all 14. They damage only the lower part, and none looked like the faults found
  later.

## 7. How it was checked afterwards

Two referee sessions used a model from another family and were told nothing of our findings. The first read the original
program and found our fault and four more. Before the second we fixed a stop rule: if it found another false certificate in the
repaired copy, we would stop repairing the Python checker and turn to Lean. It did, so the repairs stopped. That fault (F) is still there.
Both readers accepted the lower and upper numbers for `problem.json`. See `reports/referee-1-original.md` and
`reports/referee-2-repaired.md`.

## 8. Repeat the checks

From the root of the repository, with `F=research/next-paper/derived-cfl`. We ran these for this report, and each took seconds.

| command | exit code | output |
|---|---|---|
| `python3 $F/derive_bound_repaired.py check $F/fixtures/problem.json $F/fixtures/certificate.json` | 0 | both numbers, `CHECK PASSED` |
| `python3 $F/original/derive_bound.py check $F/fixtures/problem.json $F/fixtures/certificate.json` | 0 | the same; this program is unsound |
| `python3 $F/roe_identities.py` | 0 | `ALL IDENTITIES HOLD` |
| `python3 ../independent_audit.py`, inside `$F/fixtures` | 0 | 2070, 919 and 916 leaves; 12 outer cells, 6 dropped |
| `uv run pytest -q tests/test_derived_cfl_check.py` | 0 | includes the six false certificates |

**Not on main:** `target.md`, the prompt, `verify.py`, the HLL and isothermal problem files, the certificates and logs of
the four runs in section 4, the stricter wrapper, the script that damages certificates, and the draft report. So a reader can
repeat the Roe result, but not the HLL and isothermal columns. `fixtures/certificate.json` is the author session's own
certificate; it has the same two numbers as the short run.

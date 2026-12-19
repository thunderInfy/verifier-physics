# Primary TVD measurement · 2026-12-18 UTC

The one-step TVD claim holds in **11/38** cases and fails in **27/38**.
Both solvers gave the same checked answers on all 36 linear cases. The other
two failures have direct exact counterexamples only.

## Replay from the repository root

Use unoptimized Linux Python 3.12. Only the standard library is needed.

```sh
python3 -B -S research/sclit-tvd/replay_primary.py
```

The script pins the [manifest](primary/manifest.json) by SHA-256, checks its
sidecar and attempt log, and regenerates `input.json`, `queries.json` and
`report.json` in a fresh temporary directory. The frozen `study.replay` checks
the complete bundle before the script prints the tables. Missing or changed
records cause a nonzero exit. Digests detect byte changes. They cannot
authenticate the log, solver executions or resource measurements, or establish
solver correctness.

## Which question was answered?

The [protocol](PROTOCOL.md) selects the 38 TVD cases among the 58 outside
`agreement` in the [historical results](../../benchmark/differential/RESULTS_FULL.md).
The original 486 comparisons and 30 controls retain their labels and
denominators. We draw no conclusions about the remaining 20 cases.
This was a post hoc diagnostic with known outcomes. We claim no blind
evaluation, novelty or Lean certification.

The primary run used a theorem-based reformulation. It did not rerun the
[original solver sentences](../../benchmark/differential/ENCODING.md).
For a translation-invariant linear three-point update at a common admissible
step, the absolute sum of the weights bounds the TV gain by the triangle
inequality. Periodic `000111` attains the bound because the two jumps have
disjoint responses. The new QF_LRA query asks whether this sum can exceed
one. For SAT (fails), the checker replays the rational step on the original
expressions and requires strict TV growth. For UNSAT (holds), it checks the
affine weights and domain independently and bounds the convex sum at both
closure endpoints. This covers every finite periodic grid.

| Historical sentence and outcome | Original comparison | Archived checker | IDs or subgroup | New TVD evidence |
|---|---|---|---|---|
| Sufficient Harten test failed | not compared | VERIFIED | g190, g191, g204, g209, g226 | 5/5 hold, linear |
| Sufficient Harten test failed | not compared | REFUTED | Remaining Harten cases | 25/25 fail, linear |
| Sufficient Harten test failed | not compared | REFUTED | g211, g220 | 2/2 fail, exact only |
| Necessary grid test, both timed out | not compared | VERIFIED | g233–g237 | 5/5 hold, linear |
| Necessary grid test held | consistent (weaker sentence) | VERIFIED | g230 | 1/1 holds, linear |

Failure of a sufficient test alone left all 32 claims undecided by that test.
The new checks split them into 5 holds and 27 failures. Across all 38 there
were zero invalid checks and zero disagreements with definite archived
checker verdicts. The historical comparison column stays unchanged.

**Minmod.** On periodic `01`, wrap every index including `uLL`. At each face
`uLL = uR`, so the two slope differences have opposite signs. Both limiters
vanish, leaving flux `a*uL`. At the signed upper endpoint `nu = a*lam = 101/100`,
g211 has `a = 2`, `lam = 101/200`, and g220 has `a = 1/3`, `lam = 303/100`.
Both give `(101/100, -1/100)`, raising periodic TV from 2 to 51/25.

**g230.** The original flux divides by `2*lam`. Cancellation in the update
preserves the exclusion of zero, leaving `0 < lam <= 3`. The weights
`(1/2 + lam/6, 0, 1/2 - lam/6)` are nonnegative and sum to one. The check
at zero uses only their continuous extension. The [five-cell argument](README.md#separate-post-hoc-observation-for-g230)
is a separate post hoc observation about conservative triples.

## Recorded costs

| Evidence | Checked | Holds | Fails | Wall s | CPU s | Max child RSS KiB |
|---|---:|---:|---:|---:|---:|---:|
| z3 | 36/36 | 11 | 25 | 8.750 | 8.490 | 53696 |
| cvc5 | 36/36 | 11 | 25 | 4.837 | 4.709 | 35080 |
| both | 36/36 | 11 | 25 | – | – | – |
| exact_only | 2/2 | 0 | 2 | – | – | – |

`both` counts the same cases once where both answers agree and pass exact
checks. Each solver recorded 11 UNSAT and 25 SAT in 36 attempts. The
`exact_only` cases received no solver attempts. The first two rows sum
child times and take the largest per-process peak RSS from Linux `wait4`.
This can include pre-exec memory. The [72 attempts](primary/attempts.jsonl)
also record individual SMT and stream byte counts.

| Phase | Wall s | CPU s |
|---|---:|---:|
| extract | 1.261 | 1.258 |
| encode | 0.021 | 0.021 |
| validate | 0.045 | 0.045 |
| collect | 13.979 | 0.307 |
| check | 0.072 | 0.072 |
| compare | 0.023 | 0.023 |
| Entire run | 15.443 | 14.968 |

Phase CPU covers the parent. Collection includes child wall time and logging,
and checking includes original-expression replay. Entire-run CPU includes
the children. The [harness notes](README.md) define measurement boundaries.
Times describe one observation with uncontrolled cache warmth and contention.
They support no speed comparison. Replay prints the recorded costs.

## Run record

Before the run, we froze the [protocol](PROTOCOL.md) and harness on the
work branch as the `research/sclit-tvd` subtree
`0859672392d0baac5688542c6d811ceb582c3088`. After the rebase, commit
`bbd85705cb927b28d9fcaa185f81f603c5104002` on `main` contains a
byte-identical public copy of that subtree.

The public [archive](../../benchmark/differential/results_full.json) and
[generator](../../benchmark/differential/gen.py) were pinned at
`d95dd93238ca7dce9dbd975f4f0ad31a95df5534`, seed 20261201.
The [implementation notes](PROVENANCE.md) document the projected inputs.

The primary used a preexisting virtual environment with Linux Python 3.12.3
and [locked](../../uv.lock) wheels z3-solver 5.4.1.0 and cvc5 1.4.2.
All processes shared one logical CPU (0, Intel Xeon 2.20 GHz). Each fresh
child had 60 s wall time and 2 GiB of address space, with no retries.
The original commands were `python -B research/sclit-tvd/study.py run <new-folder>`
then `python3 -B -S research/sclit-tvd/study.py replay <folder>` on that same
folder. Their stdout matched.

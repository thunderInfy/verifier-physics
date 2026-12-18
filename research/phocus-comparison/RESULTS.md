# Matched Burgers LF ranges on one known box

**End-to-end CPU and peak RSS are unavailable, including preflight.** In
all eight attempts the inner CPU phases sum to more than the launcher's
reported process CPU. The raw wait4 fields are retained for audit only.
No speed ranking follows.

The exact adapter establishes J and both padded row-five targets.
Phocus reports numerical inclusion on all three, yet some stored
intervals omit attainable values. This post hoc [pilot](README.md)
follow-up shares trajectories across questions and duplicates answers
across repetitions. It gives no held-out evidence or scaling inference.

## What makes the range argument work

For [protocol 1](PROTOCOL.md)'s real product B and λ = 1/2, the
simultaneous update H = (L+R)/2 + (L²−R²)/8 has nonnegative partials
(2+L)/4, 0, (2−R)/4 on [−2,2]³. Copying each end's own value or
wrapping preserves order. Constants are fixed, so this domain is
invariant and the corners of B bound and attain every component
extremum despite later correlations. Rational face differences check
order and domain through row five.

For a global interval in this domain, its constant endpoints preserve
inclusion from k through 25. A strict miss at k refutes the claim.
Dirichlet J = [−1/16, 7/8] starts at one, excluding the initial maximum
0.89. The sitewise envelope applies only at five.

NumSpec recorded VERIFIED for local consistency and monotonicity
(Python rationals, no Lean replay). The adapter adds the grid argument
and corner iteration. Phocus recorded Safe on rows 0–4 and row-five
TV upper bounds ≈2.866916 (Dirichlet) and ≈2.984034 (periodic), both
over 19 edges. Native diagnostics alone settle no range question.

## Planned results

All 8/8 batches succeeded, with no retries or validation discrepancies.
Each entry gives **distinct / including repeats**. Columns pair
Phocus / NumSpec. Numeric means the stored intervals fit. Unknown means
an overrun, which still counts as supported. Inclusion and violation
are exact, the latter with a replayed initial vector, site, row and value.

| Group | Planned | Jointly supported | Numeric / inclusion | Unknown / inclusion | Unknown / violation |
|---|---:|---:|---:|---:|---:|
| J | 1 / 2 | 1 / 2 | 1 / 2 | 0 / 0 | 0 / 0 |
| Sensitivity | 12 / 24 | 12 / 24 | 6 / 12 | 2 / 4 | 4 / 8 |
| Envelope | 2 / 4 | 2 / 4 | 2 / 4 | 0 / 0 | 0 / 0 |
| Total | 15 / 30 | 15 / 30 | 9 / 18 | 2 / 4 | 4 / 8 |

Zero pairs have exact evidence from both sides. Independent validation
cannot certify floating arithmetic or upgrade an unknown.

In both modes and repetitions, error is the Phocus maximum minus exact
U for B. Sites start at zero. Only display uses rounding.

| k | Site | U | Signed error | At U |
|---|---:|---:|---:|---|
| 1 | 4 | 16849/20000 | ≈−7.88702437 × 10⁻¹⁷ | numeric / inclusion |
| 5 | 5 | ≈0.635241566942580868 | ≈+6.99314861 × 10⁻¹⁷ | unknown / inclusion |

At **U−10⁻⁸**, both rows give unknown / violation. The all-upper
corner exceeds the limit by exactly 10⁻⁸ at the listed site. Equality
is inclusive, but the stored maximum overshoots U at five. At
**U+10⁻⁸**, both give numeric / inclusion. The lower limit stays at −1/16.

## Where the hull is missed

Each column counts Phocus misses among 20 cells in one row, per
repetition. A cell counts once if either endpoint cuts into the exact
hull. NumSpec matches B's exact hull everywhere.

| Reference | Boundary | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---:|---:|---:|---:|---:|---:|
| B | Dirichlet | 4 | 4 | 3 | 4 | 4 | 5 |
| B | Periodic | 4 | 5 | 5 | 7 | 7 | 7 |
| Stored product, post hoc | Dirichlet | 0 | 5 | 4 | 5 | 7 | 6 |
| Stored product, post hoc | Periodic | 0 | 6 | 6 | 8 | 12 | 11 |

The initial 10⁻¹⁵ tolerance allows inward errors. A separate post hoc
rational propagation treats stored Phocus row-zero intervals as an
independent product.

For exact [l,h] from B and reported [a,b], outward slacks are l−a and b−h.
At row five the most negative is ≈−3.94922 × 10⁻¹⁷ (Dirichlet, lower at 5)
or ≈−5.21385 × 10⁻¹⁷ (periodic, lower at 4). In both, the largest
absolute slack is positive at site 7, upper, ≈1.10865917 × 10⁻¹⁶
(strictly below 111/10¹⁸ by exact comparison). Thus [a,b] fits
[l−10⁻⁸,h+10⁻⁸] everywhere while [l,h] fails to fit [a,b] at the
counted sites. Replay prints exact extrema.

## Post hoc illustration outside all counts

Choose **t = 1897028753039137/2251799813685248**, the reported row-one
maximum itself. In both modes and both repeats all reported row-one
intervals fit [−1/16,t], with equality at site 4. Applying the numerical rule
would give inclusion. Yet the exact upper corner at that same site
already exceeds t at row one, refuting the global claim through 25.

| Initial box | Exact excess over t |
|---|---|
| B | 111/1407374883553280000 |
| Stored product | 53654084520641141/649037107316853453566312041152512 |

The adaptive limit differs from the predeclared equality limit U.
These saved rows establish neither a cause nor a failure of an
ideal-real transformer theorem.

## Replay and accounting

Run from the repository root with standard-library Python on Linux.

```sh
python3 -B -S research/phocus-comparison/replay.py
python3 -B -S research/phocus-comparison/test_replay.py -v
```

[primary.json](primary.json) records the frozen commit, tree and ten
file hashes for use across rebases. After all eight
successes an external copy script expected a relative path and received
an absolute one. The originals were recovered byte-for-byte without
rerunning. Repeated outputs were compared bytewise before sharing.
Replay checks the freeze and manifest, regenerates targets and validation,
and verifies all 38 original hashes by reconstructing the files in
memory. Only structured phases and a fixed banner enter the error
stream reconstruction. Private logs remain external. The tests
check this archive and selected mutations. They cannot verify the
original environment or establish general solver soundness.

Across eight launches wall time totaled 44.471 s. Inner phase CPU totaled
36.304 s, including first-use proofs where applicable. Independent
parent validation added 0.266 s wall and 0.207 s CPU. Setup wall was
10.600 s including 10.545 s translation preflight. Target construction
took another 0.0085 s and 0.0089 s wall in boundary order. Batches
share rows across queries. See [RUN.md](RUN.md) for phase scope and
limits, subject to the accounting warning above.

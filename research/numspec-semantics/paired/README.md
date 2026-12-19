# Sharp CFL certificates from eight quadratic-field answers

The executable entry point is `NumSpec.Paired.discover r`. Its only input is
`r : RealProbes.Sector → ℚ × ℚ`. Each sector supplies **two exact rationals**
`(u,v)` representing the value `u + v√2` at [`RealProbes.probe`](../realprobes/Upper.lean).
The result is either `.invalid` for incompatible data or `.accepted d` with
a rational radius and a ternary ray certificate. To decide whether a
compatible input admits a strictly positive bound, use `answer r`. This
returns false for both an invalid input and an accepted radius of zero.

The [promise](../identify/Identify.lean) requires a flux in
`Language.Quadratic` with F(x,x) = x²/2 for every real x. Equivalently, the
function has rational homogeneous quadratic pieces on the eight closed
cones and satisfies that diagonal identity ([`Optimal.promised_iff`](../optimal/Optimal.lean)).
Compatibility proves the existence of a promised match. It cannot establish
that an unknown source belongs to this class.

## Reconstruction and rejection

In sector `(i,j,first)`, the probe is the axis generator plus √2 times the
diagonal generator. Its weights in the formula A x² + B xy + D y² give
the pair (A + 2D, B). The axis sign is i when `first` is true and j otherwise.
The [recovery code](Recovery.lean) uses

```text
A(first,i)   = r(i,i,first).1 − 1
D(i,j)       = (r(i,j,true).1 − A(true,i)) / 2
B(i,j,first) = r(i,j,first).2
```

The promise fixes D(i,i) = 1/2. The Boolean `compatible` checks both such
diagonals and compares the re-encoded pair with the given pair for every
Boolean triple. In particular, the two off-diagonal rational parts with
`first = false` must agree with diagonals derived using `first = true`.

* `realizes_iff` and `unique_replies` use `RealProbes.split_answer` to prove
  that every promised flux has exactly one array of pairs.
* `compatible_iff` characterizes compatibility by existence of a promised
  flux with the specified real values. `witness` gives the compiled table
  `flux r` as such a flux. `accepts_iff` proves discovery succeeds exactly
  on compatible data.
* `recover` and `reconstruct` recover the table and the evaluations at
  **all** real inputs for every promised match. `spec` gives the certificate
  returned by [`Discover.burgers`](../discover/Burgers.lean), its radius in
  [0,1], nine coordinates in {−1,0,1}, and `Join.Sharp` on the promised
  source. The same certificate passes `Center.certify` on both the compiled
  flux and the source. In `coefficients_eq`, equality at weights (1,0),
  (0,1), and (1,1) gives identical sector coefficients in both orientations.
  Hence the solver makes the same choices, including ties (`solve_eq`).
  For nonnegative bounds, monotonicity holds exactly up to the radius.
  Above it, each positive step ratio admits a strict counterexample.

[Examples.lean](Examples.lean) gives all eight pairs for local Rusanov.
`local_realizes` verifies the data and `local_third` checks the returned
radius 1/3 and certificate. Changing (15/4,2) to (19/4,2) in sector
`(true,false,false)` leaves the candidate coefficients unchanged
(`same_table`) but fails the comparison (`reject_conflict`).

## What counts as a query

* [`Optimal.optimal`](../optimal/README.md) counts rational positions with
  one rational answer each. Fourteen calls are necessary and sufficient
  for deterministic positivity decisions on the promise class.
* [`RealProbes`](../realprobes/README.md) allows exact real observations.
  [`local_run_lower`](Decision.lean) allows arbitrary real positions chosen
  adaptively. On the local flux a correct deterministic decision policy
  needs at least eight calls. A shorter run replays unchanged on a promised
  flux of sharp radius zero by `RealProbes.matching_sharp_zero` and
  `Adaptive.RunFrom.replay`.
* The executable takes eight fixed field answers, or **sixteen rational
  coordinates**. `answer_iff` proves its positivity decision for promised
  data. The field representation is supplied directly. There is no decoder
  for arbitrary reals or approximations. Ordinary floats cannot be treated
  as exact field answers. The call count implies no savings in bits,
  arithmetic, or running time over fourteen rational samples.

## Focused replay

From the repository root with the pinned dependencies already built, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/paired/replay.py
```

[replay.py](replay.py) uses the [discovery core](../discover/replay.py)
via the optimal replay and checks all three results in one Lean module.
It runs pinned Lean with `-j1` and warnings as errors, verifies the two
center evaluations, and checks every axiom report against `propext`,
`Classical.choice`, and `Quot.sound`. The default library search uses
`lean/.lake/packages/*/.lake/build/lib/lean`. Set `LEAN_PATH` to a
path-separated list of absolute library directories to override it.

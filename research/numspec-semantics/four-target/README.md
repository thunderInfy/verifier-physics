# Sharp Burgers CFL interval from four raw observations

[Bridge.lean](Bridge.lean) proves `IndependentFour.fourObservationClaim` with
the exact type `IndependentFour.FourObservationClaim` from [Target.lean](Target.lean).

For real A, B, C, W observed at (t, 0), (0, −t), (−t, t), (t, −t) with t > 0,
put T = t², a = 2A/T − 1, b = 2B/T − 1, z = −2C/T and k = W/T.
We use the [normalized theorem](../four-data/Four.lean) for arbitrary real
two-point fluxes satisfying F(x, x) = x²/2. Competitors need only match at t.
We assume no regularity, homogeneity or syntactic form.

## Proof map

- `consistent_iff`, `update_eq`, `inBox_iff` and `monotoneUpdates_iff` identify
  the update x + λ(F(l, x) − F(x, r)) with the normalized update. For every
  λ > 0 it must preserve coordinatewise order on [−c/λ, c/λ]³. Each coordinate
  x thus satisfies λ|x| ≤ c. The condition c > 0 enters in `attains_iff`
  and remains explicit in `attainable_iff`.
- `observations_iff` and `scaledObservations_iff` translate all four values.
  `dataConditions_iff` identifies A, B ≥ T/2, C ≤ 0 and W ≥ max(A, B)
  with a, b, z ≥ 0 and k ≥ max((1 + a)/2, (1 + b)/2).
- `maximum_eq` gives M/T = max(1 + D, k + m/2) for all data, with
  D = max(a, b, (a + b + z)/2) and m = max(z, |a − b| − 1).
  The last term is (W + |A − B| − T/2)/T. For admissible data,
  `maximum_pos` gives M > 0 before `upper_eq` converts the reciprocal.
- `positive_iff` and `inadmissible` use `Four.positive_iff` to decide existence.
  `attainable_interval` uses `Four.exists_iff` to prove set equality with
  (0, T/M]. `simultaneous` uses one witness from `Four.simultaneous` at T/M
  for all four evaluations scaled by (s/t)² at every s > 0.

## Statement provenance and scope

A separate Codex CLI 0.177.3 session (`gpt-6.3-astra`, high reasoning effort)
received only [claim.tex](claim.tex) as mathematical input and wrote the
propositions. The session record shows three audited calls with no outside
paths or network flags.

Prompt task excerpt (full brief SHA-256
`0777d5d0190616b6a4b99e7b85da7f0663e644f1868f92826279762261bd414b`)

> Translate only the supplied mathematical excerpt claim.tex into an independent Lean 4 statement. Produce a standalone Target.lean with import Mathlib, a fresh namespace IndependentFour, real-valued definitions and a top-level def FourObservationClaim : Prop comprising all three claims. State the admissibility of some positive number iff the data conditions, the exact positive interval under those conditions, and existence of a single flux working at the upper endpoint across scales. Use the raw observations and the formula as written. Give the statement directly in the mathematics of the excerpt. Do not try to prove it or inspect any other materials. No proof holes, axioms, opaque declarations, elaborator extensions, network, installs, subworkers, repo or external files. There is no Lean installation supplied. Read for syntax and quantifiers. Keep necessary explanations short, in comments.

This checks one independent translation of our draft claim. Readers judge
its fidelity to the prose. The check establishes neither independent discovery
nor priority. Arbitrary sample locations and compilation to solver syntax
are outside its scope.

## Focused offline replay

With the pinned Lean toolchain and prebuilt dependencies, run from the repository root

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/four-target/replay.py
```

[replay.py](replay.py) accepts absolute library directories in `LEAN_PATH`
or defaults to `lean/.lake/packages/*/.lake/build/lib/lean`. It checks both
input hashes, preserves the complete target including `import Mathlib` and
assembles each project fragment once. It runs
`lean -j1 -DwarningAsError=true --stdin` in `lean/` and requires exactly one
report per theorem in order (83 inherited and 17 new). Unexpected output
or axioms outside `propext`, `Classical.choice` and `Quot.sound` fail the check.

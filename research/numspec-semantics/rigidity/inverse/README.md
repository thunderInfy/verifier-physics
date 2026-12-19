# Synthesize a CFL-optimal Burgers flux

[Inverse.lean](Inverse.lean) takes three exact rational observations
`x = F(1,0)`, `y = F(0,−1)`, and `w = F(−1,1)`. In
`NumSpec.Rigidity.Inverse`, the executable entry point is

```lean
synthesize (x y w : ℚ) : Option (Flux × Rays.Certificate)
```

For example, append this to the assembled Lean module to inspect the
discovered radius and run the checker on the returned pair.

```lean
open NumSpec NumSpec.Rigidity.Inverse

#eval (synthesize (3/4) (3/4) (-1/2)).map fun (f, d) =>
  (d.radius, Center.certify f d)  -- some (1/2, true)
```

## Construction and guarantees

The solver computes the three defects and the least feasible budget from
[the joint theorem](../joint/README.md).

```text
a = 2x − 1        b = 2y − 1        z = −2w
m = max(a, b, (a + b + z)/2)        u = min(z, m − a)
```

If any defect is negative, the solver returns `none`. Otherwise it splits
the mixed defect into `u` and `z − u`, compiles `Joint.flux m a b z` and
returns the expression with the certificate from
[`Discover.burgers`](../../discover/Burgers.lean).

* `compile_quadratic` proves membership in [the quadratic grammar](../../language/Grammar.lean).
  `eval_compile` proves equality with the real construction at every pair of states.
* `synthesize_complete` proves that nonnegative defects always give a
  returned pair. Given an equality `h : synthesize x y w = some (f, d)`,
  `synthesize_sound h` gives a `Solution x y w f d`. Its fields include
  exact rational observations, real Burgers consistency, discovery acceptance,
  `checked.certified : Center.certify f d = true` and a positive radius
  `d.radius = optimum x y w = 1/(1 + m)`.
* `Solution.monotone` gives monotonicity at this radius.
  `Solution.optimal` and `upper_bound` compare with **every** consistent
  real flux matching these three values. Any CFL threshold under which
  such a flux is monotone is at most the returned radius.
* `rejected_iff` characterizes `none` by the absence of a consistent matching
  real flux with **any positive** monotonicity CFL. At zero the box contains
  just the zero triple, so monotonicity there imposes no restriction.

The proof uses `Joint.simultaneous` for attainability and
`Joint.radius_isGreatest` at scale one for the upper bound. Discovery's
`FiniteSpec.sharp` applies in both directions. The candidate's monotonicity
forces the discovered radius to be at least the optimum, and the certificate's
own monotonicity puts it under the universal bound.

## Local Rusanov example

The `Examples` theorems evaluate `Paper.localFlux` at the three inputs,
giving `(3/4, 3/4, −1/2)` and defects `(1/2, 1/2, 1)`. Here `m = 1`.
The fourth input distinguishes two fluxes with the same observations.

| Flux | Checked radius | Value at (1, −1/2) |
| --- | ---: | ---: |
| Local Rusanov | 1/3 | 17/16 |
| Synthesized | 1/2 | 15/16 |

`Examples.rejected_sample` uses `(1/2, 1/2, 1/4)`, whose mixed defect is negative.

Matching three inputs implies neither flux equivalence nor identical
numerical performance or accuracy. The guarantee concerns the real
three-point monotonicity condition. The solver works on Lean `Flux` trees
with rational coefficients and makes no claim about serializing arbitrary
rationals through a file grammar.

## Focused offline replay

With the pinned toolchain and prebuilt libraries, run from the repository root

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rigidity/inverse/replay.py
```

[The replay](replay.py) uses absolute library directories from `LEAN_PATH`
when supplied, defaulting to `lean/.lake/packages/*/.lake/build/lib/lean`.
It assembles the discovery core once, then appends the rigidity, sharpness,
joint and inverse fragments. Lean runs with `-j1 -DwarningAsError=true --stdin`.
Each expected axiom report must appear exactly once by name, allowing only
`propext`, `Classical.choice` and `Quot.sound`.

# First compact disagreement for local Rusanov

For a rational box bound $c$, put $T=2^{215}$. The exact and rounded
checks agree on **every compact dyadic witness at every positive integer
precision** exactly when $c<4/T$. This is a threshold for simultaneous
agreement. It gives neither a precision cutoff for arbitrary $c$ nor a
sharp bound at each individual precision.

[FirstCompact.lean](FirstCompact.lean) proves three theorems in
`NumSpec.Edge` for `Paper.localFlux`.

* `compactDyadic_before_first_false` proves both checks false below $4/T$.
* `compactDyadic_first_hit` exhibits a single compact witness with a true
  rounded check at one bit and a false exact check for every $c\ge4/T$.
* `compactDyadic_first_disagreement_iff` combines these statements.

The [exact check](../Checker.lean) and [rounded check](../rational-operation-rounding/OperationRounding.lean)
share the step, box and order guards. The rounded check takes the inputs
directly and uses binary nearest-even rounding with unbounded exponents
at the specified operations. A true verdict requires a strict update drop.

## Why agreement ends here

Let $x=2^{-106}$ and $s=2^{-109}$. At step $s$ take
$u=x(-4,-3,-3)$ and $v=x(-3,-3,-3)$. The largest guard product is $4/T$.
In units of $x^2/4$ the common exact right interface is 18 and the exact
left interfaces are 17 and 18. At one bit the right interface becomes 16
and the left interfaces become 32 and 16. In units of $x$ this gives

| Mode | Update at $u$ | Update at $v$ |
| --- | ---: | ---: |
| Exact | $-3-1/(4T)$ | $-3$ |
| One bit before final rounding | $-3+4/T$ | $-3$ |
| One bit after final rounding | $-2$ | $-4$ |

The update argument at $v$ lands exactly on a tie. Both box guards
continue to pass for this same pair as $c$ increases.

## Why earlier drops are impossible

[Compact dyadic inputs](../rational-dyadic-exact/DyadicExact.lean) have
power-of-two reduced denominators. Absolute numerators and denominators
are below $10^{32}$ for states and $10^{33}$ for steps. Thus the
[guard grid](../rational-guard-grid/GuardGrid.lean) writes the inputs as
$jx$ and $ks$ for integers $j,k$. With passing guards below $4/T$,
$k\ge1$ and $k|j|<4$. For $k>3$ both triples vanish. Otherwise it suffices
to consider indices between $-3$ and $3$.

[Exact safety](../rational-state-limit/StateLimit.lean) covers this interval.
The [inherited classification](../rational-state-classification/StateClassification.lean)
also covers the rounded check for $p\ge214$. For smaller precisions the
proof works directly with physical inputs.

1. The binade endpoints lie on the rounding grid even at one bit.
   Monotonicity on a grid, the endpoint bounds and sign symmetry give
   monotonicity across binades and $|\mathrm{RN}_p(y)|\le 2|y|$.
   Applying the latter bound at each operation gives an interface bound
   $2^{-200}$ and an absolute correction at most $2^{-111}=x/32$.
   A center increase of at least $x$ therefore orders the arguments of
   the final rounding for arbitrary neighbors.
2. For equal centers at five bits or more, squares, sum, jump and speed
   product have grid numerators of magnitude at most 18. The
   [scaled integer lemma](../rational-scaled-integer/ScaledInteger.lean)
   and [exact binary shifts](../rational-flux-grid/FluxGrid.lean)
   leave only the last rounding of the exact interface. Its order follows
   from [exact interface monotonicity](../rational-strict/Strict.lean).
   At four bits Lean checks the six adjacent comparisons in each of
   seven rows. At one to three bits it checks the row for center zero.
   Integer induction extends each row to arbitrary ordered neighbors.
   Reflection gives the other interface order.
3. For positive centers at one to three bits, rounding the two endpoints
   of the correction interval gives the same value except at the one-bit
   center $3x$. Two short interface checks then give a difference of at
   least $2^{-214}$ away from the maximal corner. The positive step is at
   least $s$, so the update rounds to $2x$ there. At the maximal corner
   the correction vanishes and the tie rounds to $4x$. Reflection and
   sign reversal cover negative centers.

## Independent controls

[replay.py](replay.py) uses the inherited [Fraction trace](../rational-operation-rounding/replay.py)
and [verdict controls](../rational-state-classification/replay.py).
Each evaluation compares all six guard products, the guards, both rounded
interfaces per triple, rounded differences and corrections, exact and
rounded outputs and both verdicts. These checks supply no proof premises.

* Three cases use the separating witness at $4/T$ and $4/T\pm1/T^2$.
  Just below the threshold only the lower box fails.
* Five cases cover both one-bit corners and left interface drops at
  one, two and three bits that leave the rounded updates tied.
* Nine cases compare zero centers at 1, 2, 3, 4, 5, 53, 213, 214 and
  512 bits. Two more vary the step to $2s$ and $3s$.
* Four cases fix the center at $3x$ and increase the left neighbor from
  $-3x$ to $-2x$. At 4, 5 and 214 bits the rounded updates tie. At 512
  bits they increase strictly.

## Pinned offline replay

Run from the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
and prebuilt packages. Set `LEAN_PACKAGES` to an absolute package directory
when using another prebuilt tree.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-first-compact/replay.py
```

The driver calls the [guard-grid replay](../rational-guard-grid/replay.py)
once and appends one stage. The [cached loader](../rational-mixed-precision/replay.py)
can inject that parent into [checked_stage](../rational-shared-precision/replay.py).
The [prefix checks](../rational-outer-order/replay.py) pin counts, lengths
and SHA-256 digests on all three pairs of streams, including the
[duplicate command check](../rational-outcomes/replay.py).

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Guard grid | 981 | 1,346 | 2,356,831 | 108,162 |
| First compact | 28 | 23 | 87,295 | 3,195 |
| Full | 1,009 | 1,369 | 2,444,126 | 111,357 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Guard grid | `1bc96d6f409a945c8e921c6fcc08b06f8fc4731fc6fe76c97f3912df35879db0` | `8bb4711d5906bbcb83d7f7d010c2239e3d490f51ffe05e7edfa6209bc3ed36e0` |
| First compact | `f4de95862ed8c42da19554ee89227e94a4cce22fd10ba4a496192b448b6bfd87` | `ddba32277782cc8301981874bff26efac26172b7226bd36bc8db81682d738b47` |
| Full | `6f8efd644806c4de0cae2e02df8fa3682f25dfc5b5f1b65fb7d455ae5b10de76` | `b4fd7b5219dfff9ec7d104e08502ed5849a9dbfdbb56bdd00246c57293b066f4` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 2,400-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. Each new
declaration must report exactly `propext`, `Classical.choice` and
`Quot.sound`. The proofs rely on the Lean kernel and pinned libraries.
The replay additionally relies on Python, local sources and subprocess
transport.

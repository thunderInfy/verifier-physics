# Sharp exact CFL limit for compact dyadic states

For the [local Rusanov flux](../Checker.lean), set $N=10^{32}$ and
$C=N/(3N-2)$. The exact checker returns false on **every** witness with
compact dyadic states if and only if the rational bound satisfies $c\le C$.
The step can be any rational. The checker tests positivity, both boxes
$r|x|\le c$ and componentwise order before a strict update decrease can
give a true verdict.

A [compact dyadic triple](../rational-dyadic-exact/DyadicExact.lean)
has three rational coordinates. In lowest terms each denominator is a
power of two, including one. Both the denominator and the absolute
numerator are strictly less than $N$.

[StateLimit.lean](StateLimit.lean) proves two results in `NumSpec.Edge`.

* `compactDyadic_exact_holdsOn` gives monotonicity for every positive
  real step on any list of `MarginState` values when $c\le C$.
* `compactDyadic_exact_safe_iff` characterizes universal safety of the
  rational check under just the two `CompactDyadicStates` hypotheses.

The domain matters. For unrestricted real triples and positive real
steps, [`local_holds_iff`](../rational-gap/Gap.lean) gives the sharp
bound $1/3$. Restricting the states increases the limit by exactly
$2/(3(3N-2))$. These results concern exact arithmetic only and make
no assertion about rounding.

## Why the limit is safe

Taking absolute values preserves the denominator and the magnitude
of the reduced numerator. For $|x|<|y|$, apply
[`margin_spacing`](../rational-verdict-margins/VerdictMargins.lean)
to those two magnitudes. Its relative gap bound gives

$$
|y|\le N(|y|-|x|),\qquad |x|\le \rho |y|,
\qquad \rho=(N-1)/N.
$$

If $a$ and $b$ both have magnitude strictly below $|y|$, the triangle
inequality gives $|a-b|\le |a|+|b|\le 2\rho |y|$. This is
[`SignedSpan`](../rational-cap/Cap.lean) on any such list. The same
file's `local_span_safe` proves monotonicity up to and including
$1/(1+2\rho)=C$.

For one witness concatenate its two triples into a list of six entries.
Each triple satisfies [`OnLevels`](../rational-levels/Levels.lean) for
that list, even with repetitions. By `not_holdsOn_iff`, a true verdict
would contradict the list result.

## Why every larger bound fails

Choose $s=(N-1)/2$ and $t=N/2$. The first has reduced denominator two
and the second is an integer. Both meet the strict size bounds, and
$s/t=\rho$. Use the ordered triples

$$
u=(-s,s,-s),\qquad v=(-s,t,-s),\qquad r=c/t.
$$

For $c>C$ the step is positive and the largest guard product is $rt=c$.
With both neighbors equal to $-s$, the flux difference at center $b$
is $b(b+s)$ for $b=s,t$. The [center change and upper secant
identities](../rational-three/Three.lean) therefore give

$$
H(u)-H(v)=(t-s)\bigl(r(t+2s)-1\bigr).
$$

Since $t/(t+2s)=C$, this difference vanishes at equality and is strictly
positive for every larger bound. The same pair realizes both the
maximal magnitude ratio and the full signed span.

## Independent controls

[replay.py](replay.py) computes both interface fluxes and updates with
Python `Fraction` arithmetic. It checks the expected order of the updates
and identifies each failed guard independently. Lean evaluates the
original checker, both updates, both center denominators and all four
guards against these values.

The 14 controls include the extremal pair and its reflection at $1/3$,
$C$, $C+10^{-80}$ and $1/2$. They exercise denominators one and two
in both orders. A mixed pair uses the step $1/(10^{45}+3)$. The last
five cases isolate a zero step, a negative step, failed ordering and
each box failure separately. The box failures retain a strict decrease
by keeping the step from just above $C$ and lowering the bound to $C$.
None of the evaluations supplies a proof premise.

## Pinned offline replay

Use the [pinned Lean toolchain](../../../lean/lean-toolchain) and
prebuilt packages. From the repository root, for a local package tree,
run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-state-limit/replay.py
```

For an external package tree, set `LEAN_PACKAGES` to its absolute path
before exporting `LEAN_PATH`. The driver calls the
[parent replay](../rational-verdict-sharp/replay.py) once. Its pinned
directory tree is `35853c6efae377971daa4c687d6d38247f5f6534`.
`stage()` returns just the new source and expected output, including
`REPORTS` and `CASES`. This lets the inherited
[`checked_stage`](../rational-shared-precision/replay.py) reconstruct
the suffix independently. `replay()` joins both streams with `assemble`
for one Lean module. Each part and the whole pass through
[`check_prefix`](../rational-outer-order/replay.py), including
[`check_inventory`](../rational-outcomes/replay.py) for counts and
duplicate rejection.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 922 | 1,052 | 1,681,225 | 100,639 |
| State limit suffix | 5 | 14 | 17,823 | 599 |
| Full module | 927 | 1,066 | 1,699,048 | 101,238 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239` | `f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878` |
| State limit suffix | `3626683a2da2d4b7d62956ff5eab623ba809abfb1c9992b5e953231fbc57df34` | `b4921fa0173d9fd9e537b3532ab1001d94f130bc65a5f20f96d0bc9adc5bd93a` |
| Full module | `1aeb978e01a0dfdffe9c3c77b5ff70729fcc6a3283d84fbea2ef341560ce9435` | `14292ca7ea511a5a796fd1d658ea954df9604a6194921978b6a589d19468bcff` |

The inherited [verifier](../rational-diagnosis/replay.py) runs
`verify(*replay(), timeout=1800)` with
`lean -j1 -DwarningAsError=true --stdin`. It requires exit zero,
byte-for-byte stdout agreement and empty stderr. All five new
declarations, including `stateLimit_abs`, `stateLimit_ratio` and
`stateLimit_drop`, must report exactly `propext`, `Classical.choice`
and `Quot.sound`. Proof checking relies on the Lean kernel and the
pinned libraries. The transcript checks also depend on the local
sources, Python and subprocess transport.

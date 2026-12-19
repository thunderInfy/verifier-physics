# Adaptive flux queries can miss a zero CFL radius

Suppose a deterministic policy queries the exact values of
`F = Paper.localFlux` at real pairs and stops. For **every** real
`ε > 0`, [`NumSpec.Adaptive.matching_run`](Queries.lean) gives a
rational-coefficient `Flux` term `g` such that

- the same policy asks the same questions in the same order, receives
  equal answers, and returns the same output on `g`,
- `|g(p,q) − F(p,q)| < ε` everywhere on the unit box,
- both fluxes satisfy `f(x,x) = x²/2` and `f(t p,t q) = t² f(p,q)`
  for every real `t ≥ 0`, and
- their sharp CFL radii are `1/3` for `F` and `0` for `g`.

Here [`Join.Sharp`](../join/Positive.lean) characterizes monotonicity at
every nonnegative bound. Above the radius it supplies a strict violation
for every positive step ratio. Thus even an arbitrarily tight uniform
error guarantee around this reference, together with the exact finite
observations, can miss the loss of **every** positive monotonicity bound.

## How the proof works

[`Protocol.lean`](Protocol.lean) defines `Policy X Y Z` on a history of
query-answer pairs, newest first. A decision is either `Sum.inl x` to
ask or `Sum.inr z` to stop. `Run π f xs z` starts with empty history and
records the queries in execution order. `RunFrom.replay` transfers a run
by induction. Each common answer leaves equal histories for the next
decision. `RunFrom.unique` proves uniqueness of the query list and output
given the policy, oracle and initial history. There is no fuel bound or
requirement to terminate on other inputs. The types are arbitrary, so
one can also use rational pairs and impose a length restriction on `xs`.

[`Uniform.lean`](Uniform.lean) adds `(1, ε)` to the list given to
[`Invisible.small_cut`](../invisible/Finite.lean). This adds
no query to the run. It forces the rational cut to satisfy
`0 < e ≤ ε` as well as `e ≤ 1/2`. The [perturbation](../invisible/Flux.lean)
vanishes at all queries, even those outside the unit box. Globally,

```text
m = min(q, e p − q)
|g(p,q) − F(p,q)| = max(0, m)² / e ≤ e p² / 4.
```

For `m ≤ 0` the difference vanishes. Otherwise `m ≤ e p/2` by averaging
the two arguments of the minimum. This gives a uniform bound of `ε/4`
on the whole strip `|p| ≤ 1`. Yet for `p > 0`, raising the right state
from zero to `e p/2` increases the altered flux by `p² e²/16`. That
small increase suffices to reverse the update inequality as proved in
[`Invisible.drop`](../invisible/Flux.lean).

[`Queries.lean`](Queries.lean) applies replay to this construction.
`local_positive` proves that the reference has a positive bound.
`no_sound_yes` proves that a Boolean policy whose positive answers are
sound on the entire admissible class cannot return `true` on the
reference. Such an answer would also occur on a flux of radius zero.

## Scope of observations

The theorem concerns exact finite point observations. Equal exact
values also give equal data after the same deterministic rounding.
The uniform estimate alone does not imply equal rounded values at
arbitrary points, since a rounding threshold may lie between them.
No model of floating-point evaluation of a formula is assumed. A method
that inspects the syntax can see the cut directly. Symbolic inspection
and randomized policies are outside the theorem.

## Replay

From the repository root with the pinned Lean toolchain and prebuilt
packages available, run

```bash
bash research/numspec-semantics/adaptive/check.sh
```

Set `LEAN_PACKAGES` to override the default `lean/.lake/packages`.
The script concatenates the sources into a single module, runs
`lean -j1 -DwarningAsError=true --stdin`, and compares the complete
output with the expected diagnostics and axiom reports. Both protocol
proofs are axiom-free. The flux results use only `propext`,
`Classical.choice` and `Quot.sound`.

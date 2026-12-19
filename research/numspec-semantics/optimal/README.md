# Fourteen rational value queries are necessary and sufficient

[`NumSpec.Optimal.optimal`](Optimal.lean) proves the following equivalence
for every natural number `N`.

```lean
(∃ π : Policy (ℚ × ℚ) ℚ Bool, ∀ f, Promised f → ∃ xs b,
  Run π (oracle f) xs b ∧ xs.length ≤ N ∧ (b = true ↔ Positive f)) ↔ 14 ≤ N
```

One deterministic [policy](../adaptive/Protocol.lean) must work for the whole
promise class. It sees only the newest-first list of questions and answers.
It can choose any rational pair next or stop with a Boolean. Each question
returns one exact rational value `eval p q f` and counts once, including
repetitions. A run starts with empty history and lists the queries in order.
Only promised inputs require termination and correctness.

The bound measures worst-case query count. It excludes access to the input
formula, derivatives, and other oracles. It makes no claim about arbitrary
real queries, randomized policies, bit complexity, or running time.

## Promise and decision

`Promised f` requires [`Language.Quadratic f`](../language/Grammar.lean)
and the identity `eval x x f = x²/2` for every real x.
`promised_iff` proves that the functions represented are exactly the
consistent functions with rational homogeneous quadratic pieces on the
eight closed signed cones. In one direction, `Quadratic.resolved` and
[`Fan.resolved_coneQuadratic`](../reconstruct/Normalize.lean) give the pieces.
Conversely, [`Fan.represent`](../fan/Represent.lean) supplies a table whose
compilation belongs to the language and agrees everywhere. The representation
witness is used only in the proof.

`Positive f` asks for some real c > 0 satisfying
[`MonotoneUnderCFL f c`](../Checker.lean). For every real λ > 0, the update
must preserve componentwise order between any two input triples in the box
λ|state| ≤ c.

## Why fourteen suffice

`policy K` asks for [`QueryUpper.position`](../queryupper/Query.lean) at
the current history length until fourteen answers have arrived. It then
reverses the history and passes the stored replies in order to K.
`policy_run` proves for **every** oracle a that the query list is exactly
`List.ofFn position` and the output is `K (a ∘ position)`. Its induction
splits this list into the prefix already recorded and the remaining queries.
Taking K to be `QueryUpper.discover` returns the full discovery result.

For the decision, `answer` tests whether the accepted radius R is strictly
positive. [`QueryUpper.accepts`](../queryupper/Query.lean) ensures acceptance
even for R = 0. In `answer_iff`, `eval_cast` identifies the rational replies
with the real function values. Then `QueryUpper.step_iff` gives the threshold
c ≤ R for each positive λ and nonnegative c. If R > 0, take c = R.
Conversely, an admissible c > 0 implies R ≥ c by taking λ = 1.

## Why adaptivity cannot save a query on a yes input

`true_run_lower` assumes only that every true run on a promised input is
sound. For a particular true run, any promised flux matching its answers at
`xs.get` follows the same queries and returns true by `RunFrom.replay`.
Thus the transcript certifies positivity, and
[`QueryLower.positive_transcript`](../querylower/Lower.lean) forces length
at least fourteen.

In `optimal`, `RunFrom.unique` transfers correctness from the promised
terminating run to every true run. The [local flux](../language/Examples.lean)
is promised and has sharp radius 1/3 by
[`Join.Examples.local_third`](../join/Examples.lean), so a true run is
required. With fewer queries, `QueryLower.indistinguishable` gives a
matching promised flux with violations at every positive bound. Its sharp
radius is zero since at c = 0 the box contains only the zero triple.
The identical history would force the same answer for 1/3 and zero.

## Focused replay

From the repository root with the pinned packages already built, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/optimal/replay.py
```

[The driver](replay.py) uses the [discovery core](../discover/replay.py)
and checks one module with the pinned Lean, `-j1`, and warnings as errors.
It checks the two challenge evaluations and every axiom report, allowing
only `propext`, `Classical.choice`, and `Quot.sound`. The default libraries
are under `lean/.lake/packages/*/.lake/build/lib/lean`. Set `LEAN_PATH` to a
path-separated list of absolute library directories to override them.

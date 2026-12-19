# Pointwise detection with one rational comparison

[`pointwise_separation`](Pointwise.lean) fixes a geometric law on ℕ with
parameter 1/2. Every seed has positive mass. For every flux, the
[policy](../adaptive/Protocol.lean) at seed `n` asks exactly `probeQuery n`
at λ = 1/2 and returns the comparison bit. The law and the
[rational query enumeration](../rational-query/README.md) are independent
of the file. All acceptance events are measurable.

## What the bit means

For any expression tree `t` and index `n`, evaluate
`check ⟨t.compile, 1/2⟩ (probe n)` using rational arithmetic.
[`probe_answer`](../rational-query/Query.lean) proves that this executable
check returns `true` exactly when the [comparison](../adaptive-order/Boolean.lean)
`H(u) ≤ H(v)` returns `false`. The checker looks for a strict drop.

For example, double both triples of the [local Rusanov witness](../Checker.lean)
and halve λ to 1/2. With `u = (−4/5, 4/5, −4/5)` and `v = (−4/5, 1, −4/5)`,
`H` falls from 4/25 to 1/10, a drop of 3/50. At `n = Encodable.encode (u, v)`
the comparison returns `false` and `check` returns `true`.

## Why every checked false proposal can be detected

Consider any file decoding to `(true, t)` with
`Pipeline.run bytes = .certified d (some b)`. If `b = true`, every seed
accepts. If `b = false`, [pipeline sharpness](../pipeline/Pipeline.lean)
puts the radius strictly below 1/2. Even at radius zero, `Spec.counterexample`
gives a real drop at λ = 1/2. `File.update_eq` transfers it to the compiled flux.

[Rational checker completeness](../rational-complete/README.md) gives every
false `Claim` a rational counterexample at some positive rational ratio.
Here `fixed_ratio_witness` preserves λ = 1/2. By `probe_covers` the resulting
pair occurs in the enumeration, so `exists_rejecting_probe` gives a rejecting
seed. Run uniqueness excludes that seed from acceptance. Its positive mass
makes acceptance strictly less than one.

False acceptance probabilities still have supremum one. By
[`acceptance_le`](../random-order/Random.lean), any upper bound α < 1 on
all checked false proposals would also apply to the checked true `half_file`,
which every seed accepts. The proof gives no uniform detection rate, time
bound, executable random source or certificate of truth from finite tests.

## Offline replay

From the repository root, set `LEAN_PATH` to the absolute library directories
of the pinned prebuilt packages and run

```sh
uv run --offline --no-project --no-python-downloads python3 -B research/numspec-semantics/pointwise-order/replay.py
```

The [driver](replay.py) checks the [query replay](../rational-query/replay.py)
with 283 axiom reports and nine exact evaluations, then two completeness
reports and three pointwise reports. That gives 288 distinct axiom reports
and 297 output lines in all.

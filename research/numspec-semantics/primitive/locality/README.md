# A primitive bound violation hidden from finite samples

[`NumSpec.Primitive.Locality.indistinguishable`](Locality.lean) starts with any
fixed real two-state flux F satisfying `Rigidity.Consistent F` and
`Rigidity.UnderCFL F 1`. Thus F(p,p) = p²/2 on the whole line, and at each
ratio μ > 0 its conservative update preserves order on [−1/μ,1/μ]³.

For every target λ > 0, tolerance ε > 0 and finite list of real state pairs,
there is **one** real flux H with all the following properties.

- H is consistent, vanishes for p ≤ 0 ≤ q, and satisfies
  0 ≤ H(p,q) − F(p,q) < ε everywhere.
- H agrees with F on an open rectangle around each listed pair.
- [`Primitive.MonoAt H μ`](../Primitive.lean) holds for all 0 < μ ≤ λ and
  for all sufficiently large μ. The theorem leaves a gap between the ranges.
- `Primitive.Cost H λ` fails. For some 0 < t < 1/(2λ), the nonnegative
  [single-site peak](../peak/Peak.lean) P with P(0) = t and P(j) = 0 elsewhere
  has λ|D P j| < 1 for every integer j, yet (T H λ P)(0) = −λt²/4 < 0.

## What the samples specify

The list is given before H is chosen. For each listed (p₀,q₀) there exists
a radius r > 0 such that **every** pair with |p−p₀| < r and |q−q₀| < r
has identical flux values. This covers repeated pairs, axes, the origin
and pairs outside the target box. The radii can depend on the construction
and the pair. The queries specify no minimum radius. The theorem concerns
a finite list of state pairs and makes no claim about adaptive algorithms
or a restricted expression grammar.

## Construction and proof

Set R = 1/λ. Write X = max(p,0), Y = max(−q,0), M = max(X,Y),
m = min(X,Y) and A = M²/2. By induction on the list, `sample_cap`
chooses 0 < K < min(ε,R²) with K < (M/2)²/2 at each sample with M > 0.
Define

    t = K/(2R),     δ = t²/(4R),
    H(p,q) = max(F(p,q), min(A + Rm − Rδ, K)).

[`Shock.bounds`](../../shock/Shock.lean) gives 0 ≤ A ≤ F. Thus replacing
Rm − Rδ by R max(m−δ,0) has the same effect. The cap bounds the increase
by K. By `unchanged`, H equals F wherever m ≤ δ or A ≥ K, including the
consistency diagonal and p ≤ 0 ≤ q. In the latter region F vanishes by
rigidity.

For a sample with M = 0, taking r = δ keeps X ≤ δ throughout its rectangle.
For M > 0, taking r = M/2 keeps the new maximum at least M/2, so the new
quadratic bound exceeds K. This proves `agreement` without a continuity
assumption on F.

For 0 < μ ≤ λ the box radius S = 1/μ satisfies S ≥ R.
`Shock.exterior` reduces F to its quadrant function at (X,Y).
By `Shock.slots`, increasing either coordinate by h ≥ 0 within [0,S]²
raises that function by an amount in [0,Sh]. The same bound holds for
A + Rm by `Peak.G_increment` at S, since reducing the coefficient of m
from S to R reduces the increment and leaves it nonnegative. Translation,
capping and taking the maximum with F preserve the bounds.

In `mono_small`, increasing the outer states can only raise the update.
For a center change b ≤ B, the outgoing flux minus the incoming flux
increases by at most

    S [(B⁺ − b⁺) + (b⁻ − B⁻)] = S (B − b),

where z⁺ = max(z,0) and z⁻ = max(−z,0). Multiplication by μ leaves at
most B − b. This uses slot bounds on the given square only. For μ ≥ 1/δ
the square lies in m ≤ δ, so `mono_large` follows directly from F.

Finally, 0 < t < R/2. At (t,−t), `Shock.diagonal_upper` gives

    F(t,−t) ≤ t² < Rt + t²/4 < 2Rt = K.

Hence H(t,−t) = Rt + t²/4. The slopes (t,−t) occur at the peak
center, giving t − λH(t,−t) = −λt²/4. All slope magnitudes are at most t.
In `peak_failure`, [`Primitive.lower_step`](../Primitive.lean) rules out
`Cost H λ` because it would preserve the lower bound zero.

## Offline replay

From the repository root, with the pinned Lean toolchain and prebuilt
libraries, run

```bash
python3 research/numspec-semantics/primitive/locality/replay.py
```

The driver honors `LEAN_PATH` (use absolute library paths) and otherwise
looks under `lean/.lake/packages`. It extends the [shock replay](../../shock/replay.py)
with Primitive, Peak and Locality in one `lean -j1 -DwarningAsError=true --stdin`
invocation. It checks the complete ordered output against exact axiom reports
for the inherited lists, the Peak theorems and all public Locality declarations.
Every report must list exactly `propext`, `Classical.choice` and `Quot.sound`.

# Exact local Rusanov safety with compact dyadic steps and states

For every rational bound $c$, **all compact dyadic witnesses are safe
exactly when $c<M$**. At $c=M$ an ordered pair passes the guards and
its exact update strictly decreases.

Set $N=10^{32}$, $T=2^{215}$ and $C=N/(3N-2)$. The threshold is an
attained finite minimum over natural numbers.

$$
K(m)=\left\lfloor\frac{T}{3m-2}\right\rfloor+1,\qquad
B(m)=\frac{mK(m)}{T},\qquad
M=\min_{N/2<m\le N} B(m).
$$

[CompactExact.lean](CompactExact.lean) defines `compactExactK`,
`compactExactB` and `compactExactRange` in `NumSpec.Edge`.
The theorem `compactDyadicWitness_exact_failure_iff` equates existence
of a compact dyadic witness accepted by the [exact checker](../Checker.lean)
for `Paper.localFlux` with existence of an admissible $m$ with $B(m)\le c$.
The theorem `compactDyadicWitness_exact_minimum` proves attainment,
minimality, the strict safety criterion and the bounds

$$
C < M \le B(N-613518) < C + 2/10^{40}.
$$

The sample supplies an upper bound. The minimizing index remains
undetermined. With the same states and arbitrary rational steps,
[safety includes the endpoint](../rational-state-limit/StateLimit.lean)
$c=C$ and fails above it. This stage concerns exact arithmetic only.

## Proof

[Compact dyadic inputs](../rational-dyadic-exact/DyadicExact.lean) have
power-of-two reduced denominators. The denominator and absolute numerator
must both be below $N$ for each state and below $10^{33}$ for the step.
The checker requires a positive step $r$, componentwise order and
$r|z|\le c$ for each of the six coordinates $z$.

### A witness for every index

Use $s=(m-1)/2^{106}$, $t=m/2^{106}$ and $r=K(m)/2^{109}$. The
[reduced fraction bounds](../rational-encoding/Encoding.lean) and
divisibility by the original denominator give compactness. At $m=N$
the reduced denominator of $t$ is $2^{74}$. The largest step numerator
occurs at $N/2+1$ and is below $10^{33}$.

The pair $u=(-s,s,-s)\le v=(-s,t,-s)$ has maximum box product
$rt=B(m)$. The [center identity and secant](../rational-three/Three.lean)
give

$$
H(v)-H(u)=(t-s)(1-r(t+2s)).
$$

The floor plus one makes $K(m)$ the least natural $k$ satisfying
$k(3m-2)>T$, including when the quotient is integral. Thus the
difference is strictly negative.

### Recover an index from a drop

If $c\ge B(N-613518)$, that sample already works. Otherwise the
sample comparison gives $c<(N+1)/(3N-1)<1$.

By [outer monotonicity](../rational-strict/Strict.lean), increasing
either neighbor preserves or increases the update. A drop therefore
requires a large center contribution at one neighbor $z$. Write
$D(w)=\max(|w|,|z|)$ and $g(w)=D(w)(w-z)$. Orient the two centers
$u,v$ so that $x=D(u)\le y=D(v)$. Following the
[span argument](../rational-cap/Cap.lean), expand

$$
g(v)-g(u)=y(v-u)+(y-x)(u-z).
$$

Equal speeds leave only the first term, controlled by $ry\le c$.
Otherwise $y-x\le |v-u|$ and $|u-z|\le 2x$. If both neighbor
contributions after scaling by $r$ were at most the center increment,
the center identity would preclude a drop. Hence some pair of compact
magnitudes satisfies $0\le x<y$, $1<r(y+2x)$ and $ry\le c$ at the
original step.

As in the [state spacing proof](../rational-verdict-margins/VerdictMargins.lean),
take the larger reduced denominator $d$ of $x,y$. Then $a=dx$ and
$m=dy$ are natural numbers with $a<m$. At least one is a reduced
numerator, so $a<N$. The caps give $d\mid 2^{106}$ and the reduced
step denominator divides $2^{109}$. Consequently $k=rT/d$ is a
natural number and

$$
T<k(m+2a),\qquad km/T\le c<(N+1)/(3N-1).
$$

Cross multiplication yields $(N+1)(m-a)<2m$. Since $a<N$, a gap
$m-a\ge2$ would imply $2m\le(N+1)(m-a)$. Thus $m=a+1$ and
$N/2<m\le N$. Now $K(m)\le k$ and $B(m)\le c$.

Finally $B(m)>m/(3m-2)\ge C$ for every admissible $m$.
`Finset.exists_min_image` applies to the nonempty interval using
`Finset.mem_Ioc` for sample membership. No interval enumeration is needed.

## Independent controls

[replay.py](replay.py) uses Python `Fraction` and the
[exact flux and update](../rational-output-family/replay.py) at
$N/2+1$, $N-613518$, $N-1$ and $N$. It checks both $K(m)$ and
$K(m)-1$ as step numerators. For each step it tests $B(m)$, the
preceding product grid point $B(m)-1/T$, $C$ and $-1$. The previous
step also gets its own maximum box product and the grid point just
below it. These 40 controls check the four guards individually,
both update values and signs, their strict order, the exact verdict
and the formulas for $K$ and $B$. The previous step gives a strict
increase at these four indices. The controls supply no proof premises.

## Pinned offline replay

Run from the repository root with prebuilt packages for the
[pinned toolchain](../../../lean/lean-toolchain). Set `LEAN_PACKAGES`
to an absolute path if the package tree is elsewhere.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-compact-exact/replay.py
```

The driver appends one suffix to the
[state classification replay](../rational-state-classification/replay.py).
The module shares the earlier definitions and private lemmas.
[`check_prefix`](../rational-outer-order/replay.py) checks byte counts,
SHA-256 digests and the [command inventory](../rational-outcomes/replay.py)
for each row. [`checked_stage`](../rational-shared-precision/replay.py)
can reconstruct the suffix from `REPORTS`, `CASES` and the Lean file.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 968 | 1,326 | 2,318,865 | 106,739 |
| Suffix | 19 | 40 | 80,155 | 2,180 |
| Full replay | 987 | 1,366 | 2,399,020 | 108,919 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603` | `a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e` |
| Suffix | `3932486f4ed15cabd4b4ee554c81dc926c5d5c7022b0d6b500caf50d14d60c6c` | `9c90fcbca940e254d902e9c9c3a1015338fa80b54dfb50cd7c2555c3fe07882a` |
| Full replay | `2f13d42c4263e928ecdc66c516d47b7e05ed4b907cd416b40e588f38f362ed28` | `5200228c32ce4fcc0857e994eaed84818f1bd827f55ecc717faa63e22172c127` |

The inherited [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. The 19
new reports include all 13 private lemmas. Only `propext` occurs for
`compactExactK`, and `compactExact_triple` uses `propext` and `Quot.sound`.
The remaining declarations use those two and `Classical.choice`.
The proofs rely on the Lean kernel and pinned libraries. Replay also
relies on the local source tree, Python and subprocess transport.

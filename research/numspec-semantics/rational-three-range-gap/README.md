# The exact step-three gap

[ThreeRangeGap.lean](ThreeRangeGap.lean) extends the
[next verdict replay](../rational-next-verdict/replay.py) directly.
Both theorems in `NumSpec.Edge` concern one pair of rational triples.
They give no coverage result, rounded verdict, first failure or improved index.

## Local hypotheses

Write $S=\texttt{first428Lower}$, $B=2^{106}$,
$r=\texttt{first428Step}=3/2^{109}$ and $q=2^{-323}$.
All parameters below are integers. Form the coordinates in $\mathbb Q$,
casting $S$ before adding or subtracting signed offsets. Set
$x=X/B$, $x'=(X+n)/B$, $y=c-S$ and $y'=d-S$.

| $e$ | $u$ | $v$ | Far field |
| --- | --- | --- | --- |
| $-1$ | $(x,S+a,y)$ | $(x',S+b,y')$ | $d=c$ |
| $1$ | $(y,S+a,x)$ | $(y',S+b,x')$ | May move |

At each endpoint both absolute neighbor values must be at most the
center. Equality is allowed. Assume $n\ge 0$ and define

$$
\begin{aligned}
h &= b-a, & m &= d-c, & Q &= hB-en,\\
A &= 30h(c-2(a+b))-110h+15m(2b+c+d)+32n,\\
J &= AB^2+2n(11+15b)B-15en^2+30QX.
\end{aligned}
$$

Let $H$ denote the exact update for `Paper.localFlux` at $r$ and write
$\Delta=H(v)-H(u)$.

* `compactDyadic_three_range_gap` proves $5\cdot 2^{323}\Delta=J$.
* `compactDyadic_three_range_unit` adds $-2q\le\Delta<0$ and proves
  $J=-5$ and $n>0$.

## Proof

Scale the center, far neighbor and small neighbor by $B$ to obtain
integers $z,Y,Z$. The center sets both interface speeds, so expanding
the flux gives

$$
H/q=32B^2z-3\bigl(e(Z^2-Y^2)+2z(2z-Z-Y)\bigr).
$$

Subtract the two integer values to get $k=\Delta/q$.
The polynomial proof factors $5k-J$ as

$$
(15S-16B-11)(2Bn-10B^2h)+(e-1)m\,15B^2(c+d-2S).
$$

The first term vanishes by the value of $S$. The second vanishes
because $e=1$ or $m=0$. Thus $J=5k$. Under the drop hypothesis,
$k$ can only be $-2$ or $-1$.

Since $4$ divides $B$, substitution of $Q$ gives
$J\equiv en(n+2X)\pmod 4$. For even $n$ both factors $n$ and $n+2X$
are even. For odd $n$ the product with $e$ is odd. This excludes
$-10$, which has residue two. The remaining value $-5$ forces $n$
odd and hence positive.

## Controls

[replay.py](replay.py) evaluates both interfaces using Python
`Fraction`, computes each scaled integer update and $J$ separately,
and compares these values with Lean. It checks the residue modulo
five and the signed difference of squares modulo four. Compactness
uses the inherited dyadic field and step limits. The theorems require
no compactness test.

| Controls | Compact | Synthetic |
| --- | --- | --- |
| Moving left neighbor at the root and on either side | 3 | 2 |
| `pairOne` and its adjacent numerators | 3 | 0 |
| Both parities of $X$ and $n$ for each orientation | 8 | 0 |
| Small neighbor at and around the speed boundary | 2 | 4 |

The tie uses $(a,b,c,d)=(-2,1,2,3)$, $e=1$, $n=0$ and
$X=-3B/2$. Shifting $X$ by $s\in\{0,\pm1,\pm4\}$ gives
$J=90Bs$. The unit shifts exceed the compact numerator limit.
The far neighbor also ties the lower center in absolute value.
For `pairOne`, Lean checks both triples and the step against the
parent witness. Its gap is $-q$.

In the last row, the lower small neighbor is $-S$ or one numerator
unit to either side. Both exact speed ties satisfy the formula.
The two exterior samples violate the speed hypothesis and the
endpoint and gap equalities. These negative controls help detect
an incorrect speed choice.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and prebuilt
packages. From the repository root, set `LEAN_PACKAGES` to their
absolute packages directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-range-gap/replay.py
```

The driver assembles the parent once, appends the suffix and uses
[`checked_stage`](../rational-shared-precision/replay.py) to reconstruct
both streams. It checks command uniqueness and pins each inventory,
byte count and SHA-256 digest. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a timeout of 5400 seconds.
Success requires exit zero, empty stderr and byte-exact stdout.
Lean checks the proofs independently of the executable controls.
The seven axiom reports use only the following standard axioms.

| Declarations | Axioms |
| --- | --- |
| `threeRangeGapVal` | `propext` |
| `threeRangeGapPoly`, `threeRangeGapMod` | `propext`, `Quot.sound` |
| `threeRangeGapFace`, `threeRangeGapInt`, both public theorems | `propext`, `Classical.choice`, `Quot.sound` |

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 7 | 22 | 58751 | 800 |
| Full | 1493 | 3515 | 6942396 | 172095 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `5c95c45069eaa7651a3b2311124d0dd6de9dc0ad725b6b286552920b5ed50e8c` | `ac88a4d9c014f8619c19a2934c3a790ac4111fcfa7dccd7e345c072bbcab8fab` |
| Full | `95a89c3e5d8db72c16376a5691a85edea493f53bb797503576a59f028d5e8139` | `2db509dcea2fa77368af270aba482e85962fbea02131e33b9d877f82e3050de2` |

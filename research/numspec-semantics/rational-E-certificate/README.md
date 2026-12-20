# Integer certificate at the step-three boundary

[ECertificate.lean](ECertificate.lean) proves
`NumSpec.Edge.compactDyadic_E_certificate` for the exact update
`H Paper.localFlux first428Step` in the [checker](../Checker.lean).
Set $B=2^{106}$, $q=2^{-323}$, $r=3/2^{109}$ and
$S=86538280975580460475508272153669$. The [step and radius index](../rational-first-428/First428.lean)
give the boundary $E=rS$.

The centers are $S-i$ and $S$. The small neighbor moves from
$X/B$ to $(X+n)/B$, both of absolute value at most 4. The other
neighbor moves from $k-S$ to $K-S$. The integer $X$ can have
either sign. The remaining parameters are natural numbers with
$1\le i\le2$, $i\le k$, $2i+k\le6$, $k\le K\le8$ and
$n\le6$. With the small neighbor on the left we also require $K=k$.
In either orientation the absolute change in the exact update exceeds
$64q$. In units scaled by $2/r$ the threshold is
$128q/r=32/(3B^2)$.

This result takes the parameter bounds as hypotheses. It needs no
compactness assumption and makes no claim about localization, rounding
or verdicts. The [verdict proof](../rational-E-verdict/README.md)
obtains these hypotheses from [neighbor motion](../rational-E-motion/README.md)
and compares the strict bound with both rounding errors combined.

## Reduction to integers

The lower center dominates both absolute neighbor values since
$S-i\ge4$ and $i\le k\le8$. The upper center dominates them
as well. Equality is allowed in the speed comparison. For center $b$,
small numerator $Z$ and far deficit $m$, write $c=Bb$ and
$Y=B(m-S)$. Take $e=-1$ for a small left neighbor and $e=1$
for a small right neighbor. Expanding the two faces with speed $b$
gives the integer update in units of $q$,

$$
T_e(b,m,Z)=32B^2c-3\bigl(e(Z^2-Y^2)+2c(2c-Z-Y)\bigr).
$$

The lemma `eCertFaces` proves both identities directly from the
[local flux expansion](../rational-three/Three.lean). In the difference
$T_e(S,K,X+n)-T_e(S-i,k,X)$ the quadratic terms in $X$ cancel.
The result is $C+LX$ with $C=T_e(S,K,n)-T_e(S-i,k,0)$ and
$L=6(iB-en)$.

The kernel checks a nested list of rows in `eCertTable`. For each
$i$ it starts at $k=i$ and takes $7-3i$ values. For every
displacement it tests one left case and $9-k$ right cases. The
list membership proof covers the inclusive bounds above. Each test
requires both $u=C\bmod L$ and $L-u$ to be at least 665.
In particular $L>0$. For any integer $X$ write
$C+LX=u+L(\lfloor C/L\rfloor+X)$. A nonnegative multiplier
gives a value at least $u$. A negative multiplier gives a value at
most $u-L$. This covers both choices in a tie. Casting back to the
rationals and dividing by $2^{323}$ proves the stated strict bound.

## Independent checks

[replay.py](replay.py) evaluates the two face numerators separately
at scale $4B^2$ using integer arithmetic. It recovers the slope by
differencing the gaps at 0 and 1 and checks both bracketing numerators
in every row. The minima below range over **all integer numerators**
of the affine polynomial, without imposing either small-coordinate bound.

| Center deficit | Small neighbor | Rows | Minimum in units of $q$ | Minimizing $(k,K,n)$ |
| --- | --- | --- | --- | --- |
| 1 | Left | 28 | 665 | (1,1,5) |
| 1 | Right | 182 | 32451855365842672678315602055801 | (2,8,3) |
| 2 | Left | 7 | 64903710731685345356631204115139 | (2,2,3) |
| 2 | Right | 49 | 16225927682921336339157801028640 | (2,7,2) |

For example, the first minimum occurs at
$X=-378604979268164514580348690672279$, below $-4B$.
No compact attainment follows. Four Lean evaluations compare the
offset, slope, remainder and both adjacent signed gaps with the
integer computation. The first row has remainder 665. In the last
row the remainder is 957329733292358844010310260700116 and the
preceding translate is closer to zero.

Seven more evaluations compare the checker at both endpoints with
an independent rational computation using the maximum of the two
absolute states at each face. These include a speed tie, stationary
and moving far neighbors, both small-coordinate boundaries and the
left case $(i,k,K,n)=(2,2,2,3)$ at
$X=-319109911097452948003436753566647$.

## Offline replay

Run from the repository root with prebuilt packages for the pinned
Lean toolchain. Set `LEAN_PACKAGES` to their absolute package directory
if they are stored elsewhere.

```sh
LEAN_PACKAGES="${LEAN_PACKAGES:-$PWD/lean/.lake/packages}"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project python3 -B research/numspec-semantics/rational-E-certificate/replay.py
```

The only direct parent is [Directions428](../rational-428-directions/replay.py).
The driver checks the unique report and evaluation inventories, byte
counts and SHA-256 hashes of the parent, suffix and assembly. It also
reconstructs the suffix with [checked_stage](../rational-shared-precision/replay.py).
The [verifier](../rational-diagnosis/replay.py) uses one Lean thread,
warnings as errors and a 3600 second timeout. It requires exit zero,
empty stderr and byte-for-byte agreement on stdout.

All nine declarations have axiom reports. The four integer and Boolean
definitions use only `propext`. The table proof also uses `Quot.sound`.
The remaining three private lemmas and the public theorem depend only on
`propext`, `Classical.choice` and `Quot.sound`. The Python computations
supply regression checks. Lean proves the residue bounds by kernel
reduction independently of the generated evaluations.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Directions428 parent | 1294 | 2573 | 4698121 | 145229 |
| Certificate suffix | 9 | 11 | 15179 | 843 |
| Full module | 1303 | 2584 | 4713300 | 146072 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Directions428 parent | `ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6` | `cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7` |
| Certificate suffix | `a0275982b753dd0639e522d90e951d804eb1fe465a0e3c33e250732865af75f7` | `366901ae03826ea86d4cff3fca4388fdc03b53a4e7cdae9d8f6428dc9ffec3d9` |
| Full module | `a9aaf23a188801b279f9dc1fbc33b5d1451220dd39bd9693c13b2bfee99eebb3` | `e1c3eade6ee5c9c9c582acf59f7108de93901dd5118bfdd091d733e9aa69f27b` |

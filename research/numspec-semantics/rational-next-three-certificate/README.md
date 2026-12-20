# Exact gaps on the next step-three grid

[NextThreeCertificate.lean](NextThreeCertificate.lean) proves
`NumSpec.Edge.compactDyadic_next_three_certificate` for the exact
[checker update](../Checker.lean) $h=H(\mathrm{Paper.localFlux},r)$.
Use the [step and lower index](../rational-first-428/First428.lean) to set
$r=3/2^{109}$ and $T=\mathrm{first428Lower}+1=86538280975580460475508272153670$.
Write $B=2^{106}$ and $q=2^{-323}$.

The center changes from $T-i$ to $T-u$, the far neighbor from $j-T$
to $J-T$, and the small neighbor from $x=X/B$ to $x'=(X+n)/B$.
Here $X$ is an integer, $|x|,|x'|\le4$, and the natural indices satisfy
$u<i\le j\le J$, $2(i+u)+J\le11$ and $n\le9$.
The signed gap is the upper update minus the lower one.

* With the small neighbor on the left and $J=j$, the absolute gap exceeds $64q$.
* With the small neighbor on the right, the same bound holds except at
  $i=j=3$, $u=n=0$ and either $(J,x)=(4,-3/2)$ or $(5,-3)$.
  The updates agree exactly in both cases. The private theorem
  `nextThreeCertTies` also checks the two equalities directly.

The theorem assumes the index and field bounds. It establishes no
geometric coverage or rounded verdict.

## Integer proof

At the lower endpoint $i\le3$ and $i\le j\le11$ imply
$|j-T|\le T-i$ and $4\le T-i$. The upper endpoint satisfies
the same inequalities with $u,J$. Thus both maxima in the
[flux expansion](../rational-three/Three.lean) equal the center,
including when the far neighbor has the same absolute speed.
The lemma `nextThreeCertFaces` uses both orientations.

For a center deficit $a$, far index $b$ and small numerator $Z$, let
$c=B(T-a)$ and $Y=B(b-T)$. With $e=-1$ on the left and $e=1$ on
the right, the update divided by $q$ is

$$
U(e,a,b,Z)=32B^2c-3\bigl(e(Z^2-Y^2)+2c(2c-Z-Y)\bigr).
$$

Subtracting cancels the quadratic term in $X$. The signed gap in units
of $q$ is $C+LX$, where $C=U(e,u,J,n)-U(e,i,j,0)$ and
$L=6((i-u)B-en)$.

The kernel checks the following rows with `decide +kernel`.
For each $i,u$, the index $j$ runs from $i$ through $11-2(i+u)$.
Each $j$ and each of the ten displacements gives one left row and
one right row for every $J$ from $j$ through the same upper limit.
List membership follows from the hypotheses by integer arithmetic.

| $(i,u)$ | Left | Right |
| --- | ---: | ---: |
| $(1,0)$ | 90 | 450 |
| $(2,0)$ | 60 | 210 |
| $(2,1)$ | 40 | 100 |
| $(3,0)$ | 30 | 60 |
| $(3,1)$ | 10 | 10 |
| $(3,2)$ | 0 | 0 |
| Total | 230 | 830 |

Write $s=C\bmod L$ and $m=\lfloor C/L\rfloor+X$.
In 1,058 rows, both $s$ and $L-s$ exceed 64. Then $s+Lm$ is at
least $s$ when $m\ge0$ and at most $s-L$ otherwise. In the two
remaining rows the test verifies $s=0$, $L>64$ and the exact value
of $-C/L$. Only $m=0$ gives equality. Dividing the root by $B$
gives the two small coordinates above. The integer bound transfers
to the rational gap by division by $2^{323}$.

## Independent controls

[replay.py](replay.py) computes both faces with exact `Fraction`
arithmetic, using the maximum absolute input at each face. It compares
both endpoints and the signed difference with the integer model at
$X=-\lfloor C/L\rfloor-1$ and $X=-\lfloor C/L\rfloor$ in every row.
At an integral root it also checks the next numerator. These 2,122
samples include exactly two zeros. Moving one numerator in either
direction from either tie gives signed gaps $-18Bq$ and $18Bq$.

The enlarged table ranges over all integer numerators. Some samples
lie outside the field bounds. The smallest nonzero magnitude is $65q$,
on the left at $(i,u,j,J,n)=(1,0,3,3,5)$ and
$X=-135216064024344469492981675240107$. Both small fields have
magnitude below four. The odd lower numerator stays unchanged on
reduction and exceeds $10^{32}$ in magnitude.
[Compact dyadic states](../rational-dyadic-exact/DyadicExact.lean)
require a reduced absolute numerator and denominator each below
$10^{32}$, with power-of-two denominator. No sharpness claim follows
for compact inputs.

Ten Lean evaluations compare the original updates, integer values,
signed gaps, field bounds and compactness with the controls. They cover
both ties and their four neighbors, the minimum, the upper field
boundary, and compact examples of both signs. The compact left example
has $(i,u,j,J,n)=(1,0,2,2,5)$ and $X=-54086425609737787797192670096048$.
Its signed gap is $-85q$. The compact right example has
$(i,u,j,J,n)=(2,1,2,4,1)$ and $X=-B$.

## Offline replay

Run from the repository root with the pinned Lean toolchain and its
prebuilt packages. Set `LEAN_PACKAGES` to an absolute package directory
if the packages are stored elsewhere.

```sh
LEAN_PACKAGES="${LEAN_PACKAGES:-$PWD/lean/.lake/packages}"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project python3 -B research/numspec-semantics/rational-next-three-certificate/replay.py
```

The only direct parent is the [427-bit extension](../rational-427-extension/replay.py).
The driver checks loader restoration, unique report and evaluation
inventories, stream lengths and SHA-256 digests. It reconstructs the
suffix with [checked_stage](../rational-shared-precision/replay.py).
The [verifier](../rational-diagnosis/replay.py) runs one Lean thread
with warnings as errors and a 3,600 second timeout. Success requires
exit zero, empty stderr and byte-for-byte agreement on stdout.

All ten declarations have axiom reports. The four definitions use
`propext`. The table proof uses `propext` and `Quot.sound`. The other
five proofs use only `propext`, `Classical.choice` and `Quot.sound`.
The proofs do not depend on the Python controls or the evaluation results.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1318 | 2691 | 4985343 | 148392 |
| Suffix | 10 | 10 | 19532 | 1021 |
| Full | 1328 | 2701 | 5004875 | 149413 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Suffix | `7a498a57b66fb54b99c0131fb1d0c8dabf23c631b6d40f42d77aea6d9f127344` | `dc34e4d2ba71d7f5cf8cabc07cec1856c6afa1d87c51a8983c6d577822396414` |
| Full | `16997e70236a21631715d890db492eef5facbfaa8b6fa26f6b6d385d223559da` | `97368a5a11e98560773e55bcd4ba58c64d9829b1a67686ccd1b6067eb8a120d6` |

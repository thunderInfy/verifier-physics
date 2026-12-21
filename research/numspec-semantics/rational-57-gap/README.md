# Exact local gaps at steps five and seven

[Range57Gap.lean](Range57Gap.lean) proves two conditional results in
`NumSpec.Edge`. Write $B=2^{106}$ and take $(k,M)=(5,1)$ or $(7,2)$.
The results concern rational geometry and exact [local updates](../Checker.lean).
They make no claim about a guard, rounding, precision or verdict.

## Mesh extraction

`compactDyadic_57_mesh` takes $R=16B/(5k)$ and a
[MarginState](../rational-verdict-margins/VerdictMargins.lean) field $x$
with $R-20000000\le |x|$. It gives $x=i/M$ for some integer $i$.
There is no upper bound on $|x|$ beyond compactness.

For both steps, $R-20000000>10^{32}/(2M)$. If the reduced denominator
were at least $2M$, the numerator bound would give
$|x|\le 10^{32}/(2M)$. Thus the denominator is a power of two below
$2M$. Since $M$ is also a power of two,
[compactExact_dvd](../rational-compact-exact/CompactExact.lean) shows
that the denominator divides $M$. Then `margin_grid` gives $xM=i$.

## Gap and residue

`compactDyadic_57_gap` takes $MP=B$, $r=k/2^{109}$ and two triples
$u,v$ with centers $l/M,j/M$. Each center dominates both adjacent
magnitudes, allowing equality. The small fields are $X/B,(X+n)/B$
and the far fields are $a/M,d/M$. For $e=-1$ the small field is on
the left and $a=d$. For $e=1$ the small field is on the right and the
far left field may move. These labels specify positions and scales.
The theorem needs no compactness, order or sign bound on the motion.

At the first endpoint put $z=Pl$ and $Y=Pa$. Substituting the center
for each maximum in the [face identity](../rational-three/Three.lean)
gives the integer

$$
F(z,Y,X)=32B^2z-k\bigl(e(X^2-Y^2)+2z(2z-X-Y)\bigr)=2^{323}H(u).
$$

Thus $G=F(Pj,Pd,X+n)-F(Pl,Pa,X)=2^{323}(H(v)-H(u))$.
With $h=j-l$, the linear terms contribute $32B^2hP$. The other
terms already contain $k$, so $k\mid G-32B^2hP$.

For the expanded equation put

$$
\begin{aligned}
Z &= 2h(a-2(l+j))+(d-a)(2j+a+d),\\
A &= 160M^2hP+5kZ+32M^2n,\\
\beta &= 5kj-16M^2P.
\end{aligned}
$$

Then

$$
5G=AP^2+2n\beta P-5ken^2+10k(hP-en)X.
$$

Subtracting the right side from $5G$ leaves
$5kP^2(e-1)(d-a)(a+d)$. The factor $e-1$ vanishes for a moving
far left field. For the other orientation $d-a$ vanishes. At $k=5$
the expanded equation loses the residue of $G$ modulo five, which
is why the proof takes the residue directly from $F$.

## Exact controls

[replay.py](replay.py) compares each integer endpoint with a separate
`Fraction` calculation using the face
$(p^2+q^2)/4-\max(|p|,|q|)(q-p)/2$. Lean reconstructs the triples,
checks both scaled updates with `H Paper.localFlux`, and checks the
gap, expansion and residue. All 20 pairs have compact fields and steps.

* Eight pairs tie the lower far speed at both steps and orientations,
  with $n=0$ or $1$. All eight gaps are negative.
* Four pairs have both speeds tied at both endpoints, with the moving
  field going from $1$ to $-1$ at fixed center $1$.
* The moving far left cases give an exact tie at each step, gaps of
  $575$ and $1225$ at five and $1757$ at seven, and the three opposite
  gaps on reversing the endpoints. The reversed pairs test signed
  motion without assuming ordered inputs.

The 24 single-field evaluations check both signs at both steps.
They test adjacent mesh points across the lower magnitude bound and
reject the next midpoint for its reduced numerator. At denominator
$2M$, the numerators $10^{32}-1$, $10^{32}$ and $10^{32}+1$ distinguish
a compact off-grid value below the bound, a fraction that reduces to
the grid and a noncompact value. The rejected inputs fail a hypothesis.

One synthetic integer evaluation uses $x=1,y=2$. It checks
$5x\equiv5y\pmod 5$ and $x\not\equiv y\pmod 5$. It has no flux inputs.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json) with absolute prebuilt
library directories on `LEAN_PATH`. For a full replay from the repository root run

```sh
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-57-gap/replay.py
```

The driver calls the [parent](../rational-next-verdict/replay.py) once
and appends the suffix in the same module to retain private lemmas.
`checked_stage` reconstructs the suffix. The driver checks distinct commands
and pins byte counts and SHA-256 digests for source and expected stdout
at all three stages.

| Stage | Reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 5 | 45 | 54350 | 676 |
| Full | 1491 | 3538 | 6937995 | 171971 |

| Stage | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `2f4da2725a4d957aaf59d32f7cbaab8707f3cbf8cc58b9ef6425f42a3175f564` | `3aa00babceafce8c3c7bbd3253cd96e3e019641c591e1c57db0c8dc834baea71` |
| Full | `f3eab7ab9335b7b391d6729be82d6f745b001c916112e00840229de752434d2f` | `631d1208b8d3b519f888557aca6299d2bfe5322b753351918551e7f28c4efbdb` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout.
It requires zero exit, empty stderr and byte-exact stdout.
Both public proofs and `r57GapFace` report `propext`, `Classical.choice`
and `Quot.sound`. The polynomial proof reports only `propext` and
`Quot.sound`. The endpoint definition reports only `propext`.
The kernel checks the proofs independently of the samples.

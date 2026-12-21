# Vanishing quotient for steps five and seven

[Range57Size.lean](Range57Size.lean) proves
`NumSpec.Edge.compactDyadic_57_size` over the integers. For
$(k,M)=(5,1)$ or $(7,2)$, take $MP=2^{106}$, $e=\pm1$,
$L=3090000$, $h>0$ and $n\ge0$. Assume

$$
|\beta-5kh|,|\beta|\le 5ML,\qquad |X|\le2MP,\qquad
319knM^2\le100kh(5LM-3kh).
$$

With $Q=hP-en$, assume the signed gap and quotient satisfy

$$
5G=AP^2+2n\beta P-5ken^2+10kQX,\qquad |G|\le2^{24},
$$

$$
W=A(hP+en)+2nh\beta+10kh^2X.
$$

The conclusion is $W=0$. The theorem assumes these bounds and identities.
It makes no claim about verdicts, precision or guards.

## Proof

Write $D=2\beta-5kh$. The lower bound on $\beta-5kh$ and the upper
bound on $\beta$ give $kh\le2ML$ and $|D|\le10ML-5kh$. Thus $h<2000000$.
Write $w=kh/M$ for the argument below. Lean clears $M$ throughout.

For $2w\le L$, the difference $7L^2-4w(5L-3w)$ factors as
$(L-2w)(7L-6w)$. Globally $25L^2-12w(5L-3w)=(5L-6w)^2$.
Both differences are nonnegative on their respective domains.
The cost bound gives $n<N=2\cdot10^{12}$ and the following paired bounds.

| Region | Upper bound $b$ on $kn$ | Upper bound $f$ on $\lvert D\rvert/M$ |
| --- | --- | --- |
| $2kh\le LM$ | 5250000000000 | 30900000 |
| $2kh>LM$ | 6300000000000 | 23175000 |

Since $h\ge1$, we have $h(P-N)\le Q\le h(P+N)$. Isolating the first
term of the gap gives

$$
|A|P^2\le h\left(5\cdot2^{24}+10NMLP+5kN^2+20k(P+N)MP\right)
<200hMP^2.
$$

Multiplying out $QW$ for each sign cancels the terms in $X$ against
the gap and gives $QW=5h^2G-n^2(A+ehD)$. Consequently

$$
|QW|\le h\left(5\cdot2000000\cdot2^{24}+M(f+200)(b/k)^2\right)
<h(P-N)\le Q.
$$

Lean checks the middle inequality after clearing $k^2$. A nonzero
integer $W$ would force $|QW|\ge Q$.

## Controls and trust

[replay.py](replay.py) compares exact Python integers with 41 Lean
evaluations. Five cases compute the signed gap by subtracting endpoint
values before testing the expanded gap identity. Both exact ties have
$n=0$. They use $(k,h,X)=(5,5,2^{105})$ and $(7,7,-2^{104})$.
The moving pairs give $G=575$ and $1225$ at five and $G=1757$ at seven.

Four numerical checks compare the cost and coefficient margins and
the final bound for each region and mesh. The parenthesized bound on
$|QW|/h$ divided by $P-N$ is below the fractions in this table.
The extra check against $93/100$ belongs only to the diagnostics.

| Step | First region | Second region |
| --- | --- | --- |
| 5 | $420/1000$ | $454/1000$ |
| 7 | $857/1000$ | $926/1000$ |

The other 32 cases are synthetic integer controls. For both signs at
each mesh, they test three consecutive heights around the split and
the integer part of $5LM/(6k)$ near the cost maximum. Equality at
$h=309000$ belongs to the first region for five. Seven crosses between
$441428$ and $441429$.

At each height the small gap example uses $n=1000$, $A=-10kh$,
$\beta=5k(h+e)$ and $X=P-n$, giving $G=ekn^2$ and $W=0$.
A second example takes the largest allowed $n$, an extreme value of
$\beta$ and $|X|=2MP$. It exceeds the gap limit and has $W\ne0$.
Both examples check the signed cancellation. No endpoint realization
is assumed for these synthetic inputs.

The kernel checks the proof independently of the evaluations.
The six private helpers and public theorem use only `propext`,
`Classical.choice` and `Quot.sound`. The cancellation helper uses
only `propext` and `Quot.sound`.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) with prebuilt
packages. From the repository root set `LEAN_PACKAGES` to the absolute
packages directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-57-size/replay.py
```

The driver calls the [parent](../rational-next-verdict/replay.py) once.
It checks unique commands, reconstructs the suffix with
[`checked_stage`](../rational-shared-precision/replay.py) and pins
counts, byte sizes and SHA-256 digests for both streams at each level.
The [full verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout.
It requires exit zero, empty stderr and byte-exact stdout.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 7 | 41 | 48788 | 906 |
| Full | 1493 | 3534 | 6932433 | 172201 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `437906cf8e70e7076e9d1a17105178e8f3e6184975889fa19b4f2be3861ed428` | `b882c9be9b88c11d5a0ba5f9c1b00f35bb988335139b923fbdcbe9d0998a26e2` |
| Full | `1193a61e1d8bf308aa1f2ce5844f317fe7a13f6acf5e41d0d0548ea0ce590671` | `c3b49db80831b1ccb3c70699867009b77a15d57804e73334c487403500bef606` |

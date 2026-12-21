# Step-three geometry for a one-sided gap at 427 bits

[Three427Geometry.lean](Three427Geometry.lean) considers the exact
[local update](../Checker.lean) at $r=\mathtt{first428Step}=3/2^{109}$.
Fix both neighbors $a,d$ and vary the center from $s$ to $t$ with $s<t$.
Write $H(b)=H(\mathtt{Paper.localFlux},r,(a,b,d))$ and set

$$
S=\mathtt{first428Lower}=86538280975580460475508272153669,\quad
K=1027000,\quad T=S+K,\quad L=64/2^{323}.
$$

Both theorems in `NumSpec.Edge` assume that all four magnitudes are at
most $T$, at least one is strictly below $5/2$, and $G=H(t)-H(s)\le L$.
This permits every negative gap, zero and positive gaps up to $L$.
A [MarginState](../rational-verdict-margins/VerdictMargins.lean) has
reduced numerator of magnitude below $10^{32}$ and a power-of-two
denominator below $10^{32}$.

* `compactDyadic_three427_sign` requires MarginState only for $s,t$.
  It proves $0<s$ or $t<0$.
* `compactDyadic_three427_centers` also requires MarginState for $a,d$
  and assumes $0<s$. It proves $S-K<s$ and $W=2(L-G)/r<3K^2$.
  In one of the two orders $(x,y)=(a,d)$ or $(d,a)$, the neighbors
  satisfy $|x|<5/2$, $y<-T+7K$ and $|y|\le s$.

The results concern fixed neighbors at this step only. The bound on
$W$ includes the entire allowance even when $G$ is negative.

## Proof

Put $h=t-s$ and $A_z=\mathtt{threeG}(t,z)-\mathtt{threeG}(s,z)$.
The [center identity](../rational-next-three-centers/NextThreeCenters.lean)
gives $2G/r=h(5S-11/3)-A_a-A_d$. By `margin_spacing`,
$h>10^{-32}$, so $\varepsilon=2L/r<10^{-32}/3<h/3$. Hence

$$
0\le W=A_a+A_d-h(5S-11/3)+\varepsilon
  < A_a+A_d-h(5T-5K-4).
$$

For $m=\min(|s|,|t|)$, the [secant bound](../rational-427-secant/Secant427.lean)
gives $A_z\le h(T+m+|z|)$. Summing twice, first with both outer
bounds and then with one small neighbor, gives
$m>(T-5K-4)/2>5/2$ and then $m>T-3K$. The first bound forces the
small field to be a neighbor. If $s\le0\le t$, the second gives
$|(s+t)/2|\le2K$. Two applications of `margin_neighbor` would give
$A_a+A_d\le h(4T+4K)$, contradicting the strict bound.

Now assume $s>0$. The small field contributes at most $h(2T+K-4)$.
With $D=\max(t,|y|)-\max(s,|y|)$ we have $0\le D\le h$ and

$$
2T(h-D)+D(T+y)\le 3Th-A_y<6Kh.
$$

The left side is at least $h(T+y)$, giving $y<-T+7K$.
Also $T(h-D)<3Kh$. This excludes $D=0$, so $|y|<t$.
Since $h<3K$ and $9K^2<T$, the missed increase
$h-D=\max(s,|y|)-s$ is below one. If $|y|>s$, both magnitudes
would exceed $10^{32}/2$ and the numerator bound would force both
denominators to equal one. Their difference cannot lie strictly
between zero and one. Thus $|y|\le s$, including the tie.

Both increments now equal $h(s+t-z)$ for their respective neighbors.
Using $x>-5/2$ and $y\ge-s$ gives $W<h(5b+7-3h)$ for $b=t-S\le K$.
Since $W\ge0$, we have $3h<5b+7$, hence $s>S-K$. Completing the
square gives $12W<(5K+7)^2-(6h-5K-7)^2<36K^2$.

## Exact controls

[replay.py](replay.py) computes the flux
$(p^2+q^2)/4+\max(|p|,|q|)(p-q)/2$ with `Fraction`.
Lean compares both updates, $G$, $W$, each field's compactness,
the hypotheses and the resulting inequalities. Each row runs in
both neighbor orders and under reflection
$(a,s,t,d)\mapsto(-d,-t,-s,-a)$, which preserves $G$.
The table gives the applicable theorems for each order.

| Sample | Original | Reflected | Feature |
| --- | --- | --- | --- |
| below | both | sign | $x=-19/8$, $G=-r/48$ |
| zero | sign | sign | $G=0$ |
| half | sign | sign | $G=L/2$ |
| limit | sign | sign | $G=L$, $W=0$ |
| above | neither | neither | $G=2L$ |
| tie | both | sign | $t=S+2$, $x=3/2$, $\lvert y\rvert=s$ |
| strict | both | sign | $t=S+2$, $x=-2$, $\lvert y\rvert<s$ |
| cap | both | sign | $t=T$, $h=\lfloor5K/6\rfloor$ |
| outside | neither | neither | $t=T+1$ |
| cutoff | neither | neither | $\lvert x\rvert=5/2$ |
| switch, upper | neither | neither | $s<\lvert y\rvert<t$ or $\lvert y\rvert=t$ |
| cross, touch | neither | neither | opposite signs or a zero center |
| equal | neither | neither | $s=t$, $G=0$ |

The first five rows use $s=S$, $t=S+1$, $y=8-S$, so
$2G/r=x+7/3$. Starting at $x=-7/3$, the offsets
$0,\varepsilon/2,\varepsilon,2\varepsilon$ give the last four gaps
in this group. Those four values of $x$ fail outer compactness.
The half case is dyadic with denominator $2^{208}$. Of the 60 pairs, 28
meet the sign hypotheses and 8 meet the center hypotheses.
One further evaluation checks the constants.

An arithmetic consequence explains why the nonnegative examples
only exercise the sign theorem. Under the center hypotheses the
proved bounds force $s,t,|y|>10^{32}/2$, so all three are integers.
Writing $x=n/q$ in lowest terms gives
$2G/(rh)=5S-11/3-2(s+t)+x+y$. Multiplication by $3q$ gives an
integer congruent to $-11q$ modulo three, nonzero since $q$ is
a power of two. Thus $|2G/r|\ge h/(3q)>\varepsilon$ since
$h\ge1$ and $q<10^{32}$. This observation about the controls
is separate from the Lean statements.

## Offline replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json). Set `LEAN_PATH`
to the absolute prebuilt package library directories. Run the complete
check from the repository root with the shared launch lock.

```sh
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-427-geometry/replay.py
```

The driver calls the [direct parent](../rational-next-verdict/replay.py)
once. It checks the loader, pins the parent and appends the suffix in
the same module so the proofs can use private lemmas.
[`checked_stage`](../rational-shared-precision/replay.py) independently
reassembles the suffix from the file, reports and cases.
The [inventory check](../rational-outcomes/replay.py) requires distinct
commands at each stage. The driver also checks both byte lengths and
SHA-256 digests.

| Stage | Axiom reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 8 | 61 | 120390 | 1172 |
| Full | 1494 | 3554 | 7004035 | 172467 |

| Stage | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `6a28599d538a9d12ae9f5e33d7dff350c92faa5a185574971e28419321a282d2` | `22df400fb745dc9557a4971c39420987486ed5ed4609ec1eb8e457930039d607` |
| Full | `f716d8fc2ecad3a62fa57d677dc6c3885af3bfdc5f58978646ac29d3bde9ab71` | `65ef4686c86f016d90bea642bee25e59de53cbc9d5ed9b73ab72583c3379db18` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout.
It requires exit zero, empty stderr and byte-exact stdout.
The six private lemmas and two public theorems must each report
`propext`, `Classical.choice` and `Quot.sound` only. Lean checks
the general proofs. The finite comparisons test the formulas and
the replay machinery.

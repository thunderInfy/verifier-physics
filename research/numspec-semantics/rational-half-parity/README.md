# A neighbor restriction from parity at 428 bits

[HalfParity.lean](HalfParity.lean) proves
`NumSpec.Edge.compactDyadic_half_parity` for the
[exact local Rusanov update](../Checker.lean) $H$. Write $v=(a,b,d)$,
$B=2^{106}$, $q=2^{-323}$ and $r=k/2^{109}$.
Assume $k\in\{3,7\}$ and
[compact dyadic states](../rational-dyadic-exact/DyadicExact.lean).
Each reduced denominator is a power of two, and it and the absolute
numerator are both below $10^{32}$.

If $H(v)/q=4n+1$ for some integer $n$, at least one neighbor has magnitude
strictly below $5/4$. If also $b>2$, the **right** neighbor must have
magnitude strictly below $5/4$. The residue is an assumption. This step
of the 428-bit analysis concerns one exact update and makes no assertion
about a pair of verdicts. The [combined proof](../rational-428-directions/README.md#why-step-five-is-necessary-through-half)
obtains the residue from the half split, reflecting the exact pair in
the negative orientation.

## Proof

Say a rational has scale $s$ if multiplying it by $2^s$ gives an integer.
Let $F$ be the local flux and $D=F(b,d)-F(a,b)$, so $H(v)=b-rD$.
All states have scale 106. A state of magnitude at least $5/4$ has scale
105 by [the numerator bound](../rational-penultimate-arithmetic/PenultimateArithmetic.lean).
Indeed a reduced denominator of $B$ would force an absolute numerator
of at least $5B/4>10^{32}$.

If both neighbors have magnitude at least $5/4$,
[the coarse difference bound](../rational-high-arithmetic/HighArithmetic.lean)
puts $D$ at scale 213 after the center squares cancel. Then $H(v)$ has
scale 322, making $H(v)/q$ even.

Now suppose $b>2$ and $|d|\ge5/4$. The first conclusion gives $|a|<5/4$,
so the speed on the left is $b$. Both $b$ and $d$ have scale 105.
With $M=\max(|b|,|d|)$, the
[flux formula](../rational-strict/Strict.lean) gives

$$
D+\frac{a^2}{4}=\frac{d^2}{4}+\frac{b(b-a)}{2}+\frac{M(b-d)}{2}.
$$

Since $b-a$ has scale 106 and $M$ and $b-d$ have scale 105, all three
summands have scale 212. Thus $m=2^{321}(b-r(D+a^2/4))$ and $i=Ba$
are integers, with

$$
H(v)/q=4m+k i^2.
$$

Writing $i=2t$ or $i=2t+1$ gives $i^2$ congruent to 0 or 1 modulo 4.
Both step indices are 3 modulo 4, so the result cannot be 1 modulo 4.

## Controls

[The driver](replay.py) compares Python `Fraction` values from the
[exact formula](../rational-output-family/replay.py) with Lean evaluations
of `H Paper.localFlux`. Each case checks the exact update, integrality in units
of $q$, its residue, the allowed step, compact size limits, power-of-two
denominator witnesses and both conclusions. It also checks scale 105 for
each input, scale 213 for $D$ and scale 212 for $D+a^2/4$, recording
both successes and failures.

* For each $k=3,7$, the four triples $(i/B,3,j/B)$ with $i,j\in\{0,1\}$
  give residues $k(i-j)\bmod 4$. Only $(i,j)=(0,1)$ gives 1.
* Ten more cases per step cover both signs, a maximal absolute numerator
  on the fine grid, neighbors at and around $5/4$, and centers below,
  at and above 2. At $(-1/B,0,-5/4)$ the residue is 1 and the right
  neighbor is on the boundary. At $(5/4,3,5/4+1/B)$ the residue is 1
  but the right numerator exceeds the compact limit. Other cases fail
  the residue assumption even with compact inputs.
* At $k=5$, $(1/B,3,0)$ and $(1/B,3,5/4)$ both give residue 1.
  The latter fails the second conclusion.

These 30 checks supply no proof premises or evidence of a rounded drop.

## Offline replay

Use the [pinned Lean toolchain](../../../lean/lean-toolchain) v4.30.0-rc1
and [locked packages](../../../lean/lake-manifest.json) including Mathlib
at `f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root
with prebuilt packages, run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-half-parity/replay.py
```

The driver loads the [direct parent](../rational-penultimate-verdict/replay.py)
once and appends this stage in the same module, preserving access to private
lemmas. [The prefix check](../rational-outer-order/replay.py) verifies
[unique inventories](../rational-outcomes/replay.py), lengths and hashes
on the parent, suffix and combined streams.
[The stage check](../rational-shared-precision/replay.py) reconstructs the
suffix against the cached assembly.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1132 | 2088 | 3732746 | 126799 |
| Parity | 4 | 30 | 37598 | 570 |
| Combined | 1136 | 2118 | 3770344 | 127369 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| Parity | `de20b98c1a2656a5447646000735beae491cefd062fa78ba26bc74d09070272c` | `dd214a8a4b473939dcfbaac67a7fd086a0832041511cfaa2ecf330892207deba` |
| Combined | `0b16ca0275af7759d5cd55b9a381d13dd68a06c687606c6c6406a68137579237` | `432300b93e537f3f1c23bdf6c32712d09518e4c19ce7e8511ebe50e2efde9ed3` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. The integer lemma
`halfParity_square` uses only `propext` and `Quot.sound`. The two other
helpers and the public theorem also use `Classical.choice`. The proof relies on Lean's kernel
and pinned libraries. Transcript reproduction also relies on local files,
Python and subprocess transport.

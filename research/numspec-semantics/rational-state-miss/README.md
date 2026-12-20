# Missed reversals with compact dyadic states

Let $N=10^{32}$ and $C=N/(3N-2)$. Fix **any** rational bound $c>C$.
For the [local flux and exact checker](../Checker.lean), no positive
binary precision preserves every verdict on compact dyadic states when
the step may be any rational.

[StateMiss.lean](StateMiss.lean) proves two theorems in `NumSpec.Edge`.

| Theorem | Precision | Witness at the given bound |
| --- | --- | --- |
| `compactDyadic_missed_drop` | $p\ge214$ | Both triples are compact dyadics. The exact check returns true, the rounded check returns false, and the two rounded updates coincide. |
| `compactDyadic_states_disagree` | $p\ge1$ | Both triples are compact dyadics and the two Boolean verdicts differ. |

The witness may depend on both $p$ and $c$. The
[state condition](../rational-dyadic-exact/DyadicExact.lean) requires
each reduced denominator to be a power of two and both that denominator
and the absolute numerator to be less than $N$. A compact dyadic **step**
would have its own power-of-two requirement and a size limit of $10^{33}$.
The construction leaves the step unrestricted. It gives no impossibility
result for compact dyadic steps.

## The switch in the exact update

Put $s=(N-1)/2$ and $t=N/2$. Keep both neighbors at $-s$ and increase
the center from $s$ to $t$. These are ordered triples with reduced
denominators $2$ and $1$ for the two centers. At center $b$ the two
fluxes are $(b^2+s^2)/4$ plus and minus $b(b+s)/2$, respectively.
Their difference is $D_b=b(b+s)$. For step $r$ the exact update is
$b-rD_b$. The gap between the updates at $s$ and $t$ is therefore

$$
H(u)-H(v)=(t-s)\bigl(r(t+2s)-1\bigr).
$$

At $r_0=1/(t+2s)$ the exact updates agree and the largest guard
product is $r_0t=C$. Every $r$ strictly between $r_0$ and $c/t$ passes
all the guards and gives a strict drop. We choose a smaller open
interval to control rounding.

## What rounds exactly

[Operation rounding](../rational-operation-rounding/OperationRounding.lean)
uses nearest binary values with ties to even and unbounded exponents.
The step enters the multiplication as the supplied rational. Guards
are exact. The two fluxes round separately before their difference
rounds in [`center214D`](../rational-center-bounds/CenterBounds.lean).

Write $A=N-1$. The following are the exact values used by
`stateMissDiff`.

| Center | Right flux | Left flux | Difference |
| --- | --- | --- | --- |
| $s$ | $3A^2/8$ | $-A^2/8$ | $A^2/2$ |
| $t$ | $(6N^2-4N+1)/16$ | $(1-2N^2)/16$ | $N(2N-1)/4$ |

At 214 and 215 bits, `decide +kernel` checks the two differences
at each precision separately. The right flux at $s$ gains $1/8$ at
214 bits and is exact at 215 bits. The right flux at $t$ loses $1/16$
at both precisions. Both left fluxes are exact. Difference rounding
recovers $D_s,D_t$ in each case, including the ties at $s$ for 214
bits and at $t$ for 215 bits.

From 216 bits onward, every input magnitude lies between $9t/10$
and $t$. [`flux214_exact`](../rational-flux-grid/FluxGrid.lean)
applies directly to all four interfaces and gives the exact value
before the last flux rounding. Each numerator in the table has
magnitude below $2^{216}$. The proof uses
[`RN_fixed_scaled_int`](../rational-scaled-integer/ScaledInteger.lean)
on each flux and on each difference at its displayed binary scale.

## Keeping both products inside corresponding cells

At the switch, set $x=r_0D_s$ and $y=r_0D_t$. Direct rational arithmetic
gives $2^{104}<x$, $y=x+1/2$ and $y+1<2^{105}$. In this binade the
grid spacing is $q=2^{105-p}\le1$. Set

$$
i=\lfloor x/q+1/2\rfloor,\qquad B=iq+q/2.
$$

The floor inequalities give $B-q\le x<B$, including the case where
$x$ is the lower midpoint. Translation by $1/2$ moves exactly
$j=2^{p-106}$ grid units. Thus $y$ lies in the corresponding interval
for index $i+j$. Each of the following three upper bounds exceeds
$r_0$, so density of the rationals supplies a step with

$$
r_0<r<\min\left(c/t,\ B/D_s,\ (B+1/2)/D_t\right).
$$

Both products move strictly to the right and remain strictly below
the upper midpoints. Since $B+1/2\le y+q$, neither leaves the binade.
[`binaryExponent_eq` and `nearestEvenInt_eq`](../rational-operation-law/OperationLaw.lean)
select exponent 104 and the two indices using strict distances below
half a unit after division by $q$. The rounded corrections differ by
exactly $1/2=t-s$. The final rounding therefore sees identical arguments,
which excludes a rounded strict drop.

For $1\le p\le213$, [`outerPoint_data` and `outerPoint_verdict`](../rational-outer-pointwise/OuterPointwise.lean)
give the opposite discrepancy. The exact check is false and the
rounded check is true since $c>C>1/4$. Together the two ranges cover
all positive precisions. The [earlier equivalence](../rational-verdict-sharp/README.md)
covers $1/4\le c\le1/3$. The [classification](../rational-state-classification/README.md)
combines [exact safety](../rational-state-limit/README.md) and
[rounded safety](../rational-strip-upper/README.md) to extend that
equivalence through $C$.

## Controls and replay

[replay.py](replay.py) computes independent `Fraction` traces. It uses
integer bit lengths to locate the binade and Python's nearest-even
`round` on the scaled rational. At each of 214, 215, 216 and 430 bits,
the three cases are the switch at $C$ and perturbed steps for $1/2$
and $C+10^{-100}$. The perturbation is half the smaller of the CFL
slack divided by $t$ and the available product distance $B-x$ divided
by $D_t$. All eight perturbed steps have reduced denominators at least
$10^{33}$.

Each Lean evaluation compares both exact updates, the rounded faces,
the rounded difference, the product before and after rounding and the
final rounded update with that trace. It also checks the inputs, order,
boxes, strict drop, rounded tie and both verdicts. Reusing the perturbed
step at $C$ keeps the first triple in the box and excludes the second.
The switch itself passes both boxes at equality for the maximum field.
The finite checks supply no assumptions to the proofs.

Use prebuilt packages matching the [pinned toolchain](../../../lean/lean-toolchain).
From the repository root, for a local package tree run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-state-miss/replay.py
```

`replay()` calls the [verdict driver](../rational-verdict-sharp/replay.py)
once and checks both prefix hashes and lengths. `stage()` builds the
standalone suffix from `StateMiss.lean`, `REPORTS` and `CASES`.
[`checked_stage`](../rational-shared-precision/replay.py) can reconstruct
that suffix and compare the concatenation with `replay()`. The assembled
source is a single module so private declarations remain available.
[Inventory checks](../rational-outcomes/replay.py) reject duplicate
reports or evaluations within the suffix and across the full module.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Verdict prefix | 922 | 1,052 | 1,681,225 | 100,639 |
| State miss suffix | 12 | 12 | 51,092 | 1,314 |
| Full replay | 934 | 1,064 | 1,732,317 | 101,953 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Verdict prefix | `6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239` | `f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878` |
| State miss suffix | `273e5a1cf0aa23373b622d1c80dd583cb3561474a304279a6f0423bc30e90708` | `aa710e3c7afe417a09d2e87c5dad6a6197f04bb93a7402589c7c6810927c1934` |
| Full replay | `87a1b8179db36b919149b34ae29fd4061e3cb712bc7ff6437afe75b169e730cc` | `e87b6f3ed2223a25b86c680e6d4c84b00c9f2df560969fc82295d85037eb6a3c` |

The inherited [verifier](../rational-diagnosis/replay.py) runs
`verify(*replay(), timeout=1800)` with `lean -j1 -DwarningAsError=true --stdin`.
It requires success, exact stdout bytes and empty stderr. The expected
reports for all ten private declarations and both public theorems list
only `propext`, `Classical.choice` and `Quot.sound`. The proof relies on
the Lean kernel and pinned libraries. The byte comparisons also trust
the local sources, Python and subprocess handling. The results concern
the specified rational operations and Boolean checks.

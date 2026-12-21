# Compact verdict agreement at the joint product

At $E+6U$ the box gains a new magnitude at both step three and step nine.
[Three427Verdict.lean](Three427Verdict.lean) proves that the
[rounded](../rational-operation-rounding/OperationRounding.lean) and
[exact](../Checker.lean) local Rusanov checks agree there for every
[compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean)
and every precision from 427 bits onward.

Write $U=2^{-109}$, $r=3U$, $S=\mathtt{first428Lower}=86538280975580460475508272153669$,
$E=rS$, $T=S+1027000$ and $q=2^{-323}$. Step $k$ means $kU$.

| Steps | Precision | Rational guard |
| --- | --- | --- |
| All | $p\ge427$ | $c<E+15U/2$ |
| Three | $p\ge427$ | $c<r(T+1)=E+3081003U$ |
| All | $p\ge428$ | [$c<r(T+1)$](../rational-three-range-verdict/README.md) |

Each bound is strict. The [427-bit range theorem](../rational-57-verdict/README.md)
covers all steps for $c<r(T+1)$, including $E+15U/2$, $E+8U$ and $rT$.
These results give no extension to the next step-three product $r(T+1)$, no new bound on
[the first failure at 428](../rational-first-428/README.md) and no
optimality claim. A verdict can agree even when an update changes.

## Step three

The two checks share the positivity, box and order tests. If the centers
coincide, [both outer monotonicity results](../rational-outer-order/OuterOrder.lean)
rule out a strict drop. For increasing centers at 427 bits, the
[compact grid](../rational-427-extension/Extension427.lean) gives
$|x|\le T$ for each passing coordinate. Above $10^{32}/2$ a compact
dyadic field must be integral. The box at $rT$ therefore suffices even
for guards strictly between $rT$ and $r(T+1)$.

Suppose the drop comparisons differ. Write $\Delta=H(v)-H(u)$ for the
exact change. The reduction in this file uses four facts.

1. The [arithmetic and reflection bounds](../rational-three-427-arithmetic/README.md)
   put the change within $64q$ of zero and locate a small field at a
   changed endpoint.
2. Freeze both neighbors there. [Fixed-neighbor geometry](../rational-three-427-geometry/README.md)
   localizes the centers. Reflection and endpoint reversal preserve
   the signed change when the centers are negative.
3. The [endpoint estimate](../rational-three-427-endpoint/README.md)
   sharpens the small outer magnitude to below $5/4$. The
   [motion bound](../rational-three-range-motion/README.md) allows
   the same estimate at both endpoints.
4. Each endpoint error is at most $q$ and each rounded output lies on
   the $4q$ grid. A rounded strict drop is at least $4q$ in magnitude,
   so it implies an exact drop. A missed drop must satisfy
   $-2q\le\Delta<0$.

Choose both neighbors from the endpoint containing the small outer
field. The [signed exact gap](../rational-three-range-verdict/README.md#signed-exact-drop)
gives $\Delta<-2q$, contradicting the inclusive lower bound even at
equality. For $p\ge428$ both public proofs apply
`compactDyadic_428_through_range` directly. Neither proof assumes
monotonicity in precision.

## All steps

At 427 bits we dispatch step three and [step nine](../rational-nine-next/README.md)
before unfolding the checks. The step-nine proof reaches the closed
guard $801/2000$, which exceeds $E+15U/2$. The existing true-verdict
bound handles steps at most $2U$. For larger remaining steps with
increasing centers, [wide localization](../rational-427-wide-arithmetic/README.md)
limits a changed endpoint to five, six, seven or eleven. Step six is
[exact](../rational-427-extension/README.md#why-step-six-is-exact).
At [eleven](../rational-427-eleven/README.md) the exact increase is at
least $2^{-219}$, greater than the combined error $2^{-299}$.

| Step | Last magnitude below the strict guard | Product | Next product |
| --- | --- | --- | --- |
| Five | $51922968585348276285304963292202$ | $E+3U$ | $E+8U$ |
| Seven | $74175669407640394693292804703146/2$ | $E+4U$ | $E+15U/2$ |

Thus both boxes at five or seven fit at $E+4U$. This is strictly
below $E+6U$, so [SevenNext.lean](../rational-seven-next/SevenNext.lean)
supplies the comparison. At $E+15U/2$ the next half step at seven
enters the box and this argument stops.

The cutoff and membership results give 427 as an upper bound for the
least positive agreeing precision. The [compact miss](../rational-compact-miss/README.md)
gives the lower bound 235 from `compactMissB` onward. The
[asymmetric miss](../rational-asymmetric-miss/README.md) raises it to
320 from `asymmetricGuard` onward. Both brackets require $c<E+15U/2$.

## Public statements

These declarations are in `NumSpec.Edge`. The reduction precedes the
seven verdict statements in the same file.

```lean
theorem compactDyadic_three427_reduction {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v)
    (bu : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) u)
    (bv : inBox first428Step (first428Step*((first428Lower : ℚ)+1027000)) v)
    (ord : ordered u v) (lt : u.2.1 < v.2.1)
    (bad : ¬ (HRounded 427 Paper.localFlux first428Step v < HRounded 427 Paper.localFlux first428Step u ↔
      H Paper.localFlux first428Step v < H Paper.localFlux first428Step u)) :
    let Δ := H Paper.localFlux first428Step v - H Paper.localFlux first428Step u
    (-2 : ℚ)/2^323 ≤ Δ ∧ Δ < 0 ∧
      (|u.1| < 5/4 ∨ |u.2.2| < 5/4 ∨ |v.1| < 5/4 ∨ |v.2.2| < 5/4)

theorem compactDyadic_three427_verdict {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) {w : Witness}
    (hw : CompactDyadicWitness w) (step : w.lam = first428Step) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w

theorem compactDyadic_427_through_joint {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428E + 15/2^110) : compactDyadicAgrees p c

theorem compactDyadic_427_at_joint {p : ℕ} (hp : 427 ≤ p) :
    compactDyadicAgrees p (first428E + 6/2^109)

theorem compactDyadic_427_joint_cutoff {c : ℚ} (hi : c < first428E + 15/2^110) :
    427 ∈ compactDyadicCutoffs c

theorem compactDyadic_427_joint_mem {c : ℚ} (hi : c < first428E + 15/2^110) :
    427 ∈ compactDyadicPrecisions c

theorem compactDyadic_427_joint_bracket {c : ℚ} (lo : compactMissB ≤ c)
    (hi : c < first428E + 15/2^110) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 235 ≤ p ∧ p ≤ 427

theorem compactDyadic_427_joint_asym_bracket {c : ℚ} (lo : asymmetricGuard ≤ c)
    (hi : c < first428E + 15/2^110) :
    ∃ p : ℕ, IsLeast (compactDyadicPrecisions c) p ∧ 320 ≤ p ∧ p ≤ 427
```

## Rational controls

[replay.py](replay.py) uses Python `Fraction` for the exact update and
the [rounded operation trace](../rational-operation-rounding/replay.py).
Lean evaluates the same inputs with the actual checker definitions.
The 18 ordered pairs appear in both orientations, with reflection
negating and reversing the fields and swapping the endpoints. At 427 and
428 bits this gives 72 evaluations. They compare all four outputs, both
signed gaps, compact field and step limits, order, thresholds, both boxes
and both verdicts. Swapping the endpoints alone and repeating either
endpoint must give false.

* Step three includes the old tie, the $-85q$ drop, speed ties,
  a moving far left neighbor and a fixed far right neighbor. Tests
  cover $E+6U$, $rT$ and $r(T+1)$. The exterior `pairOne` misses a
  $-q$ drop at both precisions when its own box opens.
* At step nine two pairs enter at $E+6U$ with changes $-85q$ and
  $365q$. At five and seven the tests compare the last and next
  magnitudes in the table. The next step-seven pair enters exactly
  at the excluded guard.
* Each pair is checked at its admission guard and one $2^{-215}$ cell
  below it. Other probes include $E+4U$, both sides of admission at
  $E+6U$ and $E+15U/2$, and the last cell before $r(T+1)$.

A separate scalar diagnostic enumerates 129,195 choices of exact gap,
endpoint errors and rounded gap. Of 731 consistent choices, 36 miss a
drop and none creates a false drop. These synthetic errors include the
case $\Delta=-2q$ with a rounded tie. They need not arise from compact
witnesses. The universal statements follow from the Lean proofs.
Evaluations outside a bound describe only those inputs.

## Offline replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) and prebuilt
package libraries. From the repository root, set `LEAN_PACKAGES` to the
absolute package directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-427-verdict/replay.py
```

The driver calls the [primary replay](../rational-three-range-verdict/replay.py)
once. It verifies the [direct parent](../rational-next-verdict/replay.py)
prefix of both streams and injects it into each sibling. Only the four
verified suffixes follow the complete primary stream. The verdict stage
contains this entire Lean file, including the six reduction declarations.
The driver checks distinct commands, both inventories, byte counts,
SHA-256 hashes and reconstruction by `checked_stage`.

Lean runs with `-j1 -DwarningAsError=true --stdin` and a 5,400 second
timeout. Success requires exit zero, empty standard error and byte-exact
standard output. All 17 new reports list only `propext`, `Classical.choice`
and `Quot.sound`. The kernel checks the proofs using the pinned imports.
The hashes check the replay inputs and transcript. The executable controls
also rely on Python and Lean evaluation.

| Stream pair | Reports | Evaluations | Source bytes | Expected bytes |
| --- | ---: | ---: | ---: | ---: |
| Direct parent | 1486 | 3493 | 6883645 | 171295 |
| Primary | 1570 | 3760 | 7546165 | 181681 |
| Nine | 5 | 14 | 67321 | 595 |
| Arithmetic | 5 | 151 | 337045 | 1288 |
| Endpoint | 9 | 72 | 268251 | 1337 |
| Geometry | 8 | 61 | 120390 | 1172 |
| Joint | 1597 | 4058 | 8339172 | 186073 |
| Verdict | 17 | 72 | 308546 | 2159 |
| Full | 1614 | 4130 | 8647718 | 188232 |

| Stage | Source SHA-256 | Expected output SHA-256 |
| --- | --- | --- |
| Direct parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Primary | `f56fe16e2683a907e5431f4e3053091dcf299c1f5337486ab8d6546809e92422` | `cc4a743bd2e8fe996ad6621bc1cca0176759b8f79a575b0befa7c4de53eeb86e` |
| Nine | `e5f45ddc7bf132a297bb91f38f43405e41da6f3d1022b1f4a4773549c00f3256` | `286e2816b6e1fcb975f9f688a62390c40e0ca58a3b3c348d421ce1411ed75f95` |
| Arithmetic | `a4eb9c399415c4a7e075140c4c2549ddcedd3d962292658d59f457ac6094da5e` | `0b4d52fbd374fcadded495548d120a7e12fbca0fd00e28731d350695565d2712` |
| Endpoint | `383972adf34a9d3e798bc924c0870d47f316fbf397a36f3be7d886b42768d24c` | `14489a7effac38abce610bade8433f1e57f5cf39419617242b065508efa87e25` |
| Geometry | `6a28599d538a9d12ae9f5e33d7dff350c92faa5a185574971e28419321a282d2` | `22df400fb745dc9557a4971c39420987486ed5ed4609ec1eb8e457930039d607` |
| Joint | `9d9d7ca73b46cd24fc5d35d48d1da795607799b7f2480e85ee3a67777ad6d2fa` | `4cf267c439c2ee8b7ebfa3bf05738fa2d51356c6d389a2d308917aca1eb4c050` |
| Verdict | `3331cf992ad4a72bd33eb594ee10d1d4a24ca7a035fbb87e5110be09724b82c8` | `75f7c99e88cf69ea618890f65f5a550e8417883c494fab01769f0800f03c67c8` |
| Full | `499d8cc5bb2924f69df67b70c2e8f6c3bd7c1ade22096ae419adc8f90effd301` | `0335dd4fb0c5593a637b4c6c2dbc2ee5bba7bd28c82a4abd02c086fc8a8cbdb4` |

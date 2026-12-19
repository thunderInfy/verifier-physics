# When operation rounding reverses the local Rusanov update

For every precision `p ≥ 3`, the [executable rounded update](../rational-operation-rounding/OperationRounding.lean)
strictly reverses an ordered pair. On that pair, the [exact update](../Checker.lean)
strictly increases. [OperationReversal.lean](OperationReversal.lean) proves the
following for **every rational CFL bound** `c`, with `s = ⟨Paper.localFlux, c⟩`
and `w = operationPair p`.

```text
t = 1 / 2^p                 r = w.lam = 2t
w.u = (1, −t−2t², 1)        w.v = (1, −t, 1)

checkRounded p s w = true   ↔   r ≤ c
check s w = false
checkOutput q s w = false   for every grid precision q
```

At three bits, `r = 1/4`. Both triples pass the box guards at `c = 1/4`.

| Center | Exact output | Operation-rounded output |
| --- | --- | --- |
| −5/32 | 17/128 | 5/32 |
| −1/8 | 5/32 | 1/8 |

The rounded implementation genuinely reverses the order. Using this result
to refute the real monotonicity claim at `1/4` would be invalid. The claim
is true by [local_holds_iff](../rational-gap/Gap.lean). At `c = 1/2` the
global claim is false, yet this same pair still supplies no exact violation.
The exact checker and its semantics are unchanged.

## Proof

In `NumSpec.Edge`, `RN_operationRoundLaw` instantiates the
[family proof](../rational-operation-family/OperationFamily.lean) with
[RN_roundLaw](../rational-operation-law/OperationLaw.lean).
`operationUpdate_eq_HRounded` identifies the two expressions by reduction at
`Paper.localFlux`. Arithmetic uses binary nearest rounding with ties to even,
unbounded exponents and no fused operations. The step, inputs, absolute
values, maxima and guards are exact. By `operationPair_inputs`, rounding the
step and all six input entries would leave them unchanged.

The right jump at the second center is `1+t`, halfway between `1` and
`1+2t`. Even parity gives `1`. At the first center the extra `2t²` puts
the jump above the tie, giving `1+2t`. The square sums both round to one.
The resulting rounded updates negate their centers. Using
`operationPair_exact` and `operationPair_rounded`, `operationPair_gaps`
gives the two positive differences.

```text
H(v) − H(u)               = (1−r) 2t² > 0
HRounded(u) − HRounded(v) =       2t² > 0
```

By `operationPair_reversal`, the exact step is positive, the triples are
ordered and both boxes hold at `r`. Widening both boxes gives sufficiency
in `operationPair_checkRounded_iff`. A unit neighbor forces `r ≤ c` for
necessity. The strict exact increase rules out the drop required by
`check`. The [output-only implication](../rational-output/Output.lean)
also rules out `checkOutput` at any grid precision.

## Quantifiers and the decoded threshold

* For each fixed rational `0 < c ≤ 1/3`, `operationPair_eventually`
  proves that there exists `P` such that for every `p ≥ P`, the claim
  holds, the rounded checker returns true and the exact checker returns
  false. Take `P = 2 c.den + 3`. Then `2^p ≥ p+1 ≥ 2 c.den` and
  `r ≤ 1/c.den ≤ c`. The witness varies with precision. This gives no
  persistent failure for a fixed witness.
* For each `p ≥ 108`, `operationPair_decoded` gives both verdicts on one
  pair for **all** [decoded proposals](../rational-proposal/Proposal.lean),
  including every true local claim in that domain. Positivity and
  `c.den < 10^32` give `c ≥ 1/(10^32−1)`. The step decreases with precision
  and already lies below this minimum at 108 bits.
* `operationPair_boundary` decodes the minimum via `proposalBytes` and
  proves the miss at 107 and the hit at 108. Indeed
  `2^106 < 10^32−1 < 2^107`. By `operationPair_all_decoded_iff`, 108
  is the least precision from three that hits every decoded proposal
  **for this family**.

No bound on witness fields is assumed. The result makes no claim about
other witnesses, compact files, machine behavior or finite exponent ranges.

## Offline replay and trust

From the repository root, set `LEAN_PACKAGES` to the absolute location of the
prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-operation-reversal/replay.py
```

The [driver](replay.py) caches the [common replay](../rational-denominator-minimum/replay.py)
and takes the full [law stream](../rational-operation-law/replay.py),
including the [rounding stage](../rational-operation-rounding/replay.py).
It compares both source and transcript prefixes, then uses
[`checked_stage`](../rational-shared-precision/replay.py) to compare the
entire [family replay](../rational-operation-family/replay.py) against
the common prefix plus its independently assembled suffix. Only that suffix
is appended before this stage. The driver checks counts, duplicate commands
and combined parent hashes. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` on one module. It requires
exit zero, byte-exact stdout and empty stderr.

At each of 3, 53, 107, 108 and 113 bits, Python uses exact `Fraction`
arithmetic, repeated scaling to find the binade and nearest-even integer
rounding. Lean compares the rounding operands, both interfaces, changes
and outputs. It decodes the minimum, 1/8, 1/4, 1/3 and 1/2 from ASCII
and compares the claim threshold, step sign, both boxes, order and all
three verdicts. These controls provide no premises for the proofs.

Each of the 14 new theorems, including the two private helpers, must
report exactly `propext`, `Classical.choice` and `Quot.sound`.

| Stream | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Common prefix | 679 | 485 | 71,212 |
| Through rounding | 693 | 503 | 72,617 |
| Through the law | 700 | 508 | 73,375 |
| With family suffix | 712 | 519 | 74,612 |
| New stage alone | 14 | 40 | 3,054 |
| Complete replay | 726 | 559 | 77,666 |

| SHA-256 | Combined parents | Complete replay |
| --- | --- | --- |
| Module | `668d600e6f59a1cec176d7d286e07f929d8a82ed917c13b56a04e7b4ed95d50d` | `7319335e0fb325b40ff0d5d850bae86214cb6866f73f276ffd3ec44bb481326f` |
| Transcript | `aa89b583678e20a251317c0bf277826a80fe8ce980592cef27ff04b9eadce227` | `caf90f1cbf863ab8115c290766d754aa1d2dac2003c083eeccc67d384d34378f` |

# A 213-bit outer flux reversal

For each rational bound `c ∈ [19/64, 1/3]`, **uniform verdict agreement on
compact dyadic witnesses requires at least 214 bits** of positive precision.
This is a necessary condition. Sufficiency at 214 bits remains open here.

[OuterReversal.lean](OuterReversal.lean) extends the
[previous proof through 212 bits](../rational-compact-reversal/CompactReversal.lean)
by changing just the left neighbor of a three-point state. At 213 bits
the exact update rises by `q/16` while the rounded update falls by `q/2`.
The [exact check](../Checker.lean) returns false and the
[operation-rounded check](../rational-operation-rounding/OperationRounding.lean)
returns true on the same witness throughout the interval. The
[local threshold theorem](../rational-gap/Gap.lean) establishes that
each proposal in the interval holds over the reals.

## The witness

```text
q = 2^(−106)             S = 19 · 2^102 − 1       r = q/4
u = (−S, S, 1)           v = (−S + 1, S, 1)
```

`compactOuter_fields` checks the [compact dyadic limits](../rational-dyadic-exact/DyadicExact.lean).
The six state fields are integers of magnitude below `10^32`. The step
has numerator 1 and denominator `2^108 < 10^33`. Rounding fixes all seven
inputs. The step is positive, the triples are ordered componentwise and
the largest guard product is `rS = 19/64 − q/4`. Thus both boxes already
hold at the lower endpoint. `compactOuter_inputs` proves these facts.

## How the left flux reverses

The speed at the left interface is always `S`. For left neighbor `a`,
write `T = a² + S²` and `P = S(S − a)`. The local Rusanov flux is
`T/4 − P/2`. At `a = −S` both terms before scaling equal `2S²`.
At `a = −S + 1` they become `2S² − 2S + 1` and `2S² − S`.
The exact left flux therefore rises from `−S²/2` to `−S²/2 + 1/4`.
The right flux and center stay fixed, so the exact update increases
by `r/4 = q/16`.

At precision 213 the two squares are exact in the binade starting
at `2^212`, where spacing is 1. The jump is exact too. The square sum
and speed product cross into the binade starting at `2^213`, where
spacing is 2. At `u` both are exactly representable. At `v` the odd
integer `S ≡ 3 (mod 4)` gives two ties with opposite outcomes.

| Quantity at v | Residue modulo 4 | Nearest with ties to even |
| --- | ---: | --- |
| T = 2S² − 2S + 1 | 1 | T − 1 |
| P = 2S² − S | 3 | P + 1 |

The even grid indices correspond to multiples of four. The quarter
of the sum loses `1/4` and the half product gains `1/2`. Subtracting
them gives a left flux error of `−3/4` at `v`. The exact increase of
`1/4` becomes a **decrease of 1/2**. The kernel checks the binades,
ties and fluxes in `compactOuter_ties` and `compactOuter_flux`.

Two more roundings determine the size of the update drop. Write `D`
for the rounded right flux minus the rounded left flux, rounded again
after subtraction. The common right flux `(3S² − 2S + 1)/4` rounds up
by `1/2`. At `u` the subtraction rounds down by `1/2`. At `v` it is
exact. Consequently `D(u) = (5S² − 2S + 1)/4` and `D(v) = D(u) + 1`.

Multiplication by `r` is exact. Before final rounding the updated
centers `S − rD` differ by `r = q/4`. Their binade starts at `2^105`
and has spacing `q/2`. Since `S ≡ −1 (mod 16)`, we have
`D(u) ≡ 2 (mod 4)`. The first updated center has odd grid index,
so the second lies halfway to the even index below it and rounds
down another `q/4`. `compactOuter_gaps` proves both signed gaps using
the original update definitions.

## Theorems in NumSpec.Edge

The witness may depend on precision. At each precision the same witness
works for every bound in the interval. For any fixed bound there, a
verdict agreement hypothesis contradicts this witness if `p ≤ 213`.

```lean
theorem compactDyadic_false_refutation_213 (p : ℕ) (hp : 1 ≤ p) (cap : p ≤ 213) :
    ∃ w : Witness, CompactDyadicWitness w ∧ RN p w.lam = w.lam ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.u = w.u ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.v = w.v ∧
      H Paper.localFlux w.lam w.u < H Paper.localFlux w.lam w.v ∧
      ∀ c : ℚ, 19/64 ≤ c → c ≤ 1/3 →
        let s : Claim := ⟨Paper.localFlux, c⟩
        check s w = false ∧ checkRounded p s w = true ∧ s.holds

theorem compactDyadic_verdict_lower_214 {p : ℕ} (hp : 1 ≤ p)
    (c : ℚ) (lo : 19/64 ≤ c) (hi : c ≤ 1/3)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux, c⟩ w = check ⟨Paper.localFlux, c⟩ w) :
    214 ≤ p
```

## Independent controls

[replay.py](replay.py) uses Python `Fraction` with the inherited
[exact flux and update](../rational-output-family/replay.py) and
[rounding trace](../rational-operation-rounding/replay.py). The trace
finds binades by repeated scaling. These controls concern only
`compactOuter`. Each change in the table is the value at `v` minus
the value at `u` after operation rounding.

| Bits | Left flux change | D change | Update change |
| ---: | ---: | ---: | ---: |
| 212 | −1 | 0 | 0 |
| 213 | −1/2 | 1 | −q/2 |
| 214 | 1/4 | 0 | 0 |
| 215 | 1/4 | −1/4 | 0 |
| 216 | 1/4 | −1/4 | q/16 |

Each precision adds four evaluations. Two compare the triples, fixed
inputs, left branch operations, both exact and rounded fluxes, difference,
step product and updates. A third compares all recorded nonzero operands,
binades and rounded values. The fourth lists pairs of exact and rounded
verdicts at `rS − r`, `rS`, `19/64`, `5/16`, `1/3` and `3/8`, in order.
The first bound fails the box guard. The only true entries are the last
five rounded verdicts on the 213-bit row. The extra bounds test the
checks without extending the interval theorem.

## Offline replay and trust

The model uses separate rational operations, binary rounding to nearest
with ties to even and unbounded exponents. The concrete proofs use
`decide +kernel`. The Python controls supply no proof premises.
Every new declaration including the private helper must report exactly
`propext`, `Classical.choice` and `Quot.sound`.

From the repository root, use absolute paths to prebuilt packages for
the [pinned toolchain](../../../lean/lean-toolchain). Adjust the first
line to point to the package directory if needed.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-outer-reversal/replay.py
```

The driver loads the [parent](../rational-compact-reversal/replay.py)
once, checks both parent hashes and transcript length, then appends
`stage()` to both streams. That function also returns the standalone
source and transcript suffixes for joint replay. The
[inventory check](../rational-outcomes/replay.py) rejects duplicate
commands in the prefix, suffix and combined module. The inherited
[verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
Success requires exit zero, byte-exact stdout and empty stderr.

| Stream | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Compact prefix | 785 | 638 | 84,264 |
| Outer stage | 9 | 20 | 1,434 |
| Full replay | 794 | 658 | 85,698 |

| Stream | SHA-256 of module | SHA-256 of transcript |
| --- | --- | --- |
| Compact prefix | `cb810f803859147a84702d3808e79051057c5642a3280654d0371a49090e70c8` | `ddfdfff9a914f66bb38ff94631c1785db2d9ecee937e6a0d80ec675a5a742652` |
| Outer stage | `6f333848b23929c9e4942b671a62f0b943e59da51a71ea5083cfbee9a34d0f5c` | `e3fd68b153e8ad40da44f9836b67d2a771d5607c12df0be6f41852054a40b1aa` |
| Full replay | `f6a1be450a20de8755edfde2edb0504ddd71b17a0c50b746c3fce95f1723e4ed` | `80bbe0b87cd5ae201a0969aa89d8b1f5ec453d06ce585b3e6337ec08767b9c81` |

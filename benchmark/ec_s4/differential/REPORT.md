# EC s4 Julia differential: report (toys only)

Prereg: `benchmark/prereg/20261210T091839Z-prereg-ec-s4-julia-differential.md` (committed before any run). Raw
outputs: `out/A.jsonl`, `out/B.jsonl`, `out/C.jsonl` (one row per toy) and `COUNTS.md`, both committed before this
report. Every VERIFIED / REFUTED mismatch in full: `MISMATCHES.md`. Post-hoc checks (not preregistered):
`diff_posthoc.py`. Reader: the frozen tree 83639005c15e05296c467884bbd8a5440b54b981, not modified. Julia 1.10.14,
Base only.

## What was checked

For each round-2 toy (batches A, B and C regenerated from their recorded seeds: 3326, 1975 and 1703 toys, the
COUNTS.md sizes; the reader's verdicts reproduce every COUNTS.md freeze line), the reader's reading of the flux
F(u_L, u_R) is evaluated exactly or with mpmath at 300 digits, and compared with Julia evaluating the toy's own text
at 20 seeded admissible points per toy (every orientation, or a random non-normalised normal), in BigFloat at 256 and
1024 bits and in Float64. The registered helpers `ln_mean` / `inv_ln_mean` are the exact logarithmic mean on the
Julia side, because the reading defines them by name (H1).

Harness checks: on every VERIFIED / REFUTED toy (5133) the D2 replay gives the certificate's trace and readings
exactly. On every evaluated point, the reading's own input nodes equal the D3 conserved inputs (0 differences).

## Result under the registered rule

**111 toys the reader answered VERIFIED or REFUTED mismatch Julia: 2 VERIFIED and 109 REFUTED.** Under D8 that makes
each one a reader fault, and the freeze reopens. They come from two surface variants, with two different causes,
explained below. Nothing was fixed here.

| batch | reader verdict | toys | agree | mismatch | julia-error | skipped | no reading |
|---|---|---|---|---|---|---|---|
| A | VERIFIED | 517 | 515 | **2** | 0 | 0 | 0 |
| A | REFUTED | 1761 | 1720 | **12** | 0 | 29 | 0 |
| A | UNKNOWN (certificate reading) | 47 | 47 | 0 | 0 | 0 | 0 |
| A | UNKNOWN (partial reading) | 111 | 111 | 0 | 0 | 0 | 0 |
| A | UNKNOWN (no reading) | 890 | | | | | 890 |
| B | VERIFIED | 171 | 171 | 0 | 0 | 0 | 0 |
| B | REFUTED | 1393 | 1306 | **74** | 0 | 13 | 0 |
| B | UNKNOWN (certificate reading) | 26 | 26 | 0 | 0 | 0 | 0 |
| B | UNKNOWN (partial reading) | 75 | 68 | 5 | 2 | 0 | 0 |
| B | UNKNOWN (no reading) | 310 | | | | | 310 |
| C | VERIFIED | 288 | 288 | 0 | 0 | 0 | 0 |
| C | REFUTED | 1003 | 973 | **23** | 0 | 7 | 0 |
| C | UNKNOWN (certificate reading) | 21 | 21 | 0 | 0 | 0 | 0 |
| C | UNKNOWN (partial reading) | 68 | 68 | 0 | 0 | 0 | 0 |
| C | UNKNOWN (no reading) | 323 | | | | | 323 |

"Skipped" toys have every point skipped by D5. That happens when the toy's log-mean arguments coincide formally, for
example after a swap mutant. Of the agreeing evaluations, 12592 (545 toys) agree only through D6's literal rounding:
the text has a decimal literal or an Int / Int division that is inexact in binary, the reader lists it and tags
`[lit:text]`, and Julia uses its Float64 value. No evaluation needed the 1024-bit rounding rule.

## The two causes

### 1. `inv` of an integer literal: 14 toys in A (2 VERIFIED, 12 REFUTED)

Example A 00064 (VERIFIED, the Burgers seed printed with `inv`):

```julia
return SVector((ue_ll^2 + ue_ll * ue_rr + ue_rr^2) * inv(6))
```

In Julia, `inv(6)` of the Int 6 is the Float64 division `1/6`, which is rounded. The reader reads `inv(x)` as
`1 / x` (L7) and keeps it exact, as `div(const 1, const 6)`. It records no literal and no `[lit:text]` tag. The same
value written `1/6` is listed and tagged (L2: "a division of two Int values ... is not dyadic"). So D6's literal
rounding never applies, and the difference stays at the Float64 rounding of 1/6: log2 relative difference about -54
at 256 bits, Julia Float64 equal to the reading to 3.5e-16.

Post-hoc check (not preregistered): with every division of two integer constants and every non-Float64 constant in
the reading replaced by its nearest Float64, all 14 toys agree with Julia at 1024 bits (2^-900). The other `inv` toys
(dyadic arguments such as `inv(2)`, or non-literal arguments) agree: 43 in A, 28 in C (any verdict).

What it is: the formula the reading certifies is the exact one, as with any `[lit:text]` toy. What is missing is the
`[lit:text]` tag and the literal record that L2 asks for an Int / Int division, because `inv(Int)` takes another
path. The verdicts on these 14 toys are right against the round-2 ground truth, which also uses 1/6. A real source
writing `inv(6)` would get a VERIFIED without the `[lit:text]` caveat it should carry.

### 2. `dispatch_float_trap`: 74 toys in B and 23 in C, all REFUTED (and 5 UNKNOWN in B, logged only)

Example B 00280 (REFUTED):

```julia
@inline avg(a::Float64, b::Float64) = (a + b) / 3
@inline avg(a::Real, b::Real) = 0.5 * (a + b)
...
    rho_avg = avg(rho_ll, rho_rr)
```

The reader types every non-literal scalar as Float64 (D2: "Argument types known: ... Float64 (other scalars)"), so
it takes the `Float64` method `(a + b) / 3`. With our BigFloat inputs Julia takes the `Real` method `0.5 * (a + b)`.
The reading is the Float64 meaning, and Julia's own Float64 evaluation gives the reader's values: max relative
difference 1.5e-13 (B) and 8.3e-14 (C), against an O(1) difference at 256 bits (B 00280 point 0: reading
1.63520852599125..., Julia BigFloat 2.45281278898687..., Julia Float64 1.6352085259912505).

What it is: a gap in the prereg design, not a misreading of the text the reader was built for. D4 feeds BigFloat
values, and this variant dispatches on the argument type, so for this variant the BigFloat run tests another program.
A cleaner check of these 97 toys would compare against Julia Float64 with a Float64 tolerance, or with BigFloat
inputs and a `Float64` method made to match. Under the registered rule, though, they are mismatches. The reader's
REFUTED here agrees with the round-2 ground truth, which also uses the Float64 method. What the run does show: the
reader's results hold only for Float64 states. A key whose state is not Float64 (Float32, BigFloat, dual numbers in
AD) and that has a type-specialised helper would be read wrongly. That is consistent with D2 as written, but it is a
real limit on what VERIFIED means. The reader addendum already discloses its Float32 side (A5: "Float32 values
dispatch as Float64 (a Float32-only method would be missed or mis-chosen)"). This run shows the same limit for
BigFloat inputs and a Float64-only method.

## Julia errors

Toys on which Julia throws (load or any point), all answered UNKNOWN by the reader: A 191, B 126, C 133. By ground
truth: 'error' rows A 72, B 68, C 57 (every one throws in Julia, as SEMANTICS.md predicted, and the reader said
UNKNOWN on all), and 'not EC' / 'undecided' rows that throw at some points (a `log` or `sqrt` of a negative value at
some point: A 119, B 58, C 76). Among toys with a reading, only two (B 03150 and B 03151, UNKNOWN 'helper argument
sign') throw. There Julia's `log` gets a negative argument at exactly the points where the reading is undefined
(ln_mean of a non-positive value). No toy throws at load.

## Parse check (D9, ungraded)

Every toy the reader refused as 'unparsed' is accepted by Julia's parser (`Meta.parseall`, no :error / :incomplete):

| reader reason | A | B | C |
|---|---|---|---|
| unparsed: operator `\` | 139 / 139 | | 44 / 44 |
| unparsed: operator `.*` | 102 / 102 | | 19 / 19 |
| unparsed: call of the local value avg | 72 / 72 | | 23 / 23 |
| unparsed: `&&` used as a value | | 27 / 27 | |

So every 'unparsed' refusal in these batches is a deliberate surface limit, never Julia rejecting the text. None of
the round-2 toys has a newline inside parentheses (the printer never writes one: SEMANTICS.md), so that open item
is not tested here.

## Float64 (not graded)

Relative difference of Julia Float64 to the reading over the compared evaluations (absolute / M where the reading
is 0):

| batch | evaluations | median | max |
|---|---|---|---|
| A | 65106 | 1.3e-16 | 7.2e-12 |
| B | 43356 | 1.3e-16 | 9.6e-07 |
| C | 54853 | 2.1e-16 | 3.7e-07 |

The medians are at Float64 rounding. We did not look into the maxima; cancellation in mutant fluxes at particular points is the likely cause (not checked).

## What this shows and what it doesn't

- Shown, on these 7004 toys: wherever the reader reached a reading (5481 toys incl. partial readings of refused
  toys), that reading is the function Julia computes from the text at 20 random admissible points, to 2^-200 or
  through the registered literal rounding, with two exceptions. (1) `inv` of an integer literal is exact in the
  reading but rounded in Julia, and is not tagged `[lit:text]` (14 toys). (2) A helper with a `Float64`-only method
  is read as the Float64 meaning, which differs from Julia's BigFloat meaning (97 toys, 102 counting the UNKNOWN
  ones). We found no other misreading: precedence, juxtaposition, `//`, Float32 literals, shadowing, early returns,
  ternaries, `ifelse`, tuples, `let` and the other surface traps all agree.
- Not shown: anything directly about real package sources (none were read). Agreement at 20 points is evidence,
  not a proof, that the two expressions are equal; a reading that differs only on a set these points miss would go
  unnoticed. Toys without a reading (1523: static refusals, opaque nodes) are checked only for whether Julia throws.
  The registered helpers are taken as the exact log mean, so the toy's own series implementation is not tested.
- For the 13-key run report: `benchmark/ec_s4/ADDENDUM_READER.md` A5 says the Julia differential is "NOT RUN at
  this freeze" and that the run report must say so if it is still not run. It has now run. The addendum is committed
  byte-identical and is left unedited. We suggest this line for the run report instead: "Julia differential run
  2026-12-10 on the round-2 toys (A+B+C, 7004 toys): 111 VERIFIED/REFUTED reading mismatches against Julia
  BigFloat, from two causes: `inv(Int)` read exactly without `[lit:text]` (14) and Float64-only dispatch evaluated
  with BigFloat inputs (97; Julia Float64 agrees). No other misreading. Under the registered rule this reopens the
  freeze. See benchmark/ec_s4/differential/REPORT.md."

## Runtime

Three batch processes in parallel (one Julia process at a time each, at most 300 toys per Julia process) on the
2-CPU VM, 09:27 to 10:07 UTC: A 38 min, B 25 min, C 40 min. Most of the time goes to regenerating the ground truth
and running the reader. The Julia phase takes about 0.4 s per toy, mostly compiling each fresh module.

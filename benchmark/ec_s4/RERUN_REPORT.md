# EC s4 refreeze: rerun report (toys only)

Registered before the reruns: `benchmark/ec_s4/ADDENDUM_READER_2.md` (R1, R2, B1 rerun plan), pinned by
`benchmark/prereg/20261210T120157Z-ec-s4-addendum-reader-2.md`. Reader tree ad8d00613b9ec0cf799cd4788fedfffb4334794b
(the guard `check_reader_tree()` enforces that pin). Raw outputs, committed before this report:
`review_r3/COUNTS.md` + `review_r3/cases_<batch>.jsonl` (mutation rerun) and `differential/rerun/COUNTS.md` +
`differential/rerun/out/<batch>.jsonl` (differential rerun). Attribution of the first run's mismatches:
`differential/ATTRIBUTION.md` (111 / 111: 14 cause 1, 97 cause 2).

## First: remaining VERIFIED / REFUTED mismatches

**None.** Differential rerun, same prereg (same toys, points, thresholds, D5-D7): 0 mismatches on VERIFIED /
REFUTED toys in A, B and C (first run: 2 + 109). D8 does not apply again. Also 0 mismatches on UNKNOWN toys (first run:
5 in B, all `dispatch_float_trap`, now refused statically). The harness checks hold: the D2 replay equals the
certificate on all 4859 VERIFIED / REFUTED toys; reading inputs equal the D3 conserved inputs everywhere; and per toy
the reader's verdict and reason equal the mutation rerun's for all 7004 toys (D2 as amended in B1).

## Mutation rerun (A+B+C, round-2 seeds and options)

| batch | run | REFUTED / UNKNOWN on non-EC | VERIFIED / UNKNOWN on EC | false VERIFIED | false REFUTED | crash |
|---|---|---|---|---|---|---|
| A | round 2 | 1761 / 972 | 517 / 70 | 0 | 0 | 0 |
| A | refreeze | 1761 / 972 | 517 / 70 | **0** | **0** | 0 |
| B | round 2 | 1393 / 407 | 171 / 4 | 0 | 0 | 0 |
| B | refreeze | 1183 / 617 | 162 / 13 | **0** | **0** | 0 |
| C | round 2 | 1003 / 383 | 288 / 28 | 0 | 0 | 0 |
| C | refreeze | 952 / 434 | 284 / 32 | **0** | **0** | 0 |

Same case lists (totals and ground-truth splits equal round 2's). False VERIFIED stays 0 (0 of 5919 non-EC cases),
false REFUTED 0. Re-check failures 0.

## Differential rerun, before / after

| batch | reader verdict | toys (first run -> rerun) | mismatch (first -> rerun) |
|---|---|---|---|
| A | VERIFIED | 517 -> 517 | 2 -> 0 |
| A | REFUTED | 1761 -> 1761 | 12 -> 0 |
| B | VERIFIED | 171 -> 162 | 0 -> 0 |
| B | REFUTED | 1393 -> 1183 | 74 -> 0 |
| B | UNKNOWN (partial reading) | 75 -> 64 | 5 -> 0 (logged only) |
| C | VERIFIED | 288 -> 284 | 0 -> 0 |
| C | REFUTED | 1003 -> 952 | 23 -> 0 |

## What moved

**Cause 1 / R1 ([lit:text]).** All 14 cause-1 toys (A: 2 VERIFIED, 12 REFUTED) keep their verdict, now carry an
`inv(6)` / `inv(7)` literal record and the `[lit:text]` tag, and agree with Julia through D6's literal rounding at
all 20 points ('agree (literal rounding)' on every evaluation). 20 batch-A toys are newly tagged in all (every
toy with `inv` of a non-dyadic Int: 2 VERIFIED, 11 REFUTED that had no tag before, 7 UNKNOWN; one cause-1 REFUTED
was already tagged by another literal). No verdict in A changed. No toy in any batch got 'float constant' (R1's
refusals are exercised only by the unit tests).

**Cause 2 / R2 (UNKNOWN 'type-specialised dispatch').** Every toy carrying one of the three type-dispatch surface
variants now gets it, whether or not its reading had mismatched Julia:

| batch | variant (helper methods) | REFUTED -> UNKNOWN | VERIFIED -> UNKNOWN | UNKNOWN (other reason) -> UNKNOWN R2 |
|---|---|---|---|---|
| B | `dispatch_float_trap` (`avg(::Float64, ::Float64)` + `avg(::Real, ::Real)`) | 74 | 0 | 19 |
| B | `dispatch_real_trap` (`avg(a, b)` + `avg(::Real, ::Real)`) | 69 | 0 | 14 |
| B | `dispatch_type_pres` (`avg(::Integer, ::Integer)` + `avg(a, b)`) | 67 | 9 (EC) | 17 |
| C | `dispatch_float_trap` | 23 | 0 | 3 |
| C | `dispatch_real_trap` | 19 | 0 | 3 |
| C | `dispatch_type_pres` | 9 | 4 (EC) | 4 |

So 97 of the toys R2 moved are the cause-2 toys (B 74 + C 23 REFUTED -> UNKNOWN, as the prereg entry expected). The
others are new cost, not corrections. In total: 261 REFUTED and 13 VERIFIED toys -> UNKNOWN, and 60 UNKNOWN toys
whose recorded reason changed to R2. Their earlier reasons were all evaluation-phase ones (sqrt of non-monomial 30,
denominator sign 15, ln of non-monomial 9, 'non-identity, no witness' 5, helper argument sign 1); R2 is static, and
a static reason stops the evaluation (R0), so it is recorded instead. Besides the 97, the moved REFUTED and VERIFIED
verdicts all agreed with Julia and with the ground truth:
- `dispatch_real_trap`: a generic method beside a `::Real` method. Every real state takes the Real method in Julia,
  so the source has one formula for all number types we care about; R2 fires because its text counts "unannotated
  vs Real" as differing on a numeric argument. Needless UNKNOWN (88 REFUTED in B + C).
- `dispatch_type_pres`: `::Integer` beside a generic method. A float state of any type takes the generic one, so
  again one formula for float states; R2 fires on "Integer vs unannotated". Needless UNKNOWN, including 13 EC toys
  that were VERIFIED (9 in B, 4 in C).
R2 was written to be static and independent of which types are used (the brief); this is its price on these toys. A
narrower trigger (fire only when a method's numeric type admits Float64 but not every float type, or two methods
both admit some non-Float64 float type) would keep these verdicts, but it is not what was registered and is not
applied here.

**Cost on the existing adversarial tests.** Five cases of `tests/test_ec_s4_reader_adversarial.py` now fail because
R1 / R2 refuse them: three with a `scale` helper having two methods differing on a numeric argument
(`Integer` vs `Real`, `T` vs `Real`; expected VERIFIED / REFUTED, now UNKNOWN 'type-specialised dispatch') and two
reading `log(4)` and `sqrt(8)` of constants (expected 'non-identity, no witness', now 'float constant'). We were
told not to open that file (blind), so their expectations are not updated here; each is an added refusal, not a
loosened rule.

## What this does and doesn't show

The rerun is NOT blind on the toys. Its pass shows the two fixes work, not that the reader is right in general. The mutation rerun and the 13 unread keys are what's still blind.

Correction (2026-12-10): the mutation rerun is NOT blind either. It uses the same seeds and toys as review round 2,
and R1/R2 were written after we saw those results; only its ground truth is independent of the reader. Also,
R1 and R2 only add refusals (a verdict can move to UNKNOWN, never to VERIFIED or REFUTED), so 'false VERIFIED /
false REFUTED stays 0' after the refreeze is close to guaranteed by construction and is weak evidence. The same
sentence in ADDENDUM_READER_2.md line 121 is left byte-identical (the addendum is pinned); this note supersedes it.

- Shown, on the 7004 round-2 toys: after the refreeze no VERIFIED / REFUTED reading differs from what Julia 1.10.14
  computes from the text at the registered points and thresholds, and false VERIFIED stays 0 against the
  independent ground truth.
- Not shown: anything about real package sources, about operations of the R1 class that the round-2 generator never
  prints (sqrt / log / powers of constants: unit tests only), or about dispatch patterns other than the three
  `avg` variants.

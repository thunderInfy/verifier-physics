# Reader-wide index allowlist IX: results

Entries: benchmark/prereg/20261212T012511Z-ec-s4-v4-index-allowlist.md (rule, toys, plan),
20261212T013322Z-ec-s4-v4-index-allowlist-main-record.md (the run on main) and
20261212T013601Z-ec-s4-v4-index-allowlist-correction.md (F2/F8, the parse clause). Code:
benchmark/ec_s4/v4/index_allowlist.py, benchmark/ec_s4/v4/svector_ctor.py. The frozen reader tree
benchmark/ec_s4/v4/reader is unchanged.

## Main wrong on a new toy: yes

On main 85ed2f5e, 15 of the 40 toys get a false verdict on both stacks. Fourteen are false VERIFIED (R1, R1i, R2-R6,
R9-R11, R13-R15, R17) and one is a false REFUTED (R16). The a4 stack gives VERIFIED-UNDER on the same toys, which is
just as false. In each toy a parameter declared Integer is rebound in the body and then indexes a `[...]` vector or an
input. No SVector appears, so A2's (viii) never runs. The reader reads Float64 1.0 as index 1; Julia throws
ArgumentError (for R6 and R11, the method does not load). This is the A2 rebound-index fault (fault 10) again, with
the same cause, reached without SVector. Records: TOYS_IX_MAIN.md, JULIA_IX.md.

## The allowlist

A non-literal index `x[n]` in a read function is admitted only if:

- (a) n is a parameter declared Integer. This is the reader's own C3, unchanged.
- (b) every occurrence of n in that function's body is a read, the body parses, it contains no nested function or try
  block (the parser drops those), and every `id` token spelled n is one of those reads.

The read positions are the only places an occurrence of n may appear:

- a block's statements, a parenthesised expression, tuple and `[...]` items;
- a return's value;
- the right-hand side of `=` and of `op=`;
- the operands of binary and unary operators, and both ends of a range;
- the positional arguments of a call;
- the object and the indexes of an index;
- the object of a field access;
- the value (not the type) of a typeassert;
- the operands of a comparison, `&&` and `||`;
- an if's or ternary's conditions and branches;
- the one argument of @inline, @inbounds, @propagate_inbounds, @noinline or @boundscheck;
- a named tuple's values.

Any other position refuses with UNKNOWN "unparsed" and a named cause:

- "rebound in the body";
- "in a nested scope";
- "inside a macro the rule does not read through";
- "in a position the rule does not model";
- "in a token the parser does not keep";
- for the whole function, "a nested function / try block the parser keeps no tokens of".

The rule lives in one module and is used twice by svector_ctor.py:

- as A2's condition (viii), which replaces the denylist (same code, same order);
- reader-wide in check_key when A2 is inactive. The record is certificate["ix"], present only on a failure, so a clean
  result is byte-identical to main's.

## Counts

- ix toys on the new code: 38/40 as expected, with no false verdict on either stack. The two misses are F2 and F8,
  expectation errors: A2 refuses an unparseable read function with (vii), so the rule never sees it (correction
  entry). The 15 false verdicts on main are now UNKNOWN. R7, R8, T1 and U1 were true VERIFIED on main and are refused
  by design. Controls K1-K7 stay VERIFIED.
- a2x toys: 29/30 (W5 is the miss recorded before). a2gap toys: 4/4.
- Julia: 39/40 as the entry predicted, for SVector and Vector states alike. F12 (`global i = i / 1`) throws
  UndefVarError rather than failing to load; it computes no flux either way.
- Mutation round (IX_MUTATION.md): 20 mutants, 19 killed by a check, 0 crashes, 1 equivalent, 0 open.

## Equivalents

| site | mutant | why no input separates it |
|---|---|---|
| index_allowlist.py: the "function does not parse" clause | parse_admitted (m14) | Through svector_ctor, the rule is reached either with a parsed body (analyse parses first, and on a parse error returns with (vii) before (viii)) or reader-wide only when A2 is inactive. An unparseable read function makes A2 active: analyse lists it as an application and fails it with (vii). |

## STEP 2 changes (STEP2_IX.md)

Every verdict, reason or tag change, by set:

- **ix toys, both stacks:** 19 changes, all decided -> UNKNOWN. 15 are main's false verdicts and 4 (R7, R8, T1, U1)
  are refusals by design.
- **a2x toys, both stacks:** 13 changes, reason text only. The verdict and code stay UNKNOWN "unparsed"; the (viii)
  wording is now the rule's ("assign" -> "assign target", "opassign" -> "/= target"), and B3's let now reports "in a
  nested scope (let ...)".
- **Every existing set (a1, a2, a2gap, a3, a3prime, a5, a6, a6r2, a4, a4n, a4v, a4l, a4s, C3 both stacks, the
  frozen reader's 58 toy keys, round 2 batches A/B/C):** no verdict, reason or tag change.
  - Round 2 tag counts equal main's record.
  - The IX reason appears 0 times.
  - No false verdict and no crash.
- **Over-refusals on existing sets:** none.
- **Rule fired with nothing changed:** the rule also recorded a failure on 10 existing cases that were already UNKNOWN
  for the reader's own reason, with verdict and reason unchanged:
  - 6 a3 generator toys ("loop: comprehension");
  - a4n thr_name_inner_function and a4l nested_function_rebinds_arg ("operator overload: ln_mean");
  - the frozen flux_with_loop, PRIMARY and S ("loop: for").

VERIFIED-UNDER is A4's hypothesis-limited verdict, and its reporting rule applies here:
the hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment).

## Addendum 2026-12-12: three a4v toys were false yeses

This report counts the a4v toys V1 thr_lit_bigfloat_sliver, V4 thr_lit_all_float32 and V5 thr_lit_f64_float32_args
as not false. They were false. On each, main's VERIFIED-UNDER (v4+A4) certifies a flux whose only `ln_mean` method
takes BigFloat or Float32 arguments, and Julia 1.10.14 throws `MethodError: no method matching
ln_mean(::Float64, ::Float64)` on all three (out/a7/julia_existing.json, run in A7's STEP 2). Julia had never run
these toys' claims before: the a4v toys were scored against their own entry's expectation (VERIFIED-UNDER), so the
verdict matched by construction, and later STEP 2s compared verdicts with main's without scoring unchanged ones
again. Same cause as fault 12 of the long paper (dispatch types ignored at helper resolution; docs/FAULTS.md, the
row of 2026-12-12); fixed by A7a (entry 20261212T035122Z, code 7238732f), under which all three are UNKNOWN
(out/a7/STEP2_A7.md). Toys only; round 2 and C3 are unchanged. The evidence, file by file, and the other toy sets
scored the same way: out/a7/A4V_SCORING.md. This file above is unchanged.

# A6 single-method toys: expected vs got (v4+A6), with main's v4 and the frozen reader beside

Entry 20261211T223154Z. v4+A6 = tripwire_v4.py + dispatch_unique.py as in this tree; main v4 = tripwire_v4.py + evalpoly_sum.py (without A6); frozen = a3prime/tripwire_a3.py + a3prime/reader. Checks: run_toys_a6r2.checks (verdicts, reason codes, tags, absent tags, scope, A6 state, the reader's reason text). 'main (entry)' is the verdict the entry expects of v4+A6 before the code change. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a6s.py [--out DIR]`.

| toy | entry | expected | v4+A6 counted | v4+A6 reader reason | a6 | single-method yes | main (entry) | main v4 | frozen | pass |
|---|---|---|---|---|---|---|---|---|---|---|
| k1_narrowed | S1 | UNKNOWN (external call) | VERIFIED [ctor:SVector, helper:math, overload:package-math] | VERIFIED: None | inactive |  | VERIFIED | VERIFIED | VERIFIED (as expected) | NO: counted, counted_reason_code, reader, reader_reason_code, tags_absent, a6, reader_reason_text |
| k1_bounded_float32 | S2 | UNKNOWN (external call) | VERIFIED [ctor:SVector, helper:math, overload:package-math] | VERIFIED: None | inactive |  | VERIFIED | VERIFIED | VERIFIED (as expected) | NO: counted, counted_reason_code, reader, reader_reason_code, tags_absent, a6, reader_reason_text |
| diagonal_where | S3 | UNKNOWN (external call) | VERIFIED [ctor:SVector, helper:math, overload:package-math] | VERIFIED: None | inactive |  | VERIFIED | VERIFIED | VERIFIED (as expected) | NO: counted, counted_reason_code, reader, reader_reason_code, tags_absent, a6, reader_reason_text |
| bounded_where_applies | S4 | VERIFIED | VERIFIED [ctor:SVector, helper:math, overload:package-math] | VERIFIED: None | inactive |  | VERIFIED | VERIFIED | VERIFIED (as expected) | yes |
| abstract_param_applies | S5 | VERIFIED | VERIFIED [ctor:SVector, helper:math, overload:package-math] | VERIFIED: None | inactive |  | VERIFIED | VERIFIED | VERIFIED (as expected) | yes |
| unknown_argument_single | S6 | UNKNOWN (external call) | VERIFIED [ctor:SVector, helper:math, overload:package-math] | VERIFIED: None | inactive |  | VERIFIED | VERIFIED | VERIFIED (as expected) | NO: counted, counted_reason_code, reader, reader_reason_code, tags_absent, a6, reader_reason_text |
| state_typed_single | S7 | UNKNOWN (external call) | VERIFIED [ctor:SVector, helper:math, overload:package-math] | VERIFIED: None | inactive |  | VERIFIED | VERIFIED | VERIFIED (as expected) | NO: counted, counted_reason_code, reader, reader_reason_code, tags_absent, a6, reader_reason_text |
| float64_single | S8 | UNKNOWN (external call) | VERIFIED [ctor:SVector, helper:math, overload:package-math] | VERIFIED: None | inactive |  | VERIFIED | VERIFIED | VERIFIED (as expected) | NO: counted, counted_reason_code, reader, reader_reason_code, tags_absent, a6, reader_reason_text |
| no_method_single | S9 | UNKNOWN (external call) | UNKNOWN [overload:package-math] | UNKNOWN: external call: cons2prim | inactive |  | UNKNOWN | UNKNOWN (external call: cons2prim) | UNKNOWN (as expected) | yes |
| two_line_declaration_single | S10 | VERIFIED | UNKNOWN [overload:package-math] | UNKNOWN: external call: cons2prim (A6: methods not determined: (c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (unqualified)) | refused: cons2prim(None, CompressibleEulerEquations1D) [scan] -> refused (not determined) |  | UNKNOWN | VERIFIED | VERIFIED (as expected) | NO: counted, reader, tags, a6 |
| two_line_declaration_two_methods | S11 | VERIFIED | UNKNOWN [overload:package-math] | UNKNOWN: external call: cons2prim (A6: methods not determined: (c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (unqualified)) | refused: cons2prim(None, CompressibleEulerEquations1D) [scan] -> refused (not determined) |  | UNKNOWN | VERIFIED | VERIFIED (as expected) | NO: counted, reader, tags, a6 |
| two_line_declaration_qualified | S12 | UNKNOWN (external call) | UNKNOWN [overload:package-math] | UNKNOWN: external call: cons2prim (A6: methods not determined: (c2) a definition of cons2prim the reader did not index at src/equations.jl:1 (qualified)) | refused: cons2prim(None, CompressibleEulerEquations1D) [scan] -> refused (not determined) |  | UNKNOWN | VERIFIED | VERIFIED (as expected) | yes |

4 / 12 as expected (v4+A6). Frozen reader: 12 of 12 fixed frozen verdicts as expected.
v4+A6 counted verdict equal to the entry's 'main' verdict on 12 of 12.

v4+A6 crashes: 0.


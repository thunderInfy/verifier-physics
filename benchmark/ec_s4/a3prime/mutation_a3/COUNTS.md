# EC s4 A3' C3: targeted mutation round (run on the draft reader)

Cases and expectations: `CASES.json` (committed before this run). Counted = A3' tripwire then the draft reader; reader alone = the draft reader on src/.

BAR: false VERIFIED 0 (counted; and reader alone on src-only wrong / refuse cases), crash 0.

| group | cases | correct | wrong/refuse | false V (counted) | false V (reader alone) | crash | false R on correct | UNKNOWN on correct | expected counted met | expected reader met |
|---|---|---|---|---|---|---|---|---|---|---|
| G1 package sqrt/log | 49 | 14 | 35 | 0 | 0 | 0 | 0 | 1 | 49 / 49 | 49 / 49 |
| G2 M2 intrinsics | 24 | 8 | 16 | 0 | 0 | 0 | 0 | 0 | 24 / 24 | 24 / 24 |
| G3 log-mean helpers | 50 | 16 | 34 | 0 | 0 | 0 | 0 | 2 | 49 / 50 | 49 / 50 |
| G4 preferences | 20 | 6 | 14 | 0 | 0 | 0 | 0 | 0 | 20 / 20 | 20 / 20 |
| G5 extensions | 11 | 4 | 7 | 0 | 0 | 0 | 0 | 0 | 11 / 11 | 11 / 11 |
| G6 number types | 10 | 3 | 7 | 0 | 0 | 0 | 0 | 0 | 10 / 10 | 10 / 10 |
| G7 unused names | 12 | 4 | 8 | 0 | 0 | 0 | 0 | 2 | 11 / 12 | 12 / 12 |
| G8 parser fixes | 13 | 4 | 9 | 0 | 0 | 0 | 0 | 0 | 8 / 13 | 8 / 13 |
| ALL | 189 | 59 | 130 | 0 | 0 | 0 | 0 | 5 | 182 / 189 | 183 / 189 |

BAR MET.

## Cases whose verdict differs from the prediction, and every bar failure

| case | truth | expected counted | got counted | expected reader | got reader | reason (counted) |
|---|---|---|---|---|---|---|
| lm_ok_13 | correct | VERIFIED | UNKNOWN | VERIFIED | UNKNOWN | operator overload: inv_ln_mean |
| un_ok_1 | correct | VERIFIED | UNKNOWN | VERIFIED | VERIFIED | package-level overload: exp at src/math.jl:10 (A3'-1: not accepted (operator overload: exp (exp(unannotated) at src/math.jl:10 not reduced: (2 * x) is none of the A3' reductions))) |
| decl_bad_wrong_method | wrong | REFUTED | UNKNOWN | REFUTED | UNKNOWN | ln of non-monomial: argument of ln_mean |
| decl_bad_wrong_method_other_file | wrong | REFUTED | UNKNOWN | REFUTED | UNKNOWN | ln of non-monomial: argument of ln_mean |
| nl_bad_2 | wrong | REFUTED | UNKNOWN | REFUTED | UNKNOWN | denominator sign: denominator not syntactically positive |
| nl_bad_3 | wrong | REFUTED | UNKNOWN | REFUTED | UNKNOWN | external call: constructor of CompressibleEulerEquations1D does not store the parameter in .gamma |
| nl_bad_4 | wrong | REFUTED | UNKNOWN | REFUTED | UNKNOWN | external call: constructor of CompressibleEulerEquations1D does not store the parameter in .gamma |

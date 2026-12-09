# What is trusted

Which code decides a verdict, and which code is re-checked and by what. This table is the plan for moving the
package so that the directory is the trust boundary. Paths are relative to `physverify/`. No code has moved
yet. The table and the Size count are those of the code with `schemes/replay.py` (the replay of refuting
witnesses, see "Done since the first count" in the honest list) after its second step, which replays the
amplification form of a stated identity and the steady step; the functions the quantifier rule added before it
are classified too.

## The rule

    domain/    types and constants: expressions, theories, claims, claim kinds, evidence records
    kernel/    TRUSTED: code whose answer is the verdict or directly decides it
    services/  UNTRUSTED: search, planners, heuristics, studies
    io/        what leaves the process, and parsing: Lean backend, C printer, file formats, interval library
    cli/       entry points, bench runners, printing
    utils/     standalone helpers with no knowledge of claims

    imports:   domain <- utils <- kernel <- services <- cli
               io imports domain and utils only; kernel uses io through narrow functions
               kernel does not import services

The test for trusted (column T/U): suppose the function returned a wrong value. Could a VERIFIED or REFUTED verdict
(or EXCLUDED, or a guarantee label, an assumption list, or the text of the claim the verdict is printed against) be
wrong with nothing downstream catching it? Then T. If the worst a wrong value can do is UNKNOWN, a weaker label or a
crash, U, and the last column names what catches it.

The directory is not the flag. Everything in kernel/ is T, except one replay function that no verdict path calls
yet (`schemes/harten_class.py:replay_farkas`). Everything in services/ is U. But domain/, io/ and utils/
hold trusted code too: the parser, the Lean backend, the polynomial normal form. The trusted base is every row
marked T, not the kernel/ directory.

Three kinds of U appear in the last column:

- "re-checked by file:function": the output passes through that function before a verdict is built. For tactic text
  the re-check is Lean, reached through the named judge function and `lean_backend.py:check` or `check_batch`. For
  the witness of a scheme refutation it is `schemes/replay.py`: the check hands the witness, the expressions as
  the spec writes them and the claim's region to it before the REFUTED row is built, and a witness it does not
  confirm gives UNKNOWN ("witness not confirmed by replay: ..."). The check that makes the call stays T: it reads
  the claim, chooses the region and the relation, and builds the row.
- "can only withhold": a wrong value gives UNKNOWN or keeps the weaker label.
- "capped": the floating-point studies are re-checked by nothing. `schemes/claims.py:strength` and `bear` give a
  check listed EMPIRICAL in `GUARANTEE` at most NOT_REFUTED or REFUTED_EMPIRICALLY on a named claim, and
  `unmet_requirements` never counts it as a met requirement. A faulty study can still print REFUTED_EMPIRICALLY
  for a true claim (exit code 1), and next to an exact VERIFIED it makes the claim INCONSISTENT. The raw rows are
  not capped by code: the three `verdict` functions never build the strings VERIFIED or REFUTED, by inspection.

## Size

Counting rule: lines that are not blank, not a comment and not part of a docstring, attributed to the top-level
function or class they sit in; module-level statements (imports, constants, tables) are the file's "(module level)"
row. 87 files, 1,564 top-level functions and classes, 22,044 lines.

| target | functions | lines T | lines U |
|---|---|---|---|
| kernel | 918 | 13,100 | 12 (one replay function that no verdict path calls yet) |
| domain | 42 | 985 | 11 |
| io | 72 | 891 | 73 |
| utils | 119 | 909 | 283 |
| services | 381 | 0 | 5,285 |
| cli | 32 | 25 (bench plumbing, bench tables only) | 470 |
| total | 1,564 | 15,910 | 6,134 |

So 72% of the package is trusted today, and kernel/ would hold 12,302 lines (58%). Most of the kernel is the exact
Python checkers: a verdict labelled `exact` that Lean has not replayed rests on them, and a verdict Lean has
replayed keeps its Python status when a proof is rejected (only the label depends on Lean). The untrusted 30% is
the Lean planners (about 2,000 lines), the floating-point studies (about 620), the witness searches of the scheme
checks (about 370, since `schemes/replay.py`), the certificate search of `rk_box.py` (about 580, with its exact-witness candidates), the searches of the two artifact doors `phi_box.py` and `stencil_box.py` (about 640) and the entry points.

How the count was made, and what it was before. The script of the first count was not kept; the table was
redone by the rule above with `tools/trust_count.py` (Python's `ast` and `tokenize`), which reads every
function's target and T/U from the table below and classifies nothing itself (every top-level function and
class of the package is in the table, and every name in the table is in the code; `tests/test_docs.py` runs the
script and compares its rows with the table above). Run on main just before
the replay, with the table as it was, it gives the first count's 942 classified functions and its lines for
domain, io, utils and cli exactly; kernel and services differ by the code added in between. The first count of this file gave 9,710 trusted of 13,416 lines (72%), at the commit that added the file.
On main just before `schemes/replay.py`, the same rule gives 9,818 trusted of 13,526 (73%): the code had grown by
the quantifier rule, whose ten new functions were not in the table. With the replay: 9,846 of 13,891 (71%).
With its second step: 9,893 of 14,015 (71%). That count also takes in `claimkinds_readme.py` (42 lines, cli, U),
a file added after the count before it and missing from the table until now, so the sentence "every function is
in the table" was false in between. With the two lines of `cellaverage.parse_spec` that refuse an empty list of
hypotheses ([FAULTS.md](FAULTS.md)): 9,895 of 14,017 (71%). With the key-path batch (Tadmor's check on Q and its exact box decision, ill-posed input as MALFORMED, witnesses off vanishing denominators, and `physverify/limits.py`, the checker's size bounds, whose guards are io U): 10,187 of 14,417 (71%). With the partial-domain rule of 2026-12-01 (a for-all row on a spec whose denominator is 0 at a rational state is MALFORMED with that state; `defined.vanishes_at`, `defined.zero_state` utils T, `schemes._not_states`, `undefined_state`, `partial_domain_row` kernel T): 10,247 of 14,477 (71%). With the walks that share repeated subtrees (nested abs/min/max/minmod: the helpers split out of `expr`, `units.dim_of`, `schemes/poly` and `tools/eulerlagrange` functions take their rows, the sort key `poly._repr_cmp` utils T, the Lean-term bound `limits.lean_term_ok` io U): 10,384 of 14,644 (71%). With the class kinds for v4 (2026-12-01: the local maximum principle of the monotone-flux class, the existential forms, the order barrier and conservation of a class; `schemes/class_exists.py` and `schemes/class_theorems.py` are kernel T except their candidate searches and the LP cross-check, services U; the registry's seven entries are domain T; the empty class is MALFORMED): 10,808 of 15,262 (71%). With the normal form kept across calls (`poly._DefaultMemo` and `poly._atom_power`, utils T like `from_expr` and `_mono_mul` they serve) and `MAX_SIGN_CELLS` moved from `schemes/checks.py` (module level, domain T) to `limits.py` (module level, io U; past it a claim is UNKNOWN, which fails safe): 10,837 of 15,292 (71%). With Harten's lemma from the coefficients of the incremental form (2026-12-02: `schemes/incremental_form.py`, kernel T except its candidate searches and member generator, services U; the registry's two entries are domain T): 11,172 of 15,726 (71%). With the all-n layer (2026-12-02: `all_n.py`, kernel T except `main`, cli U; its four registry entries are domain T, the README's column for them cli U): 11,404 of 15,969 (71%). With the `excludes` field of amendment (a) (2026-12-02: one registry entry, domain T, and `claimkinds.excludes`, domain U): 11,406 of 15,973 (71%). With the box-semantics order kernel for printed Runge-Kutta tableaux (2026-12-02, not wired into any claim kind: `rk_box.py` services U except `order`, `text` and its module level, kernel T; `rk_box_recheck.py`, the independent re-check every verdict waits for, kernel T): 11,770 of 16,839 (70%). With the decimal-reading rule agreed for printed tableaux (2026-12-02, frozen by the prereg, not wired into any claim kind yet: `typed_entry.py`, kernel T): 11,804 of 16,873 (70%). With the exact-witness step of rk_box (2026-12-02: the candidate search `_simplest`, `_candidates`, `_points` services U; the witness re-check `rk_box_recheck._recheck_witness` and the per-entry widths of the REFUTED sentence, `rk_box._widths`, `_halfwidth_text`, kernel T): 11,845 of 16,992 (70%). With the artifact doors for limiters and stencils (2026-12-03, not wired into any claim kind yet: `phi_box.py` and `stencil_box.py` services U except `check`, `text` (and `stencil_box._say`) and their module level, kernel T; `phi_box_recheck.py` and `stencil_box_recheck.py`, the independent re-checks every verdict waits for, kernel T): 12,714 of 18,503 (69%). With the stencil door widened (2026-12-03: offsets -3..3 and the exact TVD criterion; the new search functions of `stencil_box.py` services U, `stencil_box_recheck._tvd_pieces` and `_box_consistent` kernel T): 12,775 of 18,725 (68%). With the round-2 verdicts by table kind and stage time (2026-12-04, not wired into any claim kind: `rk_round2.py`, kernel T; its COMPUTED-WITHIN-BOUND rests on rk_box's search, services U): 13,003 of 18,953 (69%). With the round-2 literal parser (2026-12-04, not wired into any claim kind yet: `typed_entry_v2.py`, kernel T): 13,173 of 19,123 (69%). With the extended conditions within the rounding bound and no 'certified' for a necessary-only verdict (2026-12-04: `rk_round2._ExtendedProblem`, `_within_bound_order`, `_failing`, kernel T; the enclosures are rk_box's search, services U): 13,229 of 19,179 (69%). With round 3's layer 1, the executed step map (2026-12-04, s13.3, not wired into any claim kind, never run on a harvested map: `stepmap/forms.py`, `probe.py`, `recognise.py` kernel T except the raise site `forms.raise_site` and the class naming `recognise._name_branch`, services U): 13,979 of 19,971 (70%). With round 3's floating-point coefficient rule, the trace shared with the Julia probe, and layer 2 (2026-12-05: the rounding metadata of `stepmap/forms.py`, the trace encoder of `probe.py`, `recognise.collect`, `analyse` and the y-rule kernel T; `stepmap/layer2.py`, measured and never VERIFIED, services U): 14,177 of 20,231 (70%). With the implicit and IMEX table machinery (2026-12-09, IMEX stage 1 B, not wired into any claim kind: `irk.py`, `irk_imex.py` and `irk_recheck.py`, kernel T): 15,100 of 21,154 (71%). With the stability conditions block (2026-12-09: pole, axis and R(inf) evaluated on every call, the first failing one named by the ladder's rule, cancelled factors reported; kernel T): 15,177 of 21,231 (71%). With IMEX order capped at the stage-1 scope (2026-12-09: `irk_imex.IMEX_MAX_ORDER` = 3, module level, kernel T; past it imex_order and imex_collapse are UNKNOWN with code LIMIT): 15,180 of 21,234 (71%). With A- and L-stability over a box of tables (2026-12-09, implicit box checker build B, not wired into any claim kind: `irk_box.py` and its re-check `irk_box_recheck.py`, kernel T): 15,819 of 21,873 (72%). With implicit tables in the box checker, order only (2026-12-09, ikraw build A, not wired into any claim kind: `rk_box.py` reads entries on or above the diagonal, printed zeros there structural, at most 4 implicit stages, the optional R(inf) = 0 row, `_pdet` services U; `rk_box_recheck._structure`, `_det`, `_butcher_ab`, `_implicit_keys` kernel T; the box-wide R(inf) refutation as Q10 registers it, det(A - 1 b^T) and det A both excluded from 0 over the box, `rk_box_recheck._excluded` kernel T): 15,910 of 22,044 (72%).

What the replay changed in this count, and what it did not. The untrusted lines rose by 337: the searches that
are U now, as functions that moved from T or as loops split out of their checks. The trusted total did not
fall; it rose by 28 lines: `schemes/replay.py` is 117 trusted lines, the glue that builds the expressions and
regions for it about 100, and the checks that call it grew. The count is per function, and a
function is T as soon as one of its answers is trusted. So `schemes/poly.py` (the normal form) and every check
that also answers VERIFIED stay T, although for the refutations listed under "Done since the first count" the
normal form and the search no longer decide: the value at the witness comes from the expression as written. The
line count does not show that; the list does.

The second step (the amplification form of `stated_identity`, `steady_nonentropy_step` in both modes) moved
five functions to U, 34 lines: the search for the complex point with the three functions that evaluate the
normal form there, and the list of candidate pairs of the steady step. The trusted total rose again, by 47
lines: `schemes/replay.py` grew by 32 (the evaluator at a complex rational point and the symbol; 149 lines now)
and the two glue functions are 26. The identities of the steady step (normal forms in lam) stay T: they carry
"at every dt/dx", which nothing replays.

## Trusted outside the package

| what | used for | what checks it |
|---|---|---|
| Lean 4 (`leanprover/lean4:v4.30.0-rc1`) and Mathlib (rev `f369f66`) | every `proven (Lean)` label and the Lean-only verdicts (theories, derivations, conserved quantities, discrete Euler-Lagrange and momentum, `update_conserves`) | nothing checks Lean. `lean_backend.py` accepts a theorem only if `#print axioms` lists nothing beyond `propext`, `Classical.choice`, `Quot.sound`, and rejects proof text matching its deny-list (`sorry`, `axiom`, `native_decide`, ...) |
| `lean/PhysVerify/` (15 files, about 3,000 lines) | the definitions the statements are written in; the meaning theorems | the theorems are kernel-checked; the definitions are read by people, nothing else |
| Python `int` and `fractions.Fraction` (CPython) | all exact arithmetic of the kernel and utils | nothing |
| mpmath interval arithmetic (`mpmath.iv`, 1.4.1 in `uv.lock`; `pyproject.toml` allows `>=1.3`) | only the trajectory enclosure (`validated-numeric` verdicts), through `tools/enclosure.py:ieval` | `tests/test_iv_rounding.py`, against references in `int` and `Fraction` at 53, 64 and 113 bits: `+ - * /`, integer powers, sqrt and rational powers by exact containment; pi, sin, cos, exp, log against rational enclosures from series with remainder bounds, on the argument ranges stated in the file. exp and log are known to return a short upper endpoint; `ieval` pads both by a relative 2^(4 - prec) and the test checks the padded calls (3,907 evaluations) with no allowance. Tested, not proven, and for 1.4.1 only |
| `statistics.NormalDist.inv_cdf` (floating point) | the z of every EXCLUDED verdict (`registry.py:z_value`) | nothing; the result is rounded up by at most 2e-4 |
| `json`, `re` | reading every spec, claim and theory file | nothing |
| the C compiler | nothing a verdict reads. `kernel_c.py:emit` prints a kernel as C; the claim "the compiled step is the program Lean verified" rests on the printer and the compiler | `tests/test_kernel.py` compiles the C (when `cc` exists) and compares it with `kernel.py:run` exactly and with `run_float` bit for bit |
| the stored Lean measurement (`papers/scheme-claims/lean_measured_*.json`, `claims/conserved/receipts/`) | not the checker: the paper's and the README's Lean-label counts. `measure_lean.py:Replay` answers `lean_backend._run` from the store, one file per theorem, keyed by the sha of the file's text | the key (git tree ids of `KEY_PATHS`, toolchain, Mathlib rev); `carry` refuses when a theorem file's text, the `lean/` tree, the toolchain or the Mathlib rev differs, or a verdict moved; `tests/test_measure_lean_carry.py`, `tests/test_conserved_receipt.py`. That the recorded answers are what Lean said on the build machine is taken on trust |
| numpy | the floating-point studies only | capped, see above |
| mpmath floating point (`mpmath.mp`) | the Lean planners' numeric screening only | re-checked by Lean with the tactic text it leads to |

## Directories at the repository root

| directory | what it is | belongs in the package? |
|---|---|---|
| `schemes/` (51 JSON files) | scheme specs: the worked examples and `identity/`, `limiters/`, `ssp/`, `systems/` | no: data. The name collides with `physverify/schemes/` only until the move |
| `claims/` (37 JSON files) | derivation and conserved-quantity claim files, and `conserved/receipts/` | no: data and a measured receipt |
| `theories/` (21 JSON files) | theory files and `receipts/` of real judge runs | no: data |
| `data/` | evidence files rebuilt from primary sources by `tools/fetch_data.py` | no. The bounds and margins in them are assumptions, and every verdict that uses a file lists its caveats |
| `tools/` | development scripts: `fetch_data.py`, `gen_claims.py`, `gen_conserved_claims.py`, `judge_receipt.py`, `measure_conserved.py`, `mutate.py`, `run_lean_tests.sh`, `spec_answer.py`, `trust_count.py`, `vm.sh` | no. None is imported by the package or decides a verdict. The name collides with `physverify/tools/` only until the move |

## The table

T/U as defined above. "(module level)" is the file's constants, tables and imports. Rows of one file are ordered
domain, io, utils, kernel, services, cli.

| file | function(s) | target | T/U | reason / re-checked by |
|---|---|---|---|---|
| `__main__.py` | `main`, (module level) | cli | U | entry point: loads, calls planner.plan then judge.judge, prints judge.render; exit code from report.verdict (a wrong exit-code map would misreport to a shell caller, not in the printed text) |
| `__init__.py` | (module level) | services | U | empty package file |
| `all_n.py` | `invariant`, `_number`, `_strings`, `refusals`, `_fixed_method`, `_leaves`, `_row`, `_global_violation`, `judge`, `check`, (module level) | kernel | T | the all-n layer (docs/ALL_N_LAYER.md): the refusal rule read from the spec and the map from the one-step verdict to the all-n verdict; a wrong refusal rule or map gives a wrong all-n verdict. The induction it cites is lean/PhysVerify/AllN.lean (core Lean, no axioms); the one-step verdict is schemes.check's |
| `all_n.py` | `main` | cli | U | prints the verdicts as JSON |
| `cellaverage.py` | `_fadd`, `_fscale`, `linear_form`, `functional`, `_combine`, `parse_spec` | io | T | spec reading: the update and the hypotheses as vectors on the polynomial coefficients (incl. the cell-average functional). No read-back; the REFUTED replay (cellaverage.py:_evaluate) uses the same parsed object, so a misreading gives a consistent verdict about another claim |
| `cellaverage.py` | `solve`, `_dot` | utils | T | exact linear solve with polynomial right side; cellaverage.py:decide takes the weights mu_i and the 'inside the span' answer from it for VERIFIED (also limiter.py:positive_weights) |
| `cellaverage.py` | `rank_independent` | utils | U | no caller in physverify/ or tests/ |
| `cellaverage.py` | `_point_solution` | utils | U | builds witness coefficients only; the datum is re-checked by cellaverage.py:_witness (through _evaluate) and, when called from limiter.py:_farkas_polys, by the test closures run in limiter.py:_search |
| `cellaverage.py` | (module level) | kernel | T | status strings, CLAIMS, the reserved name lam (BENCH path is cli) |
| `cellaverage.py` | `Unknown` | kernel | T | raised to withhold; caught in cellaverage.py:check_claim as UNKNOWN |
| `cellaverage.py` | `decide` | kernel | T | VERIFIED: update = sum mu_i H_i identically and every mu_i >= 0 on [lo, hi] (schemes/univariate.py:nonneg_on); otherwise hands lam0 to the refuters |
| `cellaverage.py` | `_outside_point` | services | U | chooses lam0 for the REFUTED witness; re-checked by cellaverage.py:_witness, which tests lo <= lam0 <= hi (also for the counterexample x of schemes/univariate.py:nonneg_on on the other path) and evaluates the datum |
| `cellaverage.py` | `_evaluate`, `_witness` | kernel | T | the replay: lam0 in the claimed range [lo, hi] (outside: Unknown, 'witness not confirmed by replay'), update and every hypothesis evaluated at the datum from the parsed spec; REFUTED only if every hypothesis is in [0, 1] and the update is outside |
| `cellaverage.py` | `_refute_negative`, `_refute_outside` | kernel | T | construct the datum and pass lam0 on; both are re-checked by cellaverage.py:_witness. Kept T for the reason text they print with REFUTED (the weight named in it is not re-checked) and because decide returns their answer |
| `cellaverage.py` | `check_claim`, `check` | kernel | T | reads the claim's lam range, calls parse_spec and decide, returns the verdict dict |
| `cellaverage.py` | `main` | cli | U | bench table printer |
| `claimkinds.py` | (module level) | domain | T | KINDS: the one reading (gloss, quantifier, Lean meaning theorem, params) of every claim name, printed in the README table and counted by the paper; the quantifier TEXT is parsed by schemes/narrowing.py:cfl_quantifier to choose NECESSARY/SUFFICIENT in bench scoring |
| `claimkinds.py` | `require` | domain | U | import-time guard that a layer's names are registered; failing to raise changes no computed value |
| `claimkinds.py` | `excludes` | domain | U | reads a kind's `excludes` (amendment (a) of 2026-12-02); no check reads it, only the scorer's spec validator (benchmark/run_later.py) |
| `claimkinds.py` | `_cell`, `table`, `readme_block`, `main` | cli | U | prints/rewrites the README claim-kinds table; tests/test_claimkinds.py compares README with table() |
| `claimkinds_readme.py` | `decided_by`, `table`, `readme_block`, `main`, `shapes`, (module level) | cli | U | prints/rewrites the short claim-kinds table of README.md (the column 'Decided by' from schemes/claims.py and a hand-written table); tests/test_docs.py compares README with it; no verdict reads it |
| `claims.py` | `check_claim`, `wrong`, `main`, (module level) | cli | U | entry point and bench scoring: loads a file, hands the planner's candidates to derivation.py:judge or conserved.py:judge and prints their Result; `wrong` compares with the file's truth label and decides the exit code only |
| `conserved.py` | `ConservedClaim` | domain | T | the claim type (Claim plus Q); layout from Claim.index |
| `conserved.py` | (module level) | domain | T | KIND and MEANING (printed as the verdict's detail); PREFIX is proof text only (Lean checks it through conserved.py:judge) |
| `conserved.py` | `is_conserved`, `load_conserved` | io | T | dispatch on `kind` and parsing of Q; no read-back |
| `conserved.py` | `lean_terms_q`, `statement` | kernel | T | write the Lean statement from the parsed claim |
| `conserved.py` | `judge` | kernel | T | maps Lean's acceptance to VERIFIED/REFUTED and attaches MEANING |
| `conserved.py` | `dims_ok` | services | U | fills Result.dims only; the `(Expr.dimOf ctx L).isSome` and `(Expr.dimOf ctx Q).isSome` conjuncts are in conserved.py:statement and proved by `decide` (PREFIX) |
| `core.py` | (module level) | domain | T | status and guarantee strings (PROVEN, VALIDATED, STATISTICAL, REFUTED, EXCLUDED, ...) printed as the verdict and compared by judge.py:judge (policy.allowed, hit = EXCLUDED if STATISTICAL) |
| `core.py` | `Candidate`, `Finding` | domain | T | record types; Finding carries status/claim/guarantee/assumptions to judge.py:render. Candidate content itself is untrusted input (only kind+args name an obligation; proof is re-checked) |
| `defined.py` | `_add`, `_mul`, `_pow`, `_Undefined`, `_nf`, `_constant`, `as_written`, `denominator_nodes`, `denominators`, `why_undefined`, `monomial_in`, `not_decided`, `vanishes_at`, `zero_state`, (module level) | utils | T | exact 'divides by identically zero' / 'which denominators are written' analysis; no claim knowledge. Trusted as a guard: schemes/__init__.py:undefined (spec not judged) and schemes/__init__.py:_on_the_domain (assumption line, demotion of REFUTED to UNKNOWN) rely on it; a missed denominator drops the assumption or lets an unchecked witness stand |
| `derivation.py` | `Claim`, `Result` | domain | T | Claim.index is the Lean variable layout every statement is serialized with (a wrong index is a statement about other variables); Result carries the verdict and the meaning text |
| `derivation.py` | (module level) | domain | T | status strings, KIND, _ATOM (the syntax of a domain atom) and MEANING, the text printed as the verdict's detail; ASSUMPTIONS is defined but read nowhere in physverify/ (the serialization assumption is not printed with these verdicts); _WITNESS_VALUES belongs to find_witness (untrusted) |
| `derivation.py` | `load_claim` | io | T | parses the claim file into what the statement is written from; no read-back of the Lean statement against the file |
| `derivation.py` | `_discontinuous` | io | U | can only withhold: an atom it wrongly lets through fails `DomainForm` (`as.all (Atom.ok n) = true`), which derivation.py:statement and conserved.py:statement put in every verified statement and which is proved by `decide` (derivation.py:witness_proof, conserved.py:PREFIX); a wrong rejection is Malformed. For variational/update/kernel files (variational.py:_check_domain) the statements carry no DomainForm: see the not-confident list |
| `derivation.py` | `lean_ctx`, `lean_terms`, `statement` | kernel | T | write the Lean statement (L, D, the claimed equations, the dimension context) from the parsed claim: a wrong term is a true theorem about another claim |
| `derivation.py` | `judge` | kernel | T | maps Lean's acceptance of statement(kind) to VERIFIED/REFUTED and attaches MEANING |
| `derivation.py` | `_qeval`, `find_witness` | services | U | search for a rational point of D; re-checked by derivation.py:judge (it writes the statement with derivation.py:statement and accepts only what lean_backend.py:check accepts): the point goes into the proof of `∃ env, D env` (a conjunct of Lean's Verified / DELVerified / UpdateVerified / KernelVerified) through derivation.py:witness_proof or variational.py:judge_prefix, so a wrong point is rejected by Lean, and None only withholds VERIFIED. conserved.py:judge uses it as a gate only |
| `derivation.py` | `lean_point`, `witness_proof` | services | U | proof text written by the judge (the point of D, `by decide` for dimsOK / NoAccel / DomainForm), prepended to the planner's tactic; re-checked by derivation.py:judge (it writes the statement with derivation.py:statement and accepts only what lean_backend.py:check accepts) |
| `derivation.py` | `dims_ok` | services | U | fills Result.dims (a column of claims.py:main) and nothing else; no verdict reads it. The dimension conjunct `dimsOK ... = true` is in derivation.py:statement (verified only) and is proved by `decide` |
| `eno.py` | `parse_spec` | io | T | reads order, selection and tie rule from the spec; no read-back (the REFUTED witness prints the data and stencils, not the rule that was read) |
| `eno.py` | `_norm`, `_dedup`, `fm_solve` | utils | T | exact Fourier-Motzkin; eno.py:decide reads fm_solve's None as 'branch empty' (branch skipped) and as 'failing system infeasible' (VERIFIED): neither is re-checked. Only its non-None solution is replayed (eno.py:eno_values, called in decide) |
| `eno.py` | `fm_max` | utils | T | exact maximisation by Fourier-Motzkin; only caller eno.py:sup_ratio, whose number the paper reports |
| `eno.py` | (module level) | kernel | T | status strings, CLAIMS, MAX_ORDER / ZIGZAG_MAX_ORDER route a claim to enumeration, witness family or UNKNOWN (BENCH path is cli; ZIGZAG_EPS only proposes) |
| `eno.py` | `Grid`, `_lin`, `_dot`, `_paths`, `branches`, `_failing`, `_reduce` | kernel | T | the branch cover, the forms J and D, and the failing systems: VERIFIED in eno.py:decide is 'every failing system on every non-empty branch is infeasible', and nothing replays that (the cover is tested on sampled data in tests/test_eno.py, not proven) |
| `eno.py` | `eno_values` | kernel | T | the replay: recomputes the ENO stencils and both interface values from the data by plain comparisons; every REFUTED of eno.py:decide and eno.py:zigzag_check rests on it and on the comparison written next to the call |
| `eno.py` | `_lift` | kernel | T | turns the FM solution into the data vector that is replayed and printed; a fault is caught by eno_values in decide (AssertionError), but it is called from decide and stays with it |
| `eno.py` | `decide` | kernel | T | builds VERIFIED (all systems infeasible) or REFUTED (after the replay by eno_values and an inline exact comparison with the claim) |
| `eno.py` | `zigzag_check` | kernel | T | holds the replay (eno_values) and the comparison J/D > c that returns REFUTED; never VERIFIED |
| `eno.py` | `check_claim`, `check` | kernel | T | routes the claim (enumeration for k <= MAX_ORDER, the family above it, else UNKNOWN) and returns the verdict dict |
| `eno.py` | `sup_ratio` | kernel | T | sup J/D over all data: no verdict reads it (eno.py:check_claim attaches it 'for the record'), but the paper reports the number (2 at order 2, 7/2 at order 3) and nothing re-checks it; tests/test_eno.py pins the values |
| `eno.py` | `zigzag`, `zigzag_limit` | services | U | witness family for orders 4..8: every member used is re-checked by eno.py:eno_values inside eno.py:zigzag_check (J and D recomputed; REFUTED decided from those values). Not re-checked: the stencils printed in the witness, and the bound J0 printed in the UNKNOWN reason (sup_ratio_at_least) |
| `eno.py` | `main` | cli | U | bench table printer; compares with expectations, decides nothing |
| `expr.py` | `E`, `var`, `lit`, `variables`, `intern`, `to_str`, `_to_str`, `substitute`, `_is`, `simplify`, `_simplify`, `diff`, `_diff`, `_diff1` | domain | T | the expression AST and its exact transformations. diff/simplify: tools/enclosure.py:System builds x'' = DF.F for the trusted replay; to_str prints the law in the claim text (obligations.py:_build); substitute/intern/variables are used by the exact scheme checkers (schemes/__init__.py:expressions and the schemes/*.py imports) |
| `expr.py` | (module level) | domain | T | FUNCS, PI, PIECEWISE (arity table read by the parser) |
| `expr.py` | `_tokens`, `_Parser`, `piecewise`, `parse` | io | T | the parser of every expression string in every spec, theory and claim file (precedence, exponent forms, abs/min/max/minmod expansion to sqrt(x^2)); no read-back: the claim text is printed from the parsed tree only in obligations.py:_build ({l.lhs!r}), elsewhere the raw string is not compared with the tree |
| `expr.py` | `_lean_rat`, `to_lean`, `_to_lean` | kernel | T | literal serialization of an expression into the PhysVerify.Expr term inside judge-written statements (lean_terms.py:expr and the claim judges); nothing reads the term back |
| `judge.py` | `Policy`, `Report`, `_verify`, `judge`, `render`, (module level) | kernel | T | the judge of theory refutations: builds the obligation itself, routes the certificate to lean_backend.check or enclosure.check_certificate, sets REFUTED/EXCLUDED/UNKNOWN/MALFORMED, renders verdict, guarantee and assumptions |
| `kernel.py` | (module level) | domain | T | KERNEL_MODULE: the Lean module the kernel statements are checked in |
| `kernel.py` | `is_kernel`, `load_kernel` | io | T | parse the kernel file: program order, temporaries and their inferred dimensions (which enter the statement's ctx); no read-back |
| `limits.py` | `fraction`, `printable` | io | T | the number a decimal text means (Fraction of it, once its exponent is within MAX_DECIMAL_EXPONENT) and the text of a number; what every params value and printed number of a scheme spec is |
| `limits.py` | `OutsideBounds`, `refuse`, `decimal_exponent_ok`, `power_ok`, `terms_ok`, `coefficient_ok`, `depth_ok`, `lean_term_ok`, `refuse_unprintable`, `_digits`, (module level) | io | U | guards only: the checker's size bounds (policy limits fixed by the team). A refusal is an exception, never a verdict; a missed refusal leaves the computation as it was before the bound (no answer at worst), a refusal of an input inside the bounds withholds an answer. No verdict depends on them |
| `kernel.py` | `fvalue`, `run_float` | utils | U | double-precision mirror of the C printer; called by tests/test_kernel.py only, on no verdict path |
| `kernel.py` | `Kernel` | kernel | T | claim type of a straight-line program with its statement writers: index (layout with temporaries), lean_prog, lean_statement, MEANING |
| `kernel.py` | `compose` | kernel | T | not only a cross-check, whatever its docstring says: load_kernel stores compose(state, program) as K.phi, and variational.py:judge_update_order decides update_conserves_order_p on K.phi; when Lean does not replay, that exact (Python) verdict rests on compose. When Lean replays, the statement is against `exec prog` and compose drops out. Tested against run by tests/test_kernel.py:test_run_agrees_with_compose |
| `kernel.py` | `Kernel.verified_prefix`, `Kernel.dims_check` | services | U | proof text (re-checked by variational.py:judge and judge_file (statement from variational.py:statement / update_statement / kernel.py:Kernel.lean_statement, accepted only through lean_backend.py:check or check_batch)) and the Result.dims note; `ProgDims ctx prog = true` is in Kernel.lean_statement and proved by `decide` |
| `kernel.py` | `Junk`, `_isqrt_q`, `qvalue`, `run` | services | U | exact evaluation for the planner's point search (only callers: tools/kernel.py:kernel_point_ok and kernel_refutation_point; tests); re-checked by variational.py:judge and judge_file (statement from variational.py:statement / update_statement / kernel.py:Kernel.lean_statement, accepted only through lean_backend.py:check or check_batch): Lean evaluates `exec prog` at the point itself |
| `kernel_c.py` | `_names`, `c_expr`, `emit`, (module level) | io | T | C printer; no verdict reads it (callers: tests/test_kernel.py only), but the claim that the compiled step is the program Lean verified rests on it and on the C compiler. Nothing proves it; tests/test_kernel.py compares compiled C with kernel.py:run (exactly) and with run_float (bit for bit) |
| `lean_backend.py` | `LeanResult`, `_env`, `_theorem`, `_run`, `_axioms`, `check`, `check_batch`, (module level) | io | T | runs Lean on judge statement + planner proof; trusted for: the deny-list _DENY, assembling the file (_theorem), reading exit code / error lines / the `#print axioms` report, attribution of errors to theorems in check_batch. A fault here accepts an unproved certificate. The deny-list refuses the command words too (a proof text that ends its block and goes on with `macro_rules`, `infixl`, `variable` changed a later statement of the batch in Lean before it did: see the honest list); a deny-list, so it refuses what we tried |
| `lean_terms.py` | `index`, `ctx`, `real`, `expr`, `law`, `bound_hyps`, (module level) | kernel | T | serializes theory objects into the Lean statement (symbol -> index, dims context, rational literals, Bnd hypotheses); no read-back of the statement text. bound_hyps's second value (hypothesis names) is used by planners only |
| `limiter.py` | `parse_spec`, `_on` | io | T | read degree, theta terms, extrema set, centre, and the claim's point set; no read-back |
| `limiter.py` | (module level) | kernel | T | status strings, CLAIMS, K_MAX, TERMS, the cell [LO, HI], the DECIDE dispatch. LOWER_WITNESS is untrusted data: limiter.py:accuracy_constant recomputes its ratio exactly (abs_max_ratio) and certifies the matching bound (_moment_certificate) (BENCH is cli) |
| `limiter.py` | `Unknown` | kernel | T | raised to withhold; caught in limiter.py:check_claim as UNKNOWN (and in _search to skip a candidate) |
| `limiter.py` | `avg_vec`, `average`, `_isqrt_frac`, `critical_points`, `points_of`, `extrema`, `centre_value`, `theta`, `limited` | kernel | T | the limiter itself (average, exact extrema over S, theta, p~): every REFUTED is an exact evaluation through these, and nothing evaluates the limiter a second way |
| `limiter.py` | `_show`, `_witness` | kernel | T | print the refuting datum (p, m, M, theta) that the REFUTED reason points to |
| `limiter.py` | `_hyp_ok` | kernel | T | checks that a candidate meets the claim's hypotheses (m <= M, centre in [m, M] when assumed); a wrong True gives REFUTED from data outside the claim |
| `limiter.py` | `_search` | kernel | T | the loop that applies _hyp_ok, limited and the test to each candidate and returns the first witness: search and replay in one function |
| `limiter.py` | `keeps_average`, `dominated`, `bounds`, `positive_weights`, `accuracy` | kernel | T | the decisions: VERIFIED by the conditions of the module docstring's argument (a paper argument, not in Lean), REFUTED by the exact test closures they define |
| `limiter.py` | `_upper_bound`, `abs_max_ratio`, `_moment_certificate`, `accuracy_constant`, `_newton_cotes` | kernel | T | the constant C printed with a VERIFIED limiter_accuracy; the grid guess in _upper_bound is certified in the same function (schemes/univariate.py:nonneg_on) |
| `limiter.py` | `check_claim`, `check` | kernel | T | parse, bound the degree (K_MAX), dispatch, return the verdict dict |
| `limiter.py` | `_pad`, `_candidates`, `_bound_values`, `_farkas_polys` | services | U | candidate data (p, m, M) only: each is re-checked by limiter.py:_hyp_ok and the exact `test` closure of limiter.py:keeps_average / bounds / accuracy, both applied in limiter.py:_search; a bad list can only lose a REFUTED (UNKNOWN) |
| `limiter.py` | `main` | cli | U | bench table printer |
| `obligations.py` | `Obligation`, `_law`, `in_regime`, `build`, `_build`, (module level) | kernel | T | writes the Lean statement, claim text, guarantee label and assumption list of every theory obligation; in_regime decides OUT_OF_REGIME vs judged; build swaps in the statistical guarantee and adds data caveats |
| `planner.py` | `plan`, (module level) | services | U | collects Candidates from tools; re-checked by judge.py:judge (statement from obligations.py:build, certificate through judge.py:_verify); a tool exception is swallowed (finds nothing) |
| `reconstruction.py` | `parse_claim`, `parse_reconstruction` | io | T | read the claim (p, form, regime, eps) and the reconstruction; no read-back (reconstruction_lean.py:obligations calls the same two parsers) |
| `reconstruction.py` | `padd`, `pscale`, `pmul`, `peval`, `sadd`, `smul`, `spow`, `sconst`, `sshift`, `first_nonzero`, `show` | utils | T | polynomial and truncated-series arithmetic in the jet; reconstruction.py:decide reads the verdict off first_nonzero of series built with them (show prints the assumption lines) |
| `reconstruction.py` | (module level) | kernel | T | status strings, CLAIMS (the layer's list), FORMS / KINDS / DATA / TARGETS, MAX_BETA_ORDER (BENCH is cli) |
| `reconstruction.py` | `Unknown`, `_NeedCap` | kernel | T | control flow of decide: withhold, or recompute with a longer series |
| `reconstruction.py` | `positive_by_form`, `nonneg_by_form` | kernel | T | the positivity-by-form tests behind D(0) > 0 and Bt_k(0) > 0; a wrong True makes the order of the cleared numerator mean nothing (Lean does not check positivity) |
| `reconstruction.py` | `primitive_coefficients`, `data_weight`, `target_weight`, `Jet`, `stencil_index`, `to_series` | kernel | T | the series model: Taylor weights of the data and the target, and the spec's formulas as series; reconstruction_lean.py:_leaves writes the Lean leaves from the same weights, so Lean does not check them independently |
| `reconstruction.py` | `_sign_at`, `_indicators`, `_weights`, `_z_weights`, `_mapped`, `_numerator`, `_split`, `_branches`, `_branch_label`, `decide` | kernel | T | the decision: cleared numerator per sign branch, VERIFIED if every low coefficient is the zero polynomial, REFUTED from the first non-zero one; _sign_at is the exact check that a WENO-Z witness jet lies in its branch |
| `reconstruction.py` | `concrete_jet` | kernel | T | the search for the refuting jet and its checks (coefficient non-zero, branch membership via accept, denominators > 0) in one function; that the jet is in the regime (f_1..f_ncp = 0, pivot != 0) holds by construction only |
| `reconstruction.py` | `check_claim`, `check` | kernel | T | dispatch to cellaverage / eno / limiter, or parse and decide; return the verdict dicts |
| `reconstruction.py` | `_eval` | kernel | T | exact evaluation of a formula; reconstruction_lean.py:_ast folds the constants of the Lean statement with it |
| `reconstruction.py` | `direct_error` | services | U | NOT a runtime replay, despite its docstring: no verdict path calls it (callers: tests/test_reconstruction.py only), so its value reaches no verdict |
| `reconstruction.py` | `_eps_label`, `main` | cli | U | bench table printer |
| `reconstruction_lean.py` | (module level) | kernel | T | LABEL (the guarantee text), MODULE, PREAMBLE, CLAIM, MAX_TERMS |
| `reconstruction_lean.py` | `Unsupported` | kernel | T | a verdict that cannot be stated keeps 'exact (Python)' |
| `reconstruction_lean.py` | `poly`, `series`, `cons`, `vname`, `_vars`, `_ast`, `_pow`, `_fold`, `_side`, `render`, `_leaves`, `_at`, `_statement` | kernel | T | write the Lean statement from the parsed spec and decide's record; a statement that says less than intended would still earn the label 'coefficient identities Lean-checked'. No read-back of these statements |
| `reconstruction_lean.py` | `obligations` | kernel | T | re-runs reconstruction.py:decide, picks what is stated (branches, e_k, D0, the witness jet) and pairs each statement with the planner's proof |
| `reconstruction_lean.py` | `certify` | kernel | T | sets the guarantee: 'exact (Python)', raised to LABEL only if lean_backend.py:check_batch accepts every theorem of the result. A rejection changes the label, never the verdict |
| `reconstruction_lean.py` | `main` | cli | U | prints the theorems; Lean is not run |
| `reconstruction_planner.py` | (module level), `values`, `_intro`, `proof`, `refutation_proof` | services | U | tactic text only; re-checked by Lean through reconstruction_lean.py:certify -> lean_backend.py:check_batch (statements written by reconstruction_lean.py:obligations); a wrong proof leaves the label 'exact (Python)' |
| `rk_box.py` | `order`, `text`, `_halfwidth_text`, `_widths`, (module level) | kernel | T | order of a printed Runge-Kutta tableau under box semantics (not wired into any claim kind yet): REFUTED and VERIFIED are printed only when rk_box_recheck.py:recheck passes on the certificate, which carries the input exactly as given and p; text writes the sentence from the verdict and its certificate (a box VERIFIED names its witness and says 'a method in the box'; `_widths`, `_halfwidth_text`: a box REFUTED prints every entry's half-width); module level: the limits (MAX_SECONDS, MAX_WITNESS_POINTS, MAX_STAGES_IMPLICIT etc. can only give UNKNOWN or a refusal) |
| `rk_box.py` | `Unsupported`, `_Limit`, `entry`, `_imul`, `_iadd`, `_ipow`, `_iscale`, `_pconst`, `_pvar`, `_padd`, `_mmul`, `_pmul`, `_pderiv`, `_pvars`, `_peval`, `_pdet`, `_pevali`, `trees`, `_children`, `Problem`, `_rnd`, `_solve`, `_inverse`, `_simplest`, `_candidates`, `_points`, `_dec`, `_fstr`, `_ivstr`, `_Search` | services | U | the certificate search (expanded polynomials, natural and mean-value enclosures, the exact-witness candidates: simplest rationals of each box and the order of the points tried, the LP start, Gauss-Newton, free sets, Krawczyk); every certificate it returns is re-checked by rk_box_recheck.py:recheck before a verdict, so a fault here costs an answer (UNKNOWN), or raises; Unsupported is a refusal, never a verdict |
| `rk_box_recheck.py` | `_read`, `D`, `_m`, `_add`, `_neg`, `_mul`, `_ser`, `_canon`, `_graft`, `_all_trees`, `_parse_tree`, `_size`, `_gamma`, `_entries`, `_conditions`, `_structure`, `_det`, `_butcher_ab`, `_canon_label`, `recheck`, `_recheck`, `_excluded`, `_recheck_witness`, `_implicit_keys`, (module level) | kernel | T | the independent re-check of rk_box.py's certificates (implicit tables since 2026-12-09: printed zeros on or above the diagonal structural and listed as assumptions, the full A, the R(inf) = 0 row and det A by its own Laplace expansion, the table at the witness or over X x {fixed}; a box-wide R(inf) refutation needs det(A - 1 b^T) and det A both excluded from 0 over the box, Q10): reads the box from the printed entries, generates the order conditions (trees by grafting), evaluates them with interval forward-mode derivatives, and checks an exclusion (REFUTED), a Krawczyk inclusion (VERIFIED) or an exact witness (VERIFIED: every box entry named, each value in its box, every condition exactly 0 there); shares no code with rk_box.py; a wrong pass gives a wrong verdict |
| `rk_round2.py` | `Entry`, `intended`, `written`, `computed`, `_RadiusProblem`, `_check_shape`, `_kind`, `_upper_zero`, `_method`, `_as_text`, `_enclosing_text`, `_residual_test`, `_check`, `stage_times`, `_bicoloured`, `_ExtendedProblem`, `_within_bound_order`, `nonautonomous_order`, `_failing`, `verdicts`, (module level) | kernel | T | round-2 order verdicts by table kind and stage time (2026-12-04, not wired into any claim kind, never run on a harvested record): VERIFIED, REFUTED, WITHIN- and NOT-WITHIN-WRITTEN-PRECISION and COMPUTED-OUTSIDE-BOUND come from rk_box.py:order (re-checked by rk_box_recheck.py:recheck; OUTSIDE on an enclosing decimal box); the kind, the entry radii, the stage-time labels, the non-autonomous text and the extended conditions are decided here; COMPUTED-WITHIN-BOUND and the extended conditions' within_bound_order (necessary conditions only, never called certified) rest on rk_box's `Problem` and `_Search.refute`, services U, not re-checked |
| `irk.py` | `Refused`, `Field`, `_rat`, `_q`, `_divisors`, `_integer_monic`, `_gcd`, `irreducibility`, `make_field`, `_field_of`, `p_trim`, `p_add`, `p_neg`, `p_sub`, `p_mul`, `p_scale`, `p_divmod`, `p_exact_div`, `p_deriv`, `p_gcd`, `p_eval`, `p_sign_at`, `sturm`, `p_variations`, `p_count`, `_matrix`, `_vector`, `_table`, `_show_matrix`, `_rowdot`, `_residuals`, `_verdict`, `_guard`, `field_check`, `order`, `orders`, `bareiss_det`, `_pq`, `_stability`, `stability_function`, `routh`, `imag_axis_F`, `nonneg_halfline`, `_cond`, `_pole`, `_axis`, `_r_inf`, `name_first`, `_why`, `_stable`, `a_stable`, `l_stable`, `stiffly_accurate`, `decide`, (module level) | kernel | T | implicit Runge-Kutta tables (2026-12-09, IMEX stage 1 B; not wired into any claim kind, run on no method from the literature): the number field Q[x]/(m) of degree <= 4 (irreducibility decided exactly, signs by Sturm-refined isolating intervals), polynomials over it, the order of a full table, the stability function (Bareiss over K[z]), A-stability (Routh-Hurwitz on Q(-z), E >= 0 by Sturm counts and gap samples), L-stability, all three conditions (pole, axis, R(inf)) evaluated and certified on every call with the first failing one named by the rule pole > axis > R(inf), a cancelled gcd(P, Q) reported and not graded, stiff accuracy and the refusals; VERIFIED and REFUTED are returned only after irk_recheck.py:recheck passes, but the field, the Sturm sequence and the gcd are shared with it, so a fault there gives a wrong verdict |
| `irk_imex.py` | `coloured_trees`, `_cchildren`, `shape`, `_coloured_residuals`, `_imex_tables`, `_counts_ok`, `imex_order`, `imex_collapse`, (module level) | kernel | T | additive (IMEX) order on bicoloured trees (2026-12-09, not wired into any claim kind): the coloured trees, their residuals, the count against OEIS A038055 (= 2 x A000151) and the collapse check A_E = A_I; decided for orders 1..3 only (`IMEX_MAX_ORDER`, the stage-1 scope; higher is UNKNOWN / LIMIT, while the count table runs to 5); re-checked by irk_recheck.py on its own trees (grafting) and evaluation |
| `irk_recheck.py` | `_Bad`, `_need`, `recheck`, `_recheck`, `_el`, `_mat`, `_vec`, `_field`, `_phi`, `_dot`, `_order`, `_det`, `_interpolate`, `_pq`, `_poly`, `_stab_common`, `_stab_fn`, `_hurwitz_ok`, `_routh_rows_consistent`, `_own`, `_pole`, `_axis`, `_r_inf`, `_astable`, `_stiff`, `_cser`, `_ccanon`, `_cgraft`, `_coloured`, `_csize`, `_cgamma`, `a038055`, `_cphi`, `_cresiduals`, `_imex_p`, `_imex`, `_collapse`, (module level) | kernel | T | the re-check of irk.py's and irk_imex.py's verdicts from the dict alone: an IMEX certificate's p within its own copy of the stage-1 cap 3, own trees (rk_box_recheck's grafting) and coloured trees, recursive evaluation, A038055 by its recurrence, P and Q by evaluation and interpolation, Hurwitz determinants instead of the Routh array, E as Q(z)Q(-z) - P(z)P(-z), each condition's status and the named condition re-derived from the rule; a wrong pass gives a wrong verdict |
| `irk_box.py` | `Refused`, `i_add`, `i_neg`, `i_sub`, `i_mul`, `i_sq`, `i_scale`, `i_div_pos`, `excludes_zero`, `is_exact_zero`, `show`, `_shows`, `_number`, `_entry`, `read_box`, `_pmul`, `_det_poly`, `pq`, `trim_exact`, `pole`, `_abs2_iy`, `e_coeffs`, `_bernstein`, `_split`, `_ceil`, `g_positive`, `axis_at_root`, `_verdict`, `_kind`, `_precondition`, `_r_inf_at_root`, `_guard`, `stable_at_order_root`, `refute_over_box`, (module level) | kernel | T | A- and L-stability over a box of tables (2026-12-09, implicit box checker build B; not wired into rk_box.py or any claim kind): interval P, Q (Leibniz expansion), the interval Routh column of Q(-z), E's coefficients, at the exact order-p table x* named by the caller's order certificate the coefficients of t^i with 2i <= p dropped (the E low-coefficient lemma, valid at x* only), then coefficient signs or Bernstein pieces on [0, T] with a Cauchy tail, never REFUTED there (Q3); and the box-wide AXIS and R_INF refutations over the whole printed box (Q4, Q10); Fractions only; VERIFIED and REFUTED are returned only after irk_box_recheck.py:recheck passes; the order certificate of route krawczyk is the caller's and is not checked here |
| `irk_box_recheck.py` | `_Bad`, `_need`, `recheck`, `_plus`, `_minus`, `_neg`, `_times`, `_k`, `_over`, `_meets`, `_nonzero`, `_zero`, `_iv`, `_ivs`, `_top`, `_laplace`, `_lagrange`, `_pq`, `_e`, `_hurwitz`, `_pole`, `_cauchy`, `_binom`, `_piece`, `_dyadic`, `_axis_root`, `_phi`, `_pre`, `_r_inf_root`, `_graded`, `_recheck`, (module level) | kernel | T | the re-check of irk_box.py's verdicts from the dict alone, sharing no code with it: its own interval arithmetic, P and Q by interval evaluation at z = 0..s (Laplace) and exact Lagrange interpolation, Hurwitz minors instead of the Routh array, E as Q(z)Q(-z) - P(z)P(-z), the tail bound and every Bernstein piece (Taylor shift and the power-to-Bernstein formula) recomputed on its own enclosures, an exact route's order re-derived; every listed enclosure must meet its own; a wrong pass gives a wrong verdict |
| `typed_entry.py` | `typed_entry`, (module level) | kernel | T | the agreed decimal-reading rule (2026-12-02, frozen by the prereg; not wired into any claim kind yet): a short decimal is its exact written value, S or more significant digits its half-ulp box; a wrong reading would give a wrong verdict |
| `typed_entry_v2.py` | `Refused`, `Typed`, `_Number`, `_plain`, `_fortran_kind`, `_number`, `_precheck`, `_split_sign`, `_parse`, `_quotient_bound`, `typed_literal`, `_v1_reading`, `typed_entry`, (module level) | kernel | T | the round-2 literal parser (2026-12-04, not wired into any claim kind yet; typed_entry.py unchanged and called as is on every text it accepts): adds Fortran d/D exponents and kind suffixes, trailing-dot, digit-separator, quotient and exact-rational literals, and decides table_kind (INTENDED / WRITTEN-DECIMAL) and the half-unit bound from the text; a wrong value, kind or bound would give a wrong verdict |
| `stepmap/__init__.py` | (module level) | services | U | package docstring only |
| `stepmap/forms.py` | `ExactNum`, `LinearForm`, `Opaque`, `ProbeArray`, `ProbeRaise`, `Run`, `Budget`, `Meta`, `_afunc`, `_boxed`, `_branch`, `_contains`, `_elements`, `_elementwise`, `_is_y`, `_linear_solve`, `_objects`, `_opaque_like`, `_probe_value`, `_put`, `_py`, `_r`, `_shape`, `_ufunc`, `_wrap`, `bound`, `exact_meta`, `float_meta`, `gamma`, `is_double`, `meta_add`, `meta_div`, `meta_mul`, `meta_worst`, (module level) | kernel | T | round-3 layer 1 (2026-12-04, s13.3; not wired into any claim kind, never run on a harvested map): the exact linear forms in y and the k_j a step map is run on, the exact t and h, and what stops the probe (every nonlinear op becomes an Opaque that cannot reach f or the output); since 2026-12-05 also each coefficient's floating-point metadata (n roundings from the trace, S, the bound gamma_n * S of the s13.3 amendment); a wrong coefficient, a missed nonlinear op or a rounding count too small would give a wrong RK-FORM table, a wrong CONSISTENT-WITHIN-BOUND and so a wrong rk_round2 verdict |
| `stepmap/forms.py` | `raise_site` | services | U | the file:line printed with a rejection; no RK-FORM verdict reads it; a wrong site misplaces a rejection's evidence, which the s13.7 hand-checked sample catches |
| `stepmap/probe.py` | `Tagger`, `check_value`, `enc_basis`, `enc_meta`, `enc_run`, `enc_value`, `fresh`, `probe_once`, (module level) | kernel | T | the tagging right-hand side (fresh k_j per call, the state and time of each call recorded), one probed call and its trace JSON (the format the Julia probe also writes); a wrong record gives a wrong table |
| `stepmap/recognise.py` | `recognise`, `collect`, `analyse`, `attach_verdicts`, `read_table`, `_dec_basis`, `_dec_meta`, `_dec_value`, `_indices`, `_norm`, `_support`, `_entry`, `_profile`, `_radius`, `_reject`, `_time_float`, `_yrule`, (module level) | kernel | T | the recogniser (one analysis for the Python and the Julia probe's traces): three (t, h) pairs, path stability, the h check, A, b and the y-coefficients from the forms, c from the time arguments (two pairs, checked at the third), the contract, the amended y-rule (EXACT, CONSISTENT-WITHIN-BOUND, no VERIFIED for a FLOATING y-coefficient), the COMPUTED entries and their radii handed to rk_round2.py:verdicts; a wrong decision here is a wrong RK-FORM table or a missed rejection |
| `stepmap/layer2.py` | `errors`, `fit`, `measure`, `_decay`, `_forced`, `_riccati`, `_rotation`, (module level) | services | U | round-3 layer 2 (2026-12-05, s13.4): measured convergence order of a step map on a closed-form suite, in doubles; it never prints VERIFIED and no certified verdict reads it (a wrong fit gives a wrong CONSISTENT/INCONCLUSIVE, a candidate at most) |
| `stepmap/recognise.py` | `_name_branch` | services | U | names the class of a rejection on a branch (implicit solve, adaptive step control, data-dependent branch) from two continuation passes; it runs only after a raise, so it cannot turn a rejection into RK-FORM; a wrong class is caught by the s13.7 hand-checked sample |
| `phi_box.py` | `check`, `text`, (module level) | kernel | T | the limiter door under box semantics (2026-12-03, not wired into any claim kind yet): REFUTED and VERIFIED are printed only when phi_box_recheck.py:recheck passes on the certificate, which carries the text exactly as given, the form and the property; text writes the sentence from the verdict and its certificate ('a limiter in the box', the witness named; a box REFUTED prints every entry's half-width); module level: the limits (MAX_ROUNDS, MAX_DEGREE, MAX_SECONDS can only give UNKNOWN), KINDS |
| `phi_box.py` | `Undecided`, `Unsupported`, `_Limit`, `_Record`, `_Undefined`, `_bp_json`, `_cauchy`, `_divisors`, `_env`, `_imul`, `_ipow`, `_key`, `_left`, `_min`, `_off_roots`, `_reduce`, `_refute`, `_right`, `_sign`, `_validate`, `alg_zero`, `conditions`, `decide`, `degree`, `denominators`, `ev_interval`, `ev_point`, `in_J`, `is_abs`, `isolate`, `normalise`, `rat`, `rational_roots`, `read`, `samples`, `squarefree_part` | services | U | the search: reading the text, the slope -> phi normalisation, the critical-polynomial fixpoint, exact root isolation, the per-piece rational functions, the enclosures at candidate r0 and the exact-witness loop; every certificate is re-derived by phi_box_recheck.py before a verdict (own parser, own properties, own normalisation, own pieces), so a fault here costs an answer (UNKNOWN), or raises |
| `phi_box_recheck.py` | `_Bad`, `_Undef`, `_count`, `_decision`, `_deg`, `_inside`, `_lowest`, `_mm`, `_n`, `_number`, `_sg`, `_sqfree`, `_subst`, `_tokens`, `_zero_at`, `interval`, `parse`, `piece`, `props`, `recheck`, `value`, (module level) | kernel | T | the independent re-check of phi_box.py's certificates: re-reads the text and the box, writes L1..L4 again, enclosures over the box for REFUTED; for VERIFIED re-derives every piece's rational functions at its own points from the certificate's breakpoints and checks that no critical root lies outside them (Sturm), rational breakpoints by exact evaluation, irrational ones by continuity; shares no code with phi_box.py; a wrong pass gives a wrong verdict |
| `stencil_box.py` | `check`, `text`, `_say`, (module level) | kernel | T | the stencil door under box semantics (2026-12-03, not wired into any claim kind yet): REFUTED and VERIFIED are printed only when stencil_box_recheck.py:recheck passes; text writes the sentence ('a stencil in the box', the witness named, box widths on REFUTED); module level: the limits and KINDS |
| `stencil_box.py` | `Unsupported`, `_entry`, `_iadd`, `_imul`, `_isq`, `_ival`, `_kernel_points`, `_refute`, `_rows`, `_squarefree_part`, `_tv`, `at`, `box_data`, `bump_state`, `chebyshev`, `coeff_at`, `consistent`, `consistent_box`, `growth_enclosure`, `kernel`, `order_conditions`, `order_wide`, `pieces`, `positive_wide`, `read`, `signs_on`, `spec_of`, `tv_enclosure`, `tvd_exact`, `von_neumann_wide` | services | U | the search: reading the weights, the spec handed to the kernel checks at each witness candidate (offsets -2..2), the same mathematics on the coefficients for offsets +-3 (order_wide, positive_wide, von_neumann_wide), the exact TVD decision sum_k abs(c_k) <= 1 (tvd_exact: pieces, signs, patterns), the consistency label, the enclosures (order coefficients, c_k(nu0), one minus the squared amplification factor, the TV of the bump state) at candidate points; every certificate and the label are re-derived by stencil_box_recheck.py, so a fault here costs an answer (UNKNOWN), or raises |
| `stencil_box_recheck.py` | `_Bad`, `_bern1`, `_box_consistent`, `_c_at`, `_cheb`, `_divide`, `_g`, `_mul`, `_read`, `_refuted`, `_rows`, `_tvd_pieces`, `_verified`, `_von_neumann`, `_weights`, `recheck`, (module level) | kernel | T | the independent re-check of stencil_box.py's certificates: re-reads the weights and the box; REFUTED by its own enclosure at the certificate's point (and its own TV step on the bump state of N = 2W + 2 cells); VERIFIED by its own decision at the witness (order conditions, Sturm non-negativity of each c_k, for TVD the pieces validated: tiling, each fixed sign by Sturm, 1 - s.c >= 0 for every allowed sign pattern; the consistency label recomputed; its own Bernstein coefficients on the kernel's tiling boxes for von Neumann); shares no code with the door or the kernel checks; a wrong pass gives a wrong verdict |
| `registry.py` | `family_size`, (module level) | io | T | reads data/ to count K of the family (a K too small gives a z too small and a wrong EXCLUDED); load = load_evidence + compile; DATA path, DEFAULT_ALPHA |
| `registry.py` | `z_value`, `compile_evidence` | kernel | T | turns value +- sigma into the box an EXCLUDED verdict is proved against (z from float NormalDist.inv_cdf, rounded up by <= 2e-4); z, K, alpha are printed in the assumption line by obligations.py:build; nothing re-checks z |
| `registry.py` | `load` | kernel | T | load_evidence + compile_evidence in one call (used by __main__.py); goes with compile_evidence |
| `theory.py` | `Law`, `Theory`, `Evidence`, `Malformed` | domain | T | the theory/evidence types every statement is written from |
| `theory.py` | `_bounds`, `load_theory`, `load_evidence` | io | T | parsing of theory and evidence JSON (expr.parse, units.parse_dim, Fraction(str)); no read-back: a misread law or bound gives a true verdict about another theory. Statements are serialized from these objects (lean_terms.py) and the claim text printed from them (obligations.py:_build) |
| `theory.py` | (module level) | io | T | no constants; classified with the loaders |
| `theory.py` | `_check_declared` | io | U | guard only (undeclared symbol -> Malformed); if it missed one: laws -> units.dim_of DimError -> MALFORMED (tools/dimension.py:well_typed_errors); central_force -> KeyError in lean_terms.py:index lookup, caught in judge.py:judge -> UNKNOWN; dynamics -> tools/enclosure.py:_setup returns None -> KeyError -> UNKNOWN |
| `units.py` | `parse_dim`, `lean_dim`, `add`, `sub`, `smul`, `DimError`, `dim_of`, `_dim_of`, (module level) | domain | T | dimension vectors: parse_dim feeds the Lean ctx (lean_terms.py:ctx) and binding.py:bind's same-dimension test; dim_of is the MALFORMED gate of judge.py:judge (via tools/dimension.py:well_typed_errors). Its other uses (derivation.py/conserved.py/variational.py dims_ok, dimension.py:propose) are mirrors Lean re-derives |
| `units.py` | `fmt_dim` | domain | U | text of dimension-error messages and planner notes only |
| `variational.py` | `VClaim`, `Integrator`, `UpdateMap` | domain | T | claim types; Integrator.index / UpdateMap.index are the Lean layouts, UpdateMap.phi is the composed map that the statements and the exact order check read; UpdateMap.lean_statement delegates to update_statement |
| `variational.py` | (module level) | domain | T | KINDS, ORDER_KINDS, UPDATE_KINDS, EXACT_PY (the guarantee label), MEANING (verdict detail text), MODULE / ORDER_MODULE / UPDATE_MODULE (which Lean definitions the statement's names resolve to), _ATOM |
| `variational.py` | `is_variational`, `is_update_map`, `_levels`, `_parse_domain`, `_check_domain`, `load_variational`, `_validate`, `load_update`, `load` | io | T | parse the claim file (and add `h > 0` to D); the variable-set checks of _validate / _check_domain have no Lean counterpart except NoAccel; no read-back |
| `variational.py` | `NotPolynomial`, `_pmono`, `p_const`, `p_var`, `p_add`, `p_mul`, `p_pow`, `_p_inv_monomial`, `to_poly`, `_hpow`, `by_hpower`, `p_str`, `p_eval` | utils | T | Laurent-polynomial arithmetic with no knowledge of claims; the exact (Python) order verdicts rest on it (callers variational.py:truncation, update_order_coeffs, order_verdict), and nothing replays consistent_order_p / exact_order_p |
| `variational.py` | `_nonzero_point` | utils | U | decides nothing: REFUTED rests on the coefficient being a non-zero polynomial (variational.py:order_verdict tests `any(coeffs[e])`); the point is only printed, with the value recomputed there by p_eval |
| `variational.py` | `claim_name` | kernel | T | the claim text the verdict is printed against (Result.claim) |
| `variational.py` | `lean_terms`, `lean_laws`, `statement`, `update_terms`, `update_statement`, `module_of`, `meaning` | kernel | T | write the Lean statement from the parsed claim, pick the module it is checked in, and pick the meaning text printed with the verdict |
| `variational.py` | `poly_expr`, `update_order_remainder`, `order_remainder_lean` | kernel | T | the remainder R that update_statement puts in the UpdateOrderVerified / KernelOrderVerified statement. Arguable: R is determined by the identity Lean proves (drift = h^(p+1) R), so a wrong R can only make Lean reject and leave the label at exact (Python) |
| `variational.py` | `jet_name`, `del_exprs`, `el_exprs`, `truncation`, `order_verdict`, `on_the_domain`, `judge_order`, `defect_expr`, `update_order_coeffs`, `judge_update_order` | kernel | T | the exact (Python) order decision: the Taylor coefficients of (1/h)DEL + EL or of J(Φ(z)) − J(z), the verdict from them, and the `every denominator ... is non-zero` assumption text. consistent_order_p / exact_order_p are never replayed; update_conserves_order_p keeps this verdict whether or not Lean replays it |
| `variational.py` | `judge`, `_want`, `replay_order`, `lean_replayed`, `judge_file`, `guarantee` | kernel | T | turn Lean's acceptance into VERIFIED/REFUTED, keep the exact verdict for order claims, and decide the guarantee label (`proven (Lean)` iff an attempt of the verdict's polarity was accepted) |
| `variational.py` | `compose_steps` | kernel | T | composes the file's sequential steps into the simultaneous Φ; Lean sees only Φ, so a wrong composition is a true verdict about another map. Checked only by tests/test_update_conserves.py (against running the steps on numbers). Called by the loader load_update today |
| `variational.py` | `UpdateMap.verified_prefix`, `UpdateMap.dims_check` | services | U | verified_prefix is proof text (re-checked by variational.py:judge and judge_file (statement from variational.py:statement / update_statement / kernel.py:Kernel.lean_statement, accepted only through lean_backend.py:check or check_batch)); dims_check only fills Result.dims (see dims_ok) |
| `variational.py` | `judge_prefix` | services | U | proof text written by the judge (the witness point, the `by decide` conjuncts); re-checked by variational.py:judge and judge_file (statement from variational.py:statement / update_statement / kernel.py:Kernel.lean_statement, accepted only through lean_backend.py:check or check_batch) |
| `variational.py` | `to_ratfn`, `update_defect`, `is_polynomial` | services | U | routing for the planner only (callers: tools/variational.py:propose_update, propose_update_order; tests); re-checked by variational.py:judge and judge_file (statement from variational.py:statement / update_statement / kernel.py:Kernel.lean_statement, accepted only through lean_backend.py:check or check_batch). `Expr.isPoly R` in the statement is proved by `decide`, not by is_polynomial |
| `variational.py` | `update_dims_ok`, `dims_ok` | services | U | fill Result.dims only (variational.py:main does not print it); the statements carry `Expr.dimOf`, `UpdDims`, `ProgDims` conjuncts proved by `decide`. The [L_d] = [L]·T comparison exists only here and gates nothing |
| `variational.py` | `main` | cli | U | entry point: prints the table from judge_file and guarantee |
| `schemes/__init__.py` | `load` | io | T | reads the spec file (json); a misread spec is judged as read, no read-back |
| `schemes/__init__.py` | `_exact_number`, `exact_numbers` | io | T | every JSON number of `params` and `claims` (not the float studies' order keys, not `test`) as its decimal text, at load, check, lean_cert.certify and all_n (FAULTS.md, 2026-12-02); a wrong conversion is a wrong number in every exact check, no read-back |
| `schemes/__init__.py` | `undefined`, `expressions`, `partial_domain`, `_denominators`, `_declared_positive`, `reached`, `witness_cfl`, `_at_zero_cfl`, `_on_the_domain`, `_not_states`, `undefined_state`, `partial_domain_row` | kernel | T | partial-domain policy: decides which exact rows keep REFUTED, which for-all rows are UNKNOWN because a written denominator is 0 at a state the claim reaches, and which assumption line (DENOMINATORS) every exact row and verdict carries; nothing downstream re-checks it |
| `schemes/__init__.py` | `_run`, `rows_of`, `check`, `_check`, `_rows` | kernel | T | chooses which checkers run on which (possibly modified) spec and hands the rows to schemes/claims.py:judge; a wrong routing (e.g. the entropy_stability defaults put into the spec) gives a row about another spec |
| `schemes/__init__.py` | `failed`, `malformed`, `render` | kernel | T | prints verdict, guarantee, statement, evidence and assumptions of every claim and row, and the FAILS / MALFORMED headline / exit code |
| `schemes/__init__.py` | (module level) | kernel | T | CLASS_ONLY routing table, DENOMINATORS text, PROVES_ITS_DENOMINATORS and WITNESS_WHERE_DEFINED (exemptions from the partial-domain downgrade), FAILURES |
| `schemes/__main__.py` | `main`, (module level) | cli | U | entry point: prints schemes/__init__.py:render or the report as json unchanged; computes the exit code only |
| `schemes/bench.py` | `through`, `conjunction` | kernel | T | map named-claim verdicts to the verdict of a reading (a conjunction of components); that reading verdict is what the bench tables print as VERIFIED/REFUTED and nothing re-checks it (arguable: bench scoring, not schemes.check) |
| `schemes/bench.py` | `_spec`, `_key`, `run` | cli | T | bench runner, trusted for the bench tables only: builds the spec a bench component is judged on (file + override + named_claims, studies dropped) and keys the verdicts by (spec, override); a fault judges another spec than the reading names. No verdict of schemes/__init__.py:check passes through it |
| `schemes/bench.py` | `score`, `components`, `validate`, `evaluate`, `_cell`, `render`, `main`, (module level) | cli | U | bench runner and table: scores a reading verdict against the expected truth and prints; a fault mis-scores a row (could hide a WRONG) but changes no verdict; not re-checked by package code |
| `schemes/checks.py` | `result`, `unconfirmed`, `NotLinear`, `NonlinearFlux`, (module level) | domain | T | the row record (result sets the exact guarantee label; unconfirmed is the UNKNOWN row of a witness the replay did not confirm), status strings, EXACT / ENTROPY_EXACT labels, stencil names, the steady-step window tables and claim texts (STEADY_*), SEMI_DISCRETE and LEAN_STURM texts; (_VALUES, STEADY_PAIRS are search candidates and go with the kernel checks) |
| `schemes/checks.py` | `is_exact_label` | domain | U | reads a recorded label; no caller in physverify/ (used by papers/scheme-claims/measure_lean.py for the stored measurement), so no verdict depends on it |
| `schemes/checks.py` | `_expr`, `pde_flux`, `numerical_flux` | io | T | spec strings to expressions with params substituted; every exact check works on what these return, no read-back in this slice |
| `schemes/checks.py` | `_solve` | utils | U | exact linear solve (no knowledge of claims); every use re-checked: schemes/checks.py:certify_farkas (mu >= 0 and the identity rest == const r), schemes/limiters.py:farkas_in_nu (the identity `rest` must be 0, Bernstein coefficients of mu >= 0), schemes/checks.py:_vertices (membership of the point in every atom) |
| `schemes/checks.py` | `update`, `stencil_of`, `_at_interface`, `entropy_pair`, `linear_coefficients`, `nu_coefficients`, `_cfl_atoms`, `_monotone_cfl_atoms` | kernel | T | the meaning of the spec: the update built from the flux, the stencil, the entropy pair (default for Burgers), the coefficients c_k(nu), the CFL region; verdicts are about these objects |
| `schemes/checks.py` | `ill_posed`, `empty_range`, `negative_bound`, `_not_a_pair`, `_not_convex`, `_convexity`, `convex_note`, `_pair_text` | kernel | T | ill-posed input: the MALFORMED row and its reason (an empty range, a negative bound, an entropy pair that is none, a non-convex entropy) with the witness replayed by schemes/replay.py; `_convexity` decides eta'' >= 0 exactly (a wrong yes lets a non-convex pair be judged); the texts are printed in the row |
| `schemes/checks.py` | `box_decide`, `certify_box`, `_region`, `_bidegree`, `_scale_states`, `_in_u`, `_f_star` | kernel | T | Tadmor's check on Q = [psi] - [v] F: the exact decision of Q >= 0 on the cone and box (lines through 0, univariate Sturm) whose certificate makes entropy_stability VERIFIED, and the F* shown in the witness |
| `schemes/checks.py` | `_negative_q`, `_entropy_point_near`, `_lams`, `no_value`, `off_denominators` | services | U | witness searches: points where Q < 0, and refuting nu passed over where the spec has no value; every point found is re-checked by schemes/replay.py before a REFUTED (no_value only tells a search to try the next candidate) |
| `schemes/checks.py` | `conservation`, `consistency`, `entropy_stability`, `_entropy_result`, `positivity_claim`, `positivity`, `monotonicity`, `steady_nonentropy_step`, `steady_nonentropy_step_semidiscrete` | kernel | T | exact checkers: return the VERIFIED/REFUTED row, its claim text and assumptions. REFUTED of consistency, conservation, entropy_stability, positivity and monotonicity is built only after schemes/replay.py has confirmed the witness (compare, sum_change, unit_response, decrease; called here or through the glue row below), so their searches are U. REFUTED of steady_nonentropy_step (both modes) is built after checks.py:_replay_steady: the update, resp. the numerical flux, as written at every window of the step at two dt/dx, uL < uR and f'(uL) < f'(uR), and the row's f and f' values come from there; 'at every dt/dx' is tested in this function on the identities of the normal form and f'' >= 0 on its form, and nothing replays those. Still T for every VERIFIED and for the claim's region and relation |
| `schemes/checks.py` | `_completed`, `_diagonal_values`, `_entropy_production`, `_replay_decrease`, `_replay_steady` | kernel | T | the glue between a check and schemes/replay.py: the expressions as the spec writes them (F(u, u) and f; Q = [psi] - [v] F from the entropy pair; the update and lam*|f'(u)|; for the steady step the update or the flux on the five-cell, resp. four-cell, windows of the step and expr.diff of f), the claim's region as conditions, and the comparison of the value the search reported with the replayed one. _completed gives the value 1 to a symbol the expressions write and the search left out (it cancelled in the normal form) |
| `schemes/checks.py` | `telescoping`, `telescoping_wide`, `periodic_change`, `_key`, `_Split`, `sign_cells`, `_affine`, `_change_of_variables`, `certify_nonneg`, `_compose_affine`, `bernstein`, `_horner`, `_scaled`, `_linear`, `certify_farkas`, `_certify_in_lam`, `_certify_partial`, `steady_identities`, `semidiscrete_identities`, `_steps`, `_call`, `_window`, `_until_nonzero`, `steady_identities5`, `semidiscrete_identities4`, `_show_atom`, `_fmt` | kernel | T | identities, sign-cell decomposition and non-negativity certificates whose answer is the row's status (certify_farkas checks its own multipliers: p - sum mu_j a_j == const r >= 0 in the normal form, inside the function); _show_atom/_fmt print the witness |
| `schemes/checks.py` | `_nonzero_point`, `_probe_cell`, `_decrease`, `_box`, `_vertices`, `_changing_state`, `_entropy_producing_point`, `_steady_candidates` | services | U | witness searches on the normal form; _steady_candidates lists the pairs uL < uR with f'(uL) < f'(uR) to try (re-checked by checks.py:_replay_steady, which tests both inequalities on the flux as written; whether a pair is frozen is not its answer). re-checked by schemes/replay.py:compare (the point of consistency, through checks.py:_diagonal_values, every coordinate non-zero; the point of entropy_stability, through checks.py:_entropy_production, lam > 0 and the claimed bound on lam*|u|), schemes/replay.py:decrease (the pair of monotonicity, through checks.py:_replay_decrease: both states in the CFL region, both values from the update as written) and schemes/replay.py:sum_change (the periodic state of conservation) |
| `schemes/checks.py` | `_points` | services | U | candidate points; the values are evaluated by the callers, which are searches now (_nonzero_point, _entropy_producing_point, identity.py:_witness). That every coordinate is non-zero, on which schemes/__init__.py exempts consistency (WITNESS_WHERE_DEFINED) from the partial-domain downgrade, is re-checked by schemes/replay.py:compare (`nonzero`) |
| `schemes/claims.py` | `outcome`, `strength`, `bear`, `label`, `unmet_requirements`, `caveats`, `with_caveats`, `rests_on`, `validate`, `judge_one`, `judge` | kernel | T | the judge: named-claim verdict, guarantee label with caveats, assumption list |
| `schemes/claims.py` | (module level) | kernel | T | the relation table CLAIMS (statement text, check, relation, premise, requires), GUARANTEE (exact/empirical per check id), _POLARITY, _LABEL: a wrong row gives a wrong verdict whose evidence line names the wrong rule |
| `schemes/class_exists.py` | (module level), `exists`, `monotone_class_exists`, `max_principle_class_exists`, `limiter_class_exists`, `ssp_class_exists`, `_claim`, `_q` | kernel | T | the existential class checks: KINDS/UNIVERSAL say which universal check decides a one-member class (a wrong entry = a VERIFIED about another property); exists builds VERIFIED only after the member passed in_*_class and the universal check on the one-member class returned VERIFIED, and never builds REFUTED; an empty class is harten_class.EMPTY_CLASS (MALFORMED); _claim and _q are the claim text and the member printed with the verdict |
| `schemes/class_exists.py` | `in_monotone_class`, `in_limiter_class`, `in_ssp_class` | kernel | T | the membership re-check of the candidate, exact (the conditions K at the member's parameters, the flux slopes within their bounds, the limiter's value between K's bounds by Sturm on every overlap, the Shu-Osher coefficients by exactlp.holds): a wrong yes lets a member outside the class verify the claim |
| `schemes/class_exists.py` | `_monotone_members`, `_points_at_lam`, `_limiter_members`, `_ssp_members` | services | U | candidate members and their one-member classes; re-checked by schemes/class_exists.py:in_monotone_class, in_limiter_class, in_ssp_class and then by the universal check (harten_class.py:monotone_class, max_principle_class, limiter_class, ssp_class.py:ssp_class) inside exists. Their 'empty' answer comes from an exact LP's infeasibility (monotone, SSP; no certificate carried, as in harten_class.py) or from harten_class.py:_empty_at (limiter) and gives MALFORMED, never VERIFIED or REFUTED |
| `schemes/class_theorems.py` | (module level), `godunov_barrier`, `_parse`, `_samples`, `dist_to_integers`, `_cvar`, `identity_parts`, `replay_identity` | kernel | T | godunov_barrier decides godunov_order_barrier: VERIFIED from the second-moment identity replayed exactly (identity_parts, replay_identity: Lean ClassKinds.second_moment_identity) and dist(nu, Z)^2 > 0; _parse reads the stencil and range, _samples the non-integer nu where the class is non-empty (none = EMPTY_CLASS, MALFORMED); the module level holds the Lean theorem names printed in the detail and GRIDS |
| `schemes/class_theorems.py` | `lp_minimum` | services | U | can only withhold: the exact-LP cross-check at a few nu; a minimum below dist(nu, Z)^2 or a non-optimal status gives UNKNOWN, a passing one adds nothing the identity does not prove |
| `schemes/class_theorems.py` | `conservation`, `telescoping_residual` | kernel | T | conservation decides conservation_class: VERIFIED when the telescoping residual is the zero polynomial on N = 1..6 periodic cells with free interface fluxes (Lean ClassKinds.conservation_class_meaning for every N); the claim text is built here |
| `schemes/convergence.py` | (module level) | domain | T | status strings NOT_REFUTED, REFUTED_EMPIRICALLY, SUSPICIOUS, UNKNOWN and the EMPIRICAL guarantee label, used by schemes/__init__.py (FAILURES) and printed on rows; TOL, GRIDS, _F, _OPS, NORMS are study parameters (services) |
| `schemes/convergence.py` | `ev`, `UndefinedState`, `_zero`, `unknown_row`, `evaluator`, `exact`, `_Neighbours`, `periodic`, `transmissive`, `_stencil`, `_grid`, `_errors`, `_rk4`, `_steps`, `combined`, `space`, `time`, `orders`, `verdict`, `table`, `_mol_ok`, `studies`, `study_keys`, `_all_studies`, `_studies` | services | U | not re-checked; capped: its check ids (order/combined, order/space, order/time, order_l1/combined, order_linf/combined) are listed EMPIRICAL in schemes/claims.py:GUARANTEE, and schemes/claims.py:strength + schemes/claims.py:bear give such a check at most NOT_REFUTED / REFUTED_EMPIRICALLY on a named claim, and schemes/claims.py:unmet_requirements never counts it as a met requirement; evaluator, _steps, transmissive, UndefinedState, unknown_row are also used by entropy.py, shock.py and systems.py:run (riemann studies), all empirical |
| `schemes/entropy.py` | `fan`, `run`, `verdict`, `study`, (module level) | services | U | not re-checked; capped: its check ids (entropy_rarefaction) are listed EMPIRICAL in schemes/claims.py:GUARANTEE, and schemes/claims.py:strength + schemes/claims.py:bear give such a check at most NOT_REFUTED / REFUTED_EMPIRICALLY on a named claim, and schemes/claims.py:unmet_requirements never counts it as a met requirement |
| `schemes/exactlp.py` | `farkas` | utils | T | returns through schemes/exactlp.py:replay, except when there are no conditions: that branch decides 'target is a constant >= 0' itself (reachable from schemes/ssp_class.py:ssp_class with no families and no conditions) |
| `schemes/exactlp.py` | `replay`, `holds`, `_dot` | utils | T | the re-checks themselves: replay is the Farkas identity behind VERIFIED of ssp_class and monotone_class; holds says a point is a method of the class before schemes/ssp_class.py:ssp_class refutes with it |
| `schemes/exactlp.py` | `_pivot`, `_simplex`, `minimize`, `minimize_affine`, (module level) | utils | U | LP search; 'optimal, value >= 0' is only used to call exactlp.py:farkas, whose multipliers are re-checked by schemes/exactlp.py:replay; points are re-checked by schemes/exactlp.py:holds (schemes/ssp_class.py:ssp_class) or schemes/harten_class.py:_holds (schemes/harten_class.py:monotone_class) before a counterexample is built from them; 'infeasible' gives UNKNOWN or, for an empty class, MALFORMED, never VERIFIED or REFUTED |
| `schemes/fixedjump.py` | `windows`, `_identities`, `_replay`, `_coefficients`, `lax_shock`, `stationary_rh_violation`, `stationary_shock_rh_violation`, `_search`, (module level) | kernel | T | exact refutation by a frozen jump: _identities (normal forms in lam) carry 'at every dt/dx', and nothing replays that universal part; _replay evaluates the update and the flux as the spec writes them (schemes/replay.py:value, compare) at every window, at the study's dt/dx and two more, and f(uL) != f(uR), f'(uL) > f'(uR): an evaluator independent of the normal form, at a few dt/dx. A pair where the update as written has no value is passed over; a value that is not the centre value gives UNKNOWN. lax_shock certifies convexity (Bernstein); candidates are generated inside _search |
| `schemes/harten.py` | (module level) | kernel | T | FAMILIES (the lines phi, xi are read on), OWN_ZERO, UP_ZERO (points of the difference-zero identities), PV, QV |
| `schemes/harten.py` | `OutOfScope` | kernel | T | exception -> UNKNOWN (subclass of poly.Undecided; caught in limiters.tvd_harten) |
| `schemes/harten.py` | `_lin2`, `_lam_parts`, `_split_key`, `_sign`, `_rational`, `_cells`, `_homogeneous`, `interface_cells`, `_ev2`, `at_point`, `decompose`, `in_nu`, `_on_line`, `_bound`, `_roots_in`, `_rational_roots`, `_extremes`, `ranges`, `decide`, `_zero`, `conditions`, `certify` | kernel | T | Harten's form with general C, D: limiters.tvd_harten returns VERIFIED on certify()['verified'] alone when the sign-cell certificate fails; the cells, the ranges of phi/xi (a too-small range is unsound) and the corner decisions are all decided here with no replay in Python (Lean replays only under --lean, through lean_cert.harten_obligations, which re-runs certify) |
| `schemes/harten.py` | `_covers_line` | kernel | T | self-check that the cell intervals cover each line; can only raise Undecided (UNKNOWN), but a wrong pass hides a lost cell in ranges() |
| `schemes/harten.py` | `_show` | kernel | T | polynomial text in the certificate and in tvd_harten's detail (rendering) |
| `schemes/harten.py` | `_lam1` | services | U | a hint for the Lean proof only (witness field lam1, read by lean_planner.harten_proof); a wrong value makes Lean reject the proof (lean_backend.py:check_batch, called from schemes/lean_cert.py:certify), and the verdict keeps its exact-Python label |
| `schemes/harten_class.py` | (module level) | kernel | T | LEAN_MONOTONE/LEAN_LIMITER (theorem names printed in the detail), RELS, BOUNDS (variable order shared with lean_cert.class_statement), INF; MONO_DATA is candidate data only (evaluated exactly by monotone_counterexample) |
| `schemes/harten_class.py` | `_mono_name`, `_lin`, `_degree`, `products`, `_value`, `_holds`, `monotone_targets`, `cons_step`, `total_variation`, `monotone_class`, `max_principle_class`, `_monotone_family`, `stencil_violation` | kernel | T | monotone_class decides tvd_monotone_class and max_principle_class decides local_max_principle_monotone_class, both through _monotone_family (the same four targets; an empty class is EMPTY_CLASS, MALFORMED); stencil_violation is the arithmetic of the max-principle replay: products/_lin build the rows the Farkas identity is checked against (a wrong product row = unsound VERIFIED), monotone_targets are the theorem's hypotheses, _holds/_value test the LP point against K with true products; REFUTED is built after replay_counterexample has recomputed the step from the reported fields (cons_step, total_variation are its arithmetic) |
| `schemes/harten_class.py` | `_show`, `_monotone_claim`, `_limiter_claim`, `show_interval`, `_show_bound` | kernel | T | text printed with the verdict: the claim line (_monotone_claim, _limiter_claim) and the labels of certificate rows / detail (stay with their callers monotone_class, limiter_class) |
| `schemes/harten_class.py` | `intersect`, `_cauchy`, `nonneg_on`, `_no_root`, `_univariate`, `_ev_bound`, `limiter_targets`, `_covered`, `_admissible`, `_clip`, `ratio`, `lim_step`, `limiter_class`, `_empty_at` | kernel | T | limiter_class decides tvd_limiter_class: cover of each region (_covered, intersect), each target as a polynomial >= 0 by Sturm + Cauchy bound (nonneg_on -> univariate.nonneg_on), class non-empty (_empty_at, also read by class_exists.py; empty = MALFORMED); REFUTED after replay_counterexample (lim_step, ratio, total_variation, _admissible are its arithmetic). Nothing re-checks the VERIFIED side |
| `schemes/harten_class.py` | `parse_condition`, `parse_interval`, `parse_bound`, `parse_pieces` | kernel | T | read the class conditions and pieces from spec strings into polynomials (through expr.py:parse and kernel algebra); no read-back for the exact-Python verdict: a misread K gives a true verdict about another class. schemes/lean_cert.py:class_layout calls the same parse_condition, so the Lean class statement is not an independent reading. parse_pieces also decides 'denominator positive on its piece' (nonneg_on, _no_root) |
| `schemes/harten_class.py` | `replay_counterexample`, `_reproduced`, `_limiter_unconfirmed` | kernel | T | the replay of a class counterexample, on the verdict path of monotone_class and limiter_class: from the reported fields alone, the flux slopes within the reported bounds (monotone), every phi value within K at its ratio and nu in [0, nu_max] (limiter), the step and both total variations recomputed in Fractions, the rise strict. It shares cons_step, lim_step, total_variation and _admissible with the generators: a second pass through the same arithmetic from the printed witness, not a second evaluator. A counterexample it cannot read counts as not reproduced |
| `schemes/harten_class.py` | `replay_farkas` | kernel | U | an independent re-check of a reported Farkas certificate, NOT called on any verdict path: only tests/test_harten_class.py calls it. The replay the detail text refers to ("replayed exactly") is schemes/exactlp.py:replay inside exactlp.farkas. Phase 2: kernel/ if wired in before result(), else a test helper |
| `schemes/harten_class.py` | `_points_at_lam`, `_interior_point`, `_designs`, `_increments_data`, `monotone_counterexample`, `limiter_counterexample`, `max_principle_counterexample` | services | U | max_principle_counterexample (a linear flux of the class and data with a new value outside its stencil range) is re-checked by schemes/harten_class.py:replay_counterexample before REFUTED. candidate points/data and the counterexample built from them; the two *_counterexample generators are re-checked by schemes/harten_class.py:replay_counterexample before REFUTED. _points_at_lam: every point is re-checked by schemes/harten_class.py:monotone_class (`all(_holds(q, r, x)...)` and `_value(p, x) >= 0` filter) and then by harten_class.py:monotone_counterexample (exact TV). _interior_point/_designs/_increments_data: re-checked by harten_class.py:limiter_counterexample (admissibility of every phi value via _admissible, then lim_step + total_variation in Fractions) |
| `schemes/incremental_form.py` | (module level), `read`, `_poly`, `_names`, `_rename`, `second_copy`, `targets`, `rows`, `farkas`, `_interval`, `sturm`, `empty`, `_in_K`, `tvd_check`, `max_check`, `_decide`, `_claim` | kernel | T | decides tvd_incremental_form and max_principle_incremental_form: reads C, D (or Q, nu: C = (Q - nu)/2, D = (Q + nu)/2) and K into polynomials (a misread gives a true verdict about another class), builds the lemma's targets (TVD: C, D, 1 - C - D at one point; maximum principle: the coupled 1 - C(x) - D(y) with the per-interface names copied, second_copy), and certifies each by a Farkas identity replayed with exactlp.replay over the products of rows(), or Sturm on an interval (_interval, sturm -> harten_class.nonneg_on); an empty relaxation is MALFORMED (empty). _claim and the LEAN_* names are the text printed with the verdict. KEYS, SECOND, MAX_DEGREE, MAX_GRID, N_CELLS, ASSUMES are module constants (MAX_GRID and N_CELLS only size the search) |
| `schemes/incremental_form.py` | `replay_counterexample`, `step`, `stencil_violation`, `_coef` | kernel | T | the replay of a refuting member, on the verdict path of _decide: from the claim's own entry and the witness's fields, every point in K (_in_K) with the global names equal, C and D at the points recomputed, the step recomputed in Fractions, TV strictly up (tvd) or v_i outside its stencil's range (max). It shares step and _coef with the generator: a second pass through the same arithmetic from the printed witness |
| `schemes/incremental_form.py` | `_candidates`, `_lp_points`, `violating_point`, `member_of_K`, `_inside`, `_data`, `counterexample`, `_jsonable` | services | U | candidate points, data and the member built from them: every point is re-checked exactly (_in_K and _value in violating_point / member_of_K / the _inside predicate) and every counterexample by replay_counterexample before REFUTED; a bad candidate costs an answer (UNKNOWN). _jsonable only formats the Sturm certificate |
| `schemes/identity.py` | `rational`, `reduced`, `_block`, `_stated`, `_defined`, `_at`, `_sub`, `_mul`, `_sides`, `_at_u`, `_domain`, `_inside`, `_written_denominators`, `_amplification`, `_replay_amplification`, `_domain_as_written`, `stated_identity`, (module level) | kernel | T | builds LHS - RHS of the stated identity from the spec and decides it by the normal form (VERIFIED) or an exact point (REFUTED); the claim text and assumptions come from here. For the three real forms REFUTED is built after schemes/replay.py:compare has evaluated LHS and RHS as written at the point, inside the stated domain (_domain_as_written) and with lam > 0. For the amplification form it is built after _replay_amplification: g as written at the complex point (schemes/replay.py:complex_value) against sum_k c_k z^k with the c_k from the update's response to unit data (schemes/replay.py:symbol), nu non-zero and in the stated domain, and z on the unit circle; the row's numbers are the replayed ones. lam = nu/a > 0 is not required of this form, as before |
| `schemes/identity.py` | `_witness`, `_amplification_witness`, `_cmul`, `_cpow`, `_ceval` | services | U | searches on the normal form: _witness for a point of the domain where N/Dn != 0, re-checked by schemes/replay.py:compare in identity.py:stated_identity (both sides as written: a written denominator that is 0 at the point is a failed replay); _amplification_witness (with _ceval, the normal form at a complex rational) for a nu and a point of the unit circle where g - symbol != 0, re-checked by schemes/replay.py:complex_value and symbol through identity.py:_replay_amplification. _ceval reads every atom that is not z as nu, a square-root atom too (a wrong value where g writes abs or sqrt); the replay has no complex value for a square root, so such a hit gives UNKNOWN (tests/test_replay.py) |
| `schemes/lean_cert.py` | (module level) | kernel | T | LEAN, LEAN_CELLS (the guarantee labels), SCOPE/CELL_SCOPE/REF_SCOPE/CLASS_SCOPE (which rows may be upgraded), HARTEN_FORM_CLAIMS (which claims the TVD theorem reaches), CELL_GOALS, SLOTS/IFACE (variable naming of statements), PREAMBLE |
| `schemes/lean_cert.py` | `Unsupported` | kernel | T | raised when a statement cannot be written faithfully; certify records "not stated" and does not upgrade |
| `schemes/lean_cert.py` | `rat`, `real`, `_nonzero`, `poly_lean` | kernel | T | serialisers of expressions/polynomials into Lean text: the statement Lean proves is what they write (a wrong node = "proven (Lean)" on another statement). _nonzero is the guard against Lean's x/0 = 0. No read-back of the expression body (lean_readback covers only the positivity head) |
| `schemes/lean_cert.py` | `layout`, `_head`, `_stencil_names`, `_with_roots`, `conservation_statement`, `consistency_statement`, `positivity_statement`, `cell_statement`, `_monotone_goals`, `_depth_goals`, `_tvd_goals`, `_tvd_head`, `class_layout`, `class_statement`, `_at` | kernel | T | statement writers: binders, domain, hypotheses and conclusion of every theorem, re-derived from the spec. Only positivity_statement's head (range, a, lam > 0, negation, predicate) is read back (schemes/lean_readback.py:positivity_disagreement, called in lean_cert.certify); everything else is trusted as written. The *_goals functions decide which per-cell facts stand for the check (a missing goal overclaims the per-cell label) |
| `schemes/lean_cert.py` | `obligations`, `harten_obligations`, `cell_obligations`, `class_obligations`, `refutation_obligations` | kernel | T | pair each trusted statement (and its name) with the planner's proof text; choose which statement stands for a row (component, negation, refutation family). The planner object is used only for the third element of each tuple (proof); no statement text takes planner output. Default planner is a lazy import of lean_planner (kernel -> services, see cross-boundary) |
| `schemes/lean_cert.py` | `_harten_form`, `check_guarantee`, `certify`, `verdict_label`, `lean_carrier`, `relabel_claims` | kernel | T | decide the guarantee label: certify upgrades a row only if every theorem behind it is accepted by lean_backend.check_batch (and, for positivity, the read-back agrees), sets lean_claims/cells_guarantee and overwrites the positivity claim text with the read-back bounds; relabel_claims/lean_carrier/verdict_label/check_guarantee carry row labels to named-claim verdicts |
| `schemes/lean_planner.py` | (module level), `_first`, `_r`, `_intro_binders`, `_vec`, `_args`, `sqrt_proof`, `_phi`, `proof`, `_farkas_term`, `_mu_proof`, `_nu_pieces`, `cell_proof`, `class_rows`, `class_combination`, `class_proof`, `_sqrt_terms`, `_cone_point`, `_combination`, `_pw`, `_nu_poly`, `_nu_nonneg`, `_Harten`, `harten_proof`, `_indent`, `refutation_proof`, `_n_identities` | services | U | tactic text only. re-checked by lean_backend.py:check_batch (sanitizer _DENY, Lean kernel, axiom report), called from schemes/lean_cert.py:certify, which upgrades a label only when `all(results[n].ok ...)`; a wrong or failing proof leaves status and the exact-Python label unchanged (certify: `if not ok: continue`). A planner exception of type KeyError/ValueError/Unsupported/NotLinear/Undecided becomes "not stated"; any other exception aborts the run (no verdict) |
| `schemes/lean_readback.py` | (module level), `Unreadable`, `_rational`, `_balanced`, `_implications`, `_scaled_lam`, `positivity`, `positivity_claimed`, `positivity_disagreement`, `positivity_line` | kernel | T | read-back of ONE statement family, positivity (`∀ lam, 0 < lam → LO ≤ (A*lam) → (A*lam) ≤ HI → NonnegComb (fun w => H)` or its negation): recovers lam > 0, A, LO, HI, negation, the conclusion's predicate; not the update H. Sole caller schemes/lean_cert.py:certify. A wrong "agrees" falls back on trusting positivity_statement; a wrong "disagrees" only withholds; but certify then prints the claim line and the read_back line from its output (checks.positivity_claim(said lo, hi), positivity_line), so its reading is printed against the verdict. positivity_claimed reads the spec through checks.pde_flux and limiters.evaluate (kernel) |
| `schemes/limiters.py` | `feasible` | utils | U | exact phase-1 simplex; every caller re-checks its answer: limiters.py:lower_dimensional (every multiplier >= 0 and the identity in the normal form), limiters.farkas_in_nu (uses only the support; multipliers re-solved by checks._solve, Bernstein signs and identity replayed there), limiters.span (identity re-checked; feeds only the overlap self-check), limiters.cone_interior -> limiters._decreasing_pair (`inside`), lean_planner._combination (replayed there, then Lean) |
| `schemes/limiters.py` | `_interior` | utils | U | random integer point search; in limiters.lower_dimensional a hit only keeps the cell (never prunes) and a miss falls through to the certified path; in limiters.cone_interior the point is re-checked by schemes/limiters.py:_decreasing_pair (`inside`: every atom > 0 at u and v, poly.evaluate) |
| `schemes/limiters.py` | `cone_interior` | utils | U | interior-point search (integers, then LP); re-checked by schemes/limiters.py:_decreasing_pair (`inside`, exact, before the pair is returned) |
| `schemes/limiters.py` | `_coeffs` | utils | U | dead code: no caller in physverify/, tests/, tools/ or papers/ (phase 2: delete) |
| `schemes/limiters.py` | (module level) | kernel | T | MAX_CELLS, MAX_DEPTH_NU bound the search (past them UNKNOWN); COVER and HARTEN are assumption texts printed with VERIFIED rows; DATA, PLACEMENTS, MONO_NUS, DIFFS are candidate/display data used inline by kernel checkers |
| `schemes/limiters.py` | `TooMany` | kernel | T | the exception that turns an oversized cell enumeration into UNKNOWN (caught as poly.Undecided by every checker here) |
| `schemes/limiters.py` | `_hook`, `normal`, `_atoms`, `_lin_vectors`, `_cells`, `cells` | kernel | T | the sign-cell decomposition every all-states verdict of this file quantifies over (tvd_harten, truncation_branches, monotonicity_wide VERIFIED; truncation_smooth_data REFUTED): a wrong cell polynomial or a lost cell is a wrong verdict; lean_cert._tvd_goals/_monotone_goals re-derive the cells with this same code, so Lean does not catch it |
| `schemes/limiters.py` | `lower_dimensional` | kernel | T | decides which cells are dropped from the cover: tests that every multiplier of limiters.feasible's answer is >= 0 and replays the identity -a_j = sum (mu_i/mu_j) a_i in the normal form, so the simplex is not trusted; a wrong True here still drops a cell |
| `schemes/limiters.py` | `lsubst`, `_solve_hyperplanes`, `_agree`, `span` | kernel | T | the overlap self-check of _cells (two cells must agree where they meet): False raises Undecided (UNKNOWN), True/None change nothing, so a fault here cannot by itself make a verdict wrong; kept in kernel because _cells calls it and it is the only detector of a wrong split (arguable: could be U) |
| `schemes/limiters.py` | `_show`, `cell_counts` | kernel | T | text of the cells and counts printed in the witness and detail of exact rows (rendering; no decision) |
| `schemes/limiters.py` | `_advection`, `_in_nu`, `_nu_parts`, `_poly_nu` | kernel | T | read a from f = a*u and rewrite lam as nu/a: every nu-range verdict here and in the callers (linear._box_data via _step, ssp, shockspeed, lean_cert, harten.certify) depends on them |
| `schemes/limiters.py` | `farkas_in_nu` | kernel | T | certificate p >= 0 on a cell for all nu in [lo, hi]: LP support search (feasible), solve (checks._solve), Bernstein sign test and replay of the identity all in this one function; VERIFIED of _tvd_cells and monotonicity_wide rests on it |
| `schemes/limiters.py` | `_tvd_range`, `tvd_claim`, `harten_assumption` | kernel | T | read claims.tvd_cfl and write the claim and assumption text the TVD verdicts are printed against (also used by linear.tvd_linear, ssp, shockspeed, lean_cert) |
| `schemes/limiters.py` | `tvd_harten`, `_tvd_cells` | kernel | T | VERIFIED tvd_harten (SUFFICIENT row for tvd_under_cfl and the max principle) from either certificate; nothing re-checks it unless --lean is run, and a rejected Lean proof leaves the verdict standing |
| `schemes/limiters.py` | `evaluate` | kernel | T | schemes/replay.py:evaluate, with a node outside the fragment raised as poly.Undecided; the evaluator of limiters._decreasing_pair (the replay of a monotonicity_wide refutation) and of lean_readback |
| `schemes/limiters.py` | `_step`, `total_variation`, `_tv_search`, `_range_search` | services | U | the step and the loops of the searches (also ssp.rk_stages and the displayed box data of linear._box_data); re-checked by schemes/replay.py:advection_step (nu in the claimed range, dt/dx > 0, the step from the update as written), with the TV rise resp. the stencil range tested on the replayed step in tv_increase and max_principle_violation |
| `schemes/limiters.py` | `tv_increase`, `max_principle_violation` | kernel | T | read the claimed range, call the search (_tv_search, _range_search), hand its state and nu to schemes/replay.py:advection_step and compare on the replayed step: TV(u^{n+1}) > TV(u^n), resp. u_i^{n+1} outside the range of its stencil as the update writes it (a superset of the normal form's stencil); REFUTED only then |
| `schemes/limiters.py` | `_linear_on_cell`, `branch_table`, `_p_smooth`, `smooth_claim`, `truncation_branches` | kernel | T | per-cell truncation order (linear.truncation_terms) and the VERIFIED verdict of truncation_branches, with its claim text |
| `schemes/limiters.py` | `_sign_near_zero`, `_lowest`, `truncation_smooth_data` | kernel | T | REFUTED truncation_smooth_data: cell membership of the stencil for small dx, tau as an exact Laurent polynomial, non-zero coefficient at a rational nu; data/placement candidates and the evaluation are in one function |
| `schemes/limiters.py` | `mono_claim`, `nonneg_in_nu`, `monotonicity_wide` | kernel | T | five-point monotonicity both ways and its claim text; nonneg_in_nu is the Bernstein certificate (no separate replay: Bernstein coefficients >= 0 is the decision) |
| `schemes/limiters.py` | `_decreasing_pair` | kernel | T | the replay of a monotonicity refutation: both states strictly inside the cell and H(u) > H(v) from the scheme's own expression (limiters.evaluate); monotonicity_wide returns REFUTED on its answer without further check |
| `schemes/limiters.py` | `_candidates` | services | U | periodic integer data to try; the candidate a search returns is stepped again by schemes/replay.py before REFUTED (tv_increase, max_principle_violation, schemes/ssp.py:ssp_violation) |
| `schemes/limiters.py` | `on_cell`, `_named`, `_slopes`, `_known` | services | U | labels in the witness's branch table only (slope names, 'Lax-Wendroff'); not re-checked, display: branch_table keys its rows by the cell polynomial as well, so a wrong label cannot merge different branches, and an exception here is Undecided -> UNKNOWN in schemes/limiters.py:truncation_branches |
| `schemes/linear.py` | (module level) | kernel | T | OFFSET, MAX_EXTRA, MAX_BOXES, SMALL_NU, Z_TRIES (budgets and trial points used inline), SMOOTH_PROBLEMS (scope of lax_richtmyer_scope) |
| `schemes/linear.py` | `coefficients`, `truncation_terms`, `truncation_order` | kernel | T | c_k(nu) of a linear scheme and the exact truncation order, VERIFIED and REFUTED (consistent_order_p); also the per-branch orders of limiters.branch_table |
| `schemes/linear.py` | `_show_coefficients`, `_kind` | kernel | T | witness text only (coefficients, 'diffusive/dispersive'); rendering inside exact rows |
| `schemes/linear.py` | `_chebyshev`, `amplification_squared`, `_grid`, `_divide_z`, `_bernstein_fixed`, `tensor_bernstein`, `_certify_box`, `_strip`, `_growth`, `von_neumann`, `von_neumann_small_cfl` | kernel | T | 1 - /g/^2 as a polynomial and the tensor Bernstein certificate over boxes (VERIFIED). REFUTED of von_neumann: nu in the claimed range, cos(theta) in [-1, 1] and |g|^2 > 1 by schemes/replay.py:amplification_squared (through _growth), which takes the c_k from the update's response to unit data, not from the normal form. REFUTED of von_neumann_small_cfl is not a point: the three spot values and z0 are replayed the same way, and 'for every nu in (0, nu1]' rests on the q_k read off the normal form in this function |
| `schemes/linear.py` | `_value` | services | U | the value of the normal-form grid at a rational (nu, z); re-checked by schemes/replay.py:amplification_squared through linear.py:_growth, which compares it with the replayed |g|^2 |
| `schemes/linear.py` | `lax_richtmyer_scope` | kernel | T | exact precondition row: the claims.py rows for converges_order_p require it VERIFIED, so a wrong VERIFIED lets consistency + stability count as convergence |
| `schemes/linear.py` | `_tvd_setup`, `negative_coefficient`, `tvd_linear`, `max_principle_linear` | kernel | T | c_k(nu) >= 0 on the range decides TVD and the max principle for linear schemes both ways; VERIFIED rests on checks.bernstein / univariate.nonneg_on. REFUTED: univariate's counterexample nu is tested in [lo, hi] (schemes/replay.py:in_range); max_principle_linear then takes c_k(nu) < 0 from schemes/replay.py:unit_response (the update as written on the unit data), tvd_linear the TV rise from schemes/replay.py:scalar_step on the box data |
| `schemes/linear.py` | `_box_data` | services | U | the box data stepped once and cross-checked against the c_k, for display; re-checked by schemes/replay.py:scalar_step in linear.py:tvd_linear (the state after the step, TV before and after) |
| `schemes/linear.py` | `_sample_nus` | services | U | rational nu at which to print a non-zero value; the value is computed exactly in schemes/linear.py:truncation_order (poly.evaluate) and the order itself comes from the normal forms, not from the sample; an empty or wrong list gives UNKNOWN or a crash |
| `schemes/narrowing.py` | `cfl_quantifier`, `quantifiers`, `relation`, `sentence_verdict`, `for_reading`, (module level) | kernel | T | turns the verdict on a narrowed instance into the verdict printed for the sentence (NECESSARY/SUFFICIENT by the quantifier); a wrong polarity prints VERIFIED/REFUTED for a sentence that only has an instance verdict; not re-checked (used by the benchmark runners outside the package, not by schemes.check) |
| `schemes/poly.py` | `Undecided`, `_Atom`, `_atom`, `_first`, `_repr_cmp`, `_key`, `_mono`, `const`, `var`, `add`, `scale`, `_mono_mul`, `_atom_power`, `_add_into`, `mul`, `power`, `inverse`, `_obviously_nonneg`, `_exact_sqrt`, `sqrt`, `from_expr`, `_DefaultMemo`, `_from_expr`, `subst`, `evaluate`, `variables`, `_atom_variables`, `divide_difference`, `derivative`, `nonneg_by_form`, `positive_by_form`, `show`, `_TooLong`, `_atom_text`, `_show`, (module level) | utils | T | the normal form every exact check decides with: 'normalises to 0' is VERIFIED (schemes/checks.py:consistency), evaluate gives the value at a refuting point, nonneg_by_form is a certificate (schemes/checks.py:certify_nonneg); show feeds witness text and one assumption test ('sqrt' in the shown F(u,u), schemes/checks.py:consistency). For the refutations that go through schemes/replay.py the value at the witness is recomputed from the expression as written, so the normal form is not trusted for them; it is for every VERIFIED and for the refutations not replayed (see the honest list) |
| `schemes/replay.py` | `Failed`, `OutsideFragment`, `evaluate`, `_apply`, `value`, `require`, `in_range`, `agree`, `inside`, `compare`, `decrease`, `step`, `scalar_step`, `total_variation`, `rk_step`, `sum_change`, `speed`, `advection_step`, `unit_response`, `amplification_squared`, `recovered_diagonal`, `_cmul`, `cpow`, `complex_value`, `symbol`, (module level) | kernel | T | the replay of a refuting witness: the one exact evaluator of an expression as written (Fraction only; a division by zero, an irrational square root, a missing symbol or a node outside the fragment is a failed replay), the region test, the strict comparison, one periodic step, one Runge-Kutta step, the response to unit data and |g|^2 from it, the diagonal of the flux an update telescopes to, and the evaluator at a complex rational point (pairs of Fractions; sums, products, quotients and integer powers only, a square root is a failed replay) with the symbol sum_k c_k z^k from the unit data. Imports nothing of the package (tests/test_replay.py). Trusted with CPython's Fraction; tested by mutating the searches (tests/test_replay.py), not proven |
| `schemes/shock.py` | `rh_speed`, `crossing`, `run`, `tol`, `verdict`, `study`, (module level) | services | U | not re-checked; capped: its check ids (shock_speed) are listed EMPIRICAL in schemes/claims.py:GUARANTEE, and schemes/claims.py:strength + schemes/claims.py:bear give such a check at most NOT_REFUTED / REFUTED_EMPIRICALLY on a named claim, and schemes/claims.py:unmet_requirements never counts it as a met requirement; rh_speed is exact but only shock.py:study calls it |
| `schemes/shockspeed.py` | `_state_free`, `_lipschitz`, `flux_lipschitz`, `_cases`, `shock_scope_monotone`, `shock_scope_tvd`, (module level) | kernel | T | exact preconditions (VERIFIED rows) that the SUFFICIENT rows of correct_shock_speed and limit_is_weak_solution require (schemes/claims.py:unmet_requirements); a wrong VERIFIED lets those rows fire |
| `schemes/ssp.py` | `_simplest_between`, `_simplest_above` | utils | T | Stern-Brocot helper, no knowledge of claims; caller schemes/ssp.py:first_sign_change checks only g(q) = 0, not that q lies in the isolating interval, so a wrong q could give a wrong exact C (ssp_coefficient) |
| `schemes/ssp.py` | (module level) | kernel | T | METHODS (what a method name means: the named tableaux/Shu-Osher arrays the claim is decided for), LEAN/LEAN_INSTANCE (theorem names in the detail), PROPERTIES, FE_KEY, _FE_MEANING and _LINEAR_EQ (assumption text), EPS |
| `schemes/ssp.py` | `Unsupported` | kernel | T | exception turned into UNKNOWN by ssp/_config/ssp_coefficient |
| `schemes/ssp.py` | `_fr`, `butcher_K`, `shu_osher_K`, `method_K` | kernel | T | read the claim's method (name, Butcher or Shu-Osher arrays) into K; no read-back. shu_osher_K is also the round-trip inside shu_osher_certificate. (io/ if phase 2 puts every spec reader there: see Arguable) |
| `schemes/ssp.py` | `shu_osher_ratio`, `shu_osher_certificate` | kernel | T | the certificate checker of the lower bound: at r, v(r), P(r) >= 0, the form is admissible with ratio >= r and converts back to K. The three checks raise explicitly (python -O does not remove them; tests/test_replay.py runs them under -O) |
| `schemes/ssp.py` | `_mm`, `am_polys`, `am_at`, `_entries`, `first_sign_change`, `_exact_root`, `coefficient` | kernel | T | C exactly. For the check `ssp` only r matters and it is re-checked by shu_osher_certificate; but ssp_class.py:ssp_coefficient compares C/lo/hi directly (upper end and exactness rest on Sturm isolation in first_sign_change/_exact_root, nothing replays them), so trusted. coefficient attaches class_witness(K, hi) without requiring it to be non-None; the detail of ssp_coefficient says whether one is attached (ssp_class.py:_evidence) |
| `schemes/ssp.py` | `_walk`, `forward_euler_form`, `_config`, `_fe_checks`, `ssp` | kernel | T | check `ssp`: VERIFIED from forward_euler_form (wrong '' = theorem applied to a non-FE update), the claim text and range (_config), the sub-spec on [0, cfl/r] handed to the forward-Euler checks (_fe_checks) and their VERIFIED |
| `schemes/ssp.py` | `_laurent_mul`, `stability_polynomial`, `_fe_linear`, `ssp_linear` | kernel | T | check `ssp_linear`: VERIFIED rests on R_k(nu) (stability_polynomial, _laurent_mul, _fe_linear) and Bernstein/Sturm; nothing replays a VERIFIED. (The REFUTED side is replayed by _linear_refutation) |
| `schemes/ssp.py` | `_violates`, `_linear_refutation`, `ssp_violation` | kernel | T | REFUTED of ssp_violation and ssp_linear: nu in [0, cfl] (schemes/replay.py:in_range), dt/dx > 0 for ssp_violation, one Runge-Kutta step by schemes/replay.py:rk_step from the update as written, and the property test _violates on the replayed step; _linear_refutation also compares the step with R(nu D) |
| `schemes/ssp.py` | `rk_stages`, `rk_step`, `_violation_search` | services | U | the stage-by-stage step of the search (through limiters._step) and its loop over candidates; re-checked by schemes/replay.py:rk_step in ssp.py:ssp_violation |
| `schemes/ssp.py` | `class_witness`, `_push_to_new_step`, `butcher_stages` | services | U | witness generator (butcher_stages is its own internal replay). Its one verdict-bearing use is re-checked by schemes/ssp_class.py:counterexample (stages recomputed by ssp_class.so_stages from the Shu-Osher arrays, fe_ok and a negative stage tested). In ssp.py:coefficient its output is only shown in the row's witness; no status depends on it |
| `schemes/ssp_class.py` | (module level) | kernel | T | LEAN_CLASS (printed), RELS, FAMILIES (names of the families a spec may cite), _CMP (the comparison a relation string means) |
| `schemes/ssp_class.py` | `names`, `_aff`, `family`, `targets`, `_arrays`, `so_stages`, `counterexample`, `ssp_class` | kernel | T | ssp_class decides ssp_class_preserves: family (what a named family means), targets (the theorem's hypotheses), VERIFIED from Farkas certificates returned by exactlp.farkas (replayed inside it by exactlp.replay), REFUTED from counterexample, which replays ssp.class_witness with so_stages and tests fe_ok and the negative stage itself; class membership by exactlp.holds |
| `schemes/ssp_class.py` | `_show`, `_claim_text` | kernel | T | text printed with the verdict: the claim line (_claim_text) and the labels of the certificate rows (_show) |
| `schemes/ssp_class.py` | `_enclosure`, `_decide`, `_evidence`, `ssp_coefficient` | kernel | T | ssp_coefficient: VERIFIED/REFUTED from comparing the enclosure of ssp.coefficient with the stated value (_decide: interval logic, half-open ends); nothing re-checks it. _evidence writes into the detail which of the two certificates (Shu-Osher form, class witness) is attached for each method |
| `schemes/ssp_class.py` | `parse_condition` | kernel | T | reads a linear condition string of the spec (through expr.py:parse and schemes/checks.py:_linear); no read-back, and the SSP class statement has no Lean replay |
| `schemes/ssp_class.py` | `_pool` | services | U | extra points of the class for the counterexample search; every point is re-checked by schemes/ssp_class.py:ssp_class (`all(exactlp.holds(q, x) for q in conds)`) and then by ssp_class.py:counterexample |
| `schemes/systems.py` | `is_system`, `_domain`, `read` | io | T | reads the spec into state, fluxes and positive set, and builds the update q0 - lam*(F(q0, qp1) - F(qm1, q0)) from a declared flux: a misreading gives a verdict about another scheme; no read-back (lean_cert.layout calls this same read) |
| `schemes/systems.py` | `_simplex` | utils | U | exact two-phase simplex; its only caller schemes/systems.py:_farkas_lp replays signs and identity, and None (infeasible) only withholds |
| `schemes/systems.py` | (module level) | kernel | T | SLOTS, DEPTH, STEP_N, DEPTH_EPS, SW_FLUX are used by the exact checks; ORDER, GRIDS, LAMS, LABEL belong to the float studies (services) and move with riemann_studies |
| `schemes/systems.py` | `_assumptions` | kernel | T | the domain assumption line printed with every exact system verdict |
| `schemes/systems.py` | `_norm`, `_base`, `jacobian`, `hyperbolicity`, `telescoping`, `_flux_from_phi`, `conservation`, `consistency` | kernel | T | exact system checks: VERIFIED by normal form / positivity by form. REFUTED after schemes/replay.py: hyperbolicity by compare on the discriminant built from expr.diff of the flux as written, consistency by compare through _diagonal_values, conservation by sum_change, each with the stated domain (positive variables > 0) tested at the witness |
| `schemes/systems.py` | `_positive_region`, `_diagonal_values`, `_replay_depth` | kernel | T | the glue between the system checks and schemes/replay.py: the stated domain as conditions, (F_c(q, q), f_c(q)) from the declared flux or from the update (replay.recovered_diagonal), and the stencil state of the depth refutation with h_j > 0, g > 0, lam > 0 and lam*(|m_j/h_j| + sqrt(g h_j)) <= c as expressions |
| `schemes/systems.py` | `_points`, `_periodic_change`, `_changing_state`, `_depth_point` | services | U | searches on the normal form: trial points (hyperbolicity, consistency), the random periodic states of conservation, the stencil states of the depth refutation. re-checked by schemes/replay.py:compare (that the point lies in the domain and, for consistency, has no zero coordinate; h_i^{n+1} <= 0 and every CFL number <= c for the depth state, through systems.py:_replay_depth) and schemes/replay.py:sum_change |
| `schemes/systems.py` | `_shallow_water` | kernel | T | gate 'the PDE is shallow water as written': depth_positivity_exact states its CFL hypothesis for that flux only (it also gates the float studies) |
| `schemes/systems.py` | `_sqrt_root`, `_depth_cells`, `_depth_scaled`, `_depth_coefficients`, `_depth_certify`, `_depth_strict`, `depth_positivity_exact` | kernel | T | exact depth positivity (EQUIVALENT row of positive_depth_under_cfl): cells with relaxed square roots, coefficient certificates, strictness and the verdict (REFUTED after schemes/replay.py:compare through _replay_depth); lean_cert._depth_goals re-derives the goals with this code |
| `schemes/systems.py` | `_farkas_lp` | kernel | T | the replay of the LP's answer: r >= 0, every mu >= 0 and p - sum mu_j a_j = r in the normal form, before a certificate (or an 'empty cell' skip) is returned |
| `schemes/systems.py` | `check_all` | kernel | T | routing of a system spec: which checker runs on which spec (same role as schemes/__init__.py:_rows, which calls it). By itself a fault here can only leave a row out (unknown in schemes/claims.py:judge_one); kept with _rows |
| `schemes/systems.py` | `_f_side`, `star_state`, `riemann_exact`, `wave_speeds`, `cell_averages`, `run`, `_l1_verdict`, `riemann_studies`, `_emp` | services | U | float studies (numpy, bisection); not re-checked but capped: depth_positivity and riemann_l1 are EMPIRICAL in claims.GUARANTEE, so schemes/claims.py:strength and bear give at most NOT_REFUTED / REFUTED_EMPIRICALLY whatever status the row carries; schemes/__init__.py:_on_the_domain touches only VERIFIED/REFUTED rows |
| `schemes/univariate.py` | `trim`, `deg`, `ev`, `add`, `mul`, `power`, `divmod_`, `monic`, `gcd`, `derivative`, `squarefree`, `sturm_sequence`, `variations`, `roots_open`, `_interior_sample`, `_sign_change`, `nonneg_on`, (module level) | utils | T | exact decision of p >= 0 on an interval; schemes/checks.py:positivity returns VERIFIED on nonneg True; REFUTED at the counterexample x only after schemes/replay.py:in_range and unit_response (x in the interval, the coefficient negative there, from the update as written), as do linear.py:max_principle_linear, tvd_linear and ssp.py:ssp_linear for the range. The VERIFIED side has no certificate a small checker could replay |
| `schemes/univariate.py` | `show`, `jsonable` | utils | U | text of certificates and messages only (callers: schemes/checks.py:positivity witness, error messages); no status, guarantee, claim text or assumption is computed from them |
| `tools/__init__.py` | (module level) | services | U | empty package file |
| `tools/algebra.py` | `_round`, `_sqrt_bounds`, `_Chain`, `certificate`, `propose`, (module level) | services | U | writes Lean tactic text (Bnd.* chain) and a float note; re-checked by judge.py:_verify -> lean_backend.py:check against the law_vs_evidence statement of obligations.py:_build. The note (lhs/rhs intervals) is printed in the finding's detail line after 'Lean kernel accepted', unchecked (informational) |
| `tools/binding.py` | `bind` | kernel | T | decides which evidence bounds, theory constants and ranges enter the statement (obligations.py:_build), the enclosure's parameter boxes (tools/enclosure.py:_setup) and the orbit statement (tools/orbit.py:_orbit_spec); not re-checked |
| `tools/binding.py` | (module level) | kernel | T | no constants |
| `tools/conserved.py` | `_add`, `_mul`, `_sub`, `_div`, `dt_expr`, `hessian`, `multipliers`, `_all_exprs`, `in_domain`, `looks_conserved`, `verified_tactic`, `_det_simp`, `_trig_hints`, `refuted_tactic`, `_qdet`, `_cramer`, `jets`, `refutations`, `propose`, (module level) | services | U | planner: multipliers, counterexample jets and tactic text; the multipliers are existentially quantified in the statement; re-checked by conserved.py:judge (statement from conserved.py:statement, accepted only through lean_backend.py:check) |
| `tools/dimension.py` | `well_typed_errors` | kernel | T | the MALFORMED gate called by judge.py:judge: a missed ill-dimensioned law lets the theory be judged (and REFUTED/NOT_REFUTED printed) where the contract says MALFORMED; a false error only withholds |
| `tools/dimension.py` | `propose`, (module level) | services | U | names a dim_mismatch obligation with proof `decide`; re-checked by judge.py:_verify -> lean_backend.py:check (Law.dimMismatch ... = true from obligations.py:_build) |
| `tools/enclosure.py` | `Unsafe`, `_ivq`, `_pad`, `ieval`, `_box`, `_subset` | io | T | the mpmath interval layer of the trusted replay: rational -> interval, Safe checks, the exp/log pad; trusts mpmath iv (tests/test_iv_rounding.py). No second evaluator re-checks it |
| `tools/enclosure.py` | `System`, `replay`, `_setup`, `obligation`, `check_certificate`, (module level) | kernel | T | the validated-numeric checker: x'' = DF.F, Picard inclusion and Taylor step on the certificate's boxes, regime test, disjointness from the observed box -> (True, ...) becomes REFUTED in judge.py:judge; obligation writes claim/guarantee/assumptions (ASSUMED, IV_TESTED). (module level) also holds iv.prec = 64 and STEPS (search only) |
| `tools/enclosure.py` | `_endpoints`, `_hull`, `_search`, `propose` | services | U | searches step boxes; re-checked by tools/enclosure.py:check_certificate (-> replay), called from judge.py:_verify. The {'not_closed': ...} report is answered False there whatever it says |
| `tools/eulerlagrange.py` | `el_exprs`, `_mul`, `_div`, `_sub`, `cert_matrix`, `neval`, `_neval`, `_neval1`, `Overflowed`, `qeval`, `_qeval1`, `phys_ok`, `_phys_ok1`, `in_domain`, `_points`, `_env_lean`, `_domain_intro`, `_positive_vars`, `_factors`, `_denominators`, `_trig_atoms`, `nontrivial_factors`, `_monomial_quotient`, `_det_expr`, `verified_tactic`, `refuted_tactic_rational`, `refuted_tactic_claims`, `_trig_hints`, `_solve`, `looks_equivalent`, `propose`, (module level) | services | U | planner: Python mirror of EL, numeric screening (mpmath, not interval), point search and tactic text; its output is (kind, tactic) only; re-checked by derivation.py:judge (it writes the statement with derivation.py:statement and accepts only what lean_backend.py:check accepts). The helpers shared with the other planners (neval, qeval, phys_ok, _solve, _env_lean, _domain_intro, _denominators, _points, NONZERO, UNFOLD) are re-checked the same way through conserved.py:judge and variational.py:judge |
| `tools/kernel.py` | `kernel_point_ok`, `kernel_refutation_point`, `kernel_verified_tactic`, `kernel_refuted_tactic`, (module level) | services | U | planner for straight-line kernels: point search and tactic text; re-checked by variational.py:judge and judge_file (statement from variational.py:statement / update_statement / kernel.py:Kernel.lean_statement, accepted only through lean_backend.py:check or check_batch) |
| `tools/orbit.py` | `_orbit_spec`, `obligation` | kernel | T | reads the perihelion/aphelion boxes, parameters and positive symbols and writes the EccentricExcluded statement, claim text and assumptions (called from obligations.py:_build) |
| `tools/orbit.py` | `_qeval`, `_promising`, `propose`, (module level) | services | U | pre-filter and a fixed tactic script; re-checked by judge.py:_verify -> lean_backend.py:check against tools/orbit.py:obligation. A wrong pre-filter only skips a candidate (no finding) |
| `tools/variational.py` | `_add`, `_mul`, `_sub`, `_neg`, `_div`, `q2_jacobian`, `_solve_sym`, `cert_matrix`, `multipliers`, `_at_q2_zero`, `_poly_expr`, `_clean`, `division_multiplier`, `_exprs`, `in_domain`, `points`, `_close`, `looks_equivalent`, `looks_conserved`, `solve_q2`, `_det`, `regular`, `_intro`, `_sign_close`, `del_verified_tactic`, `_point_steps`, `del_refuted_tactic`, `mom_verified_tactic`, `mom_refuted_tactic`, `refute_del`, `refute_momentum`, `refutation_point`, `update_points`, `update_point_ok`, `update_refutation_point`, `update_verified_tactic`, `update_refuted_tactic`, `_h_only_positive`, `update_order_point`, `update_order_refuted_tactic`, `propose_update_order`, `propose_update`, `propose`, (module level) | services | U | planner: certificates, routing, point search and tactic text; re-checked by variational.py:judge and judge_file (statement from variational.py:statement / update_statement / kernel.py:Kernel.lean_statement, accepted only through lean_backend.py:check or check_batch). For update_conserves_order_p it can only change the label: the verdict is variational.py:judge_update_order's, and variational.py:replay_order tries only candidates of that polarity |

## Imports that break the rule today

Found from the code with `ast`: for every top-level function, each name it uses that another function or module
defines, compared under the classification above. Listed per function, since most files split. "Phase 2" is what
the move does about it. None of these shows a wrong classification; where we chose between two, it is said.

### kernel uses services (51 caller-callee pairs, five groups)

1. Planner defaults (11). Every statement writer takes a planner argument and imports the planner when it is None.
   - `schemes/lean_cert.py:obligations`, `harten_obligations`, `cell_obligations`, `class_obligations`,
     `refutation_obligations` -> `schemes/lean_planner.py:proof`, `sqrt_proof`, `harten_proof`, `cell_proof`,
     `class_proof`, `refutation_proof`
   - `reconstruction_lean.py:obligations` -> `reconstruction_planner.py:proof`, `refutation_proof`
   - `variational.py:judge_file` -> `tools/variational.py:propose`

   Phase 2: the planner becomes a required argument in kernel/; a wrapper in services/ binds itself as the
   default. Callers to change: `schemes/__main__.py`, `variational.py:main`, `papers/scheme-claims/measure_lean.py`,
   `papers/scheme-claims/paper_numbers.py`, the Lean tests. No statement text takes planner output today.
2. Study runners (6). `schemes/__init__.py:_rows` -> `convergence.py:studies`, `shock.py:study`,
   `entropy.py:study`; `check` takes `shock.GRIDS` and `entropy.GRIDS` as defaults; `FAILURES` reads status strings
   from `convergence.py`; `schemes/systems.py:check_all` -> `riemann_studies`, and `systems.py` imports
   `convergence.py` at module level for it. Phase 2: the status strings and the EMPIRICAL label go to domain/; the
   study runners are passed into `check` (as `check_all` already takes `run`); the Riemann studies leave
   `systems.py` for services/, and numpy leaves the kernel with them.
3. Helpers of the Lean judges whose output Lean re-checks inside the judge's own statement (14).
   `derivation.py:judge` -> `find_witness`, `witness_proof`, `dims_ok`; `conserved.py:judge` -> `find_witness`,
   `dims_ok`; `variational.py:judge`, `replay_order`, `judge_file` -> `derivation.py:find_witness`, `judge_prefix`,
   `dims_ok`; `judge_update_order` -> `dims_ok`. Phase 2, to choose: (i) the judge takes the witness point and the
   prefix writer as arguments and the `dims` note is filled by the caller; or (ii) these stay in kernel/ as
   Lean-checked helpers, about 115 lines, and kernel/ is then not all T. We list them as services (i).
4. Proposers called from inside the function that decides (17). Each proposal is evaluated exactly by its caller.
   - `eno.py:zigzag_check` -> `zigzag`, `zigzag_limit`
   - `limiter.py:_search` -> `_candidates`, `_bound_values`; `limiter.py:accuracy` -> `_candidates`, `_farkas_polys`
   - `schemes/limiters.py:tv_increase`, `max_principle_violation` and `schemes/ssp.py:ssp_violation` ->
     `schemes/limiters.py:_candidates`
   - `schemes/linear.py:truncation_order` -> `_sample_nus`
   - `schemes/harten_class.py:monotone_class` -> `_points_at_lam`; `limiter_counterexample` -> `_designs`,
     `_increments_data`; `limiter_class` -> `_interior_point`
   - `schemes/ssp_class.py:ssp_class` -> `_pool`; `schemes/ssp_class.py:counterexample` and
     `schemes/ssp.py:coefficient` -> `schemes/ssp.py:class_witness`

   Phase 2: the generator becomes a parameter with its default bound in services/, or the search moves to
   services/ and calls a kernel replay (see "Trusted today, need not be"). Where neither is worth it (5 to 15
   lines each) the proposer stays in the kernel file and counts as kernel lines.

   Not in the 51: the pairs that `schemes/replay.py` made, by turning a search into U while its check stays T (the
   script of the first count was not kept; these are read off the table). Each search's answer goes to
   `schemes/replay.py` before a verdict.
   - `schemes/checks.py:consistency` -> `_nonzero_point`; `conservation` -> `_changing_state`; `entropy_stability`
     -> `_entropy_producing_point`; `monotonicity` -> `_probe_cell`, `_decrease`; `steady_nonentropy_step` ->
     `_steady_candidates`
   - `schemes/identity.py:stated_identity` -> `_witness`; `_amplification` -> `_amplification_witness`
   - `schemes/systems.py:hyperbolicity`, `consistency` -> `_points`; `conservation` -> `_changing_state`;
     `depth_positivity_exact` -> `_depth_point`
   - `schemes/limiters.py:tv_increase` -> `_tv_search`; `max_principle_violation` -> `_range_search`
   - `schemes/linear.py:von_neumann`, `von_neumann_small_cfl` -> `_value`; `tvd_linear` -> `_box_data`
   - `schemes/ssp.py:ssp_violation` -> `_violation_search`
   - `schemes/harten_class.py:monotone_class` -> `monotone_counterexample`; `limiter_class` ->
     `limiter_counterexample`
   - `cellaverage.py:decide` -> `_outside_point`
   - utils: `schemes/limiters.py:lower_dimensional` -> `feasible` (kernel uses a U function of utils)
5. Labels and hints (3). `schemes/limiters.py:branch_table` -> `_slopes`, `_known` (names shown in the witness);
   `schemes/harten.py:certify` -> `_lam1` (a hint for the Lean proof). Phase 2: `branch_table` returns rows without
   labels and cli adds them; `lean_planner.py:harten_proof` computes `lam1` itself.

### io uses kernel (5)

- `kernel.py:load_kernel` -> `Kernel`, `compose`; `kernel_c.py:_names`, `emit` -> `Kernel`. Phase 2: the `Kernel`
  record goes to domain/ and its statement writers to kernel/; the loader returns the program and kernel/ composes.
- `variational.py:load_update` -> `compose_steps`. Same: the loader returns the steps, kernel/ composes.

### domain uses kernel (3)

- `schemes/checks.py` builds the steady-step window tables at import with `_steps` and `_call`: the tables move
  with those functions to kernel/.
- `variational.py:UpdateMap.lean_statement` -> `update_statement`: drop the method, callers use the function.

### utils uses kernel (3)

- `cellaverage.py:solve`, `rank_independent` raise `cellaverage.py:Unknown`: the exception goes to utils/.
- `schemes/limiters.py:cone_interior` -> `_lin_vectors`: goes to utils/ with it.

### anything uses cli (7)

`if __name__ == "__main__": main()` at the bottom of `cellaverage.py`, `eno.py`, `limiter.py`,
`reconstruction.py`, `reconstruction_lean.py`, `claimkinds.py`, `variational.py`. Phase 2: the entry points move to
cli/; `python -m physverify.<name>` needs a shim or new names.

### Reported by the script and not real

`schemes/systems.py:_simplex` and `check_all` use a local name `run` that shadows the module's study function `run`.

### Also to untangle while moving

- Kernel code lives under `tools/`: `binding.py:bind`, `dimension.py:well_typed_errors`, `orbit.py:obligation`,
  `enclosure.py:replay` and `check_certificate`. `obligations.py` and `judge.py` import them, two of them lazily to
  break a cycle (`obligations.py` <-> `tools/orbit.py`, `tools/enclosure.py`). Moving the functions ends both.
- Cycles kept apart by lazy imports: `variational.py` <-> `kernel.py`; `schemes/limiters.py` <-> `linear.py`,
  `harten.py`; `schemes/checks.py` <-> `limiters.py`.
- Private names used across files, to be made public where they land: `defined._nf`; `cellaverage._dot`,
  `_point_solution`; `enclosure._box`; `variational._check_domain`, `_parse_domain`; `claims._POLARITY`;
  `limiters._candidates`, `_tvd_range`, `_advection`, `_step`; `systems._depth_certify`; `checks._linear`, `_solve`.
- `reconstruction_lean.py` imports `rat` from `schemes/lean_cert.py`, which loads the whole scheme layer: `rat`
  goes to a small Lean-text helper.
- io functions the kernel calls (the "narrow functions"): `expr.py:parse`; `lean_backend.py:check`, `check_batch`;
  `tools/enclosure.py:ieval`, `_box`, `_subset`, `_ivq`; the file loaders; `schemes/checks.py:_expr`, `pde_flux`,
  `numerical_flux`; `schemes/systems.py:read`; the `parse_spec` functions. `cellaverage.py:functional` (the
  cell-average functional, called by `limiter.py:avg_vec`) is mathematics inside a parser: move it to kernel/.
- Three exact simplex implementations (`schemes/exactlp.py`, `schemes/limiters.py:feasible`,
  `schemes/systems.py:_simplex`) and two polynomial arithmetics (`schemes/poly.py`, the `p_*` functions of
  `variational.py`) could be merged; not needed for the move.
- Dead code: `schemes/limiters.py:_coeffs`, `cellaverage.py:rank_independent` (no caller).

## The honest list

### Not classified with confidence

- `lean_backend.py:check_batch`. All theorems of a batch share one file. Tried in Lean
  (`tests/test_lean.py::test_a_proof_text_cannot_change_a_later_statement`; the pinned toolchain, Lean's own
  library only, the file as `check_batch` assembles it, compiled by `lean` without lake or Mathlib): a proof text
  can end its tactic block and go on with commands, and with the deny-list as it was, three kinds of command
  made Lean accept a later statement of the batch that is false as the judge wrote it: `macro_rules` (on a name
  or on `<=`), `infixl` with a priority, and `variable` (with `include`, or with an instance argument). The old
  pattern had `macro` and `infix` as whole words, which do not match `macro_rules` and `infixl`. `namespace` with
  `def` or `abbrev` compiled as well and proved `Evil.t2`; it was refused only because the axiom report then
  names `Evil.t2` and not `t2`. `def` with `open` or `export`, and a `def` at the root, were rejected by Lean as
  ambiguous. Our planners write no such text: of the 1,250 proof texts (503 distinct) they hand to `check` and
  `check_batch` over the 131 units of the stored Lean measurement, the claim files and the theory files, the old
  pattern and the new one refuse none (collected by recording the two functions). The deny-list now
  refuses the command words and the suffixed forms, and `tests/test_fast.py` checks that every attack text is
  refused before Lean is called. Still open: it is a deny-list, so it refuses what we tried. One file per
  theorem (as `papers/scheme-claims/measure_lean.py:Replay` already does for the stored measurement, whose
  counts therefore never depended on this) or an allow-list of tactic words would close the class. The single
  `check` has no later statement to change.
- `tools/enclosure.py:replay`: the regime is compared for state variables in the step boxes only. A regime
  declared on a parameter symbol is not tested on the trajectory path (`obligations.py:in_regime` is called for
  the law and orbit obligations only). Possibly REFUTED where OUT_OF_REGIME is right. Not checked on a file.
- `variational.py:_check_domain` for variational, update-map and kernel files: their statements carry no
  `DomainForm`, so Lean does not re-check that the domain atoms are continuous. Whether that matters depends on the
  discrete meaning theorems being pointwise; we did not open them for this.
- `variational.py:module_of`: picks the Lean module a statement is checked in. A wrong module most likely fails to
  compile; we did not check that no two modules define one name differently.
- `theory.py:_check_declared` as U: three paths traced (MALFORMED, UNKNOWN, UNKNOWN); an undeclared symbol with
  evidence of the same name was reasoned about, not traced.
- `schemes/bench.py:through`, `conjunction`, `_spec`, `_key`, `run` and `schemes/narrowing.py`: they decide the
  reading and sentence verdicts of the bench tables, not a verdict of the checker. T here; cli and U if the trust
  section covers checker verdicts only.
- `kernel_c.py`: T though no verdict reads it, because the claim about the compiled step rests on it.
- `eno.py:sup_ratio`, `fm_max`: T because the paper reports the number; no verdict reads it.
- `reconstruction.py:direct_error`: its docstring calls it the independent check of a witness; only
  `tests/test_reconstruction.py` calls it. Listed under services; it is a test oracle.
- `schemes/harten_class.py:replay_farkas`: written as a replay, called by `tests/test_harten_class.py` only. Do
  not cite it as the replay of a verdict. (`replay_counterexample` is on the verdict path now.)
- Self-checks kept in kernel though a fault in them can only withhold: `schemes/limiters.py:_agree`, `span`,
  `_solve_hyperplanes`, `lsubst`; `schemes/harten.py:_covers_line`. About 75 lines.
- Parsers that build semantic objects (`schemes/checks.py:update`, `schemes/systems.py:read`, the `parse_spec`
  functions, the class-condition parsers): the line between io/ and kernel/ is a choice. All are T either way.

### Done since the first count: the replay of refuting witnesses

`schemes/replay.py` (149 code lines; it imports nothing of the package) evaluates the expressions as the spec
writes them at the witness in `fractions.Fraction`, tests the claim's region and the violated relation, and
returns the numbers compared. A check builds its REFUTED row only after that; a witness the replay does not
confirm gives UNKNOWN with "witness not confirmed by replay: ...". Tested by breaking the searches
(`tests/test_replay.py`: a point outside the region, a point that does not violate, a wrong value), not proven.
On the committed specs no row changed (102 specs, every row and witness compared before and after). The second
step (the amplification form, the steady step) changed none either: the 80 spec files under `schemes/` and
`benchmark/` that load, every row and witness of `schemes.check` and of the three rewired checks called
directly; the only difference is the detail line of the one `von_neumann_small_cfl` refutation, which now says
which part was replayed. Outside the committed specs one verdict does change, and was wrong before: a stated
amplification factor that writes `abs` or `sqrt` (see the `schemes/identity.py` search row of the table).

| check | what the replay evaluates | what it does not cover |
|---|---|---|
| `consistency` (scalar and system) | F(q, q) and f(q) at the point; every coordinate non-zero; the stated domain. With no declared flux: the diagonal of the flux the update telescopes to, from the update on a few windows (`recovered_diagonal`) | that the update is in flux form (normal form) |
| `conservation` (scalar and system) | one periodic step of the update as written, the sum of the changes; lam != 0; the stated domain | |
| `entropy_stability` | Q = [psi] - [v] F from the flux and the entropy pair at (uL, uR, lam); lam > 0; the claimed bound on lam*abs(u) | that (eta, q) is an entropy pair (normal form) |
| `positivity`, `max_principle_linear` | nu in the claimed range; c_k(nu) as the update's response to unit data | that the update is linear (normal form) |
| `tvd_linear` | nu in the range; the box data stepped; TV before and after | |
| `monotonicity` (three-point) | both states in the CFL region lam*abs(f'(u)) <= c, lam > 0, the increment > 0, H at both | |
| `stated_identity` (three real forms) | LHS and RHS as written at the point; the stated domain; lam > 0 | |
| `stated_identity` (amplification form) | g(z, nu) as written at the complex rational point, in pairs of Fractions (`complex_value`: a square root or any other function in g is a failed replay); sum_k c_k z^k with the c_k from the update's response to unit data; nu non-zero and in the stated domain; z on the unit circle | that the update is linear (normal form). lam = nu/a > 0 is not asked, as before the replay |
| `hyperbolicity` | the discriminant from `expr.diff` of the flux, at the point; the stated domain | |
| `depth_positivity_exact` | h_j > 0, g > 0, lam > 0, lam*(abs(u_j) + sqrt(g h_j)) <= c with exact square roots, h_i^{n+1} <= 0 | |
| `tv_increase`, `max_principle_violation` | nu in the range, dt/dx > 0, one periodic step; the TV rise, the stencil range | |
| `ssp_violation`, `ssp_linear` | nu in [0, cfl]; one Runge-Kutta step from the update as written; the property on that step | |
| `von_neumann` | nu in the range, cos(theta) in [-1, 1], abs(g)^2 > 1 from the response to unit data | |
| `von_neumann_small_cfl` | the three spot values and z0 in [-1, 1] | "for every nu in (0, nu1]": the bound on the q_k of the normal form |
| `stationary_rh_violation`, `stationary_shock_rh_violation` | the update at every window and f at uL, uR, as written, at a few dt/dx; f'(uL) > f'(uR) | "at every dt/dx" (identities in the normal form); convexity (Bernstein) |
| `steady_nonentropy_step`, `steady_nonentropy_step_semidiscrete` | uL < uR; f'(uL) < f'(uR) from `expr.diff` of f as written; at dt/dx = 1/2 and 1 the update as written returns the centre value at each of the six five-cell windows of the step, resp. the numerical flux as written has one value at the five four-cell windows; the row's f and f' values | "at every dt/dx" (identities in the normal form); f'' >= 0 (by form, on the normal form); a pair where the update or the flux as written has no value is passed over |
| `monotone_class`, `limiter_class` | `harten_class.py:replay_counterexample`: the step and the total variations from the reported fields, the bounds, the range of nu | it shares its arithmetic with the generators |

Also done: `schemes/limiters.py:lower_dimensional` tests the sign of the multipliers; `cellaverage.py:_witness`
tests lo <= lam0 <= hi; `schemes/ssp.py:shu_osher_certificate` raises instead of asserting; the detail of
`ssp_coefficient` no longer names a class witness that is not attached.

### Trusted today, need not be

Each item names the replay or read-back that would make the code before it untrusted. None is done here.

Refutations whose witness is not replayed apart from the search:

- Not a point: `schemes/limiters.py:truncation_smooth_data` (the witness is polynomial data and a Laurent
  polynomial tau(dx) whose lowest coefficient is non-zero: a statement about all small dx; a replay could
  evaluate tau at a few dx from the update as written, which would check the cell and the substitution and not
  the order); `schemes/linear.py:truncation_order`; the universal parts named in the table above ("at every
  dt/dx" of the two stationary-jump checks and of the steady step, "for every nu in (0, nu1]" of
  `von_neumann_small_cfl`).
- `schemes/limiters.py:monotonicity_wide` REFUTED is already replayed by `_decreasing_pair` with the one
  evaluator (`replay.evaluate`), inside limiters.py; it does not go through `schemes/replay.py:decrease`.
- The top-level reconstruction track, search and evaluation in one function: `limiter.py:_search` (needs: the
  limiter evaluated a second way at the datum, and `_hyp_ok` apart from the search); `reconstruction.py:concrete_jet`
  (needs: the regime of the jet tested, f_1..f_ncp = 0 and the pivot non-zero, and the cleared numerator's
  coefficient evaluated from the formulas as written; `direct_error` is the oracle, used by tests only);
  `eno.py:zigzag_check` (already recomputes J and D with `eno_values`; needs the comparison apart from the family
  generator, and `fm_solve`'s "no solution" a certificate). `cellaverage.py` has its replay (`_witness`).
- `schemes/harten_class.py:monotone_class`, `limiter_class`: the replay recomputes with the generators' own
  step functions; a replay through `schemes/replay.py:step` on a flux expression would make them independent.

Certificates:

- `schemes/exactlp.py:farkas` returns through `replay` except when there are no conditions.
- `schemes/checks.py:certify_farkas`, `schemes/limiters.py:farkas_in_nu`: search and identity check in one
  function; a split would leave a few lines trusted.
- `eno.py:fm_solve`: its solution is replayed, its "no solution" is not, and that answer is what VERIFIED is made
  of and what drops a branch as empty. A Farkas certificate per infeasible system would make it untrusted.
- `schemes/ssp.py:coefficient` for `ssp_coefficient`: the upper end and the exactness of C rest on root isolation
  alone. `class_witness(K, hi)` is attached, may be None and is never required (the detail text now says which).
  Requiring a replayed witness would cover enclosures.
- Bernstein and Sturm decisions (`schemes/limiters.py:nonneg_in_nu`, `schemes/linear.py:_certify_box`,
  `schemes/univariate.py:nonneg_on` VERIFIED side, `schemes/harten.py:ranges`): no certificate a small checker
  could replay. Lean replays some of them when run.
- The sign-cell cover (`schemes/limiters.py:_cells`, `schemes/harten.py:_cells`,
  `schemes/systems.py:_depth_cells`): `schemes/lean_cert.py:_tvd_goals`, `_monotone_goals`, `_depth_goals`
  re-derive the cells with the same code, so a lost cell is lost in the Lean statement too. Only
  `harten_obligations`, which states TVD itself, does not depend on the cells.

Verdicts that stay Python when Lean does not replay:

- `consistent_order_p`, `exact_order_p` (`variational.py:truncation`, `order_verdict`, the `p_*` arithmetic):
  never replayed.
- `update_conserves_order_p` without a replay, and then `kernel.py:compose` (its docstring says "a cross-check
  only"; the order verdict of a kernel file is computed from it) and `variational.py:compose_steps`.
- ENO, cell-average and scaling-limiter verdicts: the checkers call Lean for none of them. The ENO sign property
  has a class theorem in `lean/PhysVerify/Recon.lean` (`eno_sign_meaning`, orders 1 to 3) that is proved once and
  is not tied to a run of `eno.py`; that the Lean definitions and `eno.py:eno_values` agree is tested on random
  rational data (`tests/test_eno_lean_defs.py`), not proven.
- `ssp_class_preserves`: no Lean class statement.

Parsing and statement text:

- The only read-back is `schemes/lean_readback.py`, for the head of the positivity statement (range, speed,
  `lam > 0`, negation, predicate), called by `schemes/lean_cert.py:certify`. It does not read the update. No other
  statement family has one: not conservation, consistency, the TVD head, the class conditions, the
  reconstruction statements, nor any statement of the derivation, conserved, variational and theory layers.
- `expr.py:parse` and `to_lean` and every file loader are trusted with no read-back. Printing the parsed
  expressions in each claim line would make the reader the read-back.
- `schemes/lean_cert.py:class_layout` reads the class conditions with the check's own `parse_condition`.
- `registry.py:z_value`: floating point; an exact bound on the normal tail checked in the kernel would make it a
  search.
- `expr.py:diff` and `simplify` inside `tools/enclosure.py:System` (the second derivative of the replay).
- `lean_backend.py`: Lean's answer is read from its text output with regular expressions.

### Printed next to a verdict and checked by nothing

- `core.py:Candidate.note`: planner text printed in the detail line of a REFUTED finding after "Lean kernel
  accepted".
- The `dims` column of `claims.py:main`: from `dims_ok` in Python; a REFUTED derivation statement has no
  dimension conjunct.
- `derivation.py:ASSUMPTIONS` (the literal-serialization assumption) is defined and read nowhere: derivation,
  conserved and variational verdicts print no assumption line for it.
- `eno.py:zigzag_limit`: the stencils in a REFUTED witness and the bound in the UNKNOWN reason.
- `variational.py:on_the_domain`: the list of denominators in the assumption line comes from `defined.py` and is
  not checked for completeness (T, listed here because it is easy to miss).
- `tools/binding.py:bind` silently drops an evidence quantity whose dimension differs from the symbol's; the
  assumption line does not say which quantities were bound.

## Move list for phase 2

SPLIT marks a file that goes to more than one place; the table above says which function goes where. New names are
proposals.

| old path | new path |
|---|---|
| `__main__.py` | `cli/theory.py` (a shim keeps `python -m physverify`) |
| `core.py` | `domain/core.py` |
| `theory.py` SPLIT | `domain/theory.py` (types), `io/theory_files.py` (loaders) |
| `registry.py` SPLIT | `kernel/statistical.py` (`z_value`, `compile_evidence`, `load`), `io/evidence_files.py` (`family_size`) |
| `obligations.py` | `kernel/obligations.py` |
| `judge.py` | `kernel/judge.py` |
| `planner.py` | `services/planner.py` |
| `lean_backend.py` | `io/lean_backend.py` (`ROOT` is computed from `__file__`) |
| `lean_terms.py` | `kernel/lean_terms.py` |
| `units.py` | `domain/units.py` |
| `expr.py` SPLIT | `domain/expr.py` (tree, `diff`, `simplify`, `substitute`, `to_str`), `io/expr_parse.py` (parser), `kernel/lean_terms.py` (`to_lean`). Or whole to `domain/expr.py`: no rule broken, 30 importers spared |
| `defined.py` | `utils/defined.py` |
| `claimkinds.py` SPLIT | `domain/claimkinds.py` (`KINDS`, `require`), `cli/claimkinds.py` (README table) |
| `claims.py` | `cli/claims.py` |
| `derivation.py` SPLIT | `domain/derivation.py` (`Claim`, `Result`, texts), `io/claim_files.py` (`load_claim`, `_discontinuous`), `kernel/derivation.py` (statement, `judge`), `services/witness.py` (`find_witness`, `lean_point`, `witness_proof`, `dims_ok`) |
| `conserved.py` SPLIT | `domain/derivation.py`, `io/claim_files.py`, `kernel/conserved.py`, `services/witness.py` |
| `variational.py` SPLIT | `domain/variational.py` (types, texts), `io/claim_files.py` (loaders), `utils/laurent.py` (`p_*`, `to_poly`), `kernel/variational.py` (statements, judges, `guarantee`, `compose_steps`), `kernel/order.py` (the exact order decision), `services/variational.py` (`to_ratfn`, `update_defect`, `is_polynomial`), `services/witness.py` (`judge_prefix`, `dims_ok`), `cli/variational.py` (`main`) |
| `kernel.py` SPLIT | `domain/` (the `Kernel` record), `kernel/straightline.py` (statement writers, `compose`), `io/claim_files.py` (`load_kernel`), `services/kernel.py` (`qvalue`, `run`), `io/kernel_c.py` (`fvalue`, `run_float`) |
| `kernel_c.py` | `io/kernel_c.py` |
| `cellaverage.py` SPLIT | `kernel/cellaverage.py`, `utils/linsolve.py` (`solve`, `_dot`, `_point_solution`), `io/specs.py` (`parse_spec` and its helpers; `functional` to kernel), `cli/cellaverage.py` |
| `eno.py` SPLIT | `kernel/eno.py`, `utils/fourier_motzkin.py`, `services/eno_witness.py` (`zigzag`, `zigzag_limit`), `io/specs.py`, `cli/eno.py` |
| `limiter.py` SPLIT | `kernel/limiter.py`, `services/limiter_candidates.py`, `io/specs.py`, `cli/limiter.py` |
| `reconstruction.py` SPLIT | `kernel/reconstruction.py`, `utils/jetseries.py`, `io/specs.py`, `cli/reconstruction.py`; `direct_error` to `tests/` |
| `reconstruction_lean.py` SPLIT | `kernel/reconstruction_lean.py`, `cli/reconstruction_lean.py` (`main`) |
| `reconstruction_planner.py` | `services/reconstruction_planner.py` |
| `schemes/__init__.py` SPLIT | `kernel/schemes/run.py` (`check`, `_rows`, the partial-domain policy), `kernel/schemes/render.py`, `io/specs.py` (`load`). `physverify.schemes.check`, `load`, `render`, `failed` are imported by `benchmark/` and `papers/` scripts |
| `schemes/__main__.py` | `cli/schemes.py` |
| `schemes/bench.py` SPLIT | `cli/bench.py`, `kernel/readings.py` (`through`, `conjunction`) |
| `schemes/narrowing.py` | `kernel/readings.py` |
| `schemes/claims.py` | `kernel/schemes/claims.py` |
| `schemes/checks.py` SPLIT | `domain/rows.py` (`result`, status strings, labels), `io/specs.py` (`_expr`, `pde_flux`, `numerical_flux`), `utils/linsolve.py` (`_solve`), `kernel/schemes/checks.py` |
| `schemes/fixedjump.py`, `identity.py`, `shockspeed.py` | `kernel/schemes/` |
| `schemes/convergence.py` SPLIT | `services/studies/convergence.py`; status strings to `domain/rows.py` |
| `schemes/entropy.py`, `shock.py` | `services/studies/` |
| `schemes/poly.py`, `univariate.py`, `exactlp.py` | `utils/` |
| `schemes/limiters.py` SPLIT | `kernel/schemes/cells.py` (the sign cells), `kernel/schemes/limiters.py`, `utils/simplex.py` (`feasible`, `_interior`, `cone_interior`), `services/candidates.py` (with `_step`, `total_variation`, the two searches), `services/describe.py` (labels) |
| `schemes/replay.py` | `kernel/schemes/replay.py` |
| `schemes/harten.py` | `kernel/schemes/harten.py`; `_lam1` to `services/lean_planner.py` |
| `schemes/linear.py` | `kernel/schemes/linear.py`; `_sample_nus` to services or inlined |
| `schemes/systems.py` SPLIT | `io/specs.py` (`read`), `kernel/schemes/systems.py`, `utils/simplex.py` (`_simplex`), `services/studies/riemann.py` |
| `schemes/harten_class.py` SPLIT | `kernel/schemes/harten_class.py`; optionally the four proposers to services |
| `schemes/ssp.py` SPLIT | `kernel/schemes/ssp.py`, `services/ssp_witness.py` (`class_witness`, `_push_to_new_step`, `butcher_stages`), `utils/rationals.py` |
| `schemes/ssp_class.py` | `kernel/schemes/ssp_class.py`; optionally `_pool` to services |
| `schemes/lean_cert.py` | `kernel/schemes/lean_cert.py` (the five planner defaults removed) |
| `schemes/lean_readback.py` | `kernel/schemes/lean_readback.py` |
| `schemes/lean_planner.py` | `services/lean_planner.py` |
| `tools/algebra.py`, `conserved.py`, `eulerlagrange.py`, `kernel.py`, `variational.py` | `services/` |
| `tools/binding.py` | `kernel/binding.py` |
| `tools/dimension.py` SPLIT | `kernel/contract.py` (`well_typed_errors`), `services/dimension.py` (`propose`) |
| `tools/enclosure.py` SPLIT | `io/intervals.py` (`ieval`, `_pad`, `_box`, `ASSUMED`, `IV_TESTED`), `kernel/enclosure.py` (`System`, `replay`, `obligation`, `check_certificate`), `services/enclosure.py` (`_search`, `propose`) |
| `tools/orbit.py` SPLIT | `kernel/orbit.py` (`_orbit_spec`, `obligation`), `services/orbit.py` |

### What the move touches outside the package

- `papers/scheme-claims/measure_lean.py:KEY_PATHS` names `lean`, `physverify/lean_backend.py`,
  `physverify/schemes`, `physverify/tools`, `physverify/variational.py`, `physverify/kernel.py`,
  `physverify/expr.py`, `physverify/derivation.py`, `physverify/reconstruction.py`,
  `physverify/reconstruction_lean.py`, `physverify/reconstruction_planner.py`. Every path but `lean` moves, so the
  tuple must be rewritten, and after the move no stored key matches HEAD. A store can be carried forward
  (`carry --from OLD`) as long as every theorem file HEAD writes has the same text as before: phase 2 must not
  change a statement, a proof or a theorem name, and the carry is the test of that.
- `tools/measure_conserved.py:KEY_PATHS` names `physverify/lean_backend.py`, `claims.py`, `conserved.py`,
  `derivation.py`, `expr.py`, `lean_terms.py`, `theory.py`, `units.py`, `physverify/tools`: the same, and
  `tests/test_conserved_receipt.py` checks the receipt's key against the code.
- `papers/scheme-claims/paper_numbers.py` reads `physverify/schemes/lean_planner.py` from git by that path, and
  imports `physverify.schemes` (`bench`, `check`, `checks`, `fixedjump`, `limiters`, `linear`, `load`, `poly`,
  `claims`, `lean_cert`), `lean_backend`, `claimkinds`, `reconstruction`, `tools.enclosure`.
- `tools/mutate.py:TARGETS` lists `physverify/schemes/*.py` and four top-level files by path; its sample is tied
  to a fixed commit, so only a new sample needs the new paths.
- `python -m physverify`, `physverify.schemes`, `.schemes.bench`, `.claims`, `.variational`, `.claimkinds`,
  `.eno`, `.cellaverage`, `.limiter`, `.reconstruction`, `.reconstruction_lean`: used in the README, the CI
  workflow's tests and the benchmark runners.
- Paths computed from `__file__`: `lean_backend.ROOT`, `registry.DATA`, `claimkinds.README`, the `BENCH`
  constants.
- 57 of the test files name package modules by their present paths.

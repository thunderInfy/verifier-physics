# Polarity-label audit (OPEN 36)

**Verdict: no committed label is wrong.** Every record in this repository labelled MISMATCH with direction
`polarity` (24 records, all of them the two C3 control mutants N1 and N3, rerun in six control sets at N and 2N) pairs
a statement with its literal negation: F is `¬ (R)` or R is `¬ (F)`, character for character. Such a pair is
non-equivalent by logic, and Lean checks that (`Polarity.lean`, below). No scored writer run (pilot 1, its rev-9
rescore, pilot 2) and no dry run has a polarity MISMATCH, and no paper under `papers/` cites any of the 24 records.
The defect is real, though: the code path gives the label with no certificate, and it fires on equivalent pairs
(`demo.py`, below). It has just never fired on a committed pair that was equivalent.

- Commit audited: main `4c3b0b7527b95453c8291a4e9a4d789a7f744a02` (this branch's base). Harness tree at that commit
  (`git rev-parse HEAD:research/next-paper/fresh-writer/harness`): `fe646385...`, the frozen rev-9 tree (`OPEN.md`, signing of revision 9).
- Counts: **1 code path of kind (a)** (`equiv.py`), **0 affected records** (24 polarity records, every one correct).
- Scripts in this folder rerun every step: `scan.py`, `equiv_counts.py`, `verify.py`, `demo.py`, `Polarity.lean`.
  No harness file was changed.

## The defect, in the code

- `research/next-paper/fresh-writer/harness/equiv.py:189-191`: `if fs.neg != rs.neg: p["step2"] = ("polarity", ...)`
  and return. The check runs before the alignment error is looked at (`:192-194`), so it fires whatever the two bodies
  are. The plan then holds only `elab`, `fnf`, `rnf`: no inclusion, no witness, no `¬ (F ↔ R)`.
- `equiv.py:470-471`: `base_outcome` returns MISMATCH, direction `polarity`, once `elab`, `fnf` and `rnf` are proved
  (`nf_label`, `:388-404`, comes first). Every other MISMATCH direction needs a Lean-accepted witness (`:472-479`
  quantifier pair; `:492-519` domain and term witnesses).
- `structure.py:150-160` (`literal`) decides `neg` by syntax: leading `¬` signs are counted, and `a < b` / `a ≠ b` are
  read as `¬ (b ≤ a)` / `¬ (a = b)`, but `<` is flipped only when both sides are arithmetic (`leanterm.is_arith`,
  `leanterm.py:351-361`, which does not count a bare identifier). `structure.py:172-177` turns an outer `¬ ∀` into
  `∃ ... ¬`. Nothing reads a `¬` inside a body (`¬ (A ∨ B)` against `¬ A ∧ ¬ B`, `¬ ∀ w` against `∃ w, ¬`).
- `PREREG-S.md:738-743` states the rule and argues it with the body B **uninterpreted**: if F is B and R is `¬ B` (or
  the reverse), they are not equivalent. That argument needs the same B on both sides, and the harness never checks
  it. It compares the `neg` flags before it compares the bodies.

`demo.py` (no Lean run; the Lean answers are simulated as "all proved", so the table shows the label the harness gives
once `elab`, `fnf` and `rnf` pass. I did not run them in Lean for these texts. Each text is already close to its own
normal form, so I expect them to pass, but that is not tested):

| pair | F | R | label |
|---|---|---|---|
| the brief's example | `∀ x : ℝ, 0 ≤ x → ¬ (x < 0)` | `∀ x : ℝ, 0 ≤ x → 0 ≤ x` | MISMATCH polarity |
| de Morgan | `∀ x : ℝ, 0 ≤ x → ¬ (x < 0 ∨ x + 1 < 0)` | `∀ x : ℝ, 0 ≤ x → (0 ≤ x ∧ 0 ≤ x + 1)` | MISMATCH polarity |
| control (same text) | `∀ x : ℝ, 0 ≤ x → ¬ (x < 0)` | the same | MATCH |

Both pairs are equivalent (pointwise, by `not_lt` / `not_or`). The first is the brief's own example. It fires because
`x` is a bare identifier, so `x < 0` is not flipped and F's literal keeps its `¬`.

## Step 1: every code path, classified

**(a) labels two statements non-equivalent on polarity alone**

| file:line | what | since |
|---|---|---|
| `research/next-paper/fresh-writer/harness/equiv.py:189-191`, `:470-471` | the defect above | harness v2 (`52bf880e`); kept through v3, v3b, v3c and rev 9 |

Before v2 (harness v1, `be490eea` to `b062b912`, the `dryrun/` outputs), a polarity difference made the split fail
and the unit was STRUCTURE_DIFFERS (`NOTES.md:139-141`). That routes the unit to the reads and is no non-equivalence
label. None of the `dryrun/*_equiv*.json` MISMATCH records (`fresh_weaker` / `fresh_stronger`) has a polarity or
negation detail (`scan.py`).

**Consumers and fixtures of (a)** (they copy no logic, they pass the label on or test it):

- `harness/score.py:324-332` (`source_of`) files a polarity MISMATCH under source "(a) the Lean obligations". That is
  loose wording: the label rests on `fnf`/`rnf` plus a Python comparison of flags. It affects no record, because no
  scored run has a polarity MISMATCH. Worth fixing in the next tree.
- `harness/c3.py:151-156` writes the two expected rows N1 (`¬ (R)`) and N3 (R without its `¬`), labelled MISMATCH
  polarity by hand before any run.
- `harness/test_harness.py:661-664` (`¬ (` + u13's reference + `)`) and `:958-977` (an un-negated swap of a negated
  reference): synthetic tests. In the first, F is the literal negation of R. In the second, F is B' against R =
  `¬ B`, where B' is B with `uL uR` swapped in one `∀` block, so B' ↔ B by `forall_comm` and the pair is still not
  equivalent. These are tests, not published labels.

**(c) compares a negation flag but gives no non-equivalence label**

- `physverify/schemes/lean_readback.py:79`, `:116-125`: reads a positivity statement's outer `¬ (...)` and compares
  it with the spec's verdict. On a disagreement, `lean_cert.certify` (`lean_cert.py:550`) only withholds the "proven
  (Lean)" upgrade (`docs/TRUST.md:364`: "a wrong 'disagrees' only withholds"). The parser accepts one exact template shape, so
  `negated` is the literal outer `¬`. No committed output carries its disagreement string (`statement read-back
  disagrees` appears only in `tests/test_lean_readback.py`). Arm S dropped it as step (c) (`OPEN.md` item 9).

**(b) "polarity" or "MISMATCH" in another sense**

| file:line | meaning |
|---|---|
| `physverify/schemes/claims.py:364-395`, `:442-480` | `_POLARITY`: what one check result says about a claim (verified / refuted / unknown) through its relation; no two statements are compared |
| `physverify/schemes/narrowing.py:5`, `:78-81` | the narrowing rule: a narrowed reading's verdict mapped through the same table |
| `physverify/variational.py:922`, `physverify/tools/variational.py:525` | a certificate "of the same polarity" as the verdict (VERIFIED / REFUTED) |
| `physverify/claimkinds.py:7`, `physverify/claimkinds_readme.py:88`, `:134` | the relation table's columns |
| `benchmark/reading_schema.py:85`, `:116`, `:158`, `:422-442` | `polarity` as a field of a structured reading (positive / negative), validated and used in a sort key |
| `benchmark/reading_layer_b.py:64`, `:278`; `benchmark/crossfamily/frozen/reading_layer_b_*.py` | a negative reading exchanges the checker's VERIFIED and REFUTED (the verdict on P read as one on `¬ P`) |
| `benchmark/run_later.py`, `benchmark/later_readings/carry_rule_doc.py` | the same exchange, as data (`CARRY_RULE.md`) |
| `benchmark/tally.py:16`, `:231`; `benchmark/outside_v3/run_v3.py:8`, `:50`, `:221`, `:870`; `papers/scheme-claims/paper_numbers.py:1242` | "the narrowing polarity rule" (rule 5) |
| `benchmark/p2_baseline/translator.py:71`, `:904-1031` | the rule-based reader sets a reading's `polarity` from a negation cue in the sentence |
| `benchmark/p2_baseline/freeze_run.py:36-37`, `:160-179`; `eval_score.py:61` | field-by-field diff of a baseline reading against a key reading (polarity is one field); display |
| `benchmark/policy_dev/posthoc_*.py` | polarity in the round-1 sort key of readings |
| `benchmark/published/build.py`, `build_1b_fv.py`, `build_1b_ssp.py`, `score.py:252`, `:269` | a source sentence annotated `asserted` / `negated`; the expected checker verdict follows from it, and agreement rests on the checker's own verdict |
| `research/next-paper/fresh-writer/harness/structure.py:1`, `:108-114` | the split that feeds (a) (its `neg` flag and `PolarityError`); it labels nothing itself |
| `research/next-paper/g1enc-referee/arm-10ii/build_10ii.py:398-403` | cuts a statement into displayed pieces ("negation of") |
| `research/next-paper/fresh-writer/runs/pilot2/tools/sqrt_watch.py:59-70` | strips `¬`, binders and hypotheses to count equation leaves |
| `benchmark/claims_r5/verdict_r5.py` (TABLEAU-/CONTRACT-MISMATCH), `benchmark/claims_r7/g1_member/probe_g1_r7.py:86`, `benchmark/ikraw/expected_oracle.py:535-559`, `benchmark/adapters_r5/make_adapter_inputs.py:376`, `benchmark/stepmap/harvest_r4.py:292`, `benchmark/artifact_harvest/loader_v2_r56.py:114`, `secondmethod/secondmethod_rk.py:1840`, `benchmark/ec_s4/run/run13.py:121` | "MISMATCH" for a tableau, contract, oracle entry, tree hash, pin or clone; nothing about negation |
| `benchmark/sign_cover/referee/depth-all-n-statements-review.manifest.json` | a referee prompt asking for MATCH / MISMATCH: a model's own verdict vocabulary, no code path |

One borderline note on (b), the reading-agreement scores (`benchmark/policy_dev/`, `benchmark/crossfamily/`,
`benchmark/later_readings/`, and `freeze_run.claim_diff`). These count a `polarity` field difference between two
readers as a disagreement. They compare canonical readings, not formal statements, and the canonical form is fixed by
rule: negation is pushed inward (`READING_POLICY.md` rule 1.2), and no claim kind states a denial
(`CARRY_RULE.md:103`), so the same claim has one polarity. One pair of forms could still say the same thing:
`at_least p` with negative polarity, and `at_most p-1` with positive polarity. `READING_POLICY.md:704` fixes the
first for "not p-th order", so the agreement score would count the second as a policy disagreement, which is what it
measures. These scores make no equivalence claim and expect no Lean certificate, so they are not (a). I did not check
them record by record. For the P2 baseline probe, the key has no negative-polarity claim and all 7 baseline claims are
positive, so no probe adjudication (`freeze/probe_adjudication.md`) can rest on polarity.

## Step 2: every committed artifact of (a)

`scan.py` walks every tracked JSON (3598 files) and finds 32 records with direction `polarity`, and no MISMATCH
anywhere whose detail mentions a negation:

| file (each at N and 2N: `c3_equiv.json`, `c3_equiv_2N.json`) | harness | records |
|---|---|---|
| `research/next-paper/fresh-writer/harness/controls/` | v2 | N1, N3 |
| `research/next-paper/fresh-writer/harness/controls-v3/` | v3 | N1, N3 |
| `research/next-paper/fresh-writer/harness/controls-v3b/` | v3b | N1, N3 |
| `research/next-paper/fresh-writer/harness/controls-v3c/` | v3c | N1, N3 |
| `research/next-paper/fresh-writer/signing/controls/` | v3c (signing of revision 8) | N1, N3 |
| `research/next-paper/fresh-writer/signing-rev9/controls/` | rev 9 (signing of revision 9) | N1, N3 |

That makes 24 harness records. The other 8 are the hand-written expected rows in `harness/controls*/c3_expected.json`
(4 files x N1, N3). The same two labels are copied into `harness/controls*/COMPARE.md` (4 files, rows "N1 polarity
flipped" / "N3 leading ¬ dropped") and into the C3 table of `PREREG-S.md:1172-1174`.

`equiv_counts.py` lists all 89 tracked equiv-shaped outputs. MISMATCH directions over all of them: weaker 408, terms
differ 94, incomparable 12, polarity 24, quantifier 12, and v1's fresh_weaker 192 / fresh_stronger 260. The scored
writer runs have no polarity MISMATCH:

| run | file | MISMATCH |
|---|---|---|
| pilot 1 (s1) | `runs/pilot/writer/s1/equiv*.json` | 1, terms differ (a Lean-accepted term witness) |
| pilot 1, rev-9 rescore | `runs/pilot/rescored-rev9/writer/s1/equiv*.json` | none |
| pilot 1 diagnostic | `runs/pilot/diagnostic/harness_on_normalized*.json` | none |
| pilot 2 (s2) | `runs/pilot2/writer/s2/equiv*.json` | none |

`score.json` / `score.md` of both pilots and `GO-NO-GO.md` therefore hold no polarity label.

## Step 3: is each label right?

There are two distinct mutants, each rerun 12 times. `verify.py` finds, for each of the 24 records, the statements file
and references file the run used (by the `inputs.statements_sha256` / `inputs.refs_sha256` the output records,
matched against every committed version of those files), and compares the texts:

| record | reference (key, verdict) | statements / references used | relation | label |
|---|---|---|---|---|
| N1 polarity flipped (conservation) | `schemes/advection-lax-friedrichs.json #1`, VERIFIED | v2: `controls/c3_statements.json` at `194805c8`, refs at `ba51ad86`; v3: `controls-v3/` at `ed113100`, refs at `6136d177`; v3b, v3c, signing, signing-rev9: `controls-v3b/c3_statements.json` at `92546667` (v3c's file has the same bytes), refs at `6136d177` | F = `¬ (` R `)` in all 12 | stands |
| N3 leading ¬ dropped (refutation) | `benchmark/outside ["upwind-advection.json", {"claims": {"positive_cfl": ["0", "2"]}}] #0`, REFUTED | the same | R = `¬ (` F `)` in all 12 | stands |

The texts, as the v3c/rev-9 runs used them:

- N1. R: `∀ (lam : ℝ), 0 < lam → PhysVerify.Scheme.Conserves (fun q : Fin 1 → ℝ => True) (fun qm2 qm1 q0 qp1 qp2 :
  Fin 1 → ℝ => ((q0 0) - (lam * (((((1 : ℝ) * ((q0 0) + (qp1 0))) / (2 : ℝ)) - (((qp1 0) - (q0 0)) / ((2 : ℝ) *
  lam))) - ((((1 : ℝ) * ((qm1 0) + (q0 0))) / (2 : ℝ)) - (((q0 0) - (qm1 0)) / ((2 : ℝ) * lam)))))) - q0 0)`. F: `¬ (`
  that `)`.
- N3. F: `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (2 : ℝ) → PhysVerify.Scheme.NonnegComb (fun w :
  Fin 5 → ℝ => ((w 2) - (lam * (((1 : ℝ) * (w 2)) - ((1 : ℝ) * (w 1))))))`. R: `¬ (` that `)`.

How it was decided. The texts are related by the literal wrapper `¬ ( ... )`, so F and R are B and `¬ B` with B the
same Lean term, and the label rests on `¬ ((¬ B) ↔ B)`, a propositional theorem.
`Polarity.lean` proves both shapes, `n1_shape (R : Prop) : ¬ ((¬ R) ↔ R)` and `n3_shape (F : Prop) : ¬ (F ↔ (¬ F))`,
and `#print axioms` reports that neither depends on any axiom (Lean 4.30.0-rc1, the toolchain `lean/lean-toolchain`
pins; core only, no Mathlib). Instantiating them at the actual statements needs only that both elaborate as
propositions. Every one of the 24 records has `elab: true`, and the v3-and-later ones also `rnf: true`. So each
label stands, and no statement-level Lean run was needed.

The v2 records (`harness/controls/`) have no `normal_form` field, because v2 stated no `fnf`/`rnf`. Their texts are
still literal negations of each other (checked above), so the same argument holds.

## Step 4: papers

No paper under `papers/` cites any of the records, or arm S at all. `git grep` for `MISMATCH`, `fresh-writer`,
`N1 polarity`, `N3 leading`, `advection-lax-friedrichs.json #1` under `papers/` finds nothing. The hits for
"polarity" in `papers/` are all sense (b): the relation table's polarity (`scheme-claims/main.tex:1499`,
`workshop-exact-checker-supplement/main.tex:385`), the reading field (`scheme-claims/policy_reading_table.tex:9`) and
the narrowing rule (`paper_numbers.py:1242`, the `prose_invariants_*` change logs). `papers/sclit-2027` cites
`research/next-paper/domain-census.md` and `independent-target.md`, which are not equiv outputs.

## What this audit does not cover

- Labels not committed (runs in `state/` or `/tmp` that never reached main).
- The reading-agreement scores, record by record (see the note under (b)).
- The fix itself. What we propose for the next harness tree (rev 9 stays frozen): a polarity MISMATCH only with a
  certificate. Either align the two bodies first and prove `B_fresh ↔ B_ref` by the EQ battery (then F is `¬ R` up to
  that, and `¬ (F ↔ R)` follows), or state `¬ (F ↔ R)` in Lean with a witness point. Otherwise UNDECIDED, to the
  reads. Also reword `score.source_of` so that it no longer files polarity under "the Lean obligations".

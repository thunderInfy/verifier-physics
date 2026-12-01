# Coverage bins of set 4: the claims layer B gives no kind

Unit: one claim (one entry of `items[].claims[]` in `benchmark/later_readings/readings_v4_r{1,2}.json`) that the
layer-B copy gives no kind. Typed claims are not binned. Each reader's claims are binned separately (r1: 125,
r2: 130).

Inputs to a binner (clean room, identical files and title for both): `benchmark/later_readings/view_v4.jsonl`
(sentence + scheme text), `benchmark/later_readings/readings_v4_r{1,2}.json`,
`benchmark/later_readings/layer_b_v4_r{1,2}.json`, `docs/claim-kinds.md`, `docs/spec-format.md`,
`docs/reconstruction-spec-format.md`, `docs/systems.md`. Nothing else: no
verdicts, no specs, no code, no FAULTS, no paper.

Decision rule: apply the questions in this order; the first YES is the bin. One bin per claim, plus a one-line
reason that names the doc section (or kind name) the decision rests on.

- Q1. **K: existing kind.** Is there a kind in `docs/claim-kinds.md` whose gloss AND quantifier state this claim (same
  property, same scope instance/class, in either direction (see sub-reason direction); parameters the sentence fixes map to keys that
  `docs/spec-format.md` section 3 lists)? -> bin K (a mapping gap, not a coverage gap). Name the kind. Sub-reason: no_row (the kind fits as stated,
  layer B has no row for it) | direction (the kind exists, the claim is its necessary or equivalent direction) |
  existential (an existential form of the kind that layer B does not map).
- Q2. **X: not checkable as stated.** Does the claim, as read, lack a definite mathematical content: a
  qualitative or comparative judgement ("robust", "accurate", "efficient", "better than"), cost/performance,
  attribution or history, or a property whose defining parameters the sentence and scheme text leave unfixed
  and that no reading convention fixes? -> bin X. Sub-reason: qualitative | comparative | cost | history |
  underdetermined. An underdetermined claim counts as X only if the reason NAMES the parameter left
  unfixed; otherwise it goes on to Q3.
- Q3. **F: new kind inside the current fragment.** Can the claim be stated over objects `docs/spec-format.md` can
  already write (section 1 object types: 1D scalar scheme or system update on a finite stencil, a class by
  polynomial/linear conditions on finitely many parameters, an explicit RK method, a reconstruction or limiter
  on polynomials of bounded degree) with the expression language of section 2, quantified over finitely many
  real variables (states, lam/nu, theta, class params)? -> bin F. Only a new claim key and kind would be needed.
- Q4. **L: needs a new layer.** Otherwise: the claim quantifies over objects the spec format cannot write
  (solutions or limits of the PDE beyond the kinds already listed, more than one space dimension, implicit or
  unbounded-step time integration, unbounded stencils, function spaces, nonlinear systems in general,
  probability). -> bin L. Sub-reason: which object is missing (one phrase).

Ties: if a binner hesitates between F and L, it picks L and writes "F?" in the reason (conservative: does not
inflate the engineering-gap count). Between K and F: K only if a named kind fits without changing its quantifier.

Report (next to the table): per reader, counts per bin, with F, F? (the L claims marked 'F?') and L reported
separately so that F to F + F? is an honest range for the engineering gap; K by sub-reason; per binner pair, raw agreement and Cohen's kappa on the
four bins; the disagreements listed by claim id. Table headline uses each binner's own counts side by side, no
adjudication. Agreement between readers' claims is not computed (claims don't align one-to-one).

Not claimed: that bin F claims would verify, or that a bin L layer is feasible. Bins are about the claim as
read, not about our roadmap.

No prediction of the proportions was recorded before binning.

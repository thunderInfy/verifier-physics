# Spec writer brief

You are a spec writer. A reader has read a list of printed sentences into a fixed form, and a lookup table has
given each of the reader's claims a claim kind, or none. For each claim with a kind you write one specification
(a spec) in the formal language of a checker, or one reason code, and you record how the spec relates to the
sentence. You write one file. You work alone and only inside your working folder.

You cannot run the checker: no code of it is in your folder. You change no reading and no claim kind.

## What is in your working folder

Under `benchmark/later_readings/`, three files, each named by the start of its name:

- `view_....jsonl`: the items, one JSON object per line, with the fields `id`, `sentence`, `scheme`,
  `hypotheses`, `location`.
- `readings_....json`: the reader's file. `items` holds, per item, either `claims` (a list; a claim's index in
  it counts from 0) or a `reason` (the item has no claim: you write nothing for it). The name of the file ends
  in `_r1.json` or `_r2.json`: that is your reader, `r1` or `r2`.
- `layer_b_....json`: a copy of the reader's file in which every claim carries `layer_b`, the entry of the
  lookup table: `kind` (a claim kind, or `class_kind_missing` / `claim-kind-missing`: no kind), `negated`,
  `params` (parameters of the kind copied from the claim) and `rule`.

And the documents:

- `docs/spec-format.md`: the format of a scheme spec and of a class spec.
- `docs/reconstruction-spec-format.md`: the format of a reconstruction spec.
- `docs/claim-kinds.md`: what each claim kind states.
- `docs/systems.md`: the checks of a system.
- `schemes/`: example specs of textbook schemes.

Besides this brief, nothing else is given to you. A link in a document to a page that is not in your folder is
to be left alone.

## What to do

1. Read the two format documents and `docs/claim-kinds.md` in full before you read any item.
2. Go through the claims of `layer_b_....json` in the order of the file. Read every field of the item in the
   view, to its end.
3. For every claim whose `layer_b.kind` is a claim kind, write exactly one entry: a spec, or a reason code. A
   claim without a kind gets no entry. An item with a `reason` in place of claims gets no entry.
4. Write one file, `specs.json`, at the top of your working folder, in the shape below.
5. When `specs.json` is final, stop. Only that file is collected. Scratch files of your own may be written
   inside your working folder.

## The file

```json
{"reader": "r1",
 "readings_sha256": "<sha256sum of the readings_... file>",
 "entries": [
  {"id": "<item id>", "claim": 0, "kind": "<layer_b.kind of that claim>", "spec": "<a key of specs>",
   "cfl_with_hypotheses": "<a value of the cfl slot>",
   "relations": {
    "alone": {"scheme": "...", "cfl": "...", "params": "...", "data": "...", "spec_cfl": "...", "text": "..."},
    "with_hypotheses": {"scheme": "...", "cfl": "...", "params": "...", "data": "...", "spec_cfl": "...", "text": "..."}}},
  {"id": "<item id>", "claim": 1, "kind": "<layer_b.kind of that claim>", "reason": "no-formula-in-item"}],
 "specs": {"<name>": {}},
 "document_gaps": []}
```

- `reader` is `r1` or `r2`, from the name of the reader's file.
- An entry with a spec has the keys `id`, `claim`, `kind`, `spec`, `relations`, `cfl_with_hypotheses`, and
  optionally `notes`; no other key. An entry with a reason code has `id`, `claim`, `kind`, `reason`; no other
  key. `kind` repeats `layer_b.kind`. A file that breaks a rule of this section is refused whole.
- A spec name matches `[a-z0-9][a-z0-9._-]*`. Several entries may name one spec, if their kinds are of one
  layer (scheme and class kinds: `docs/spec-format.md`; reconstruction kinds:
  `docs/reconstruction-spec-format.md`).
- `document_gaps`: a list of strings, the defects of the DOCUMENT that you met: a place where one of the
  documents in your folder is silent, wrong or contradicts itself about the format. An empty list if there is
  none.

## Rules for a spec

- **One claim of the reader, one claim of yours.** One entry, one kind, one statement. Do not add a second
  claim to say more than the reader's claim says. "Of order exactly p" and "not of order p + 1" are not yours
  to state: the format cannot say them in one claim, and a denial is recorded by the reader, in `polarity`.
  The reconstruction document shows `"expect"` and a second claim of p + 1 for "exactly p": do not use either.
- **The spec states the PROPERTY, never its denial**, whatever the claim's `polarity` and `layer_b.negated`
  are. They are not your business.
- **The kind is given.** You do not choose among kinds, also where a document says that one sentence could be
  mapped to several.
- **Scheme and class specs.** Do not write `named_claims`: it is set for you from the kinds of the entries that
  name the spec. Under `claims` write only keys that the per-kind table of `docs/spec-format.md` (3.3) lists
  for those kinds, under "Keys" or "also reads". A key of another kind is refused, also one the format accepts
  elsewhere (`positive_cfl` or `tvd_cfl` beside `ssp_preserves` alone; a `shock_speed` block beside
  `conservative` alone).
- **A study block** (`shock_speed`, `entropy_rarefaction`, `riemann`, and `test` with `order`) only when the
  kind needs one.
- **Reconstruction specs.** `claims` is a list, and it holds exactly one entry of each kind the spec is used
  for. Two claims of the reader with the same kind (two regimes, two orders) need two specs.
- **"At least order p".** The spec states the order p of the reading (`layer_b.params.p`,
  `property_params.order`), not a higher one that you know to hold.
- **Numbers.** Write numbers as fractions or short decimals; no exponent notation (`"1/1000000"`, not the
  spelling with `e` that some blocks of the documents show).
- **Every symbol is declared**: in a flux or an update, a name is a variable with a fixed meaning there, `lam`,
  or a param.
- **Lists.** A list of cases, of dt/dx values, of search data, of candidates, weights, indicators, hypotheses,
  terms of theta, points: never empty.
- **CFL ranges are ranges of the signed number nu = a dt/dx**, closed, and the claim is about every real nu in
  them (`docs/spec-format.md`, 3.1). Write "CFL number at most c" as `["0", "c"]` for a > 0 and `["-c", "0"]`
  for a < 0, never `["-c", "c"]`. A lower end is never above the upper end. The keys that are one bound
  (`monotone_cfl`, `entropy_stability.cfl`) assume dt/dx > 0. `ssp.cfl` is the range 0 <= nu <= c, so an SSP
  spec needs a > 0.
- **"Under a CFL condition" with no number.** If the kind is `stable_for_small_cfl`, nothing is to choose: the
  kind has no key. For any other kind, take the range (0, c] with c the largest bound the item prints (in
  `scheme` or `hypotheses`). If the item prints none, choose c yourself and put `"cfl_chosen_by_writer"` in the
  entry's `notes`.
- **A parameter the sentence does not print and the spec must fix** (the eps of a WENO weight, a speed): see
  the params slot below.
- **Self-check.** Before you stop, compare every spec with the per-kind key table of its document
  (`docs/spec-format.md` 3.3; `docs/reconstruction-spec-format.md` section 3) and with the tagged example
  blocks. You may write small scripts that parse your file; there is nothing to run the specs with.

## Reason codes

In place of a spec, exactly one of:

- `no-formula-in-item`: the item does not print the scheme, flux, weights or coefficients that a spec has to
  write out.
- `parameter-not-given`: the item leaves open a number the spec needs, and no rule above lets you choose it.
- `outside-documented-fragment`: the documents have no spelling for what the claim is about.

## The relation of the spec to the sentence

An item is scored in two fields, and they are the same claim under two sets of conditions: `alone` is only
what the sentence states; `with_hypotheses` is the sentence together with the conditions of the item's
`hypotheses` field. You write ONE spec and record, for each field, how it relates to the claim. You choose no
field.

The checker decides one statement: for every member of the spec's set, in every slot, the property holds. A
spec at one scheme or one value has a set of one member. The four slots are those of the reader's
`quantifier`: `scheme` (the scheme: a condition on a coefficient of the scheme belongs here), `cfl`, `params`,
`data` (the data of the problem: the flux, the speed a, the system, the initial data). For each slot you record the relation of two SETS, the
spec's S' against the sentence's S, and nothing about a quantifier:

- `same`: S' = S. Also: both have nothing in the slot; or, on the cfl slot, both state "there is a bound below
  which".
- `narrowed`: S' is a proper part of S. Against a sentence that says "there is a bound" and names no set: S'
  is a range (0, c].
- `widened`: S is a proper part of S'.
- `incomparable`: neither contains the other; or one side has nothing in the slot and the other has a set or a
  bound; or, against "there is a bound", S' contains no range (0, c].

and `spec_cfl`, what the spec states in the cfl slot:

- `range`: a set of more than one CFL number. Also for the kinds whose key is one number c and whose statement
  is over every CFL number up to c (`monotone_under_cfl`, `positive_depth_under_cfl`, `ssp_preserves`).
- `value`: one CFL number.
- `some_bound`: only for the kind `stable_for_small_cfl`.
- `none`: no CFL number occurs in the spec's statement.

`text`, per field: one or two sentences, in words, on how the spec relates to the claim under that field. Never
empty.

Further rules:

- The slot values of the reader (`quantifier`) are read from the sentence alone. For `alone`, S is what the
  reader recorded. For `with_hypotheses`, S in the scheme, params and data slots is still the reader's, and in
  the cfl slot it is what the sentence and the `hypotheses` field say together.
- **`cfl_with_hypotheses`**: one value per entry with a spec, yours and not the reader's: the cfl slot for the
  sentence and the item's `hypotheses` field read together. By this table, first match, over the wording of
  both:

  | wording | value |
  |---|---|
  | a printed bound or numbered CFL condition | `universal_range` (for every time step within the bound) |
  | "suitable", "a CFL condition", "sufficiently small time step", "conditionally" | `existential_bound` (there is a bound below which it holds) |
  | "for some time step / CFL number" | `some_value` |
  | "unconditionally", "for any dt", "for any choice of dx, dt", "without restriction" | `unconditional` |
  | one numerical CFL number ("at CFL = 0.1") | `fixed` |

  If no row matches: `not_applicable` when `class_params.time` is `semi_discrete`, or the family is
  `polynomial_limiter` or `numerical_flux`, or the property is one of `order_of_accuracy`, `convergence_rate`,
  `consistency`, `conservation`, `conserves_functional`, `representable_as`, `coefficient_condition`,
  `ssp_coefficient`, `sign_property`, `stated_formula`, `entropy_conservation`. Otherwise `unstated`. You do
  not supply a CFL condition that neither the sentence nor the `hypotheses` field states.
- A sentence's range (0, c] against the spec's `["0", "c"]` is `same`.
- If the sentence does not fix the flux, or the sign of the speed a, and the spec does, that narrows the data
  slot, not the scheme slot: the flux and the speed are data of the problem. Where `narrowed` cannot be
  recorded for the reader's data value (the table below), record `incomparable`.
- The kinds decided on the spec's own data (`converges_order_p`, `converges_order_p_l1`,
  `converges_order_p_linf`, `converges_to_riemann_solution`, `correct_shock_speed`) have a set of one datum,
  chosen by you: against a sentence about all data that is `narrowed`.
- `stable_for_small_cfl` on a class states that each scheme has its bound, not one bound for all.
- Where the cfl value is `unstated`, record the relation as for `existential_bound`.

**Which relations can be recorded.** The class of a slot value:

- scheme: `universal` = universal; `existential` = existential; `single` = fixed
- cfl: `universal_range`, `unconditional` = universal; `existential_bound` = existential_bound; `some_value` =
  existential; `fixed` = fixed; `not_applicable` = not_applicable; `unstated` = neither
- params: `universal`, `listed` = universal; `existential` = existential; `none` = not_applicable
- data: `universal`, `restricted` = universal; `specific` = fixed; `not_applicable` = not_applicable

A universal or existential set has more than one member; `fixed` is one named member; `not_applicable` is
nothing in the slot. So some pairs cannot be, and a file that records one is refused. In the scheme, params
and data slots the column `spec_cfl` is `any`. For the cfl slot, the class is that of the reader's value in
`alone` and of your `cfl_with_hypotheses` in `with_hypotheses`.

<!-- admissible:begin -->
| class | `spec_cfl` | relations that can be recorded |
|---|---|---|
| universal | any, range | `same`, `narrowed`, `widened`, `incomparable` |
| universal | value, some_bound | `narrowed`, `incomparable` |
| universal | none | `incomparable` |
| existential | any, range | `same`, `narrowed`, `widened`, `incomparable` |
| existential | value, some_bound | `narrowed`, `incomparable` |
| existential | none | `incomparable` |
| existential_bound | range | `narrowed`, `widened`, `incomparable` |
| existential_bound | value, none | `incomparable` |
| existential_bound | some_bound | `same` |
| fixed | any | `same`, `widened`, `incomparable` |
| fixed | range | `widened`, `incomparable` |
| fixed | value | `same`, `incomparable` |
| fixed | some_bound, none | `incomparable` |
| not_applicable | any | `same`, `incomparable` |
| not_applicable | range, value, some_bound | `incomparable` |
| not_applicable | none | `same` |
| neither | range, value, some_bound, none | `same`, `narrowed`, `widened`, `incomparable` |
<!-- admissible:end -->

Record the relation that is true. If the true relation is not in the row of the class (the spec had to fix
something in a slot where the reader recorded one member, or nothing), record `incomparable`. Which verdict
then counts for the sentence is decided elsewhere, from what you record; it is not yours to consider.

**The params slot, worked.** A WENO sentence prints no eps, and the spec must fix one (`"eps": {"c": "1/1000000",
"m": 0}`).

- The reader recorded params `universal` or `existential` (the sentence has a free parameter): the spec's
  parameters are one member of that set. Record `narrowed`. No note.
- The reader recorded params `none` (class not_applicable): `narrowed` cannot be recorded. Record
  `incomparable` in BOTH fields and put `"param_chosen_by_writer"` in the entry's `notes`. The note is allowed
  with params `none` only; anywhere else it makes the file refused.

`notes` is a list out of `"param_chosen_by_writer"`, `"cfl_chosen_by_writer"`, each at most once; leave the
key out when there is none.

**Three worked cases** (invented sentences, no item):

1. *Narrowed.* "Every scheme of the family F has property P for CFL numbers up to 1." Read: scheme universal,
   cfl universal_range. The spec takes one member of F and every CFL number in [0, 1]: scheme `narrowed`, cfl
   `same`, `spec_cfl` `range`.
2. *Widened.* "The method M has P for CFL numbers up to 0.5." Read: scheme single, cfl universal_range. The
   spec states P for M and every CFL number in [0, 1]: scheme `same`, cfl `widened`, `spec_cfl` `range`.
3. *A denial.* "No scheme of the class C has P for CFL numbers up to 1." Read: scheme universal, cfl
   universal_range, polarity negative. The spec states P (not its denial) for every scheme of C and every CFL
   number in [0, 1], as a class spec: scheme `same`, cfl `same`, `spec_cfl` `range`.

**One worked entry** (an invented sentence, no item). Sentence: "For u_t + u_x = 0 the first-order upwind
scheme is stable if the CFL number is at most 1." The `hypotheses` field is empty. The reader's claim 0: scope
instance, family `linear_scheme`, property `stability`, quantifier scheme `single`, cfl `universal_range`,
params `none`, data `universal`, polarity positive. `layer_b.kind`: `von_neumann_stable_under_cfl`.

```json
{"reader": "r1", "readings_sha256": "<sha256sum of the readings_... file>",
 "entries": [
  {"id": "invented:01", "claim": 0, "kind": "von_neumann_stable_under_cfl", "spec": "upwind-speed-one",
   "cfl_with_hypotheses": "universal_range",
   "relations": {
    "alone": {"scheme": "same", "cfl": "same", "params": "same", "data": "same", "spec_cfl": "range",
              "text": "the sentence's scheme and equation; every CFL number in [0, 1] for the sentence's (0, 1]"},
    "with_hypotheses": {"scheme": "same", "cfl": "same", "params": "same", "data": "same", "spec_cfl": "range",
                        "text": "the hypotheses field adds nothing: as for the sentence alone"}}}],
 "specs": {"upwind-speed-one": {"name": "first-order upwind, u_t + u_x = 0", "pde": {"flux": "a*u"},
   "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"}, "claims": {"von_neumann_cfl": ["0", "1"]}}},
 "document_gaps": []}
```

Here the params relation is `same` because both sides have nothing in the slot: the speed a = 1 is the
sentence's own, not a parameter you chose.

## Rules

- Do not use the network in any way: no URL, no web search, no download, no package installation, no command
  that opens a connection.
- Do not try to read, list or search anything outside your working folder.
- Do the work yourself, in this one session. Do not start another session or hand items to a helper session.
- Do not edit any file you were given.
- Do not look for the source of a sentence.
- Do not ask, and do not try to work out, what verdict a spec would get or what the right answer for an item
  is. Write what the claim states.

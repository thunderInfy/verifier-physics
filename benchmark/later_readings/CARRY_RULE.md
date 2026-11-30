# The carry rule of the later readings

Written by `carry_rule_doc.py` from `carry_rule.json` (second version), which is the rule and gives a reason
for every row.
**The principle.** The checker decides a specification, not the printed sentence. What it decides is always:
for every member of the specification's set, in every slot, the property holds (a specification at one scheme
or one value has a set of one member). VERIFIED: that is true. REFUTED: some member is a counterexample. The
checker never decides a "for some" statement. The quantifier is the sentence's: it comes from the slot value
the reader recorded. The writer of the specification records, for each slot, the relation of the two SETS,
the specification's S' against the sentence's S, and nothing about a quantifier:

- `same`: S' = S: the specification's set in this slot is the sentence's set. Also: both have nothing in the slot (class not_applicable; on the cfl slot spec_cfl `none`), or both state 'there is a bound below which' (class existential_bound with spec_cfl `some_bound`).
- `narrowed`: S' is a proper part of S. Where one side names no set, the intervals (0, c] stand in for it: against a sentence of class existential_bound, `narrowed` is S' = (0, c] for a c > 0; with spec_cfl `some_bound`, `narrowed` is that the sentence's set S contains (0, c] for some c > 0.
- `widened`: S is a proper part of S'. Against a sentence of class existential_bound: S' contains (0, c] for some c > 0 and is not itself such an interval, for instance every CFL number. Never available with spec_cfl `some_bound`.
- `incomparable`: Neither set contains the other; they may be disjoint. Also: one side has nothing in the slot and the other has a set or a bound; against a sentence of class existential_bound, S' contains no interval (0, c], as a range that does not reach down to 0 or one CFL number; with spec_cfl `some_bound`, the sentence's set contains no interval (0, c].

and for the cfl slot what the specification states there (`spec_cfl`):

- `range`: cfl slot only: S' is a set of more than one CFL number; the decided statement is the property for every one of them.
- `value`: cfl slot only: S' is one CFL number.
- `some_bound`: cfl slot only: the specification states 'there is a bound below which the property holds for every CFL number' (the claim kind stable_for_small_cfl); VERIFIED and REFUTED are about that statement and S' is not a set.
- `none`: cfl slot only: no CFL number occurs in the specification's statement, so it has nothing in this slot.
- `any`: the other three slots, which have no such distinction: S' is a set of one or more members, or the specification has nothing in the slot.

A verdict passes to the claim only if it follows logically from the decided statement. What does not follow
does not pass. A verdict passes only if all four slots let it pass. `error` is a record that no pair of sets
can be (the scorer refuses); so is a row that is missing.

**Classes of the slot values** (a universal or existential set has more than one member):
- scheme: `universal` = universal; `existential` = existential; `single` = fixed
- cfl: `universal_range`, `unconditional` = universal; `existential_bound` = existential_bound; `some_value` = existential; `fixed` = fixed; `not_applicable` = not_applicable; `unstated` = neither
- params: `universal`, `listed` = universal; `existential` = existential; `none` = not_applicable
- data: `universal`, `restricted` = universal; `specific` = fixed; `not_applicable` = not_applicable

A value is `fixed` when the sentence names one member and `not_applicable` when the claim has nothing in the
slot; `class_reasons` in the file gives the reason for each value.

**Positive polarity** (the property holds for the slots as recorded). A cell lists the verdicts that pass.

| class of the slot | `same` | `narrowed` | `widened` | `incomparable` |
|---|---|---|---|---|
| universal, spec_cfl any or range | V and R | R | V | none |
| universal, spec_cfl value or some_bound | error | R | error | none |
| universal, spec_cfl none | error | error | error | none |
| existential, spec_cfl any or range | V | V | V | none |
| existential, spec_cfl value or some_bound | error | V | error | none |
| existential, spec_cfl none | error | error | error | none |
| existential_bound, spec_cfl range | error | V | V | none |
| existential_bound, spec_cfl value or none | error | error | error | none |
| existential_bound, spec_cfl some_bound | V and R | error | error | error |
| fixed, spec_cfl any | V and R | error | V | none |
| fixed, spec_cfl range | error | error | V | none |
| fixed, spec_cfl value | V and R | error | error | none |
| fixed, spec_cfl some_bound or none | error | error | error | none |
| not_applicable, spec_cfl any | V and R | error | error | none |
| not_applicable, spec_cfl range or value or some_bound | error | error | error | none |
| not_applicable, spec_cfl none | V and R | error | error | error |
| neither | none | none | none | none |

**Negative polarity** (the property fails for the slots as recorded). First `data` is applied to the
checker's verdict on the property, with the positive table. Then VERIFIED and REFUTED are exchanged. Then `scheme`, `cfl`, `params`
are applied with this table, whose V and R are the verdicts AFTER the exchange (V: the checker refuted the property).

| class of the slot | `same` | `narrowed` | `widened` | `incomparable` |
|---|---|---|---|---|
| universal, spec_cfl any or range | R | R | R | none |
| universal, spec_cfl value or some_bound | error | R | error | none |
| universal, spec_cfl none | error | error | error | none |
| existential, spec_cfl any or range | V and R | V | R | none |
| existential, spec_cfl value or some_bound | error | V | error | none |
| existential, spec_cfl none | error | error | error | none |
| existential_bound, spec_cfl range | error | R | R | none |
| existential_bound, spec_cfl value or none | error | error | error | none |
| existential_bound, spec_cfl some_bound | R | error | error | error |
| fixed, spec_cfl any | V and R | error | R | none |
| fixed, spec_cfl range | error | error | R | none |
| fixed, spec_cfl value | V and R | error | error | none |
| fixed, spec_cfl some_bound or none | error | error | error | none |
| not_applicable, spec_cfl range or value or some_bound | error | error | error | none |
| not_applicable, spec_cfl none | V and R | error | error | error |
| not_applicable, spec_cfl any | V and R | error | error | none |
| neither | none | none | none | none |

Verdict words: only `decisive` (VERIFIED, REFUTED) have rows; for a word of `carries_nothing` (UNKNOWN, NOT_REFUTED, REFUTED_EMPIRICALLY, SUSPICIOUS, INCONSISTENT, NOT_APPLICABLE, SPEC_ERROR, NOT_STATABLE) there is no lookup and the field is undecided; any other word is a refusal.
Directions scored: sufficient, none; never reaching the scorer: necessary, equivalent. One sensitivity lookup, beside the endpoint and never the endpoint: cfl `unstated` with the class existential_bound.

**Notes on claim kinds** (from `docs/claim-kinds.md`):
- `stable_for_small_cfl` is the one kind that does not state "for every member of a set": it states "there
  is a bound below which", and is recorded with spec_cfl `some_bound`. Its VERIFIED proves "there is a bound"
  and "for some CFL number", and nothing about a given value or range. Its REFUTED refutes "there is a bound"
  and every "for every CFL number of S" whose S contains (0, c] for some c > 0.
- `limiter_accuracy` says "there is a constant C such that for all ...". The constant is not a slot; over the
  four slots the statement is "for every".
- `ssp_coefficient` is a statement about numbers, with no quantifier: it has nothing in the cfl and data slots.
- `converges_order_p`, `converges_order_p_l1`, `converges_order_p_linf`, `converges_to_riemann_solution` and
  `correct_shock_speed` are decided on the specification's own data: S' has one member, chosen by the writer,
  which is `narrowed` against a sentence that is universal over data. Most of their verdicts are words of
  `carries_nothing`.
- "At least p" in the order kinds is not a matter of this file: the order is in the reading's
  `property_params`, not in a quantifier slot, and the specification states the order the reading states. When
  the reading's order is a free symbol, the params slot is universal and a specification at one order is
  `narrowed`.
- No kind states the denial of a property, so the exchange for negative polarity is the only one.

**Five worked cases** (invented sentences, no item of any set):
1. *Narrowed, universal.* "Every scheme of the family F has property P for CFL numbers up to 1." Read: scheme
   universal, cfl universal, positive. The specification takes one member of F and every CFL number in (0, 1]:
   scheme `narrowed`, cfl `same`. REFUTED passes: one failing member refutes "every". VERIFIED does not pass:
   the other members were not looked at, and the sentence stays undecided as printed.
2. *Widened.* "The method M has P for CFL numbers up to 0.5." Read: scheme fixed, cfl universal, positive. The
   specification states P for M and every CFL number in (0, 1]: cfl `widened`, spec_cfl `range`. VERIFIED passes,
   since (0, 0.5] lies inside (0, 1]. REFUTED does not: the failure may be at 0.8, where the sentence is silent.
3. *Negative, with the trap.* "No scheme of the class C has P for CFL numbers up to 1." Read: scheme universal,
   cfl universal, negative. The specification states P for every scheme of C and every CFL number in (0, 1]:
   both slots `same`. The checker answers REFUTED; exchanged, that is VERIFIED, and it does NOT pass: the
   checker found one scheme of C failing at one CFL number, and the sentence says every scheme fails at every
   one. Had the checker answered VERIFIED, the exchanged REFUTED would pass: P holds throughout.
4. *Verified on a wider set proves "for some".* "The method M has P for some CFL number between 0.5 and 1."
   Read: scheme fixed, cfl existential, positive. The specification states P for M and every CFL number in
   (0, 1]: cfl `widened`, spec_cfl `range`. VERIFIED passes: P holds at every CFL number of [0.5, 1], so at one
   of them. REFUTED does not pass, and would not on any relation: one failing CFL number refutes "for every",
   never "for some".
5. *The sentence at one value, the specification on a range.* "At CFL number 0.1, the method M has P." Read:
   scheme fixed, cfl fixed, positive. The specification states P for M and every CFL number in (0, 0.5]: cfl
   `widened`, spec_cfl `range`. VERIFIED passes: 0.1 lies in (0, 0.5]. REFUTED does not: the failure may be at
   0.4. A specification at CFL number 0.1 itself is `same` with spec_cfl `value`, and both verdicts pass.

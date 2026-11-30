# The carry rule of the later readings

Written by `carry_rule_doc.py` from `carry_rule.json`, which is the rule and gives a reason for every row.
**The principle.** The checker decides a specification, not the printed sentence. Its verdict passes to the
claim read from the sentence only if it follows logically from the decided statement, given the four quantifier
slots the reader recorded and, for each slot, how the specification relates to the sentence there (`same`,
`narrowed`, `widened`, `incomparable`; for the cfl slot also whether the decided statement is over a `range` of
CFL numbers or at one `value`). What does not follow does not pass. A verdict passes only if all four slots
let it pass. `error` is a record that cannot be scored (the scorer refuses); so is a row that is missing.

**Classes of the slot values:**
- scheme: `universal` = universal; `existential` = existential; `single` = fixed
- cfl: `universal_range`, `unconditional` = universal; `existential_bound` = existential_bound; `some_value` = existential; `fixed`, `not_applicable` = fixed; `unstated` = neither
- params: `universal`, `listed` = universal; `existential` = existential; `none` = fixed
- data: `universal`, `restricted` = universal; `specific`, `not_applicable` = fixed

**Positive polarity** (the property holds for the slots as recorded). A cell lists the verdicts that pass.

| class of the slot | `same` | `narrowed` | `widened` | `incomparable` |
|---|---|---|---|---|
| universal, spec_cfl any or range | V and R | R | V | none |
| universal, spec_cfl value | V and R | R | error | none |
| existential, spec_cfl any or range | V and R | V | R | none |
| existential, spec_cfl value | V and R | V | error | none |
| existential_bound, spec_cfl range | V and R | V | V | none |
| existential_bound, spec_cfl value | error | none | error | none |
| fixed | V and R | error | error | error |
| neither | none | none | none | none |

**Negative polarity** (the property fails for the slots as recorded). First `data` is applied to the
checker's verdict on the property, with the positive table. Then VERIFIED and REFUTED are exchanged. Then `scheme`, `cfl`, `params`
are applied with this table, whose V and R are the verdicts AFTER the exchange (V: the checker refuted the property).

| class of the slot | `same` | `narrowed` | `widened` | `incomparable` |
|---|---|---|---|---|
| universal, spec_cfl any or range | R | R | R | none |
| universal, spec_cfl value | V and R | R | error | none |
| existential, spec_cfl any or range | V | V | V | none |
| existential, spec_cfl value | V and R | V | error | none |
| existential_bound, spec_cfl range | R | R | R | none |
| existential_bound, spec_cfl value | error | none | error | none |
| fixed | V and R | error | error | error |
| neither | none | none | none | none |

Verdict words: only `decisive` (VERIFIED, REFUTED) have rows; for a word of `carries_nothing` (UNKNOWN, NOT_REFUTED, REFUTED_EMPIRICALLY, SUSPICIOUS, INCONSISTENT, NOT_APPLICABLE, SPEC_ERROR, NOT_STATABLE) there is no lookup and the field is undecided; any other word is a refusal.
Directions scored: sufficient, none; never reaching the scorer: necessary, equivalent. One sensitivity lookup, beside the endpoint and never the endpoint: cfl `unstated` with the class existential_bound.

**Three worked cases** (invented sentences, no item of any set):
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

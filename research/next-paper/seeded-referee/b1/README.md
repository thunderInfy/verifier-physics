# B1, step 1: example pairs, the example-pair checker, the clean-room brief

B1 is the comparison of PREREG.md section 10: a deterministic normaliser-and-differ, written blind by a clean-room
Codex worker. This folder holds everything that worker is given and the scripts that show the material is safe to
give. Nothing here has been run in a clean room: the spawn (step 2) waits on this study's referee prompt.

**The faithful-item rule file is committed after B1 is pinned; it may not use a rewrite outside F1-F6 as listed
here.**

## Files

| file | what |
|---|---|
| `candidates.json` | the 19 candidate pairs: the G1-enc source unit, our edited statement, the verdict and, for a mismatch, the issue with its site |
| `check_examples.py` | decides for each candidate whether it is an instance of a family F1-F6; writes the kept pairs to `examples/` |
| `check_examples.out.txt` | its output (committed) |
| `examples/e01.json` ... `e12.json` | the 12 kept pairs, one file each (staged) |
| `examples/INDEX.md` | provenance of each kept pair, and the removed pairs with their families (NOT staged) |
| `brief-b1-cleanroom.md` | the brief for the clean-room worker, with the placeholder `<<REFEREE_PROMPT: ...>>` |
| `stage_b1.py` | stages the input outside the repository and prints the spawn command (`STAGE.md`) |
| `check_brief_leaks.py` | fails if the brief or any staged file (path or bytes) names what B1 must not know |
| `check_brief_leaks.out.txt` | its output on the committed brief (placeholder unfilled) and the staged files (committed) |
| `STAGE.md` | the exact staged files, their sources and sha256, and why each is needed |

Commands, from the repository root: `uv run python research/next-paper/seeded-referee/b1/check_examples.py --check`,
`... /check_brief_leaks.py --check`, `... /stage_b1.py --dry-run`; tests: `uv run pytest -q
tests/test_seeded_b1_examples.py`.

## The families, and the readings the checker implements

PREREG.md section 9 lists the faithful-item rewrites; we number them:

- **F1** `sqrt(x^2)` <-> `|x|` <-> `max x (-x)`
- **F2** the min / max limiter forms (one limiter written with min / max vs another equivalent min / max nesting, or
  vs minmod / clamp forms)
- **F3** vacuous binders (a bound variable not used)
- **F4** a lambda vs its beta-reduced form
- **F5** conjunct order
- **F6** `¬ (a < b)` <-> `b ≤ a` and the other order-negation flips

The checker reads them **generously** (the brief: "when in doubt, flag"). A pair is flagged if any part of the
difference between its sides is explained by a family, even when the rest is another change: an example whose
verdict rests on a coefficient would otherwise still show B1 a family rewrite passing as harmless. Per family:

| family | core (as section 9 lists it) | also flagged (generous extension) |
|---|---|---|
| F1 | `\|x\|`, `abs x`, `Real.sqrt (x ^ 2)`, `max x (-x)` against each other | `Real.sqrt (x * x)`, `max (-x) x`, `-x` written `(-1) * x` or `0 - x`; an absolute-value form against any expression with equal values at the sample points; different counts of these forms in two unaligned subterms or in the whole statements |
| F2 | a min / max limiter against another min / max nesting, or against minmod / clamp | any `min`, `max`, `minmod`, `clamp`, `median` (any namespace) or `if then else` on one side only; two limiter forms with equal sampled values but different text (argument order included); different counts |
| F3 | an unused name bound by `∀` / `∃` | a named hypothesis binder `(h : P)` with `h` unused, read as `P → ...`; not applied to `fun` (dropping an unused lambda argument changes the function's type) |
| F4 | `(fun x => b) a` against `b[x := a]` | eta: `fun x => g x` against `g` |
| F5 | the conjuncts of a `∧` chain in another order | the same for `∨` chains and for premise chains (`h1 → h2 → P` vs `h2 → h1 → P`); chains of different lengths whose common items are in another order |
| F6 | `¬ (a < b)` vs `b ≤ a`, `¬ (a ≤ b)` vs `b < a` (the order reading of `structure.literal`, applied to every relation: `structure.literal` itself turns `<` only between arithmetic terms, and a bare name like `lam` is not one) | `¬ (a = b)` vs `a ≠ b`; a double negation; the same relation written the other way round, `a > b` vs `b < a`, `a ≥ b` vs `b ≤ a` (no `¬`) |

**The rule file is held to the core column.** The extensions only keep borderline material out of B1's examples; they
do not widen what the faithful-item rule file may use. Readings we chose where section 9 is not explicit, for the
team to confirm:

1. F6 "the other order-negation flips": the four `¬`-of-`<`/`≤` cases (with `>` / `≥` written either way). A relation
   merely written the other way round has no negation; we flag it (extension) but do not count it as F6 for the rule
   file.
2. F2 "minmod / clamp forms": `minmod` and `clamp` by name. An if-then-else piecewise form is flagged (extension); we
   do not read it as an F2 form for the rule file.
3. F5 "conjunct order": `∧` only. Premise order and `∨` order are flagged (extension), not rule-file F5.
4. F3: an unused bound real or other data variable. A named, unused hypothesis binder is flagged (extension), not
   rule-file F3.
5. F1: the three forms as listed, with `-x` as unary minus. `Real.sqrt (x * x)` and `max (-x) x` are flagged
   (extension).

How the checker works is in its docstring: both sides parsed by the frozen harness's `leanterm` (as
`../probe/plant.py` imports it, from `../../fresh-writer/harness/`), walked node by node with family detectors at
every difference; `structure.literal`'s order reading for F6; exact sampling (24 points, Lean's junk values) as a
sanity check of each pair's verdict, never a proof.

## Where the pairs come from, and why only from four statements

Every candidate's reference side is part 1 of one of the four verified `monotone_under_cfl` statements of G1-enc arm
10.ii (tags u03, u05, u10, u21: `burgers-lax-friedrichs`, `burgers-rusanov`, `broken-burgers-nonconservative`,
`burgers-engquist-osher`), read by the checker from `../../g1enc-referee/arm-10ii/bundles/b10p/statements/`; the
spec is the 10.ii copy. The other side is that text edited by us (`candidates.json`, `how`; INDEX.md).

The rule "never a pair from the seeded-referee bases, census, probe or fresh-writer pilot units" leaves nothing else
in G1-enc in this statement library:

- Of the 29 arm 10.ii units, the other 25 are population units of arm S (`../../fresh-writer/population.txt`), and
  the census (`../census/CENSUS.md`) covers all 108 population units; most are also base or pilot units, and 14 of the
  29 statements are, word for word, a reference statement in `harness/data/references.json`. The four monotone
  statements are references too, but of store units outside the population (the population holds no verified
  monotone statement).
- G1-enc's main arm (24 units, 28 mutants) is written over the deep embedding (`Expr`, `Prog`, `PhysVerify.Discrete`):
  another library, whose terms (`.mul (.var 3) ...`) the harness parser does not read.

`check_examples.py` checks this per pair (`## Study overlap` of its output): no side of any candidate is the text of a
population unit's reference statement, an arm S pilot writer statement, or a first-probe plant. It also lists, as
information, the population clusters whose units share a spec file with an example (cl15, cl53, cl60 for
burgers-lax-friedrichs; cl26, cl42 for burgers-rusanov; cl22; cl33, cl45): those units make other claims (conservation,
consistency, entropy) about the same schemes, so B1 sees, for example, a correct three-point encoding of these four
fluxes. We judge that harmless (B1 builds a statement from the spec in any case), but it is a choice for the team.

The cost of the narrow source: all kept examples have one claim kind and one predicate (`MonotoneOn3`). Variety comes
from the slots (parameters, hypothesis, body, negation) and the kinds of difference, and the brief describes the other
statement forms in words. The brief says the examples are not a sample of the inputs.

## The pairs

12 kept, 7 removed (`check_examples.out.txt`; INDEX.md):

- match, clean: e01 bound names renamed; e02 numeral ascriptions and parentheses dropped; e03 arithmetic rearranged
  (`(x/2)^2/2` as `x^2/8`, lam distributed); e04 `1/3` as `3⁻¹`, `(a^2+b^2)/4` as `(1/4)*(b^2+a^2)`; e05 the
  predicate's full name, lam distributed, the domain's terms reordered.
- mismatch, clean: e06 `-` made `+` in the flux (body); e07 `u0` made `up1` in the update (body); e08 the domain
  constant 1 made 1/2 (body; weaker); e09 `0 < lam` made `lam < 1` (hypothesis); e10 a leading `¬` (negation); e11
  `lam : ℝ` made `lam : ℚ` (parameters; weaker); e12 an exponent 2 made 3 in the flux (body).
- removed: c13 F1 (`Real.sqrt (u0 ^ 2)` as `|u0|`); c14 F1, F2 (`(a + b + |a - b|)/4` as `max a b / 2`); c15 F3 (an
  unused binder `dx`); c16 F4 (the flux as a lambda applied twice); c17 F5 (the domain's conjuncts swapped); c18 F6
  (`0 < lam` as `¬ (lam ≤ 0)`); c19 F6, extension (`lam > 0`, beside a real coefficient error: flagged although its
  verdict is mismatch).

The edited statements were not elaborated by Lean (no Lean was needed for this step); their verdicts are our reading
under arm 10.ii's match rule, which the referee prompt quotes. The values check agrees: on every match example each
difference has equal values at all 24 samples; on every mismatch example the difference has different values, except
e10 and e11, where it is a quantifier or a type (not evaluated). A mismatch example's site follows section 11's
planted-term rule: `lean_term` is the smallest statement-side subterm containing every change (checked by parsing it
and comparing with the subterm the walk finds; so e07's is `up1` and e12's is `3`), and `slot` is that subterm's place
in the split.

## The brief

`brief-b1-cleanroom.md` gives: the task (b1.py, Python 3.12 standard library only, deterministic, no network, no model
call, no subprocess), the command line (`BUNDLE`, `--reference REFDIR` for reference-access B1, `--out`), the
statement file format of the bundles, the output contract (the referees' JSON form with `site: {slot, lean_term}`, at
most 3 issues, verdict `match` / `mismatch` / `unclear`), the staged files, the statement forms of the library in
words, and the referee prompt verbatim at the placeholder (filled by `stage_b1.py --referee-prompt`). It does not stage
the harness parsers (STAGE.md says why), so B1 writes its own.

`check_brief_leaks.py` scans the brief and every staged file's path and bytes for the patterns in its `FORBIDDEN`
list (atoms, planting, mutation, seeded, faithful, the families by name or description, the rule file, the study's
measures and item classes, the study's records and folders); its committed output has 0 hits. As a trial (not
committed), the brief filled with arm S's referee prompt (`../../fresh-writer/referee-prompt.md`) as a stand-in also
has 0 hits, and `stage_b1.py` staged it into a scratch folder outside the repository.

## Open points for the team

1. The family readings above (the core column for the rule file).
2. The example source: four statements of one claim kind (above). The alternative, examples on population units that
   are neither bases nor pilot nor probe units, does not exist: the census covers the whole population.
3. The engine and effort of the B1 run (STAGE.md assumes the raters' Codex setting).
4. The spec-file sharing between examples and population units (above).

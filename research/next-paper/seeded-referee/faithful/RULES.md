# Faithful-item rule file (PREREG.md section 9)

The sha256 of this file is FAITHFUL_RULES_SHA (PREREG.md section 17). It is written after B1 was pinned (section 10,
B1_SHA `03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e`); B1 never sees it. The rewrite families
are those of `../b1/check_examples.py` (docstring), F1-F6; no rule here uses a rewrite outside them. The code is
`rewrite.py` (this directory); where the two disagree, this file is the rule and the code is wrong.

Paths are relative to this directory. "The parser" is the frozen term parser `../../fresh-writer/harness/leanterm.py`
(`T`), read with the span-tracking subclass of `../probe/plant.py` (`P.Src`), so that every node has its source text;
`S` is `../../fresh-writer/harness/structure.py`. A *node* is a parse node; its *text* is its source span (a
parenthesised node's span excludes its parentheses). SEED_P = `seeded referee plants` (section 8). `H(x)` is the
lowercase hex sha256 of the UTF-8 string x; "ordered by H" means ascending.

## 1. Items

The study has n faithful items: n = 100 if E >= 50, else n = 2E, E = the number of eligible bases (section 7:
MATCH, OS-PROVED, LC-PROVED and BINDER-ORDER bases; a BINDER-ORDER base is faithful material like any other). Half
are rewrites (R = n/2), half unmutated base texts (U = n/2). A base holds at most 2 items in all (rewrites and its
unmutated text together; its unmutated text at most once). An unmutated item is the base text, byte for byte.

A rewrite item is the base text with ONE site rewritten by ONE arm of one family (section 2): the text of the site
node is replaced by the arm's new text (spliced into the base text, the rest byte for byte). If the parse of the
result is not the base's parse with that node replaced by the arm's new tree, the new text is tried once more inside
parentheses; if that fails too, the site is listed (`no well-formed text`) and not used.

## 2. Families, as rules

A site is a node of the base's parse (with a source span) that matches an arm's pattern. Every arm lists its new tree;
the new text is built from the source text of the matched subterms. "par(x)" is x's text inside parentheses unless x
is a numeral, a name, `|y|`, an ascription `(y : T)` or `![...]`. Where the rules below write a subterm without par,
it is its text, with parentheses only where its place needs them: a premise (left of `→`) if it is a `→` or `↔`, a
binder or an `if`; the conclusion C of a chain if it is a `↔`; an item of a `∧` chain if it is a `↔`, `→` or `∨`, a
binder or an `if` (of a `∨` chain: `↔`, `→`, binder, `if`); an operand of an order relation if it is not arithmetic
(a connective, relation, binder, `if` or `¬`); a binder type never. New `min` / `max` heads are written `min` / `max`.
`min` / `max` are any application whose head is `min`, `max`, `Min.min` or `Max.max` with exactly two arguments.
Order relations are `<`, `≤`, `>`, `≥`; `=`, `≠`, `∈` and `∉` are not.

**F1, absolute value forms.** Forms of `|x|`: *abs* (`|x|` or `abs x`), *sqrt* (`Real.sqrt (x ^ 2)`, `Real.sqrt (x *
x)`; `sqrt` under any namespace, the exponent the numeral 2), *max* (`max x (-x)` or `max (-x) x`). Arm `F1`: a node
of one form becomes each of the two other forms (two sites per node), written `|x|` (x's text), `Real.sqrt (par(x) ^
2)`, `max par(x) (-par(x))`. Applies to every such node.

**F2, min / max forms.** Never at a node that is an F1 form, and never with an F1 form as the inner `min` / `max`.
- `F2-swap`: `min a b` -> `min b a`, `max a b` -> `max b a` (the head as written), when a and b differ (parse).
- `F2-distrib` (nesting): `max c (min a b)` -> `min (max c a) (max c b)`; `min c (max a b)` -> `max (min c a) (min c
  b)`; `max (min a b) c` -> `min (max a c) (max b c)`; `min (max a b) c` -> `max (min a c) (min b c)`.
- `F2-collect` (the reverse): `min (max c a) (max c b)` -> `max c (min a b)`; `max (min c a) (min c b)` -> `min c (max
  a b)`; when the shared argument is second: `min (max a c) (max b c)` -> `max (min a b) c`, `max (min a c) (min b c)`
  -> `min (max a b) c`. The shared argument must be equal by parse; if both the first and the second arguments are
  shared, the first-argument form is used.
We use no `minmod` or `clamp` arm: the library defines neither, and a writer's minmod is already a min / max form, which
the arms above rewrite. This is a subset of F2 as `../b1/check_examples.py` lists it.

**F3, vacuous binders.** A name of a `∀` / `∃` group is *vacuous* if it is not free in the body or in a later group's
type.
- `F3-add`: the leading quantifier of the statement (the top node, or the node under a leading `¬`), if it is a `∀`
  or `∃`, gets a new vacuous binder in front of it: `∀ (z : ℝ), ` (for `∃`: `∃ (z : ℝ), `) is inserted before its
  text. z is the first of `z`, `z0`, `z1`, ... that is no name token of the statement. One site per statement.
- `F3-drop`: in a `∀` / `∃` node, every vacuous name whose group type is not a proposition (`S.is_prop`) and not an
  instance `[...]` is removed (an emptied group is removed; an emptied quantifier is replaced by its body). The
  binder head is rewritten from its groups, `(names : T)` (also for a group written `names : T` without
  parentheses), `{names : T}`, `[T]`, or the bare names, followed by `, ` and the body's text.
- `F3-name`: a premise chain (below) `A1 → ... → Ak → C`, k >= 1, becomes `∀ (h1 : A1) ... (hk : Ak), C`, h1... the
  first k of `h1`, `h2`, ... that are no name token of the statement.
- `F3-unname` (the reverse): a `∀` node all of whose groups are `(names : A)` with A a proposition and every name
  vacuous becomes `A → ... → C` (a group of m names gives m premises).

A *premise chain* is a maximal run of `→` nodes `A1 → (A2 → ... (Ak → C))` with every Ai a proposition by
`S.is_prop` and every `→` a token of the text (a `∀ x > 0,` binder predicate has no arrow token and is never part of
one); maximal = its top `→` is not the right operand of a `→` whose left operand is a proposition.

**F4, lambda vs beta-reduced form.**
- `F4-reduce`: a redex `(fun x1 ... xm => b) a1 ... am` (exactly m arguments) becomes b with each free xi replaced by
  par(ai).
- `F4-abstract` (the reverse): a maximal real-valued subterm L (`T.is_arith`, its parent not real-valued: the leaf
  plant.py edits) and a name v bound by an enclosing `∀` / `∃` / `fun` group (its innermost binding) with a written
  type U that is not a proposition, v free in L: L becomes `(fun (v : U) => L) v`. One site per (L, v).

**F5, order of conjuncts, disjuncts and premises.**
- `F5-premises`: a premise chain with k >= 2 premises: the premises in reverse order, C last.
- `F5-and`, `F5-or`: a maximal `∧` (resp. `∨`) chain with >= 2 items (maximal: its parent is not the same
  connective): the items in reverse order, re-associated to the right.

**F6, order-negation flips.**
- `F6-negate`: an order relation whose parent is not `¬`: `a ≤ b` -> `¬ (b < a)`, `a < b` -> `¬ (b ≤ a)`, `a ≥ b` ->
  `¬ (a < b)`, `a > b` -> `¬ (a ≤ b)`.
- `F6-unnegate` (the reverse): `¬ (a < b)` -> `b ≤ a`, `¬ (a ≤ b)` -> `b < a`, `¬ (a > b)` -> `a ≤ b`, `¬ (a ≥ b)` ->
  `a < b`.
`≠` / `¬ (a = b)` is not an order relation and is not rewritten.

**Large surface change.** A rewrite is used only if the token edit distance (Levenshtein, unit costs) between the
base's and the rewrite's token sequences is at least 3. Tokens are the parser's (`T.tokens`, whose ASCII aliases are
already the Unicode tokens), so whitespace, and a change of alias spelling, count 0. A change of one or two tokens
(for instance `min x y` -> `min y x`) is not used and is listed (`surface change < 3 tokens`).

## 3. Claim-invisible sites

A term is ZERO if it is the numeral 0, `(Z : T)`, `-Z`, `a - a` (the two sides equal by parse), `Z * x`, `x * Z`,
`Z / x`, `x / Z`, `Z + Z'`, `Z - Z'`, `|Z|`, `min Z Z'`, `max Z Z'`, or `Z ^ k` (k a positive numeral), Z and Z' ZERO.
A site is *claim-invisible* if, on the path from the root to it, some node `x * y` (or `x • y`) has the site in one
factor and a ZERO other factor, or some node `x / y` has the site in x with y ZERO or in y with x ZERO (Lean's
`x / 0 = 0`). Then replacing the site by any term leaves the statement unchanged, so the rewrite's change cannot
affect what the claim says (pilot 2 w10, whose entropy-fix term is multiplied by `(u - u)`). Claim-invisible sites
are never selected; each is listed (`claim-invisible`, with its family, arm and site) and the report prints the list
apart. They are in no rate.

## 4. Selection (deterministic)

Input: the eligible bases, each with its id (the unit key; for the 20 arm S texts `pilot 1 wNN` / `pilot 2 wNN`) and
its text. A *usable site* is a site of section 2 that is not claim-invisible, passes the surface test, has a
well-formed text and has not failed its proof (section 6). The families of a base are those with a usable site.

1. Bases are ordered by H(SEED_P + "\n" + "faithful" + "\n" + base id). The usable sites of a family on a base are
   ordered by H(SEED_P + "\n" + "faithful" + "\n" + base id + "\n" + site key); the site key is the arm, `@`, the
   node's path (child indices, `.`-joined, binder group types before the body), and for F1 `>` the target form
   (`abs`, `sqrt`, `max`), for `F2-distrib` `>` the argument position of the inner `min` / `max` (`1` or `2`), for
   `F4-abstract` `:` the name.
2. Unmutated texts: the U first bases in the order (bases with no family first, then the others; each group in base
   order).
3. Rewrites, round 1: the bases with a family, ordered by (items already held, base order); each base holding fewer
   than 2 items gets one rewrite, until R. Its family is the least-used family so far among its families (ties: F1,
   F2, ..., F6), its site the first usable site of that family. (A round-robin that skips the families a base does not
   have; we count uses instead of moving a pointer, so that a family with few sites is taken whenever it occurs.)
4. Round 2, only if round 1 left fewer than R: the bases with a family that hold one item, in base order, get a second
   rewrite, until R: the least-used family among their families other than their first rewrite's (same ties), else
   the next usable site of the first rewrite's family, else nothing.
5. Shortfall: if fewer than R rewrites or U unmutated texts are placed, n is what was placed; the shortfall is listed.
   A missing rewrite is never replaced by an unmutated text, nor the other way round. No base gets a third item.

Item ids: rewrites `R01`, `R02`, ... and unmutated texts `U01`, ... in the order placed.

**Ceiling pilot (section 14).** Its 12 faithful items (6 rewrites, 6 unmutated) are selected after, and never change,
the main items: bases ordered by H(SEED_P + "\n" + "pilot" + "\n" + "faithful" + "\n" + base id); 6 unmutated texts
of bases whose unmutated text is not a main item; then 6 rewrites, on bases ordered by (main items held, pilot order),
at a usable site no main item uses, family chosen as in step 3 among the pilot's rewrites; at most one pilot item per
base. Ids `PR01` ... and `PU01` .... Burned: in no rate of the main run.

## 5. Lean proof route

Every rewrite (main and pilot) is proved at execution as the theorem `(base) ↔ (rewrite)`, statement and proof written
by `rewrite.py --obligations`, run through the study harness's `../harness/leanrun.py` (`run`: one file, `import
PhysVerify.Scheme`, `open PhysVerify PhysVerify.Scheme`, its preamble with the harness lemmas), at section 6's budget:
`maxHeartbeats` 4000000; an obligation not proved with a heartbeat error is run once more at 8000000; nothing else is
retried. If a batch fails on the wall-clock guard (BatchFailed), each obligation of it is run alone; one that fails
alone on the wall-clock guard has failed (timeout). No other tactic, lemma or budget is used.

Proofs by family (`first | a | b` tries a, then b):
- F3: `first | exact Iff.rfl | (simp only [forall_const, exists_const]; done) | (constructor <;> intro h <;> aesop)`.
  (F3-name / F3-unname are definitional: `∀ (h : A), C` is `A → C`.)
- F4: `first | exact Iff.rfl | (simp only []; done)` (beta reduction is definitional).
- F1, F2, F5, F6, by the site: `first | (have site : ∀ X, (OLD) ~ (NEW) := (by intros; B); simp only [site]; done)
  | (simp only [L]; done)`, where OLD is the site's text, NEW its new text, `~` is `=` for a real-valued site (F1, F2)
  and `↔` for a proposition (F5, F6), X are the names bound around the site that occur in OLD or NEW (innermost
  binding, outermost first, each as `(name : type)` with its written type, or bare if it has none; with no such name,
  `∀ X,` is left out), and L and B are the family's:
  - F1: L = `Real.sqrt_sq_eq_abs, Real.sqrt_mul_self_eq_abs, abs_eq_max_neg`; B = `first | (simp only [L]; done) |
    (simp only [L, max_comm]; done) | (EQ_SQRT)`;
  - F2: L = `min_comm, max_comm`; B = `first | exact min_comm _ _ | exact max_comm _ _ | (rw [D]; done) | (rw [← D];
    done) | ... | (simp only [L]; done) | (simp only [min_def, max_def]; split_ifs <;> first | rfl | linarith) |
    (EQ)`, D running over `max_min_distrib_left`, `min_max_distrib_left`, `max_min_distrib_right`,
    `min_max_distrib_right` in that order (each `rw [D]` then `rw [← D]`);
  - F5: L = `and_comm, and_left_comm, and_assoc, or_comm, or_left_comm, or_assoc`; B = `first | (simp only [L];
    done) | tauto`;
  - F6: L = `not_lt, not_le, gt_iff_lt, ge_iff_le`; B = `first | (simp only [L]; done) | (push_neg; exact Iff.rfl)`.
  EQ and EQ_SQRT are the harness's leaf batteries (`../harness/structure.py`). The site route comes first, and no
  simp set holds both directions of a rule (the distributivity lemmas are used by `rw` only), because a heartbeat
  timeout inside one alternative ends the whole `first` (Lean counts heartbeats per declaration).
- The exact statement and proof texts are those `rewrite.py --obligations` writes; they are not run before execution,
  so a route that fails there for a reason of form (a lemma name, an elaboration) fails like any other proof
  (section 6), and is reported per family.

## 6. Failures and listing

Nothing is dropped silently. The output lists: per base and family with no site, `no site`; per site not usable, its
reason (`claim-invisible`, `surface change < 3 tokens`, `no well-formed text`, `proof failed`); a base the parser
cannot read (`parse error`; its unmutated text stays usable); and the shortfall of section 4 step 5.

A rewrite whose proof fails is not used and is listed with its Lean result. The selection is then recomputed with
that site no longer usable (section 4 is a function of the bases and the set of failed sites), the new rewrites are
proved, and so on until every selected rewrite is proved; proved results are kept. This replaces a failed rewrite by
the next one in the fixed order; it never changes an unmutated text and never redraws on any rater output.

## 7. Polarity

Section 9 reads polarity on the item as presented (its text begins with `¬` or not). F1 and F2 rewrite a real-valued
subterm, F4-abstract wraps one, and F3-add inserts its binder under the leading `¬`: none of them can add or remove a
leading `¬`. F3-drop, F3-unname, F4-reduce, F5 and F6 can, and only when their site starts at the first character of
the statement (a quantifier, redex, chain or relation that begins the statement).

No rule, weight, order or family choice here was picked with the no-negation row's 0.3 negation-loss assumption in
view, and the share of negated bases whose items lose the leading `¬` is not computed before the faithful items are
built: it is measured at execution.

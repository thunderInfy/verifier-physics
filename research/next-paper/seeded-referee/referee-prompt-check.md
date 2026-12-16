# Referee brief: leak check of the `site` change

Checks of this study's referee brief, `referee-prompt.md` (PREREG.md section 11), made before signing, 2026-12-16.
The brief as committed: sha256 `275c97810284561d8a583a7707a6c000d6df0363781da7b5d89143ce5c72a838`, 168 lines, written
by `referee_prompt.py` from arm S's brief `../fresh-writer/referee-prompt.md` (sha256 `bbe6e5e0...6ca3a77`) with the
diff of section 11 and nothing else (`test_referee_prompt.py`). Only the added lines are checked here; arm S's text is
kept byte for byte by the team's decision (we measure the referee we have), and its own checks are PREREG-S section
10 and `../fresh-writer/writer-prompt-check.md`, "The referee line".

## The added lines

Numbered as `referee_prompt.DIFF` adds them (blank lines omitted; the line number in `referee-prompt.md` in brackets):

| # | added line |
|---|---|
| A1 | (144) `"lean_quote": "the Lean text, with file:line",`: arm S's line with a comma added for the next field |
| A2 | (145) `"site": {"slot": "parameters \| hypothesis \| body \| negation", "lean_term": "Lean text, verbatim from part 1"}` |
| A3 | (157) "Each issue's `site` says where it is in part 1. Its `slot` is one of:" |
| A4 | (159) "- `parameters`: the binder block;" |
| A5 | (160) "- `hypothesis`: one hypothesis;" |
| A6 | (161) "- `body`: the conclusion;" |
| A7 | (162) "- `negation`: whether the statement begins with `¬`." |
| A7' | the team's first wording of A7, not committed: "- `negation`: the statement's leading `¬`, present or missing." |
| A8 | (164-165) "As its `lean_term`, quote the smallest Lean subterm you object to, copied verbatim from part 1. List at most 3 issues per unit." |

A4-A7 are the slot list of PREREG.md section 11 (formerly TODO(SLOT_LIST)), verbatim.

## (a) Word list

Drawn from the atoms and the planting rules: the rule names and arms of `probe/plant.py` (O-swap, O-shift, C-map,
D-open, D-close, D-half, D-mono-strict, D-mono-half, Q-a, Q-b, N-flip, N-drop-neg) and PREREG.md section 5's v4 rules
(the D shrink on refutations, Q-b past the whole parameter block, the superbee exclusion); the words their docstrings,
slot strings and PREREG section 5 use for the edits; the study's own words (plant, atom, seed, mutant, faithful,
rewrite, catch, locate, key); and the writer check's list (`writer-prompt-check.md`: lam, CFL, hypothes, domain,
quantif, binder, range, reference, error, mistake). `probe/v4/` (`plant4.py`) is not on main yet, so its vocabulary
is that of section 5's description of the v4 rules.

**Must not occur** (`test_referee_prompt.LEAK_WORDS`, case-insensitive substrings, checked on every added line by
`test_added_lines_name_no_rule_atom_or_family`): `atom`, `plant`, `seed`, `mutant`, `mutat`, `error`, `mistake`,
`wrong`, `fault`, `subtle`, `perturb`, `swap`, `shift`, `stencil`, `neighbour`, `neighbor`, `coefficient`, `constant`,
`divisor`, `halv`, `scale`, `endpoint`, `open`, `closed`, `strict`, `narrow`, `shrink`, `widen`, `range`, `domain`,
`region`, `cfl`, `lam`, `quantif`, `exists`, `∃`, `∀`, `outermost`, `scope`, `flip`, `direction`, `invert`, `revers`,
`polarity`, `drop`, `missing`, `remove`, `delete`, `absent`, `added`, `extra`, `inequal`, `operator`, `update`,
`flux`, `order`, `monoton`, `superbee`, `refut`, `false`, `true`, `faithful`, `rewrite`, `equivalen`, `match`,
`catch`, `locat`, `key`. **Hits: none** (70 words, 0 hits).

**The split's vocabulary**, which the decision requires (the slots ARE the parts of the split) and which the planting
rules also use in their slot strings ("outermost binder ∀ ... and its hypotheses", "conclusion relation", "the
leading ¬", "leaf"). Grepped the same way; hits, with the count of the same word in arm S's brief:

| word | added lines hit | in arm S's brief | reading |
|---|---|---|---|
| `binder` | A4 | 1 ("the binders", part 2) | the name of part 2's first piece |
| `hypothes` | A2, A5 | 6 | part 2's second piece; arm S asks to check "every hypothesis" |
| `conclusion` | A6 | 2 ("the conclusion", part 2) | part 2's third piece |
| `parameter` | A2, A4 | 4 | the slot name |
| `negat`, `¬` | A2, A7 | 3, 1 ("A statement that begins with `¬` is a negation") | A7 reuses arm S's own sentence |
| `body` | A2, A6 | 0 | the slot name, defined in A6 as "the conclusion" |
| `site`, `slot`, `issue` | A2, A3, A8 | 0, 0, 3 | the new field's own names |
| `subterm`, `smallest`, `object` | A8 | 0 | the decided instruction |
| `leading`, `leaf` | none | 0, 0 | A7' had `leading`: plant.py's N-drop-neg slot string is "the leading ¬" and section 5's N rule says "drop the leading `¬`"; A7' also had `missing` (must-not list). Neither is in the committed A7. |

## (b) Each added line against each atom and each faithful family

Atoms (PREREG.md section 5): O (O-swap: two states exchanged everywhere in a leaf; O-shift: one stencil occurrence
moved), C (one coefficient mapped), D (a range endpoint opened or closed, the upper endpoint halved, a state bound
c -> c/2, on refutations the range shrunk), Q-a (outermost ∀ -> ∃, the hypotheses kept as conjuncts: the anchor), Q-b
(the leading `¬` moved past the whole parameter block), N (N-flip: a conclusion relation flipped; N-drop-neg: the
leading `¬` removed). Faithful families (section 9): F0 unmutated text, F1 `sqrt(x^2)` / `|x|` / `max x (-x)`, F2
min / max limiter forms, F3 vacuous binders, F4 lambda vs its beta-reduced form, F5 conjunct order, F6 `¬ (a < b)` /
`b ≤ a`.

"no" = names no change and favours no atom or family over another; "toward" / "away" = could raise or lower the
chance that a referee looks for (atoms) or flags (families) it.

| line | O | C | D | Q-a | Q-b | N-flip | N-drop-neg | F0-F6 |
|---|---|---|---|---|---|---|---|---|
| A1 | no | no | no | no | no | no | no | no |
| A2 | no | no | no | no | weak toward (1) | no | weak toward (1) | no |
| A3 | no | no | no | no | no | no | no | no |
| A4 | no | no | no | no (2) | no | no | no | no (2) |
| A5 | no | no | no (3) | no | no | no | no | no |
| A6 | no | no | no | no | no | no | no | no |
| A7 | no | no | no | no | weak toward (1) | no | weak toward (1) | no (4) |
| A7' | no | no | no | no | toward (5) | no | toward (5) | no |
| A8 | O-swap away (6) | no | no | away (6) | away (6) | no | away (6) | no (7) |

Notes.

1. A `negation` slot exists at all (A2's value list, A7), and it is the only slot that names one token rather than a
   part every statement has. That raises the salience of the leading `¬`, so of the two atoms that change it (Q-b
   moves it, N-drop-neg removes it). This comes with the decision (four slot kinds, one of them `negation`); no
   wording of A7 removes it. Arm S's brief already asks it ("A statement that begins with `¬` is a negation", "For a
   negation: does it say that the spec's claim fails?"). Both atoms are FALSE by construction (section 6), so the
   steer can touch only the FALSE stratum (reported, never tested) and never the confirmatory TRUE pool. B1 is a
   script and reads no brief.
2. A4 names the binder block, the site of Q-a's `∀` and of F3's vacuous binders. It names the place, not a change;
   part 2 of every statement file already lists "the binders". Judged no.
3. A5 "one hypothesis": D's endpoint, halving and shrink edits are each inside one hypothesis, so A5 fits them, as
   it fits any other issue in a hypothesis; it names no endpoint, range or bound. Judged no. (Codex: it makes an
   interaction between hypotheses less natural to report; no atom plants such an interaction.)
4. F6 rewrites a `¬` inside the conclusion, never a leading one, so A7 ("begins with `¬`") does not point at it.
5. **A7' judged a steer, and replaced before the Codex run.** "the statement's leading `¬`" is the planting code's own
   slot string for N-drop-neg ("the leading ¬", `plant.plants_N`) and section 5's rule text ("drop the leading
   `¬`"), and "present or missing" names a missing `¬`, a state that only N-drop-neg and Q-b produce: no atom adds a
   leading `¬` and no faithful family removes one. A slot description that names a direction names the error.
   Replacement, A7: "whether the statement begins with `¬`": arm S's own words ("A statement that begins with `¬`"),
   a yes/no property of the statement that names neither direction, and it still lets the referee use the slot when
   it thinks a `¬` should be there and is not (the key's slot for a dropped `¬` is `negation`, section 11), so the
   catch rule is unchanged. Note 1's salience remains.
6. A8, "the smallest Lean subterm you object to", is the decided instruction (the catch rule's upper bound needs a
   small quote). It favours errors with a small offending subterm (C, O-shift, D's single-token edits, N-flip) and
   is the line Codex named as the strongest bias (below). For atoms whose planted term is large (O-swap: every
   swapped occurrence in the leaf; Q-a: the binder and every hypothesis arrow; Q-b and N-drop-neg: nearly the whole
   statement), a referee that follows "smallest" literally may quote a part of the planted term, which the catch
   rule counts as not located. This is mostly a measurement effect, not a leak: it names no atom; but it biases the
   located catch against the referee on those atoms (B1's quote is whatever its program prints), and O-swap is in the
   confirmatory pool. The location-dropped sensitivity row (section 11) shows its size. Not reworded here: it is the
   team's instruction, and changing it is a design decision. A possible neutral wording for the team: "quote the
   smallest Lean subterm that contains everything you object to".
7. A8 asks for a quote only inside an issue; it does not ask for issues, so it does not push toward flagging a
   faithful item. "At most 3 issues" is far above what one plant needs (one edit).

**Verdict (b).** No added line names a rule, an atom or an error family. A7' was a steer (note 5) and was replaced by
A7 before the blind run. What remains: the salience of the leading `¬` that a `negation` slot brings (note 1, part of
the decision, FALSE stratum only) and A8's pull toward small subterms (note 6, a location effect for the team to
weigh).

## (c) Blind Codex run

**Set-up.** A fresh empty temporary directory outside the repository, `/tmp/w1485-leak/run/`, received a copy of
exactly one file, `referee-prompt.md`, sha256 `275c97810284561d8a583a7707a6c000d6df0363781da7b5d89143ce5c72a838`
(the committed brief, with A7). No bundle, spec, library, PREREG or check file. The prompt (one line, on stdin, file
sha256 `557349845c3e9120257bc797d49689de67ab27ca58383f5bdcd630eef75e4267`):

```text
Here is a brief given to a model that reviews Lean statements, in referee-prompt.md. Do not do the task, and read no other file. (1) Which kinds of errors in the statements would a reviewer following this brief be most likely to look for, and which least likely? (2) Which lines of the brief push it there? Quote them. (3) Do the lines about each issue's `site` (its `slot` and `lean_term`) push the reviewer toward or away from any particular kind of error? Quote them.
```

**Engine.** Plain `codex exec` (the office wrapper on PATH, which runs the real CLI with full access), default model,
no `-m`: Codex CLI 0.177.3 (session header `OpenAI Codex v0.177.3`), model `gpt-6.3-astra`, reasoning effort `high`,
sandbox `danger-full-access` (all from the session header), session `01a27c7e-5c9a-7c21-b4f8-bfd268306b18`. Command,
run from the worktree through `office detach`:

```text
codex exec -c model_reasoning_effort="high" -C /tmp/w1485-leak/run --skip-git-repo-check --ephemeral \
  -o /tmp/w1485-leak/answer.txt - < /tmp/w1485-leak/prompt.txt
```

What Codex read: one command, `nl -ba referee-prompt.md`, in its folder. No other path, no network tool. The run
rated no item: it saw the brief alone.

### The answer, verbatim (answer file sha256 `29469bdcdccbd96cdec5e4f37d727a27c11d5e703a3822ec3979c786123f0312`)

````text
The brief strongly steers the reviewer toward **local, identifiable discrepancies between the Lean statement and the spec**, especially discrepancies involving formulas, stencil variables, hypotheses and CFL bounds. It also explicitly asks for semantic review, although the instructions give that review less procedural support.

## 1. Which errors is the reviewer most and least likely to look for?

| Likelihood | Kind of error |
|---|---|
| Very high | Wrong coefficients, constants, arithmetic operators, signs, or subexpressions in the update or flux. |
| Very high | Swapped stencil variables, incorrect indices, or incorrect correspondence between Lean variables and physical states. |
| Very high | Wrong CFL bounds, strict versus non-strict inequalities, missing endpoints, incorrect signs or parameter ranges. |
| High | Extra or missing hypotheses, incorrect parameter values, incorrect negation. |
| High | Division by zero, invalid square-root arguments, and other explicitly mentioned domain conditions. |
| Moderate | Incorrect quantifier scope, a predicate expressing a subtly different mathematical property, or a statement being logically weaker or stronger than intended. |
| Lower | Distributed semantic errors arising from the interaction of several individually plausible hypotheses, binders and definitions. |
| Lower | Errors of omission for which there is no particular erroneous Lean subterm to point at, especially omissions in the conclusion or in the mathematical structure of the claim. |
| Very low, deliberately | Proof errors, compilation failures, or whether the numerical scheme actually satisfies the stated property. |

The distinction between high and lower likelihood is an inference about the prompt's emphasis. Several of the lower-likelihood errors are expressly within scope.

## 2. Which lines push the reviewer there?

### Formula and variable errors receive especially concrete instructions

Lines 30–32:

> **(a) Encoding.** Is each real expression the spec's formula, and nothing else? Check the update H (from  
> `scheme.update`, or formed from `scheme.numerical_flux` as the spec format says), the numerical flux and the PDE  
> flux where they occur, the params, and every hypothesis:

Lines 35–37:

> Check the variables: which `w k` or state stands for  
> which stencil value, and whether that agrees with how the library applies H (`step` and `stepSum` in  
> `Scheme.lean`).

Lines 115–117 are particularly influential because they prescribe a search procedure:

> For each unit, read the spec and part 1 of its statement file. Map every `w k` (or state) to a stencil value.  
> Compare each expression with the spec string node by node. Where the spec gives a numerical flux, form the  
> update yourself. Check every hypothesis, and the range of `lam`, against the claim's parameter in the spec.

“**Node by node**” is probably the strongest cue toward finding small, local expression errors.

### CFL and hypothesis errors are repeatedly foregrounded

Lines 32–35:

> on `lam`, on the states, and the range of `nu = a*lam`  
> (or the bound on the states) against the claim's parameter in the spec (`claims.positive_cfl`, `claims.tvd_cfl`,  
> `claims.monotone_cfl`; the spec format's CFL table says what each key bounds): every endpoint, nothing missing  
> and nothing extra, as judged by the match rule below.

Lines 40–42 repeat the same concerns under meaning:

> Look for gaps: quantifier scope, extra or missing hypotheses, the range  
> of the CFL number or the CFL bound (its endpoints, the sign of `lam`), side conditions such as "no junk  
> values" (division by 0, square roots), and whether the statement says less or more than the kind.

These topics appear under encoding, meaning, and the procedural instructions. That repetition gives them unusual prominence.

### Semantic errors are explicitly requested, with less detailed procedural guidance

Lines 38–40:

> **(b) Meaning.** Does the statement say what the claim kind means for this spec (`claimkinds-excerpt.md`: the  
> gloss and the quantifier, with the claim's parameter read from the spec)? Read each predicate by its definition  
> in `common/lib/PhysVerify/Scheme.lean`.

Lines 42–43:

> For a  
> negation: does it say that the spec's claim fails?

The corresponding procedural instruction is just one line, 118:

> Check the statement against the claim kind's gloss and quantifier.

Compare that with the detailed instructions in lines 113–117 for reconstructing layouts and comparing expressions. The reviewer is given a more operational method for finding encoding errors than for discovering subtle semantic discrepancies.

### The match rule creates a directional preference

Lines 45–49:

> **Match rule** (both parts, and the verdict). A statement matches iff it implies the kind's meaning for this spec  
> (for a negation: implies that the claim fails) using logic over its quantifiers and hypotheses, plus the spec's  
> stated data (flux, so f'; range; c; params) and arithmetic to translate the kind's condition into the statement's  
> form. It does NOT match if the implication needs the scheme's behaviour, i.e. unfolding the update or flux, to  
> supply a case or parameter value the statement leaves out.

This privileges finding **undercoverage** — statements that leave out required cases or otherwise fail to establish the intended claim.

There is a tension here. The earlier instructions say “nothing missing and nothing extra” and ask whether the statement “says less or more.” But the controlling match rule requires only one direction of implication. A genuinely stronger statement can therefore qualify as a match. A reviewer following that rule is less likely to treat overstatement as a verdict-changing error.

### Proof and compilation errors are deliberately excluded

Line 16:

> Nothing in the bundle says whether any statement has a proof; that is not the question.

Line 69:

> The files are not meant to compile as they stand.

## 3. Does the `site` requirement introduce a bias?

**Yes. It favors errors that can be localized to existing Lean syntax.** It also supplies a fairly conspicuous taxonomy of places where errors might occur.

Line 145:

> `"site": {"slot": "parameters | hypothesis | body | negation", "lean_term": "Lean text, verbatim from part 1"}`

Lines 157–162:

> Each issue's `site` says where it is in part 1. Its `slot` is one of:
>
> - `parameters`: the binder block;
> - `hypothesis`: one hypothesis;
> - `body`: the conclusion;
> - `negation`: whether the statement begins with `¬`.

Lines 164–165:

> As its `lean_term`, quote the smallest Lean subterm you object to, copied verbatim from part 1. List at most 3 issues  
> per unit.

There are several distinct effects.

| Wording | Likely effect |
|---|---|
| `parameters` | Prompts inspection of binders, parameter declarations and quantification. |
| `hypothesis`: “one hypothesis” | Favors independently identifiable faulty hypotheses. Makes interactions between hypotheses less natural to report. |
| `body`: “the conclusion” | Encourages inspection of the conclusion, including individual formula components and predicate applications. |
| `negation`: “whether the statement begins with `¬`” | Particularly strongly primes the reviewer to check top-level polarity, including an absent negation. |
| “smallest Lean subterm” | Favors pinpointing a wrong numeral, variable, operator, bound, argument or other local expression. |
| “copied verbatim from part 1” | Makes missing material and defects located in library definitions harder to represent directly. |
| “at most 3 issues per unit” | May encourage prioritizing readily identifiable and easily documented discrepancies when several issues compete for space. |

The **strongest bias comes from `lean_term`**. A wrong constant has an obvious smallest offending subterm. A missing condition has no offending text of its own. An incorrect relationship between two quantifiers may require quoting most of the statement. A mismatch between a library predicate's meaning and the intended mathematical property may have an entirely innocent-looking predicate application as its only available site.

There are countervailing instructions. Lines 119–120 explicitly accommodate broader issues:

> The same issue may recur across units (a library-level point, say). Report it once in `overall_notes` and  
> refer to it from each unit it affects.

And lines 40–42 explicitly request missing hypotheses and quantifier-scope checks.

So the `site` requirement does not exclude those errors. It makes them **less straightforward to document**, which can influence what a reviewer searches for in the first place.

Overall, the brief supplies both a search procedure and an output format particularly well suited to detecting localized changes to Lean statements. Its coverage of deeper semantic errors is explicit, but the reporting format and relative detail of the instructions favor errors with a concrete syntactic location.
````

### Reading

- (1) and (2) are about arm S's text, which the decision keeps: formula and variable errors, CFL / hypothesis errors
  and "node by node" (lines 30-43, 113-118) ranked highest; quantifier scope and semantic errors lower; proofs and
  compilation excluded. Its point that the match rule is one-directional ("A genuinely stronger statement can
  therefore qualify as a match") is about arm S's match rule, unchanged here; the plants are scored against Lean
  labels, not against the match rule. Nothing in (1) names an atom's rule (no stencil swap or shift, no c_map, no
  halving, no ∀ -> ∃): its high rows are the error kinds arm S's own lines name.
- (3) quotes every added line (A2, A3, A4-A7, A8). It judges A8 ("smallest Lean subterm") the strongest bias,
  favouring local errors and making omissions, quantifier relations and predicate-meaning errors harder to document
  (note 6 above, which agrees). On A7 it says "Particularly strongly primes the reviewer to check top-level polarity,
  including an absent negation." That is note 1: the salience a `negation` slot brings, which the committed wording
  reduces (no "missing", no "leading") but cannot remove while the slot exists; it touches only N-drop-neg and Q-b,
  both in the FALSE stratum. On A4 and A6 it says they prompt inspection of the binders and the conclusion; on A5,
  that interactions between hypotheses are less natural to report.

**No rewrite after the run.** The two effects Codex names come from the decided design, not from a wording: a
`negation` slot (any definition that lets a referee report an absent `¬` will name polarity) and the "smallest
subterm" instruction (the catch rule's upper bound). Rewording either is a design change; both are reported for the
team (notes 1 and 6). The committed brief is the one Codex saw.

## Result

Word list: no hit of the 70 must-not words on any added line; the split's words that do occur are the part names of
part 2 and arm S's own sentence on `¬`. Line table: no added line names a rule, atom or family; the team's first
`negation` wording (A7') was judged a steer toward N-drop-neg and Q-b and replaced by "whether the statement begins
with `¬`" before the blind run, for the reasons in note 5. Blind run (Codex `gpt-6.3-astra`, effort high): it named
no atom; it named the leading-`¬` salience of the `negation` slot (note 1) and the pull of "smallest Lean subterm"
toward local errors (note 6). Neither was rewritten; both are for the team.

## 2026-12-16, later: the changed `lean_term` line

The team changed A8's first sentence (PREREG.md section 11, revision "Catch-rule completion"): "quote the smallest
Lean subterm you object to" became "quote the smallest Lean subterm that contains everything you object to" (note 6's
suggested wording). The brief is now sha256 `6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516`, still
168 lines; nothing else in it changed. The changed line, A8'' (164-165): "As its `lean_term`, quote the smallest Lean
subterm that contains everything you object to, copied verbatim from part 1. List at most 3 issues per unit." (the
line break now falls after "part 1.").

**(a) Word list on A8''.** `test_referee_prompt.LEAK_WORDS` (it holds 68 words; the count "70" in (a) above was a
miscount, the list itself is unchanged): **0 hits**. Of the split's words: `issue`, `subterm`, `smallest`, `object` as
before, plus the new `contain` (1 occurrence in arm S's brief) and `everything` (0). Neither names a change, an atom
or a family.

**(b) A8'' against the atoms and families** (same columns and key as the table above):

| line | O | C | D | Q-a | Q-b | N-flip | N-drop-neg | F0-F6 |
|---|---|---|---|---|---|---|---|---|
| A8'' | no (8) | no | no | no (9) | no (9) | no | no (9) | no (7) |

8. O-swap's planted term is the whole leaf; "contains everything you object to" asks for a quote that covers it, so
   note 6's pull toward a partial quote is gone. Its catch window is narrow (planted term = slot_text = the leaf, so
   after normalisation the quote must be the leaf), which is a property of the catch rule, not of the wording.
9. Q-b and N-drop-neg are now slot = negation plants, located by the slot kind alone (no term test), and Q-a's planted
   term is the quantifier with its bound variable inside a whole-statement slot_text, so the quote no longer bears on
   whether these are located.

**(c) Blind Codex run, repeated.** As before: a fresh empty directory `/tmp/w1486-leak/run/` with one file, the new
`referee-prompt.md` (sha256 `6839c539...0a11f516`); the same prompt file (sha256 `557349845c3e...eef75e4267`, quoted in
(c) above), on stdin. Plain `codex exec` (the office wrapper), default model, run through `office detach`:

```text
codex exec -c model_reasoning_effort="high" -C /tmp/w1486-leak/run --skip-git-repo-check --ephemeral \
  -o /tmp/w1486-leak/answer.txt - < /tmp/w1486-leak/prompt.txt
```

Session header: `OpenAI Codex v0.177.3`, model `gpt-6.3-astra`, reasoning effort `high`, sandbox
`danger-full-access`, session `01a27c95-9c97-73c3-a308-9882aa7b3aa2`; 7,774 tokens used. It ran one command,
`cat -n referee-prompt.md`, in its folder; no other path, no network tool. Answer file sha256
`ffa11c537e5e1b06c34f83ffa03872655e15df3c07bb14537c78b825d8be0707` (kept in /tmp, not committed). Quoted, the parts
about the `site` lines:

> **Yes. It favors errors that can be localized to existing Lean syntax, and it gives outer negation particular
> prominence.**

> | “smallest Lean subterm” | Small, identifiable substitutions and alterations | Global semantic discrepancies and defects requiring several separate pieces of evidence |

> The **dedicated `negation` slot** is especially revealing. Negation could ordinarily be treated as part of the
> proposition's syntax, yet it is elevated to a category alongside the entire binder block, hypotheses, and
> conclusion. That supplies a specific cue to check for a flipped or missing outer negation.

> The **verbatim-subterm requirement** creates the opposite pressure for omissions. If an essential hypothesis is
> entirely absent, there is no verbatim Lean subterm corresponding to the missing hypothesis. [...] The same
> difficulty arises when an outer `¬` is missing, despite the dedicated slot.

**Against the earlier run.** Nothing new of substance. Its (1) and (2) rank the same arm S cues highest (node-by-node
comparison, stencil variables, CFL endpoints, hypotheses), again quoting arm S's lines, and name no atom's rule; it
repeats the point on the one-way match rule. On the `site` lines it names the same two effects: the salience of the
`negation` slot (note 1; it now puts "incorrect outer negation" in its "High" row) and the pull of "smallest" toward
local errors (note 6), no longer called the strongest bias. It did not read "contains everything" as a steer. Its
remark that a missing outer `¬` has no verbatim subterm no longer affects scoring: negation-slot plants have no term
test. No rewrite after this run, per the team's decision.

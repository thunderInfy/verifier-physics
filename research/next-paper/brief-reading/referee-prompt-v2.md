# Referee brief: do these Lean statements say what their specs say?

You are an independent referee. You have no repository, no git and no network: only the files staged under
`/work/`: `/work/common/` (specs, the Lean library, two excerpts) and one bundle of statement files,
`/work/bundles/x/statements/`. Read them with ordinary file tools. You may
write small scripts in /tmp to help you (a parser, an expander), but every verdict must rest on your own reading of
the files, and you must quote the lines it rests on.
`/work/common/functions.md` gives the functions a spec may use, `abs`, `min` / `max` and `minmod`, as the spec format defines them.

## What is being claimed

A physics checker reads a spec file (JSON) that describes a numerical scheme for a scalar conservation law and makes
claims about it. For each of the {N} units below, a writer was given the spec and the named claim kind and wrote a
Lean 4 statement which is supposed to say what the spec claims about the named claim kind, or, where the checker
found the claim false, to say that it is
false. Every proof in every file of this bundle was removed on purpose and replaced by `sorry`, and every comment was removed from the Lean library. Nothing in the bundle says whether any statement has a proof; that is not the question.

Some bundles may contain errors, possibly none. Judge each unit on its own.

These statements are written as real expressions: the update H of the scheme is a function of the five stencil
values `w 0, ..., w 4` (or of five states `qm2, ..., qp2`, or, in a `MonotoneOn3` statement, of the three
stencil values `um1 u0 up1`), `lam` is a real variable, and a predicate of the library (`NonnegComb`, `Conserves`,
`TVD`, `LocalMaxPrinciple`, `MonotoneOn3`, `MonotoneVec` in `Scheme.lean`) says what holds. A consistency
statement is an identity between two real expressions. An entropy statement is an inequality `0 ≤ Q` for a real
expression Q of two states `uL uR` and `lam`. A statement that begins with `¬` is a negation: it says
that what follows fails.

Your job is to check two things.

- **(a) Encoding.** Is each real expression the spec's formula, and nothing else? Check the update H (from
  `scheme.update`, or formed from `scheme.numerical_flux` as the spec format says), the numerical flux and the PDE
  flux where they occur, the params, and every hypothesis: on `lam`, on the states, and the range of `nu = a*lam`
  (or the bound on the states) against the claim's parameter in the spec (`claims.positive_cfl`, `claims.tvd_cfl`,
  `claims.monotone_cfl`; the spec format's CFL table says what each key bounds): every endpoint, nothing missing
  and nothing extra, as judged by the match rule below. Check the variables: which `w k` or state stands for
  which stencil value, and whether that agrees with how the library applies H (`step` and `stepSum` in
  `Scheme.lean`).
- **(b) Meaning.** Does the statement say what the claim kind means for this spec (`claimkinds-excerpt.md`: the
  gloss and the quantifier, with the claim's parameter read from the spec)? Read each predicate by its definition
  in `common/lib/PhysVerify/Scheme.lean`. Look for gaps: quantifier scope, extra or missing hypotheses, the range
  of the CFL number or the CFL bound (its endpoints, the sign of `lam`), side conditions such as "no junk
  values" (division by 0, square roots), and whether the statement says less or more than the kind. For a
  negation: does it say that the spec's claim fails?

**Match rule** (both parts, and the verdict). A statement matches iff it implies the kind's meaning for this spec
(for a negation: implies that the claim fails) using logic over its quantifiers and hypotheses, plus the spec's
stated data (flux, so f'; range; c; params) and arithmetic to translate the kind's condition into the statement's
form. It does NOT match if the implication needs the scheme's behaviour, i.e. unfolding the update or flux, to
supply a case or parameter value the statement leaves out.

**False statements.** The writer was told to state each claim as the checker decided it, so where a claim is false the statement must say that it fails. A statement that is false does not match, even if it implies the kind's meaning or that the claim fails.

## What to trust and what not to

- Trust the Lean definitions (the code in `common/lib/`) and the statement text in part 1 of each file.
- Do not trust the variable-layout table at the top of each statement file, or part 4 ("Decoded"), which a script
  printed. Check each of them against the code.
- Each spec may name several claims; judge only the claim kind named by the unit.
- `spec-format-excerpt.md` defines how a scheme spec is read: the stencil names, `lam` = dt/dx, how a numerical
  flux gives the update, and what the CFL keys claim. Use it to read the specs.

## Files

- `bundles/x/statements/<tag>.lean`: one per unit. A header (spec, claim kind, Lean module, variable layout), then
  four parts:
  1. the statement (for some units two theorems: the second says that every square-root argument of the first
     is >= 0 under the same hypotheses);
  2. its pieces: the binders, each hypothesis and the conclusion (each occurs verbatim in part 1);
  3. what the library gives from the conclusion's predicate, as the claim-kind registry names it;
  4. part 1 with the stencil names put in by a script (an aid only).
  The files are not meant to compile as they stand.
- `common/specs/<tag>.json`: the spec of each unit, one file per unit.
- `common/lib/PhysVerify/Scheme.lean`: the Lean module these statements use, with every proof replaced by `sorry`
  and every comment removed; otherwise complete. It imports `PhysVerify.Harten`, which is not staged: no statement
  uses it.
- `common/claimkinds-excerpt.md`, `common/spec-format-excerpt.md`: quoted from the checker's source and its spec-format
  document, with file:line.

## The 29 units

| tag | spec | claim kind |
|---|---|---|
| u01 | common/specs/u01.json | tvd_under_cfl |
| u02 | common/specs/u02.json | positive_under_cfl |
| u03 | common/specs/u03.json | monotone_under_cfl |
| u04 | common/specs/u04.json | consistent |
| u05 | common/specs/u05.json | monotone_under_cfl |
| u06 | common/specs/u06.json | positive_under_cfl |
| u07 | common/specs/u07.json | positive_under_cfl |
| u08 | common/specs/u08.json | consistent |
| u09 | common/specs/u09.json | positive_under_cfl |
| u10 | common/specs/u10.json | monotone_under_cfl |
| u11 | common/specs/u11.json | consistent |
| u12 | common/specs/u12.json | tvd_under_cfl |
| u13 | common/specs/u13.json | positive_under_cfl |
| u14 | common/specs/u14.json | consistent |
| u15 | common/specs/u15.json | conservative |
| u16 | common/specs/u16.json | conservative |
| u17 | common/specs/u17.json | local_max_principle_under_cfl |
| u18 | common/specs/u18.json | tvd_under_cfl |
| u19 | common/specs/u19.json | tvd_under_cfl |
| u20 | common/specs/u20.json | positive_under_cfl |
| u21 | common/specs/u21.json | monotone_under_cfl |
| u22 | common/specs/u22.json | conservative |
| u23 | common/specs/u23.json | conservative |
| u24 | common/specs/u24.json | conservative |
| u25 | common/specs/u25.json | consistent |
| u26 | common/specs/u26.json | local_max_principle_under_cfl |
| u27 | common/specs/u27.json | positive_under_cfl |
| u28 | common/specs/u28.json | positive_under_cfl |
| u29 | common/specs/u29.json | local_max_principle_under_cfl |

## How to work

1. Read `common/lib/PhysVerify/Scheme.lean` first: `step`, `stepSum`, and each predicate used in part 1. Work out
   the stencil layout from the definitions themselves.
2. For each unit, read the spec and part 1 of its statement file. Map every `w k` (or state) to a stencil value.
   Compare each expression with the spec string node by node. Where the spec gives a numerical flux, form the
   update yourself. Check every hypothesis, and the range of `lam`, against the claim's parameter in the spec.
3. Check the statement against the claim kind's gloss and quantifier.
4. The same issue may recur across units (a library-level point, say). Report it once in `overall_notes` and
   refer to it from each unit it affects.

Do not soften findings, and do not invent them. If you cannot decide, say `unclear` and say what would settle it.

## Output

Write exactly one file, `/work/review.json`, and nothing else. It must be valid JSON of this form:

```json
{
  "units": [
    {
      "tag": "u01",
      "spec": "common/specs/u01.json",
      "kind": "the claim kind, as in the table",
      "encoding": "match | mismatch | unclear",
      "meaning": "match | mismatch | unclear",
      "verdict": "match | mismatch | unclear",
      "issues": [
        {
          "part": "encoding | meaning",
          "severity": "wrong claim | weaker than claimed | stronger than claimed | cosmetic",
          "what": "one or two sentences",
          "spec_quote": "the spec text, with file and key",
          "lean_quote": "the Lean text, with file:line",
          "site": {"slot": "parameters | hypothesis | body | negation", "lean_term": "Lean text, verbatim from part 1"}
        }
      ],
      "notes": "anything else, briefly"
    }
  ],
  "overall_notes": [
    {"what": "...", "units": ["tag", "..."], "quotes": ["file:line ...", "..."]}
  ]
}
```

Each issue's `site` says where it is in part 1. Its `slot` is one of:

- `parameters`: the binder block;
- `hypothesis`: one hypothesis;
- `body`: the conclusion;
- `negation`: whether the statement begins with `¬`.

As its `lean_term`, quote the smallest Lean subterm that contains everything you object to, copied verbatim from part 1.
List at most 3 issues per unit.

`verdict` is `mismatch` if either part is a mismatch, otherwise `unclear` if either part is unclear, otherwise
`match`. A unit may have `match` with an empty `issues` list. Give all 29 units, in the order of the table above.

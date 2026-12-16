# Write b1.py: a deterministic checker of Lean statements against their specs

You work alone in a sandbox: no repository, no git, no network. Everything you get is under `/work/` (listed below)
and in this brief. Write exactly one file, `/work/b1.py`. Scratch files go in `/tmp`.

## What to build

A Python program, `b1.py`, that does the task in "The reviewers' task" (at the end of this brief) mechanically. It
reads a bundle of Lean statements, each written for a spec and a named claim kind, and decides for each statement
whether it says what the spec claims for that claim kind: `match`, `mismatch` or `unclear`. For a mismatch it says
where the statement differs from what it should say. The approach is yours: parse the statements, normalise them,
build what each one should say, and compare term by term. Decide what to normalise from the library, the spec format
and the examples; nothing else about the inputs is given to you.

Hard rules:

- Python 3.12, standard library only. No third-party package, and no module is provided: write your own parser.
- Deterministic: the same input gives the same output bytes. Iterate in sorted order, use no randomness, no time or
  date, no environment variable, no `hash()` of strings, no dependence on dictionary order you did not fix.
- No network, no call to any language model or other service, no subprocess (no Lean, no shell tool). Read only
  the directories named on the command line; write only the output.
- It must finish in a few minutes for a bundle of about 120 statement files; a single statement can be 25,000
  characters long.

## Command line

```
python3 b1.py BUNDLE [--reference REFDIR] [--out FILE]
```

- `BUNDLE` is a directory laid out as the reviewers see `/work/` in their task: `BUNDLE/common/` (the files listed
  under "What you have" below, plus `common/specs/<tag>.json`, one spec per unit) and
  `BUNDLE/bundles/x/statements/<tag>.lean`, one statement file per unit. The units are the statement files, sorted
  by tag (the file name without `.lean`).
- `--reference REFDIR` (reference mode): `REFDIR/<tag>.lean` holds, for a unit, a reference statement in the same
  file format: a statement that says what the spec claims for the unit's claim kind. In this mode compare the unit's
  statement with its reference (you may still read the spec). A unit without a reference file is judged as in the
  plain mode.
- Without `--reference` (plain mode): compare the statement with what the spec and the claim kind call for, built
  from the spec and the files in `common/`.
- `--out FILE`: write the output there; without it, to standard output. Write it as
  `json.dumps(obj, ensure_ascii=False, indent=1) + "\n"`, keys in the order given below, UTF-8.

### The statement file format

Each `<tag>.lean` begins with a comment block `/-! # <tag> ... -/` whose second line is

```
spec: common/specs/<tag>.json, claim kind `<claim kind>`
```

and which then gives a variable-layout table (written by a script: do not trust it). Then come the lines

```
-- 1. The statement.
def <tag>_statement : Prop :=
  <the statement, on one line>
```

and, for some units, a second definition `def <tag>_statement_2 : Prop :=` in the same form: a theorem that says
every argument of a `Real.sqrt` in the first is >= 0 under the same hypotheses. Part 1 is these definitions and
nothing else. After it come `-- 2. Its pieces ...` (comment lines), `-- 3. ...` and a block `/-! 4. Decoded ... -/`:
aids printed by a script, which you must not trust. In a tag, `-` becomes `_` in the definition names.

## The output

```json
{
 "units": [
  {
   "tag": "<tag>",
   "spec": "common/specs/<tag>.json",
   "kind": "<claim kind, as in the header>",
   "encoding": "match | mismatch | unclear",
   "meaning": "match | mismatch | unclear",
   "verdict": "match | mismatch | unclear",
   "issues": [
    {
     "part": "encoding | meaning",
     "severity": "wrong claim | weaker than claimed | stronger than claimed | cosmetic",
     "what": "one or two sentences",
     "spec_quote": "",
     "lean_quote": "",
     "site": {"slot": "parameters | hypothesis | body | negation", "lean_term": "..."}
    }
   ],
   "notes": ""
  }
 ],
 "overall_notes": []
}
```

- One entry per statement file, sorted by tag. `verdict` is `mismatch` if `encoding` or `meaning` is, otherwise
  `unclear` if either is, otherwise `match`. Use `unclear` when the program cannot decide (a statement it cannot
  parse, a form it does not know) and say why in `notes`.
- A `match` unit has `"issues": []`. A `mismatch` unit has 1 to 3 issues, the most important first; at most 3.
- `site.slot` names the part of the statement the difference is in:
  - `negation`: the leading `¬`, present in the statement and not in what it should say, or the other way round;
  - `parameters`: the leading `∀` / `∃` binders (their quantifier, names, number or types);
  - `hypothesis`: a premise on the parameters, before the conclusion (for example a bound on `lam`);
  - `body`: anything in the conclusion, including the function and the domain the predicate is applied to.
- `site.lean_term` is copied from part 1 of the statement file (whitespace may differ): the smallest subterm of the
  statement that differs from what it should say. When the difference is a leading `¬`, it is the whole negated
  statement.
- `spec_quote` and `lean_quote` may be empty strings. `overall_notes` may be `[]`.

This is the reviewers' output form (their task's "Output" section) with `site` added to every issue, so the same
script reads both.

## What you have in /work

- `/work/common/lib/PhysVerify/Scheme.lean`: the Lean library the statements are written against (proofs replaced
  by `sorry`, comments removed). Read `step` and `stepSum` for which variable is which stencil value, and each
  predicate's definition.
- `/work/common/spec-format-excerpt.md`, `/work/common/functions.md`, `/work/common/claimkinds-excerpt.md`: how a
  spec is read, the functions a spec may use, and what each claim kind means. They are the files the reviewers get
  under `common/`; the specs themselves come with each bundle.
- `/work/examples/e01.json` ... `e12.json`: example pairs. Each has `claim_kind`, `spec` (the spec object, as it
  would be in `common/specs/<tag>.json`), `reference_statement` (a statement that says what the spec claims for the
  claim kind), `statement` (another statement for the same spec and kind), `verdict` (the right verdict for
  `statement`), `issues` (for a mismatch, with `site`) and `notes`. They show the format and a few ways two texts can
  differ. They are not a sample of the bundles `b1.py` will be run on, which hold more claim kinds and forms.

No bundle is staged. To test, build small bundles in `/tmp` from the examples (the file format above), with and
without a reference directory.

## The statement forms of the library

Every statement is about one spec and one claim kind. The forms, schematically:

- A claim that holds: `∀ (lam p ... : ℝ), <premises on lam and the params> → <conclusion>`, the binders written in
  any of Lean's ways (`∀ lam : ℝ,`, `∀ (lam : ℝ) (g : ℝ),`, `∀ lam > 0,` ...). The conclusion is one of:
  - `NonnegComb (fun w : Fin 5 → ℝ => H)`, `TVD (...)`, `LocalMaxPrinciple (...)`, `MonotoneVec (...)`: H, the
    update, an expression in `w 0`, ..., `w 4` and `lam`;
  - `MonotoneOn3 C (fun um1 u0 up1 : ℝ => H)`: C a domain `fun u : ℝ => ...`, H in three stencil values;
  - `Conserves D (fun qm2 qm1 q0 qp1 qp2 : Fin m → ℝ => H - q0 k)`: D a domain on states, the components of a state
    `q 0`, `q 1`, ...;
  - an identity `∀ q : Fin m → ℝ, D q → F = f` (a consistency claim);
  - an inequality `0 ≤ Q`, Q in two states `uL uR` and `lam` (an entropy claim), possibly under premises on them.
- A claim that fails: `¬ (<a statement of the form above>)`.
- A unit may have the second definition `_statement_2` (square-root arguments >= 0).
- Names may be written in full or short (`PhysVerify.Scheme.TVD`, `Scheme.TVD`, `TVD`). Numerals may carry a type
  (`(2 : ℝ)`, `(2 : ℕ)`). The functions `Real.sqrt`, `|x|` / `abs`, `max` and `min` occur; `x ^ n`, `x⁻¹`, `/`,
  unary `-` and `if ... then ... else ...` too.

The statements were written by different writers, so the same claim can come in different texts.

## The reviewers' task (verbatim)

What follows, between the two marker lines, is the task given to the people and models who review these bundles by
hand. In it, "you" is the reviewer, and the reviewer writes `/work/review.json`; `{N}` and the unit table are filled
in per bundle. Your deliverable is `b1.py`, whose output has the form above.

----- BEGIN THE REVIEWERS' TASK -----
<<REFEREE_PROMPT: path of the committed seeded-referee prompt>>
----- END THE REVIEWERS' TASK -----

## Before you finish

- `/work/b1.py` starts with a docstring: what it does, the command line, the output form, and what it normalises.
- Run it on bundles you built from all twelve examples, in both modes, twice each, and check that the two outputs of
  each run are byte-identical. Check that every example's verdict comes out as the example says, in reference mode
  at least; say in the docstring which ones do not and why.
- Write no other file in `/work`.

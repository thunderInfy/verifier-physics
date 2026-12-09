<!--
IMEX stage 2, step (c): blind triage brief (benchmark/prereg, the IMEX stage 2 entry). Inputs built by
benchmark/imex_s2/make_triage_inputs.py; the exact sandbox files are listed in SANDBOX_FILES.txt and hashed in
INPUT_HASHES.json.
Disclosure: two blind writers, same model, so blind but not independent; the agreement count is a consistency measure,
not inter-rater reliability.
-->
# Triage brief

You are given a list of claims about time-stepping methods in numerical software packages, and the documentation
text each claim was extracted from. For each claim, say which property of the method it asserts.

## Your files

- `TRIAGE_ITEMS_w*.json`: a JSON list of items. Each item has exactly these fields:
  - `id`: an opaque identifier (e.g. `T017`). Use it in your output.
  - `repo`: the package the claim is about (`owner/name`), or null when the text is not from a package.
  - `function`: the function or type name the claim is about, as stated, or null.
  - `scheme`: the scheme name as stated, or null.
  - `stated_order`: the order of accuracy as stated, or null when none was stated.
  - `evidence`: the verbatim text the claim was taken from, a list of `{file, lines, quote}`: `file` is a path inside
    that package's documentation folder, `lines` the line range `[first, last]` in that file, and `quote` the text
    (whitespace may be collapsed). `file` and `lines` are null when the text is not from a documentation file.
- Documentation folders, one per package, named `<owner>__<name>` (e.g. `CliMA__ClimaTimeSteppers.jl`). You may search and read
  them to understand an item's context (about 2 MB in all: search them, do not read them whole). Not every item's package has a folder here; then work from the quotes.

Work only from these files. Do not use the web, and do not use anything you remember about these packages or the
methods they name: if the given text does not say it, it is not stated.

## Classes

Put each claim in one class from this list (copied verbatim from our pre-registered plan):

order | A-stable | L-stable | IMEX order | same-abscissae | OUT: multistep | OUT: rosenbrock_w | OUT: solver_tolerance | OUT: parametrised_family | OUT: not_a_tableau_claim | OUT: triage_disagreement (set only by the disagreement rule below, never by a writer)

You may NOT use `OUT: triage_disagreement`: it is an outcome we assign afterwards when two answers conflict, not a
class you can choose. Every other class is open to you.

Short glosses (ours, to fix the vocabulary, not a hint about any item):
- `order`: the claim states the order of accuracy of one Runge-Kutta coefficient table (Butcher tableau).
- `A-stable`, `L-stable`: the claim states that property of a Runge-Kutta method's stability function.
- `IMEX order`: the claim states the order of accuracy of an implicit-explicit (additive) Runge-Kutta pair as a pair.
- `same-abscissae`: the claim states that the implicit and explicit tables of a pair share their abscissae (c).
- `OUT: multistep`: the method is a linear multistep method (uses more than one previous step), not Runge-Kutta.
- `OUT: rosenbrock_w`: the method is a Rosenbrock or W-method (linearly implicit), not a Runge-Kutta table.
- `OUT: solver_tolerance`: the claim is about a nonlinear or linear solver, a tolerance or a convergence setting, not
  about the time-stepping method's coefficients.
- `OUT: parametrised_family`: the claim is about a family of methods with a free parameter rather than one fixed
  table.
- `OUT: not_a_tableau_claim`: anything else that is not a statement of one of the properties above about a fixed
  Runge-Kutta table or pair.

## Several properties in one claim

If a claim asserts several properties (e.g. an order and a stability property), split it: one class per property.
Record every class the claim asserts. Do not merge them and do not pick one.

## Citing

For each class you assign, cite where the text states it: the documentation file and line (`path:line`, a path
inside the package's folder), or the exact words of an evidence quote. If the property is not stated in the given
text but you still assign the class (e.g. you read it off a name), write `unstated` as the cite and say why in the
note.

## Output

Write one JSON file, `triage_out.json`, in your working directory: a list with exactly one object per item, every
`id` once:

```json
[
  {"id": "T017", "classes": ["order"], "cite": ["docs/src/x.md:12"], "note": ""},
  {"id": "T023", "classes": ["order", "L-stable"], "cite": ["docs/src/y.md:40", "unstated"], "note": "..."}
]
```

- `classes`: one or more classes from the list above, one per property the claim asserts (one entry if it asserts
  one property; an OUT class is normally alone).
- `cite`: a list of the same length as `classes`; `cite[i]` supports `classes[i]`.
- `note`: free text, may be empty; say here what you were unsure about.

Check before you finish that the file is valid JSON and that every item id appears exactly once.

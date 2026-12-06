# Task: write the time-stepping claims this documentation makes

You are given one folder: a copy of the documentation of one software repository. It holds the repository's README,
the files of its docs/ (or doc/) tree, and, under `_docstrings/`, the docstrings of its Python and Julia source
files (for each: the qualified name, a `signature:` line with the definition line only, and the docstring). Code
blocks that define code were removed by a script and replaced by the line `[code block removed]`; blocks that only
call an API were kept. `MANIFEST.json` lists the files; it is not documentation and is never evidence.

Work only from these files. You see nothing else of the repository and you must not look for anything else: no
other folder, no web, no memory of the package. If something is not written in these files, it is unstated.

## What to write

Write one file, `claims.json`, in your working folder: a JSON list of claim objects, one per time-stepping method the
documentation describes (a scheme the docs present for advancing a solution in time, e.g. a Runge-Kutta method, a
multistep method, an IMEX scheme). If the docs describe no time stepping at all, write `[]`.

- Claim only a function, type or method that the package documents as its own: one its API reference or
  docstrings document, or one that examples import or call from the package. Do not claim a function that a
  tutorial, example or notebook defines itself for illustration. If the docs describe no time-stepping method the
  package provides, write `[]`.

The claim language and the reading rules below are copied verbatim from the protocol; follow them exactly.

- 15.A1 CLAIM LANGUAGE v0. One JSON object per claim; the loader refuses unknown fields. Fields:
  - repo (string): owner/name, fixed by us.
  - function (string): API name as written in the docs (often an algorithm type or solve call, not the step map); null if the docs never name one.
  - scheme (string): scheme name as the docs give it (e.g. "SSPRK33", "Heun").
  - tableau_source (enum cited / in_docs / unstated, plus a string): literature citation or doc location; never code.
  - order (int or null): claimed classical order p; null if the docs don't state one.
  - contract (enum STATE / INCREMENT / unstated): what one call returns.
  - eltype (string or unstated): number type the docs promise.
  - time_dependence (enum autonomous / non-autonomous / unstated): which ODE class the order claim covers.
  - method_class (enum explicit_rk / low_storage_rk / imex / implicit / multistep / other): as stated in the docs.
  - doc_evidence (list of {file, line range, quote <= 200 chars}): every field above must trace here, else unstated.
- 15.A2 READING RULES (pre-stated).
  - R5-1. time_dependence unstated => the order is read as non-autonomous (general y' = f(t, y)), the standard meaning of an RK order claim. An autonomous-only order counts only when the docs say "autonomous".
  - R5-2. Writers record order only as the docs state it (else null). At load time the SAME closed R4-(i) DATA name list (no additions) fills order for a null-order claim whose scheme name is on the list; such claims are labelled 'order via closed list' and counted separately. Null order and not on the list => recorded, not scorable.
  - R5-3. A field with no doc_evidence line must be unstated/null. Off-schema fields => file refused (as G1).

## File format: how each field is written in JSON (exact keys; any other key makes the whole file refused)

```
{
  "repo": "<owner/name: copy the value of \"repo\" from MANIFEST.json>",
  "function": "<API name exactly as written in the docs>" or null,
  "scheme": "<scheme name exactly as the docs give it>" or null,
  "tableau_source": {"kind": "cited" | "in_docs" | "unstated", "text": "<citation or doc location>" or null},
  "order": <positive integer> or null,
  "contract": "STATE" | "INCREMENT" | "unstated",
  "eltype": "<number type the docs promise>" or "unstated",
  "time_dependence": "autonomous" | "non-autonomous" | "unstated",
  "method_class": "explicit_rk" | "low_storage_rk" | "imex" | "implicit" | "multistep" | "other",
  "doc_evidence": [
    {"file": "<path relative to the folder that holds MANIFEST.json>",
     "lines": [<first line>, <last line>],
     "quote": "<text copied from those lines, at most 200 characters>",
     "fields": ["<names of the fields this line supports>"]}
  ]
}
```

One complete claim object, for an invented repository (the names, file and lines are made up; only the shape
matters):

```json
{
  "repo": "example-org/ExampleSolver",
  "function": "SSPStepper",
  "scheme": "SSPRK33",
  "tableau_source": {"kind": "cited", "text": "Shu and Osher (1988)"},
  "order": 3,
  "contract": "unstated",
  "eltype": "unstated",
  "time_dependence": "unstated",
  "method_class": "explicit_rk",
  "doc_evidence": [
    {"file": "docs/timestepping.md",
     "lines": [12, 14],
     "quote": "SSPStepper implements the three-stage, third-order SSP Runge-Kutta method SSPRK33 of Shu and Osher (1988).",
     "fields": ["function", "scheme", "tableau_source", "order", "method_class"]}
  ]
}
```

- `scheme` is null if the docs name no scheme; a null scheme needs no evidence item.
- `tableau_source.text` is null exactly when `kind` is "unstated". "cited": the docs cite a paper or book for the
  method's coefficients (text: the citation as written). "in_docs": the docs themselves give the coefficients or the
  formulas (text: the file and the place).
- `doc_evidence`: line numbers count from 1 in the file as given; `quote` must appear in those lines word for word
  (differences in spaces and line breaks are ignored); `fields` names one or more of function, scheme,
  tableau_source, order, contract, eltype, time_dependence, method_class. Every field you fill with a value must be
  named by at least one evidence item; `method_class` always needs one. A field no evidence item
  supports must be null or "unstated".
- Evidence is checked mechanically against the files: a quote that is not in the cited lines, a line range past the
  end of a file, or a file that is not in the folder voids the claim file.

## Rules for reading

- Every value comes from what the documentation states. If the docs do not state it, write null / "unstated". Do not
  guess, do not fill in what you know about a method from elsewhere.
- Never infer an order from a scheme's name. If the docs say "SSPRK33" but never state its order, the order is
  null (that is done later, not by you). Write the order only when the docs state it in words or numbers.
- `method_class` is as the docs state or plainly describe it (e.g. "explicit Runge-Kutta", "low-storage", "IMEX",
  "implicit", "multistep", "BDF", "Adams"). If the docs give no class, or a class outside the list, use "other".
- `function` is the name a user calls or passes, as written in the docs (often an algorithm type or a solve call);
  null if the docs never name one.
- `contract`: "STATE" if the docs say one call returns (or overwrites with) the new state, "INCREMENT" if it returns
  the change / increment; otherwise "unstated".
- One claim per method. If the docs list several methods (a table of schemes, a list of algorithm types), write one
  claim for each, each with its own evidence.
- Write only `claims.json`, valid JSON, a list (possibly empty).

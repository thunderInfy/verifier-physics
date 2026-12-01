# Repair brief

You are a repair session. A spec writer wrote a file of specifications (specs) in the formal language of a
checker. Each spec was then read by the checker's validation, without running any check, and some specs were
refused. You may repair the refused specs, once. You write one file. You work alone and only inside your working
folder.

You cannot run the checker or its validation: no code of it is in your folder. You change no entry, no relation
and no spec that was not refused.

## What is in your working folder

Under `benchmark/later_readings/`, two files, each named by the start of its name:

- `specs_....json`: the spec writer's file (the first draft). `entries` says which claim each spec is for;
  `specs` holds the specs by name.
- `specs_..._validation.json`: the result of the validation of the first draft. Under `specs`, for each spec
  name, either `"ok"` or the list of its errors. Each error names the spec, the key and the rule it breaks.

Besides this brief, nothing else is given to you.

## What to do

1. Read the validation file in full.
2. For each spec whose value in the validation file is a list of errors, read the spec in the first draft and
   the entries that name it, and write a corrected spec that removes every error listed for it. Change only what
   the errors require; keep the rest of the spec as the writer wrote it. If you cannot remove the errors of a
   spec, leave that spec out of your file.
3. Write one file, `repair.json`, at the top of your working folder, in the shape below.
4. When `repair.json` is final, stop. Only that file is collected. Scratch files of your own may be written
   inside your working folder.

## The file

```json
{"reader": "r1",
 "repairs_sha256": "<sha256sum of the specs_... file>",
 "validation_sha256": "<sha256sum of the specs_..._validation.json file>",
 "specs": {"<name>": {}}}
```

- `reader` is the value of `reader` in the first draft.
- `specs` holds ONLY specs whose value in the validation file is a list of errors, each under the name it has in
  the first draft. A spec whose value is `"ok"`, or a name that is not in the first draft, makes the file
  refused. No new spec, no renamed spec.
- The entries are not repaired: do not write `entries`. A spec keeps the claim kinds of the entries that name it.

## Rules for a repaired spec

- The repaired spec states the same claim as the first draft, for the same kinds. Do not change what it states
  to make it pass; only remove what the errors name (a key the kind does not read, an undeclared symbol, a range
  whose lower end is above its upper end, a bound of the wrong sign, an empty list, a missing key the rule
  names).
- **Numbers.** Write numbers as fractions or short decimals; no exponent notation.
- **Every symbol is declared**: in a flux or an update, a name is a variable with a fixed meaning there, `lam`,
  or a param.
- Do not write `named_claims`.

## Rules

- Do not use the network in any way: no URL, no web search, no download, no package installation, no command
  that opens a connection.
- Do not try to read, list or search anything outside your working folder.
- Do the work yourself, in this one session. Do not start another session or hand items to a helper session.
- Do not edit any file you were given.
- Do not look for the source of a sentence.
- Do not ask, and do not try to work out, what verdict a spec would get or what the right answer for an item
  is.

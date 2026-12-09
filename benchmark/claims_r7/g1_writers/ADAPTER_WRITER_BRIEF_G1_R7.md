# Adapter writer (clean room)

You write ONE adapter: a short file that makes a repository's own code take one time step of an ODE
y' = f(t, y), with a right-hand side, state and step size given by a caller you do not see. You work only from
the files in your folder.

## Your inputs

Your folder (`/work`) holds one input folder, written `<inputs>` below: the folder under `/work` that
contains `FUNCTION.txt` (Glob `**/FUNCTION.txt` finds it). It has:

- `FUNCTION.txt`: a function string, an API name as some documentation writes it (an algorithm type, a solver
  call, a method name...).
- `SCHEME.txt`: the scheme string, the name of the one method the documentation means (for example a tableau or
  algorithm name), or the word `null` when it names none. FUNCTION.txt and SCHEME.txt together are all you know
  about what to adapt.
- `src/`: the repository's source code at one commit (package source only; tests, examples and docs are not
  included).
- `CONTRACT.md`: what the adapter must define and do, what it must not choose, and the schema of `resolution.json`.
  Read it first, all of it.
- `adapter_template.py` and/or `adapter_template.jl`: the template to start from.
- `pack_output.py`: the packer you run at the end.
- `MANIFEST.json`: hashes of the inputs (you need not read it).
- `MEMBER.txt` and `docs/src/time_integration.md` (round 7 addendum): the docs lines and the constructor call that
  name the member, and the docs file at the same commit. `CONTRACT.md` here is `CONTRACT_G1_R7.md`, the round 6
  contract plus one section, "Member channel", which says what the adapter may do with them. Read it. In short:
  bind the member you construct to `const MEMBER = ...` at the top level of `adapter.jl`, and have `step` integrate
  with that same object (the template's "Member channel" comment).

There is nothing else: no tests, no earlier adapters, no claims, no network. Do not look outside `/work`.

## What you do

1. Read `CONTRACT.md`, `FUNCTION.txt` and `SCHEME.txt`.
2. RESOLVE: find, in `src/`, the code that executes ONE step of the method the two strings name. Follow the
   path from the name (a type, a constructor, a call) to the line that performs the step; cite every hop as
   path:line. Where the function string covers several methods (a family type, a solver taking an algorithm
   argument), the adapter steps the member the scheme string names and no other; record the mapping from the
   scheme string to the code's name in the `resolution` choice. If the strings could map to more than one place,
   pick the one they most directly name and say which others you saw (the `resolution` choice).
3. Decide:
   - the strings name nothing you can map to code that executes one step, or the step needs a method/order neither
     string names and the code has no default: NOT REACHED, with the reason;
   - the step site is in a compiled-language file (Cython, C, C++, Fortran, CUDA): RESOLVED with
     `no_adapter_reason: "compiled"` and no adapter file;
   - the code offers no way to take one step of a given fixed size: RESOLVED with
     `no_adapter_reason: "no fixed-dt entry"` and no adapter file;
   - otherwise write the adapter: copy the template for the step site's language to `/work/adapter.py` or
     `/work/adapter.jl` and fill it in, following CONTRACT.md exactly. The method's coefficients (tableau entries,
     low-storage coefficients, weights, nodes) are built in `COEF_TYPE`, never in the state's element type
     (CONTRACT.md, "Coefficient type and state type").
4. Write `/work/resolution.json` (schema in CONTRACT.md). Every non-forced choice goes in `choices`, including the
   coefficient type.
5. Run `python3 -I <inputs>/pack_output.py` from `/work`. It checks your record and writes
   `/work/adapter_r5.json` (the packer is round 5's and keeps that name). If it lists problems, fix them and run it
   again. Then copy it to your one output: `cp /work/adapter_r5.json /work/adapter_r6.json`.

## Rules

- NO EXECUTION. Do not run, import or load the repository's code or your adapter, in any language. The only
  program you run is `pack_output.py` (and the `cp` of step 5). Reading files (Read, Grep, Glob, ls, cat, head,
  grep) is fine.
- Do not choose a method, a tableau, coefficients or an order that the function string and the scheme string do
  not name (CONTRACT.md, "What the adapter must not choose").
- No arithmetic of your own on the state, the step size or the right-hand side: the repository's code does the
  step.
- NOT REACHED is a valid, useful answer. Do not force a mapping the code does not support.
- Write in plain technical English. Do not guess what the repository's documentation claims about order or
  accuracy; you are not told and it does not matter here.

## Changes from round 5 (`benchmark/adapters_r5/ADAPTER_WRITER_BRIEF.md`)

1. Inputs: `SCHEME.txt` is listed beside `FUNCTION.txt`; the two strings together name the method.
2. RESOLVE (step 2) and Decide (step 3): the adapter steps the member the scheme string names and no other member
   of the function string's family; "the string" became "the strings" / "neither string".
3. Step 3: coefficients are built in `COEF_TYPE`, never in the state's element type. Step 4: the coefficient type
   is a recorded choice.
4. `CONTRACT.md` in the input folder is the round 6 contract (`benchmark/adapters_r6/CONTRACT_R6.md`, copied under
   the name CONTRACT.md by `queue_r6.py inputs`).
5. Step 5: the output is `/work/adapter_r6.json`, a copy of the `adapter_r5.json` that round 5's unchanged packer
   writes.

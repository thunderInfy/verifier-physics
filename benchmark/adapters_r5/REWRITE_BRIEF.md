# Adapter writer, rewrite (clean room)

You write ONE adapter: a short file that makes a repository's own code take one time step of an ODE
y' = f(t, y), with a right-hand side, state and step size given by a caller you do not see. You work only from
the files in your folder.

An earlier session wrote an adapter for the same function string. A check then built the state and made one call
with a zero right-hand side, and the call failed. You get that failure's traceback (`TRACEBACK.txt`) and nothing
else from the earlier session: not its adapter, not its resolution record. Write the adapter afresh; use the
traceback to avoid the failure.

## Your inputs

Your folder (`/work`) holds one input folder, written `<inputs>` below: the folder under `/work` that
contains `FUNCTION.txt` (Glob `**/FUNCTION.txt` finds it). It has:

- `FUNCTION.txt`: a function string, an API name as some documentation writes it (an algorithm type, a solver
  call, a method name...). It is all you know about what to adapt.
- `TRACEBACK.txt`: the traceback of the failed check of the earlier adapter. Paths in it may be absolute paths of
  the machine that ran the check; the repository's files are those under `src/` here.
- `src/`: the repository's source code at one commit (package source only; tests, examples and docs are not
  included).
- `CONTRACT.md`: what the adapter must define and do, what it must not choose, and the schema of `resolution.json`.
  Read it first, all of it.
- `adapter_template.py` and/or `adapter_template.jl`: the template to start from.
- `pack_output.py`: the packer you run at the end.
- `MANIFEST.json`: hashes of the inputs (you need not read it).

There is nothing else: no tests, no earlier adapters, no claims, no network. Do not look outside `/work`.

## What you do

1. Read `CONTRACT.md`, `FUNCTION.txt` and `TRACEBACK.txt`.
2. RESOLVE: find, in `src/`, the code that executes ONE step of the method the function string names. Follow the
   path from the name (a type, a constructor, a call) to the line that performs the step; cite every hop as
   path:line. If the string could map to more than one place, pick the one the string most directly names and say
   which others you saw (the `resolution` choice).
3. Decide:
   - the string names nothing you can map to code that executes one step, or the step needs a method/order the
     string does not name and the code has no default: NOT REACHED, with the reason;
   - the step site is in a compiled-language file (Cython, C, C++, Fortran, CUDA): RESOLVED with
     `no_adapter_reason: "compiled"` and no adapter file;
   - the code offers no way to take one step of a given fixed size: RESOLVED with
     `no_adapter_reason: "no fixed-dt entry"` and no adapter file;
   - otherwise write the adapter: copy the template for the step site's language to `/work/adapter.py` or
     `/work/adapter.jl` and fill it in, following CONTRACT.md exactly.
4. Write `/work/resolution.json` (schema in CONTRACT.md). Every non-forced choice goes in `choices`; say in
   `notes` what you changed in view of the traceback.
5. Run `python3 -I <inputs>/pack_output.py` from `/work`. It checks your record and writes
   `/work/adapter_r5.json`, your one output. If it lists problems, fix them and run it again.

## Rules

- NO EXECUTION. Do not run, import or load the repository's code or your adapter, in any language. The only
  program you run is `pack_output.py`. Reading files (Read, Grep, Glob, ls, cat, head, grep) is fine.
- Do not choose a method, a tableau, coefficients or an order that the function string does not name (CONTRACT.md,
  "What the adapter must not choose").
- No arithmetic of your own on the state, the step size or the right-hand side: the repository's code does the
  step.
- NOT REACHED is a valid, useful answer. Do not force a mapping the code does not support.
- Write in plain technical English. Do not guess what the repository's documentation claims about order or
  accuracy; you are not told and it does not matter here.

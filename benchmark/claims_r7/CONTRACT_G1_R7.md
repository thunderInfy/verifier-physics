# Adapter contract (round 6)

Copied from `benchmark/adapters_r5/CONTRACT.md`; every change is listed in "Changes from round 5" at the end.

An adapter makes the repository's own code take ONE time step of an ordinary differential equation y' = f(t, y)
whose right-hand side f, start time t, state y and step size h are given by the caller. The caller is a separate
program that is not part of your input; it supplies its own number types for y, t and h, so the adapter must not
assume floating-point numbers. The element type of y need not be a real number at all: it supports +, - between
two of its values and *, / by a real number, and little else (no conversion to a float, no construction from an
integer, no comparison).

Your input has two strings: FUNCTION.txt (the function string) and SCHEME.txt (the scheme string the claim names,
or the word `null` when the claim names none). Together they name the one method this adapter takes a step of.

## What the adapter file must define

Python (`adapter.py`, from `adapter_template.py`):

- `GLUE = (os.path.abspath(__file__),)`
- `COEF_TYPE`: the number type the method's coefficients are built in (see "Coefficient type and state type").
- `CONTRACT`: `"state"` if one call returns the new state, `"increment"` if it returns y_next - y_n (or a scaled
  update that the code itself adds to the state elsewhere: say which in resolution.json `notes`).
- `SHAPE`: `None` for a scalar state, or a tuple such as `(2,)`.
- `maps(src)`: `src` is the path of the repository's source root (the folder you see as `src/`, at the same commit);
  returns a dict with exactly one entry `{label: step}`.
- `step(t, y, h, f)`: see below.

Julia (`adapter.jl`, from `adapter_template.jl`): top-level `CONTRACT`, `SHAPE` (`nothing` or a tuple),
`COEF_TYPE` and `step(t, y, h, f)`. The file is included into a fresh module with the repository's package environment active.

## What `step(t, y, h, f)` does

1. BUILD the state: from y, in the form the code expects (its own state type, array, field of an object). Keep y's
   element type: no conversion to Float64 / float, no copy into an array of a fixed element type; work arrays come
   from y itself.
2. INJECT the right-hand side: f(t, y) returns dy/dt with the shape of y. Pass it to the code as its right-hand
   side. A wrapper may only adapt the calling convention (argument order, in-place output, unused parameters);
   it contains no other arithmetic.
3. FIX dt: pass h as the step size. Nothing may change it during the call (no adaptive control, no clipping to an
   end time that h would cross: choose an end time far enough away and record it as a choice).
4. CALL one step: exactly one call of the code that executes one step.
5. RETURN the output: the state or increment the code produced, read out of its objects, with no arithmetic of ours.

## Coefficient type and state type

The method's coefficients (tableau entries, low-storage A/B/C, weights, nodes) are numbers of `COEF_TYPE`, never of
the state's element type. Where the code derives its coefficient type from the state (for example
`tableau(alg, eltype(du))` in its set-up), building them that way fails when the state holds the caller's numbers:
call the code's own coefficient constructor with `COEF_TYPE` and pass the result to the code's next set-up step, as
the code itself does. `COEF_TYPE` is `Float64` / `float` when the code writes its coefficients as decimal literals
and `Rational{BigInt}` / `fractions.Fraction` when it writes them as exact integers or rationals; record it as a
non-forced choice with `"what": "coefficient type"`. The coefficients' values are the code's: the type changes how
they are stored, never which coefficients are used.

Every call builds everything afresh (no state carried between calls; the caller calls step many times). Nothing is
printed, no file is written except the construction log of the template, no network, no randomness.

Construction failures: wrap the building of the repository's objects (not the step call) in the template's
try/catch, which logs the failure and raises `AdapterConstructionFailed`. The smoke check calls `step` twice: once
with Float64 numbers and once with the same number types the caller uses (state elements that are not real numbers,
exact t and h); both calls must construct and return.

## What the adapter must not choose

The adapter must not choose a method, a tableau, a coefficient set or an order beyond what the function string and
the scheme string name. Where the code needs such a value:

- the function string or the scheme string names it (a type, a constructor, a keyword value, a method name written
  in either string): use it, and record the mapping from the scheme string to the code's name in the `resolution`
  choice;
- neither string names it and the code has a default (a default argument, a default constructor): use the
  default and record it as a non-forced choice with `"what": "default method/order"`, the default in `value` and
  the path:line of the default in `cite` (never null);
- neither string names it and the code has no default: do not pick one. Write NOT REACHED with the reason
  `step needs a method/order the function string does not name` (the round 5 text, kept verbatim so the two rounds'
  records read the same way).

Everything else the code does not force (state shape, end time, parameters the step only forwards, mesh or domain
set-up, solver options left at defaults) is a non-forced choice: make the smallest one the code accepts and record
it in `choices`.

## Resolution record (`resolution.json`)

One JSON object, exactly these keys:

| key | value |
|---|---|
| `schema` | `"adapters_r5/resolution v1"` |
| `function` | the content of FUNCTION.txt, verbatim |
| `status` | `"RESOLVED"` or `"NOT REACHED"` |
| `reason` | NOT REACHED: why the string cannot be mapped to code that executes one step (non-empty); RESOLVED: `null` |
| `step_site` | `{"path": "<path under src/>", "line": <int>}`: the line of the code that executes one step; `null` iff NOT REACHED |
| `language` | language of the step site's file: `"python"`, `"julia"`, `"cython"`, `"c"`, `"c++"`, `"fortran"`, `"cuda"` or `"other"`; `null` iff NOT REACHED |
| `call_path` | list of `{"path", "line", "what"}`, one per hop from the function string to the step site (may be empty for NOT REACHED) |
| `adapter_file` | `"adapter.py"` (python), `"adapter.jl"` (julia) or `null` |
| `no_adapter_reason` | `null` when there is an adapter file or the status is NOT REACHED; otherwise `"compiled"` (the step site is in a cython, c, c++, fortran, cuda or other file) or `"no fixed-dt entry"` (the code offers no way to take one step of a given size) |
| `contract` | the adapter's `CONTRACT` (`"state"` or `"increment"`); `null` when there is no adapter file |
| `choices` | list of `{"what", "value", "cite", "why_not_forced"}`: every non-forced choice (`cite` is a path:line or `null`). A RESOLVED record always has one entry with `"what": "resolution"`: the mapping of the function string to the step site, with the alternatives you saw in `why_not_forced`. A method, tableau, coefficient set or order the string does not name and you took from the code's default has one entry with `"what": "default method/order"` (RESOLVED only, `cite` a path:line) |
| `notes` | a string or `null` |

`pack_output.py` checks these rules and refuses a record that breaks one.

The record's schema stays `"adapters_r5/resolution v1"` and `pack_output.py` is round 5's, unchanged: `function` is
FUNCTION.txt verbatim; the scheme string is not a field of the record (it is in the input folder's SCHEME.txt and
MANIFEST.json).

## Changes from round 5

1. Key and inputs. A round 6 adapter answers one (repository, function, scheme) key, not one (repository, function)
   key. The input folder adds SCHEME.txt (the claim's scheme string verbatim, or `null`). A member the scheme string
   names counts as named (section "What the adapter must not choose"); the NOT REACHED reason text is unchanged.
2. Coefficient type separate from state type. New section "Coefficient type and state type"; the templates define
   `COEF_TYPE` and build coefficients in it, never in `eltype(y)`. Cause in the round 5 records: three
   ClimaTimeSteppers adapters failed construction at probe time with `MethodError: no method matching
   LinearForm(::Int64)`, because the code's set-up builds its tableau in the state's element type.
3. The caller's state may hold numbers that are not real numbers (first section), and the smoke check calls the
   adapter with those types as well as with Float64 (section "What `step(t, y, h, f)` does").
4. The rest (what step does, the resolution record, pack_output.py's rules) is round 5's text.

## Member channel (round 7, G1: trixi-framework/Trixi.jl #0 and #1 only)

Entry item 7 (PREREG_R7.md, entry "Round 7, G1"), quoted verbatim:

> 7. Contract: the member channel lets the adapter build `semi` from the docs lines named in MEMBER.txt, past the
>    contract's five inputs. Nothing else in the contract moves. Trixi.jl #2 stays UNDER-SPECIFIED (earlier entry).

For a key whose input folder holds MEMBER.txt:

- The adapter may evaluate the docs lines named in MEMBER.txt (their text in the folder's copy of the docs file, at
  the repository's record commit) to build `semi`.
- The adapter must construct the member from the docs constructor call that MEMBER.txt names.
- The adapter must not hard-code coefficients, must not read hashes from MEMBER.txt, and must not call
  `check_member` itself: the probe does that.
- The adapter binds the member it constructed to the module-level name `MEMBER`: in `adapter.jl`,
  `const MEMBER = <the constructor call>` at the top level of the file, so it is assigned before the first call of
  `step`; every call of `step` integrates with that same object and constructs no other member. (The member object is
  immutable, so keeping it between calls carries no state.) This rule is how the probe applies item 3 of the round 7
  writer entry: the probe reads `MEMBER` from the loaded adapter and checks that the steps run with it.

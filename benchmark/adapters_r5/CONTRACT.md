# Adapter contract (round 5)

An adapter makes the repository's own code take ONE time step of an ordinary differential equation y' = f(t, y)
whose right-hand side f, start time t, state y and step size h are given by the caller. The caller is a separate
program that is not part of your input; it supplies its own number types for y, t and h, so the adapter must not
assume floating-point numbers.

## What the adapter file must define

Python (`adapter.py`, from `adapter_template.py`):

- `GLUE = (os.path.abspath(__file__),)`
- `CONTRACT`: `"state"` if one call returns the new state, `"increment"` if it returns y_next - y_n (or a scaled
  update that the code itself adds to the state elsewhere: say which in resolution.json `notes`).
- `SHAPE`: `None` for a scalar state, or a tuple such as `(2,)`.
- `maps(src)`: `src` is the path of the repository's source root (the folder you see as `src/`, at the same commit);
  returns a dict with exactly one entry `{label: step}`.
- `step(t, y, h, f)`: see below.

Julia (`adapter.jl`, from `adapter_template.jl`): top-level `CONTRACT`, `SHAPE` (`nothing` or a tuple) and
`step(t, y, h, f)`. The file is included into a fresh module with the repository's package environment active.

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

Every call builds everything afresh (no state carried between calls; the caller calls step many times). Nothing is
printed, no file is written except the construction log of the template, no network, no randomness.

Construction failures: wrap the building of the repository's objects (not the step call) in the template's
try/catch, which logs the failure and raises `AdapterConstructionFailed`.

## What the adapter must not choose

The adapter must not choose a method, a tableau, a coefficient set or an order beyond what the function string
names. Where the code needs such a value:

- the function string names it (a type, a constructor, a keyword value written in the string): use it;
- the string does not name it and the code has a default (a default argument, a default constructor): use the
  default and record it as a non-forced choice with `"what": "default method/order"`, the default in `value` and
  the path:line of the default in `cite` (never null);
- the string does not name it and the code has no default: do not pick one. Write NOT REACHED with the reason
  `step needs a method/order the function string does not name`.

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

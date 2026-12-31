# C functions with branches, read as a list of paths

`CFile.extract_paths(name)` (`creader.py`) turns a function with branches into at most 256 paths. A path is an ordered
list of (comparison, true or false) and one formula per output. `extract(name)` still refuses every branch, also in a
called function. The extraction is **tested, not proved**: `branches.py` compares it with the compiled original.

**Read:** `if`, `else`, `else if`, `?:`, nested blocks with C scope and shadowing, `return;` in a branch (from a called
function it goes back to the caller), branches in called functions, and `< <= > >= == !=` between floats and doubles joined by
`&& || !`. Only comparisons that C evaluates are recorded, in C's order. Only the arm of `?:` that is taken is read.

**Refused, with the line:** a double, number, integer variable or assignment as a condition; an assignment inside a
comparison; a comparison of integers, or used as a number; a statement no path reaches, also when that is because of a
fixed integer; a variable or output not set on some path, named, even if that path is impossible; more than 256 paths,
with the count (from 4096 on, "at least"); loops, `long double`, `switch`, `goto`, function pointers.

## Parameters, assignments, casts, options (tested)
| | read | refused, with the line |
|---|---|---|
| by value | `double x`, `float x`; `int d` if the job fixes it, or a known integer as argument | other types, wrong number of arguments |
| arrays | of `double` or `float`: parameters `double *f`, `double u[]`, `double u[3]`, with or without `const`; local arrays `double v[3];` and `double v[3] = {...};` with one size written as a number (or left out before a list); `u[2]`, `u[d]`, `u[1 - d]` | an index that is not a known integer or is outside the size, every other local array (`static`, of `int` or structs, two sizes, a size that is no literal), `u + 1`, `&u[1]` unless it is an argument, `u++`, `[N]` unless `N` is a literal, `[static 3]`, two indices, writing through `const` |
| structs | members `double`, `float`, struct, `double u[3]`, `float u[3]`, also mixed: `s->u[d]`, `s.u[1]` | a whole array member as argument, `t = *s`, any other member type |
| integers | `int` locals, literals, `+ - * %` with C's sign; to `double` or `float` only where C converts | `/`, `% 0`, overflow, a value not known on some path, `++`, `%=`, a double or float made an `int` |
| scalar pointers | `*s = ...`, `&x` of a `double` or `float` local | `*s` read before it is set, the same local passed twice, `&` of anything else but an array element (next row) |
| pointer arguments | `&u[i]` with a known `i` inside an array of numbers: in the callee it is this one element, `*p` or `p[0]`, and the same storage as `u`, so it may be passed next to `u` or twice; `c ? p : q` between pointers of the same type, `const` if one of them is; the path takes one arm and records `c` | `p[1]`, `p[-1]`, `p + 1` on such an element, also where the array goes on; `&u[n]` behind the end; `&s->x`, `&s->m[i]`; `&u[i]` as the value of a local pointer or for an opaque function; an arm that is `0`, a cast or a call; arms of two types |
| the same array twice | `g(f, f)` with a whole array of `double` or `float`, if the body of `g` is read and can write through exactly one of the two parameters: it runs on one array with two names, in C's order | `g` opaque; three times; both written; `u + 1`; a struct; `restrict` on a pointer to numbers, everywhere |
| own calls | as a statement; in an expression; `if (f(a, b))` with `f` an `int` function that returns known numbers; each path of the callee is a path of the caller. A callee that writes through a pointer: where C fixes its order, which is the whole condition of an `if`, initial value, `return` or right side of `x = ...` with `x` a local number, and from there through casts, `!`, `&&`, `\|\|`, `?:` and a comparison with a literal: `if (a > 0 && f(x, out)) return;`. On a path where the left side of `&&` or `\|\|` decides, the call is not made | a callee that writes, or calls one that writes, anywhere else: an operand of `+`, a comparison with anything but a literal, an argument, a subscript, `x += ...`, `*p = ...`; recursion |
| constants | file-scope `static const double` or `float` with a constant initialiser | every other global, also if only read |
| assignment | `=`, `+=`, `-=`, `*=`, `/=` on doubles and floats, the right side taken as a whole | `<<=`, ..., an assignment inside an expression |
| casts | `(double)`, `(float)` of a double, a float or a known integer up to 2^53 | `(double)(1/2)`, `(int)`, `(long double)` |
| library | `sqrt fabs fmin fmax` and `sqrtf fabsf fminf fmaxf` | every other function, `sqrtl` |
| powers | `pow`, `powf` with a constant rational exponent | an exponent that depends on an input or is irrational |
| options | `-D NAME`, `-D NAME=VALUE`; in a job also `-std=c11 -O0 -O2 -O3 -ffinite-math-only -fno-signed-zeros -fsignaling-nans` | anything else; `FLT_EVAL_METHOD` other than 0 |
| files | several sources, include folders; `math.h`, `stdlib.h`, `stdbool.h`, `stdio.h`, `stddef.h` | one function or `static` name defined in two files; a struct that differs between files; a prototype that does not fit; a call of an unknown function such as `printf` |

**The job** (`examples/constructs.json`, `examples/join/join.json`): `"sources"`, `"include"`, `"defines"`,
`"cflags"`, `"fixed": {"dim": 0}`, `"outputs": ["s"]`, `"opaque": ["estimate"]`. A verdict is about the fixed integers only, and the
compiled reference is called with the same ones. `"outputs"` are the pointers we expect to be written: another one written,
or one of them not, is refused. Without it a non-`const` array that is never written is refused.

**Inputs and outputs.** An element or struct field is an input if some path reads it before writing it, and an output if some
path writes it; it can be both. A struct that is written to must not be read first. Every path must write every output;
otherwise the function is refused, naming the element and the path, also where C would keep the old value. If one element of
`double f[3]` is written, all three must be. Of an array without a size, only the elements that are written are outputs.

**Two limits of what is read.** For `&a[i]` on an array parameter without a size (`double *a`, `double a[]`) the reader has no upper
bound to compare `i` with: it refuses a negative `i`, and an `i` outside a size that is written in the C, and nothing else.
Whether the callers' array is long enough is not checked. The list of the places where a call that writes may stand (row
"own calls") is argued from the order of evaluation in C11 (the sequence points of its Annex C). It is not tested against
compilers: a test on some compilers could not show that another one must keep the order.

**Overlap.** The formulas take every pointer parameter as memory of its own. When a path reads or writes through one
pointer after writing through another, that can be false, and the result lists the pair under `assumes`; `branches.py` and
`audit.py` print it. An empty list means overlap does not matter. A test calls 160 random functions of two pointers on
shared memory: where the list is empty, all formulas held. The list says nothing about whether callers keep the
parameters apart. For the struct pointers we read before:

| file | must not overlap |
|---|---|
| `burgers_flux.c`, `burgers_state.c`, `advection_minmod.c`, `donor_cell.c` | nothing: overlap does not matter |
| `shallow_hll.c` | `l` and `out`; `r` and `out` |
| `shallow.c` (`sw_flux`) | `u` and `out`; `p` and `out` |

**Options.** Give `"defines": ["DAMP=0.5"]` in the list, or `-D DAMP=0.5`. The reader's preprocessor and the compiled
reference get the same options, and the result records them: a verdict is about that one configuration. The reader uses
empty stand-ins for the headers, so it also compares its text with what gcc sees with the real headers, at -O0 and -O2,
and refuses a file that differs (`#ifdef EOF`, `#ifdef __OPTIMIZE__`, an own value of `M_PI`). `audit.py`
takes `"defines"` too, and arrays and doubles if the mapping gives them a role and names their `"components"`
(`examples/shallow_arrays.json`); `repro.py` writes no program for those.

`examples/sound_flux.c` (our own) uses all of these. `examples/constructs.json` reads it in three configurations: 1536
inputs each, no disagreement at -O0 or -O2, 1 pair of paths, VERIFIED.

## Float and powers: one reading, two views (tested)
Every node of the table has a C type, and every rounding to `float` is a node of its own.
- **Rounded view:** that table as it is, each operation in the type C uses. It must equal the compiled code bit for bit.
- **Exact view:** the same table without the roundings, in real arithmetic. Proofs and verdicts use this one. A constant is
  what its expression says: `static const float K = 5.0/3.0 - 1.0` is 2/3, `0.1` and `0.1f` are 1/10.

`pow(x, 1.0/3.0)` has the exponent 1/3 in the exact view, and there a whole exponent up to 64 is a product. The rounded
view calls the C library with the rounded exponent. The path needs a
positive base; if the exponent is whole, up to 64 it needs nothing and down to -64 a base that is not zero. In a proof a
power is a free positive symbol, one for each base and exponent. A failure found that way is no witness: it needs a state
where the values with the true powers differ, else UNKNOWN.

A condition on rounded values can go the other way than on exact ones. Bits are compared on the path of the rounded view;
the report counts the inputs where the exact view takes another path (`"exact view"`), and that is not a disagreement.

`examples/floats.json`, our own invented formulas:

| function | paths | inputs | disagreements | exact view on another path | where the paths meet |
|---|---|---|---|---|---|
| `settle` (float and double, a stored 2/3), with and without other options | 2 | 1566 each | 0 | 8 each | VERIFIED |
| `grown` (exponents 1/3 and -5/7) | 2 | 1566 | 0 | 0 | VERIFIED |
| `dropped` (a jump of the size of the power) | 2 | 1572 | 0 | 0 | REFUTED at `r = s = 1/4` |
| `split` (no jump, but it needs r^(1/3) r^(2/3) = r) | 2 | 1572 | 0 | 0 | UNKNOWN |
| `join_float` (float twin of the join below), two directions | 16 each | 2439, 2412 | 0 | not counted | not asked |

Of the five double files below only `advection_minmod.c` has such inputs, 3 of them. All five kept their verdicts, path
counts and bits.

`float_witness.py` says whether a mistake is shown by the compiled code or may be rounding: rule 6 of
`hllc/PROPERTIES.md`, D >= 100 R, at inputs that are exactly floats. For a jump it uses two neighbouring floats.

**We assume about the build:** no contraction to fused operations (`-ffp-contract=off`), and `pow` really called
(`-fno-builtin-pow -fno-builtin-powf`; gcc otherwise may turn `pow(x, 2.0)` into `x*x`). The reference is compiled so. A
build without these options can differ in the last bits.

Eleven faults planted in the reader (`test_float.py`) are caught by bits: rounding dropped at a store, initialiser,
return, argument, library argument, constant or cast; float op float done in double; double op float done in float; an `f`
literal read as double; `sqrtf` read as `sqrt`. One more at an opaque call is caught too. Some do not show everywhere:
float op float or `sqrtf` done in double gives the same bits if the result is stored in a float at once, `0.25f` is the same
number as a double, and `0.5 * x` done in float differs only if the last bit of a subnormal is lost. An exponent rounded in
the exact view **changes no bits**; the exact value of 8^(1/3) and the lost proof for `grown` show it.

## The cut (`pieces.py`, tested)
`uv run --with pycparser python research/code-audit/pieces.py research/code-audit/examples/join/join.json`

A callee named in `"opaque"` is not read. Each path lists its calls in order with every argument as a formula, and what the
callee can write becomes a new symbol such as `estimate#1.sl[0]`. Refused: a callee that could write to a non-`const`
global or through a pointer inside a struct, or an array argument of unknown size. We trust that a callee does not cast
`const` away. `compose` puts separately read pieces together again, except where the result of an opaque call is used.
`in_terms_of` rewrites one output with others as symbols (an identity on each path) and lists what is left in it.

`examples/join` is our own: an estimator with three outputs, then a sampler. For both directions the joined pieces have 16
paths (4 times 4), all hit by about 2400 inputs, without a disagreement at -O0 or -O2, and they equal the entry point read
whole. (A) compares the recorded arguments with the intended ones. (B) compares the intended pieces, joined as intended,
with the compiled file. **Pieces of a faulty file compared with the same faulty file always agree:** that tests the reader, not
the code.

| fault planted in the C | (A) | (B) |
|---|---|---|
| two outputs swapped **inside** the estimator's body | **missed** | caught |
| two outputs swapped in the call, in the parameter list, or on the way to the sampler | caught | caught |
| left and right state swapped, for the estimator or the sampler | caught | caught |
| direction 1 for 0 | caught when read with `dim = 0`; for `dim = 1` nothing changes | the same |
| one output given twice to the sampler | caught | caught |
| `&sl, &sl` given to the estimator | refused by the reader | caught |
| the sampling position a constant | caught | caught |

## Path test (tested)
`uv run --with pycparser python research/code-audit/branches.py --plants research/code-audit/examples/branch_plants.json`

At each input exactly one path must have all its conditions true, and its formulas must equal the original compiled at
-O0 and at -O2 bit for bit (+0 and -0 count as equal on paths with `fmin` or `fmax`). `gcov` counts of the original at
-O0 must match the predicted ones, path by path. Ties of every comparison are made on purpose. All five files are our own.

| file | paths | inputs per path | at a tie | gcov counts | disagreements |
|---|---|---|---|---|---|
| `burgers_flux.c` | 5 | 400, 451, 202, 201, 534 | 374 | 12 | 0 |
| `burgers_state.c` | 5 | 409, 442, 534, 201, 202 | 374 | 8 | 0 |
| `shallow_hll.c` | 3 | 72, 49, 1400 | 23 | 16 | 0 |
| `advection_minmod.c` | 12 | 653, 0, 182, 0, 190, 0, 0, 835, 0, 195, 0, 231 | 943 | 9 | 0 |
| `donor_cell.c` | 7 | 647, 95, 424, 346, 41, 121, 81 | 661 | 7 | 0 |

No input was skipped here; inputs that meet NaN or infinity are skipped and counted. The six empty minmod paths ask
`a > 0` twice with different answers: **proved** impossible, like every side of a comparison we never saw (`h < 0` in
`donor_cell.c`, and the second `a > 0`). Without a proof the report says "not shown impossible".

## Where two paths meet
For each pair: the states where the first comparison they decide differently is defined and a tie, and all other
conditions of both hold, equality allowed. VERIFIED (**proved**, for real arithmetic): the outputs agree on all of them.
REFUTED (exact witness, seen again in the compiled code at most 2^-29 away in each input; if the code has floats,
at most two steps of 2^-26 or of the gap between floats there, if that is larger): they differ. UNKNOWN: neither.

At a witness both outputs and every condition the two paths share are defined. A condition that only one of them evaluates
may be undefined there; the value of that path is then its formula at the witness, which the code takes beside it, and
the report lists the condition under "undefined there". A jump found only where a shared condition is undefined (or has an
irrational root) is UNKNOWN, with the state under "jump at a limit". The two proved verdicts cover such limits too.

| file | VERIFIED | REFUTED | never meet (proved) | UNKNOWN |
|---|---|---|---|---|
| `burgers_flux.c` | 10 | 0 | 0 | 0 |
| `burgers_state.c` | 9 | 1 | 0 | 0 |
| `shallow_hll.c` | 2 | 0 | 1 | 0 |
| `advection_minmod.c` (6 possible paths) | 15 | 0 | 0 | 0 |
| `donor_cell.c` | 13 | 8 | 0 | 0 |

A jump is a fact, not a bug. The Burgers state jumps by 1/2 at `l.u = 1/4, r.u = -1/4` (a shock standing still); the
flux does not. `donor_cell.c` jumps at `l.m = 0, r.m = -1/4`, and at dry cells (`h = 0`) that still have momentum. Seven of
its eight witnesses are of the second kind: `m / h`, which only one of the paths evaluates there, is undefined at them.

**A fault we fixed.** "Never meet" could be wrong: `x*y/(x*x) > 0` was simplified to `y/x > 0` and multiplied by `x` as if
`x` were positive, giving `y >= 0`, false at `x = y = -1`. Now the factor itself must be known not to be negative, and an
odd power of an input of unknown sign is raised to an even one (here `x*y >= 0`). No verdict in the table changed; random
tests that divide by any nonzero expression, and tests of the facts at limits, fail on the old code and pass on the new.

## Planted faults (tested)
Twelve formulas read from a changed file, against the unchanged original: all caught. Nine give wrong values. Three give
the right values and only `gcov` sees them: two ties where the arms agree, and `&&` with its operands swapped. A path
with a flipped or a missing condition is caught because zero or two paths fit. **Missed:** a wrong formula on an
impossible path, since no input runs it.

Seventeen faults in the reader itself (`test_constructs.py`), such as `a *= b + c` read as `a * b + c`, a called function
that changes the caller's `double`, an overlap not recorded, or options that do not reach the reader: all caught. Ten more in `test_calls.py` and nine in `test_pieces.py`, at least one
for each new construct: all caught, one (conditions in the wrong order) only by the comparison with the whole reading.

## Limits
- Overlap was tested in functions without branches: arrays, scalar pointers, array members and opaque calls. Pointers of different types that overlap are
  undefined in C and not looked at.
- Conditions are over real numbers: with NaN, `!(a < b)` is not `a >= b`. Nothing is said about NaN or infinity.
- `audit.py` refuses `float` in the functions it reads. The file's own validity checks it only runs.
- The proofs are about real arithmetic; the compiled code rounds. A jump below 1e-6 is not searched for: UNKNOWN.
  If the code has floats, that limit is 100 * 2^-24 (6e-6) times the larger of 1 and the values.
- `gcov` does not say which count is "true", and a plain line is checked only if it holds one statement and no comparison.
- A condition the compiler folds, or a branch in an included file, gives a false alarm in the counts, not silence.

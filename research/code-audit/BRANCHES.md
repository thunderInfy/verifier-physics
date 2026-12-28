# C functions with branches, read as a list of paths

`CFile.extract_paths(name)` (`creader.py`) turns a function with branches into at most 256 paths. A path is an ordered
list of (comparison, true or false) and one formula per output. `extract(name)` still refuses every branch, also in a
called function. The extraction is **tested, not proved**: `branches.py` compares it with the compiled original.

**Read:** `if`, `else`, `else if`, `?:`, nested blocks with C scope and shadowing, `return;` in a branch (from a called
function it goes back to the caller), branches in called functions, and `< <= > >= == !=` between doubles joined by
`&& || !`. Only comparisons that C evaluates are recorded, in C's order. Only the arm of `?:` that is taken is read.

**Refused, with the line:** a double, number, integer flag, call or assignment as a condition; an assignment inside a
comparison; a comparison of integers, or used as a number; `return` with a value in a branch; a statement no path
reaches; a variable or output not set on some path, named, even if that path is impossible; more than 256 paths, with
the count (from 4096 on, "at least"); as before loops, `float`, `switch`, `goto`, integers, function pointers.

## Parameters, assignments, casts, options (tested)
| | read | refused, with the line |
|---|---|---|
| by value | `double x`, also in called functions; a whole number as argument | other types by value, wrong number of arguments |
| arrays | `double *f`, `double u[]`, `double u[3]`, with or without `const`; `u[2]` | any index but a decimal literal, an index outside the declared size, `*u`, `u + 1`, `&u[1]`, `u++`, `[N]` unless `N` is a literal, `[static 3]`, two indices, writing through `const` |
| assignment | `=`, `+=`, `-=`, `*=`, `/=` on doubles, the right side taken as a whole | `%=`, `<<=`, ..., `++`, an assignment inside an expression |
| casts | `(double)` of a double or of an integer literal up to 2^53 | `(double)(1/2)` and other integer arithmetic, `(int)`, `(float)`, `(long double)` |
| options | `-D NAME`, `-D NAME=VALUE` | anything else |
| headers | `math.h`, `stdlib.h`, `stdbool.h`, `stdio.h` | a call of any function that is neither in the file nor a known one of `math.h`, such as `printf` |

**Inputs and outputs.** An element or struct field is an input if some path reads it before writing it, and an output if some
path writes it; it can be both. A struct that is written to must not be read first. Every path must write every output;
otherwise the function is refused, naming the element and the path, also where C would keep the old value. If one element of
`double f[3]` is written, all three must be. Of an array without a size, only the elements that are written are outputs.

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
and refuses a file that differs (`#ifdef EOF`, `#ifdef __OPTIMIZE__`, an own value of `M_PI`). `audit.py` takes no `-D`
yet and refuses a mapped function with an array or a plain `double`: its mapping gives roles to struct fields only.

`examples/sound_flux.c` (our own) uses all of these. `examples/constructs.json` reads it in three configurations: 1536
inputs each, no disagreement at -O0 or -O2, 1 pair of paths, VERIFIED.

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
REFUTED (exact witness, seen again in the compiled code at most 2^-29 away in each input): they differ. UNKNOWN: neither.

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
that changes the caller's `double`, an overlap not recorded, or options that do not reach the reader: all caught.

## Limits
- Overlap was tested for two pointers in functions without branches. Pointers of different types that overlap are
  undefined in C and not looked at.
- Conditions are over real numbers: with NaN, `!(a < b)` is not `a >= b`. Nothing is said about NaN or infinity.
- The proofs are about real arithmetic; the compiled code rounds. A jump below 1e-6 is not searched for: UNKNOWN.
- `gcov` does not say which count is "true", and a plain line is checked only if it holds one statement and no comparison.
- A condition the compiler folds, or a branch in an included file, gives a false alarm in the counts, not silence.

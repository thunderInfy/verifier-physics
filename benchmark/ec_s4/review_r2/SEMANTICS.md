# Julia semantics the round-2 printer relies on

The generator (`r2_printer.py`) writes Julia text whose meaning is the tree it was given; the ground truth
(`r2_truth.py`) is computed from that tree. So every rule below is an assumption about Julia that, if wrong, would make
a ground-truth label wrong. **No Julia was run** (there is none on the VM); the rules are taken from the Julia manual
as we remember it, section names given so they can be checked. Where we were not sure, the printer does not use the
construct (listed at the end).

## Arithmetic and literals

- **A1 precedence and associativity** (manual: Mathematical Operations and Elementary Functions > Operator Precedence
  and Associativity). From high to low: `^` (right associative), unary `+ - √`, `//`, `* / \`, `+ -`; binary
  operators of one level associate to the left. `a + b + c` and `a * b * c` parse as n-ary calls `+(a, b, c)`,
  `*(a, b, c)`: on exact values the same as left association. Hence:
  - `-x^2` is `-(x^2)` (trap `negpow_trap`; `negneg_pow` prints `-(-x^2)` = `x^2`);
  - `a * b / c * d` is `((a * b) / c) * d` (`abcd_pres`, `abcd_trap`: `P * Q * c * c / c * c` = `P Q c^2`);
  - `x / 4//2` is `x / (4//2)` since `//` binds tighter than `/` (`rat_slash`); `x * 1//3` is `x * (1//3)`
    (the `consts: rational` style prints every non-integer constant this way, so all its cases test it);
  - `a - b + c` is `(a - b) + c` (the printer uses minimal parentheses everywhere, so every case tests this).
- **A2 numeric literal coefficients** (manual: Integers and Floating-Point Numbers > Numeric Literal Coefficients).
  `2x` is `2 * x`; it binds tighter than any other binary operator except `^`, where it binds tighter only as the
  exponent: `2x^2` is `2 * (x^2)`, `1 / 2x` is `1 / (2x)` (traps `juxt_recip_trap` `(2 / 2x)` = `1/x`,
  `intdiv_juxt_trap` `(1/2x)` = `1/(2x)`; `juxt_sq_over` `(2x^2 / 2x)` = `x`; `juxt_pair` `(3x - 2x)` = `x`).
- **J2 literal continuation** (same section, "syntax conflicts"): after a numeric literal, `e` or `E` followed by
  digits is an exponent (`2e1` = 20.0) and `f` followed by digits makes a Float32 literal (`3f1` = 3.0f1 = 30.0f0).
  So `3f1 - 2f1` is the constant 10, not `f1` (trap `float32_literal_trap`). The other juxtaposition variants are
  never applied to a name starting with `e`, `E` or `f`. (Found the hard way: the first quick run printed
  `3f1 - 2f1` meaning `f1`; the reader read the Float32 literal and was right, our label was wrong.)
- **A3 `x^-1`** (Base docstring of `^`: a literal integer exponent is lowered to `Base.literal_pow(^, x, Val(-1))`);
  for a Float64 `x` it is `1/x`. Printed only on Float64 values (`pow_m1`).
- **A4 left division** (manual: Arithmetic Operators): `a \ b` is `b / a` for scalars (`ldiv`, `ldiv_trap`).
- **A5 integer division** (manual: Arithmetic Operators): `/` of two Ints is a Float64 division; `1/3` is the
  float nearest 1/3. The ground truth uses the exact rational, as prereg N3 reads it ("the formula the text
  encodes", tag [lit:text]). `1/2` is exact.
- **A6 rationals** (manual: Rational Numbers): `1//2` is the exact Rational; `Rational * Float64` is a Float64, exact
  for the dyadic values used.
- **A7 decimal literals** are read from their text (prereg N3): the printer writes only terminating decimals as
  decimals (`0.5`, `0.25`, `0.2`); others as `p / q` or `p//q`.
- **A8 functions with a documented value**: `inv(x) = 1/x`, `abs2(x) = x^2` for real x, `muladd(a, b, c)` and
  `fma(a, b, c)` = `a*b + c` (up to rounding; Base docstrings), `sqrt`, `log` the real functions (a negative
  argument throws DomainError: the ground truth skips such a point as undefined).
- **A9 broadcast** (manual: Functions > Dot Syntax for Vectorizing Functions): `a .* b` on scalars is `a * b`.

## Statements and control flow

- **S1 newline ends a complete statement** (manual: the parser ends an expression at a newline when it is complete;
  a line ending in a binary operator is incomplete and continues). `y = A` newline `+ B` is the assignment `y = A`
  followed by the separate expression `+B` whose value is discarded (`split_statement_trap`); `y = A +` newline
  `B` is `y = A + B` (`split_continued`). The printer splits only at the top level of a statement, never inside
  parentheses.
- **S2 return** (manual: Functions > The return Keyword): a function returns at the first `return` executed;
  statements after it are unreachable (`dead_return`, `early_return_trap`). Inside a `let` block, `return` returns
  from the enclosing function (`style_let`).
- **S3 sequential assignment / shadowing** (manual: Scope of Variables): a local assigned twice holds the later
  value from the second assignment on; uses before it see the earlier one (`shadow_before_def`,
  `shadow_between_uses_trap`).
- **S4 destructuring** (manual: Functions > Tuples / Destructuring Assignment): `a, b = A, B` evaluates the tuple
  `(A, B)` first; the printer pairs two bindings only if the second does not use the first.
- **S5 local functions** (manual: Scope of Variables, local scope; Functions): `avg(a, b) = ...` inside a method
  body defines a local function `avg` that shadows a global `avg` in that body (`local_helper_pres`,
  `local_helper_trap`; printed before any use). A local *value* `avg = 0.5` makes a call `avg(x, y)` a MethodError
  (a Float64 is not callable): ground truth 'error', only UNKNOWN is right (`local_value_call`).
- **S6 conditionals** (manual: Control Flow > Conditional Evaluation): `c ? a : b` with spaces around `?` and `:`; a
  line ending in `:` continues (`ternary`, `ternary_ne`, `ternary_trap` = `orientation == 1 ? A2 : A1`, which gives
  orientation 1 the other branch). `ifelse(c, a, b)` (Base docstring) evaluates both and returns one.
- **S7 tuples** (manual: Functions > Tuples): `return a, b` returns the tuple `(a, b)`; `(a,)` is a 1-tuple. The
  reader reads tuples and SVectors as the same vector (READER_RULES C2); the ground truth uses the components.

## Constructs we did not use (not sure of the Julia meaning without running Julia)

- A newline inside parentheses (`(a` newline `- b)`): we believe Julia parses a parenthesised block there, but did
  not rely on it.
- `2^3x`, `√2x`, `x^2^3`, `-2^2` with literals only, `2(x)` juxtaposition with a parenthesis, `x'`.
- Integer overflow and unsigned literals (covered by round 1 per READER_RULES L5/L6).

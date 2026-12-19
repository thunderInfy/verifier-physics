# Quadratic splines on the eight signed cones

In `NumSpec.Fan`, [Compile.lean](Compile.lean) defines the executable
`compile : Table → Flux`. The 16 entries of a table are arbitrary rationals.
`compile_mem` proves membership in [Language.Quadratic](../language/Grammar.lean)
and `compile_resolved` gives resolution in both input orientations.

## Reading the table

Let `s true = 1` and `s false = −1`. For signs `i, j` and axis and diagonal
weights `x, y ≥ 0`, [Sectors.generators](../sectors/Check.lean) gives these
coordinates and coefficients.

| `first` | (L, R) | x² | xy | y² |
| --- | --- | --- | --- | --- |
| true | (s i · (x+y), s j · y) | A true i | B i j true | D i j |
| false | (s i · y, s j · (x+y)) | A false j | B i j false | D i j |

`quadratic_compile` proves that `Rays.quadratic` returns `some` of the indicated
triple. `eval_compile` applies [Rays.quadratic_sound](../rays/Evaluate.lean)
to obtain the real polynomial on the entire closed cone. The coefficient of
xy is used directly, with no factor of two.

## Why this covers every spline

Each cone uses a signed axis vector and a signed diagonal vector. These form
a basis with determinant ±1, so changing between (L, R) and (x, y) preserves
homogeneity, degree and rational coefficients.

On an axis (`y = 0`), both incident pieces give the same A times x². On a
diagonal (`x = 0`), both give the same D times y². Every piece vanishes at the
origin. Thus four A values and four D values ensure agreement along all
shared rays. The eight B values are independent because xy vanishes on both
boundary rays. The resulting function is continuous since the polynomial
pieces agree on the overlaps of a finite closed cover.

Conversely, [Represent.lean](Represent.lean) proves `represent`. Given a single
real function with a rational homogeneous quadratic formula on each closed
cone, there exists a table whose compiled flux agrees with it everywhere.
The proof compares the two incident formulas at each unit generator to
identify the shared coefficients. The theorem `cover` supplies a cone for any
input, using the smaller magnitude as y and the difference of magnitudes as x.
The hypothesis requires the formulas throughout the cones. Finite samples
alone cannot certify this property for an arbitrary function.

## Construction and checks

Writing `u⁺ = max(u, 0)`, the axis hats are `(s i · L − |R|)⁺` and
`(s j · R − |L|)⁺`. The diagonal hat is `min((s i · L)⁺, (s j · R)⁺)`.
We express the minimum by negating a maximum of negatives.
`linear_axisHat` and `linear_diagonalHat` check all Boolean indices in the
kernel. On a given cone the incident hats equal x and y respectively,
and every other hat is zero. The compiler adds one weighted square per ray
and one weighted product of incident hats per cone.

`sample_checks` evaluates a table with signed fractional coefficients at
`(5, −2)` and `(2, −5)`, obtaining `−17/6` and `14/3`. It also checks
`Sectors.polynomial` in forward and reversed orientations.

## Focused replay

From the repository root with the pinned dependencies already built, run

```sh
uv run --no-project --offline python3 -B research/numspec-semantics/fan/replay.py
```

The replay uses `lean/.lake/packages/*/.lake/build/lib/lean` by default or
accepts a path-separated `LEAN_PATH` of absolute library directories.
It feeds one module to the pinned Lean from `lean/` with `-j1` and warnings
as errors. The compiler is outside the noncomputable section. Axiom reports
must use only `propext`, `Classical.choice` and `Quot.sound`.

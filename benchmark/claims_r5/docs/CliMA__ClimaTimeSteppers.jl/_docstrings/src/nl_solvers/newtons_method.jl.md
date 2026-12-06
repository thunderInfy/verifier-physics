# Docstrings from src/nl_solvers/newtons_method.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ForwardDiffStepSize (src/nl_solvers/newtons_method.jl, line 34)]
signature: abstract type ForwardDiffStepSize end

    ForwardDiffStepSize

Abstract type for step-size strategies used by [`ForwardDiffJVP`](@ref).
Subtypes are callable: `ε = step_size(Δx, x)` returns the base step `ε`
before any `step_adjustment` scaling.

See [`ForwardDiffStepSize1`](@ref), [`ForwardDiffStepSize2`](@ref),
[`ForwardDiffStepSize3`](@ref).

[docstring: ForwardDiffStepSize1 (src/nl_solvers/newtons_method.jl, line 107)]
signature: struct ForwardDiffStepSize1 <: ForwardDiffStepSize end

    ForwardDiffStepSize1()

A [`ForwardDiffStepSize`](@ref) derived from a truncation-vs-roundoff error
analysis of the forward difference approximation
`j(x) * Δx ≈ (f(x + ε Δx) - f(x)) / ε`. Not commonly used with Newton-Krylov
methods in practice, but provides intuition for setting `step_adjustment` in a
[`ForwardDiffJVP`](@ref).

Reference: [Oregon State roundoff/truncation notes](https://web.engr.oregonstate.edu/~webbky/MAE4020_5020_files/Section%204%20Roundoff%20and%20Truncation%20Error.pdf).

# Returns

The optimal step size that minimizes the error upper bound is

    `ε = step_adjustment * sqrt(eps(FT)) / ‖Δx‖`,

where `step_adjustment = 2 * sqrt(S * R)` (default 1). Increase
`step_adjustment` when `f` is very smooth (`S ≫ 1`) or has large roundoff
(`R ≫ 1`). For a central difference approximation, the `sqrt` becomes a cube
root (generally, an `n`-th root for order `n - 1`).

# Derivation

## Forward difference error decomposition

The first-order Taylor expansion of `f(x + ε Δx)` around `x` is

    `f(x + ε Δx) = f(x) + j(x)(ε Δx) + e_trunc(x, ε Δx)`,

where `j(x) = f'(x)`. In floating point we can only evaluate `f̂(x)`, with

    `f(x) = f̂(x) + e_round(x)`.

Substituting and rearranging gives the approximation error

    `‖error‖ = ‖e_trunc(x, ε Δx) - e_round(x + ε Δx) + e_round(x)‖ / ε`.

Applying the triangle inequality and approximating
`‖e_round(x + ε Δx)‖ ≈ ‖e_round(x)‖` for small `ε`:

    `‖error‖ ≤ (‖e_trunc(x, ε Δx)‖ + 2 ‖e_round(x)‖) / ε`.

## Bounding truncation error

From Taylor's theorem for multivariate vector-valued functions
([proof](https://math.stackexchange.com/questions/3478229)):

    `‖e_trunc(x, ε Δx)‖ ≤ sup_{x̂ ∈ X} ‖f''(x̂)‖ / 2 · ‖ε Δx‖²`.

Defining the smoothness parameter `S = ‖f(x)‖ / sup ‖f''(x̂)‖` (default `S ≈ 1`;
larger values indicate a small Hessian relative to `f`):

    `‖e_trunc(x, ε Δx)‖ ≤ ε² / (2S) · ‖Δx‖² · ‖f(x)‖`.

## Bounding roundoff error

Assuming componentwise roundoff `|e_round(x)[i]| ≤ R · eps(FT) · |f(x)[i]|`
(default `R ≈ 1`):

    `‖e_round(x)‖ ≤ R · eps(FT) · ‖f(x)‖`.

## Optimal step size

Substituting both bounds into the error bound:

    `‖error‖ ≤ ε/(2S) · ‖Δx‖² · ‖f(x)‖ + 2R · eps(FT) · ‖f(x)‖ / ε`.

Minimizing over `ε` (set derivative to zero) gives
`ε = 2√(SR) · √eps(FT) / ‖Δx‖`, i.e., `step_adjustment = 2√(SR)`.

[docstring: ForwardDiffStepSize2 (src/nl_solvers/newtons_method.jl, line 119)]
signature: struct ForwardDiffStepSize2 <: ForwardDiffStepSize end

    ForwardDiffStepSize2()

A [`ForwardDiffStepSize`](@ref) from Knoll & Keyes, "Jacobian-free
Newton–Krylov methods: a survey of approaches and applications".
This is the step size used by the Fortran package NITSOL:

    `ε = √(eps(FT) * (1 + ‖x‖)) / ‖Δx‖`.

[docstring: ForwardDiffStepSize3 (src/nl_solvers/newtons_method.jl, line 133)]
signature: struct ForwardDiffStepSize3 <: ForwardDiffStepSize end

    ForwardDiffStepSize3()

A [`ForwardDiffStepSize`](@ref) from Knoll & Keyes, "Jacobian-free
Newton–Krylov methods: a survey of approaches and applications".
This is the average step size obtained from element-wise forward differences:

    `ε = √eps(FT) · Σᵢ(1 + |xᵢ|) / (length(x) · ‖Δx‖)`.

This is the default step size used by [`ForwardDiffJVP`](@ref).

[docstring: JacobianFreeJVP (src/nl_solvers/newtons_method.jl, line 149)]
signature: abstract type JacobianFreeJVP end

    JacobianFreeJVP

Abstract type for matrix-free Jacobian-vector product strategies.
Subtypes compute `j(x) * Δx` without forming `j` explicitly, using only
function evaluations of `f`. Called via
`jvp!(method, cache, jΔx, Δx, x, f!, f, prepare_for_f!)`;
`jΔx` is modified in-place. Allocate `cache` with
`allocate_cache(method, x_prototype)`.

See [`ForwardDiffJVP`](@ref).

[docstring: @kwdef (src/nl_solvers/newtons_method.jl, line 165)]
signature: Base.@kwdef struct ForwardDiffJVP{S <: ForwardDiffStepSize, T} <: JacobianFreeJVP

    ForwardDiffJVP(; default_step = ForwardDiffStepSize3(), step_adjustment = 1)

A [`JacobianFreeJVP`](@ref) that approximates the Jacobian-vector product via
first-order forward differences:

    `j(x) * Δx ≈ (f(x + ε Δx) - f(x)) / ε`,

where `ε = step_adjustment * default_step(Δx, x)`.

# Keyword Arguments
- `default_step`: a [`ForwardDiffStepSize`](@ref) (default [`ForwardDiffStepSize3`](@ref))
- `step_adjustment`: multiplicative scaling factor for `ε` (default `1`)

[docstring: ForcingTerm (src/nl_solvers/newtons_method.jl, line 196)]
signature: abstract type ForcingTerm end

    ForcingTerm

Abstract type for the relative tolerance schedule `rtol[n]` used by
[`KrylovMethod`](@ref) inside Newton-Krylov iterations. Called via
`get_rtol!(method, cache, f, n)`, which returns `rtol[n]`. Allocate
`cache` with `allocate_cache(method, x_prototype)`.

See [`ConstantForcing`](@ref), [`EisenstatWalkerForcing`](@ref), and
[Eisenstat & Walker (1996)](http://softlib.rice.edu/pub/CRPC-TRs/reports/CRPC-TR94463.pdf)
for convergence guarantees.

[docstring: ConstantForcing (src/nl_solvers/newtons_method.jl, line 211)]
signature: struct ConstantForcing{T} <: ForcingTerm

    ConstantForcing(rtol)

A [`ForcingTerm`](@ref) that returns the fixed value `rtol ∈ [0, 1)` on every
Newton iteration.

# Convergence properties
- `rtol > 0`: linear convergence with asymptotic rate ≤ `rtol`
- `rtol = 0`: exact Krylov solve → quadratic Newton convergence

Smaller `rtol` gives faster asymptotic convergence but increases the risk of
*oversolving* (spending Krylov iterations on accuracy that Newton discards).

[docstring: @kwdef (src/nl_solvers/newtons_method.jl, line 248)]
signature: Base.@kwdef struct EisenstatWalkerForcing{T1, T2, T3, T4, T5} <: ForcingTerm

    EisenstatWalkerForcing(;
        initial_rtol = 0.5,
        γ = 1,
        α = 2,
        min_rtol_threshold = 0.1,
        max_rtol = 0.9,
    )

Adaptive [`ForcingTerm`](@ref) ("Choice 2" from Eisenstat & Walker, 1996) that
automatically tightens `rtol[n]` as `‖f(x[n])‖` decreases, balancing convergence
speed against oversolving risk.

# Keyword Arguments
- `initial_rtol ∈ [0, 1)`: tolerance for the first Newton iteration
- `γ ∈ [0, 1]`: scaling factor for the tolerance update
- `α ∈ (1, 2]`: convergence-order exponent — larger means faster
  convergence but higher oversolving risk
- `min_rtol_threshold ∈ [0, 1)`: safeguard against tolerance decreasing too
  quickly
- `max_rtol ∈ [0, 1)`: upper bound on `rtol[n]`

# Notes
This is "Choice 2" (not "Choice 1") because it only requires `‖f(x[n])‖`
to compute `rtol[n]`, whereas "Choice 1" also needs the final Krylov residual.

[docstring: KrylovMethodDebugger (src/nl_solvers/newtons_method.jl, line 291)]
signature: abstract type KrylovMethodDebugger end

    KrylovMethodDebugger

Abstract type for diagnostic hooks run before each Krylov solve. Called via
`print_debug!(method, cache, j, M)`. Allocate `cache` with
`allocate_cache(method, x_prototype)`.

See [`PrintConditionNumber`](@ref).

[docstring: PrintConditionNumber (src/nl_solvers/newtons_method.jl, line 304)]
signature: struct PrintConditionNumber <: KrylovMethodDebugger end

    PrintConditionNumber()

A [`KrylovMethodDebugger`](@ref) that prints `cond(j)` and, when a
preconditioner `M` is available, `cond(M⁻¹ j)` (the effective condition number
seen by the Krylov solver).

!!! warning
    This computes dense representations of `j` and `M⁻¹ j`, which is
    much slower than the Krylov solve itself. Use only for debugging.

[docstring: KrylovVectorAdapter (src/nl_solvers/newtons_method.jl, line 372)]
signature: struct KrylovVectorAdapter{X, B, TF, FF}

    KrylovVectorAdapter

Translation layer between the structured state vectors used by `f!`, `jvp!`,
and preconditioners (e.g., a `ClimaCore.Fields.FieldVector`) and the flat
workspace vectors of type `S = Krylov.ktypeof(x_prototype)` used by Krylov.jl.

When `S` differs from the state type and a [`krylov_adapter`](@ref) method is
available for it, [`KrylovMethod`](@ref) hands Krylov.jl a linear operator and
preconditioner that copy each flat workspace vector into a structured staging
buffer, apply the structured operation, and copy the result back. The copies
are block-wise array-level `copyto!`s (no scalar indexing), so for GPU-backed
states the entire Krylov solve stays on the GPU.

Fields: `Δx_stage` and `jΔx_stage` are structured staging buffers, `b_flat` is
the flat right-hand-side buffer, and `to_flat!(flat, structured)` /
`from_flat!(structured, flat)` perform the block-wise copies.

[docstring: krylov_adapter (src/nl_solvers/newtons_method.jl, line 389)]
signature: krylov_adapter(x_prototype, ::Type)

    krylov_adapter(x_prototype, ::Type{S})

Construct the [`KrylovVectorAdapter`](@ref) between states of type
`typeof(x_prototype)` and flat Krylov workspace vectors of type `S`, or return
`nothing` if no translation is needed (Krylov.jl natively supports the state
type, as it does for dense arrays). Extended for `ClimaCore.Fields.FieldVector`
in `ClimaTimeSteppersClimaCoreExt`.

[docstring: @kwdef (src/nl_solvers/newtons_method.jl, line 516)]
signature: Base.@kwdef struct KrylovMethod{

    KrylovMethod(;
        type = Val(GmresWorkspace),
        jacobian_free_jvp = nothing,
        forcing_term = ConstantForcing(0),
        args = (),
        kwargs = (; memory = 20),
        solve_kwargs = (;),
        disable_preconditioner = false,
        verbose = Silent(),
        debugger = nothing,
    )

Iterative linear solver for Newton's method: finds `Δx[n]` such that
`‖f(x[n]) - j(x[n]) * Δx[n]‖ ≤ rtol[n] * ‖f(x[n])‖`, where `rtol[n]` is
controlled by the [`ForcingTerm`](@ref). Called via
`solve_krylov!(method, cache, Δx, x, f!, f, n, prepare_for_f!, j = nothing)`;
`Δx` is modified in-place. Allocate `cache` with
`allocate_cache(method, x_prototype)`.

This is a wrapper around `Krylov.jl` solvers. By default, unrestarted GMRES
is used with a preallocation hint of 20 Arnoldi vectors.

# Keyword Arguments
- `type`: Krylov solver type, wrapped in `Val` (default `Val(GmresWorkspace)`).
- `jacobian_free_jvp`: a [`JacobianFreeJVP`](@ref) for matrix-free operation
  (default `nothing` → uses `j` directly)
- `forcing_term`: a [`ForcingTerm`](@ref) setting `rtol[n]`
  (default `ConstantForcing(0)` → exact solve)
- `args`, `kwargs`: forwarded to the `Krylov.KrylovSolver` constructor
  (default `args = ()`, `kwargs = (; memory = 20)`). For GMRES, `memory` sets
  the Arnoldi basis size; see "GMRES robustness options" below for the interaction
  with `solve_kwargs`.
- `solve_kwargs`: forwarded to `Krylov.solve!`
- `disable_preconditioner`: if `true`, skip preconditioning even when `j` is
  available (default `false`)
- `verbose`: `Verbose()` to print the Krylov residual each iteration
- `debugger`: a [`KrylovMethodDebugger`](@ref) run before each Krylov solve
- `preconditioner`: a custom left preconditioner `M` (e.g., a matrix-free
   preconditioner or block-diagonal operator) supporting `ldiv!` (default `nothing`)

# Operator construction

The solver operates on a `LinearOperator` `opj` representing `j(x[n])`:
- **With `jacobian_free_jvp`**: `opj` evaluates `mul!(jΔx, opj, Δx)` via the
  JVP (e.g., finite-difference or AD), so no explicit Jacobian is needed.
- **Without**: `opj` wraps `j` directly, so `mul!` reduces to `mul!(jΔx, j, Δx)`.

# Preconditioning

When `disable_preconditioner` is `false` and a `preconditioner` is provided, it
is used as the left preconditioner `M`. Otherwise, when *both* a
`jacobian_free_jvp` and an explicit `j` are provided (and `disable_preconditioner`
is `false`), `j` is used as a left preconditioner `M`.
The solver calls `ldiv!(Δx′, M, f′)` (not `mul!`), so `M` is treated as an
approximation of `j` rather than as its inverse. If no preconditioner or `j` is
available, or preconditioning is disabled, `M = I`.

# Tolerances

`atol` is fixed to 0 so the convergence criterion remains purely relative:
`‖r‖ ≤ rtol * ‖f‖`. A nonzero `atol` would add a constant floor that prevents
the forcing term from driving the residual to zero, breaking the convergence
guarantees of the Newton-Krylov method.

# Convergence failures

A failed Krylov solve (most often a singular or inconsistent Jacobian) is *not*
raised or warned about: warning from inside the hot, GPU-dispatched Newton loop
would be both noisy and problematic on accelerators. Instead, `Δx` is set to the
least-squares solution returned by `Krylov.jl`, and the failure is reported only
at `@debug` level. To diagnose suspected non-convergence, set `verbose =
Verbose()` (to print the Krylov residual each iteration) or attach a
[`KrylovMethodDebugger`](@ref) such as [`PrintConditionNumber`](@ref).

# Extensibility

All constructor and solver arguments can be overridden via `args`, `kwargs`, and
`solve_kwargs`, so any `Krylov.jl` feature not explicitly covered by this
wrapper remains accessible.

# GMRES robustness options

Two `Krylov.jl` GMRES kwargs affect numerical robustness and are passed
via `solve_kwargs`:

- `reorthogonalization::Bool = false` — a second modified Gram-Schmidt (MGS)
  pass in the Arnoldi step. Single MGS loses orthogonality as the basis
  grows, and the Givens residual GMRES monitors then decouples from the
  true residual. Recommended `= true` whenever the basis grows large.
  Cost: roughly doubles the orthogonalization work.
- `restart::Bool = false` — bound the Arnoldi basis at `memory` and restart
  from the current iterate. Restarting bounds storage but discards the
  accumulated basis, so GMRES(m) loses the minimal-residual property and
  can stagnate. `memory` and `restart` interact:
    - `restart = true`, `memory = m` — classical restarted GMRES(m).
    - `restart = false`, `memory = m` — full (unrestarted) GMRES; `memory`
      is only a preallocation hint, and `Krylov.jl` silently grows storage
      past `m` as the basis grows.

[docstring: @kwdef (src/nl_solvers/newtons_method.jl, line 704)]
signature: Base.@kwdef struct NewtonsMethod{

    NewtonsMethod(;
        max_iters = 1,
        update_j = UpdateEvery(NewNewtonIteration),
        krylov_method = nothing,
        convergence_checker = nothing,
        verbose = Silent(),
        line_search = false,
    )

Solve `f(x) = 0` by iterating `x[n+1] = x[n] - j(x[n]) \\ f(x[n])`, where
`j(x) = f'(x)` is the Jacobian. Called via
`solve_newton!(method, cache, x, f!, j!, prepare_for_f!)`;
`x` is modified in-place from its initial guess.

# Keyword Arguments
- `max_iters`: maximum Newton iterations (default `1`)
- `update_j`: [`UpdateSignalHandler`](@ref) controlling when the Jacobian is
  recomputed (see *Jacobian update strategies* below)
- `krylov_method`: a [`KrylovMethod`](@ref) to solve the linear system
  approximately. If `nothing`, uses direct `ldiv!` (see *Krylov variant* below)
- `convergence_checker`: a [`ConvergenceChecker`](@ref) that can terminate
  early based on `x[n]` and `Δx[n]`. Without one, always runs `max_iters`
  iterations; if `verbose` is set, a warning is printed when convergence has
  not been reached by `max_iters`.
- `verbose`: `Verbose()` to print `‖x‖` and `‖Δx‖` each iteration
- `line_search`: a [`LineSearch`](@ref) instance to apply backtracking
  (halving up to 5×) when the residual norm does not decrease or becomes
  `NaN`. Default `nothing` (no line search).

# Jacobian update strategies

The `update_j` parameter accepts any [`UpdateSignalHandler`](@ref):
- `UpdateEvery(NewNewtonIteration)` — fresh Jacobian every iteration (default)
- `UpdateEvery(NewNewtonSolve)` — reuse across iterations within one solve
  (the *chord method*: `j(x[n]) ≈ j(x₀)`)
- `UpdateEvery(NewTimeStep)` — reuse across solves within a timestep

External signals can also update the Jacobian between solves via
`update!(method, cache, signal, j!)`.

# Krylov variant

When `krylov_method` is set, `Δx[n]` is computed approximately — this is
a *Newton-Krylov* method. If the Krylov method additionally uses a
Jacobian-free JVP (see [`ForwardDiffJVP`](@ref)), neither `j_prototype`
nor `j!` need to be specified (*Jacobian-free Newton-Krylov*). When both
a JVP and `j` are provided, `j` serves as a left preconditioner.

# Notes on `j_prototype` (in `allocate_cache`)

`j_prototype` should support `ldiv!` directly (e.g., a pre-factorized matrix
or `LinearOperator`). Dense matrices are accepted for convenience but trigger
an `lu` factorization on every solve — suitable only for testing. Note that
`Krylov.jl` does not support dense-matrix preconditioners; when using a
Jacobian-free JVP, `j_prototype` must be `ldiv!`-compatible.

# Docstrings from src/solvers/imex_ark.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: IMEXARKCache (src/solvers/imex_ark.jl, line 24)]
signature: struct IMEXARKCache{SCU, SCE, SCI, T, Γ, NMC, TAB}

    IMEXARKCache{SCU, SCE, SCI, T, Γ, NMC, TAB}

Pre-allocated workspace for an unconstrained IMEX ARK timestep.

# Fields
- `U`: stage state (sparse container of length `s`).
- `T_lim`: limited explicit tendency at each stage.
- `T_exp`: explicit tendency at each stage.
- `T_imp`: implicit tendency at each stage.
- `temp`: scratch array for the implicit solve.
- `γ`: common SDIRK diagonal coefficient (or `nothing` for non-SDIRK).
- `newtons_method_cache`: cache for [`NewtonsMethod`](@ref).
- `tableau`: the [`IMEXTableau`](@ref) with optional eltype cast.

[docstring: compute_stage_value! (src/solvers/imex_ark.jl, line 140)]
signature: @inline function compute_stage_value!(

    compute_stage_value!(U, u, dt, a_exp, a_imp, T_lim, T_exp, T_imp, f, p, t_exp, v_i::Val{i})

Compute the stage value `U` by accumulating the linear combination dictated by the
Butcher tableau from previous explicit (limited + unlimited) and implicit tendencies.

[docstring: solve_stage_implicit! (src/solvers/imex_ark.jl, line 177)]
signature: @inline function solve_stage_implicit!(

    solve_stage_implicit!(U, temp, p, t_exp, t_imp, dtγ, i, f, alg, cache)

Apply DSS to the stage value, set up the implicit solve (calling
`initialize_imp!` and refreshing the implicit cache), and run the implicit
solver. The pre-solve DSS is skipped on stage 1 (the state is already
continuous from the end of the previous timestep), but `initialize_imp!` and
the implicit-cache refresh still run. Skips the implicit solve when γ == 0.
Shared by the IMEX-ARK and IMEX-SSPRK stage loops.

[docstring: evaluate_stage_tendencies! (src/solvers/imex_ark.jl, line 267)]
signature: @inline function evaluate_stage_tendencies!(

    evaluate_stage_tendencies!(T_exp, T_lim, T_imp, U, temp,
                               p, t_exp, t_imp, dtγ, v_i, f,
                               a_exp, b_exp, a_imp, b_imp)

Evaluate explicit and implicit tendencies at the current stage value for use
in later stages and the final update.

[docstring: solve_implicit_equation! (src/solvers/imex_ark.jl, line 298)]
signature: @inline function solve_implicit_equation!(

    solve_implicit_equation!(U, U₀, p, t_imp, dtγ, T!, newtons_method,
                             newtons_method_cache, cache_imp!)

Solve the implicit stage equation ``U = U₀ + Δtγ\\, T(U)`` via Newton's
method. Post-Newton bookkeeping (`dss!`, `constrain_state!`, `cache!`) is
handled by the caller so that stage-index-dependent gating (e.g. skipping
the final-stage updates for FSAL tableaux) can be applied.

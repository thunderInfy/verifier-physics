# Docstrings from src/Solvers/Solvers_1_SIMPLE.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: simple! (src/Solvers/Solvers_1_SIMPLE.jl, line 31)]
signature: function simple!(

    simple!(model_in, config;
        output=VTK(), pref=nothing, ncorrectors=0, inner_loops=0, progress=true,
        transpose_stress=true, consistent=false)

Incompressible variant of the SIMPLE algorithm to solving coupled momentum and mass conservation equations.

# Input arguments

- `model` reference to a `Physics` model defined by the user.
- `config` Configuration structure defined by the user with solvers, schemes, runtime and hardware structures configuration details.
- `output` select the format used for simulation results from `VTK()` or `OpenFOAM` (default = `VTK()`)
- `pref` Reference pressure value for cases that do not have a pressure defining BC. Incompressible solvers only (default = `nothing`)
- `ncorrectors` number of non-orthogonality correction loops (default = `0`)
- `inner_loops` number to inner loops used in transient solver based on PISO algorithm (default = `0`)
- `transpose_stress` include the explicit viscous stress ∇·(ν_eff dev2((∇U)ᵀ)) in the momentum equation (default = `true`)
- `consistent` use the consistent (SIMPLEC) pressure–velocity coupling (default = `false`). The pressure equation and the velocity and face-flux corrections then use rDt = V/(a_P + Σ a_N), the inverse row sum of the under-relaxed momentum matrix, instead of rD = V/a_P, with the terms (rDt - rD)∇p added to the predicted velocity and face fluxes. rDt does not shrink with the velocity relaxation factor, so the pressure correction is not over-damped and pressure needs little or no under-relaxation; the converged solution is unchanged. Rows with Σ_N a_N + a_P ≤ 10⁻³ a_P keep rD

# Output

This function returns a `NamedTuple` for accessing the residuals (e.g. `residuals.Ux`) with the following entries:

- `Ux` Vector of x-velocity residuals for each iteration.
- `Uy` Vector of y-velocity residuals for each iteration.
- `Uz` Vector of y-velocity residuals for each iteration.
- `p` Vector of pressure residuals for each iteration.

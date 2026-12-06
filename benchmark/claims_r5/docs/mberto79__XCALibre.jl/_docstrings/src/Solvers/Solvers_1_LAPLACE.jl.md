# Docstrings from src/Solvers/Solvers_1_LAPLACE.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: laplace! (src/Solvers/Solvers_1_LAPLACE.jl, line 31)]
signature: function laplace!(

    laplace!(model_in, config; 
        output=VTK(), pref=nothing, ncorrectors=0, inner_loops=0, progress=true)


Top-level entry point for solving the Laplace (heat conduction) equation on `model.domain`.  
Optionally runs in steady or transient mode and can call Conduction energy model for high fidelity (k and cp are recomputed at each iteration).


# Input arguments

- `model` reference to a `Physics` model defined by the user.
- `config` Configuration structure defined by the user with solvers, schemes, runtime and hardware structures configuration details.
- `output` select the format used for simulation results from `VTK()` or `OpenFOAM` (default = `VTK()`)
- `pref` Reference pressure value for cases that do not have a pressure defining BC. Incompressible solvers only (default = `nothing`)
- `ncorrectors` number of non-orthogonality correction loops (default = `0`)
- `inner_loops` number to inner loops used in transient solver based on PISO algorithm (default = `0`)

# Output

This function returns a `NamedTuple` for accessing the residuals (e.g. `residuals.Ux`) with the following entries:

- `T` Vector of T residuals for each iteration.

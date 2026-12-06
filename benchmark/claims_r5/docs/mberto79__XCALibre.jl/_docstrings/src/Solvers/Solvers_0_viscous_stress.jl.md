# Docstrings from src/Solvers/Solvers_0_viscous_stress.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: transpose_stress! (src/Solvers/Solvers_0_viscous_stress.jl, line 19)]
signature: function transpose_stress!(source, mueff, gradU, U_BCs, time, config; cell_mueff=nothing)

    transpose_stress!(source, mueff, gradU, U_BCs, time, config; cell_mueff=nothing)

Set `source` = ∇·(μ_eff dev2((∇U)ᵀ)) from the cell gradient `gradU` and the face viscosity
`mueff` (ν_eff for the incompressible solvers), using the current values of both. With the
cell viscosity `cell_mueff` (see `cell_nueff` and `cell_mueff`) internal and periodic faces
interpolate the product μ_eff dev2((∇U)ᵀ) of the two cells, and boundary faces use `mueff`
times the boundary-face gradient (see `_transpose_stress_boundary!`), whose fixed-value
conditions, including `DirichletFunction`, take their face value at `time`.

[docstring: cell_nueff (src/Solvers/Solvers_0_viscous_stress.jl, line 116)]
signature: cell_nueff(nu::Union{ConstantScalar,ScalarField}, turbulence) =

    cell_nueff(nu, turbulence)

Cell ν_eff = ν + ν_t for `transpose_stress!` in the incompressible solvers (ν alone for
laminar flow). `nu` must be a cell value (constant or cell field); `nothing` otherwise, and
the term then uses the face viscosity at every face.

[docstring: cell_mueff (src/Solvers/Solvers_0_viscous_stress.jl, line 127)]
signature: cell_mueff(rho::Union{ConstantScalar,ScalarField}, nu::Union{ConstantScalar,ScalarField}, turbulence) =

    cell_mueff(rho, nu, turbulence)

Cell μ_eff = ρ(ν + ν_t) for `transpose_stress!` in the compressible and multiphase solvers,
the cell counterpart of their face `mueff = rhof*(nuf + nutf)`. `rho` and `nu` must be cell
values (constant or cell fields); `nothing` otherwise.

[docstring: prime_face_nut! (src/Solvers/Solvers_0_viscous_stress.jl, line 143)]
signature: function prime_face_nut!(model, boundaries, config)

    prime_face_nut!(model, boundaries, config)

Set the face eddy viscosity from the current cell values at the start of every run, as
`turbulence!` does: interpolated to the faces, boundary values from the conditions, and the
wall-function values on wall faces. `turbulence!` updates the face values only after the first
momentum solve, so without this the first iterations would see face values that do not match
the cell ν_t used by the explicit transpose stress: zero after initialisation (the implicit
Laplacian then holds ν alone while the explicit term carries the initial ν_t, typically
10³-10⁴ ν), or values left by an earlier run on fields since re-initialised. Either makes the
explicit part dominate the first iterations, which can trigger a divergence.

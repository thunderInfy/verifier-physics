# Docstrings from src/Postprocess/Postprocess_functions.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: pressure_force (src/Postprocess/Postprocess_functions.jl, line 19)]
signature: function pressure_force(patch::Symbol, model, config)

    pressure_force(patch::Symbol, model, config)

Calculate the pressure force vector `[Fx, Fy, Fz]` acting on a given patch/boundary.

# Input arguments

- `patch::Symbol` name of the boundary of interest (as a `Symbol`)
- `model` `Physics` object defining the simulation
- `config` `Configuration` object (provides the hardware backend)

On a distributed mesh the call is collective: every rank must make it, and all ranks return the
force on the whole patch.

[docstring: viscous_force (src/Postprocess/Postprocess_functions.jl, line 93)]
signature: function viscous_force(patch::Symbol, model, config; time=0)

    viscous_force(patch::Symbol, model, config; time=0)

Calculate the viscous force vector `[Fx, Fy, Fz]` acting on a given patch/boundary.

# Input arguments

- `patch::Symbol` name of the boundary of interest (as a `Symbol`)
- `model` `Physics` object defining the simulation
- `config` `Configuration` object (provides boundary conditions and hardware backend)

# Optional arguments

- `time` the time at which the velocity condition of the patch is evaluated (default `0`). It
  matters only for a `DirichletFunction` whose function depends on time: pass the solution time
  (the iteration number for steady runs), as the solvers do when they evaluate the condition.

The force of each face is the viscous stress the momentum equation applies there,
`-ρ ν_eff (∇U_b + ∇U_bᵀ - ⅔ tr(∇U_b) I)⋅n A`. `ν_eff = ν + ν_t` uses the wall-function value of
`ν_t` on the face, and `∇U_b` is the owner-cell gradient (the gradient scheme of `U` in
`config.schemes`, `Gauss` if none) with its normal component replaced by the normal gradient of
the velocity condition, `(U_b - U_c)/δ`. This includes the transposed (explicit) stress term of the
momentum equation, so the result is the force the solver applies. `U_b` is the face value of the
velocity boundary condition: the fixed vector of `Wall` and `Dirichlet`, the function of
`DirichletFunction` evaluated at the face centre and `time`, or the rotation velocity of
`RotatingWall`. `NeumannFunction` uses its prescribed normal gradient at the face centre and
`time`; zero-gradient conditions have a zero normal gradient, so only the tangential derivatives
of the cell gradient act there. Patches with a `Slip` or `Symmetry` velocity boundary
condition exert no shear, so their viscous force is zero.

On a distributed mesh the call is collective: every rank must make it, and all ranks return the
force on the whole patch.

[docstring: boundary_average (src/Postprocess/Postprocess_functions.jl, line 213)]
signature: function boundary_average(patch::Symbol, field, fieldBCs, config; time=0)

[code block removed]

[docstring: wall_shear_stress (src/Postprocess/Postprocess_functions.jl, line 260)]
signature: wall_shear_stress(patch::Symbol, model, config; time=0)

    wall_shear_stress(patch::Symbol, model, config; time=0)

Function to calculate the wall shear stress acting on a given patch/boundary. Returns the
kinematic viscous stress acting on each face of the patch, `-ν_eff (∇U_b + ∇U_bᵀ - ⅔ tr(∇U_b) I)⋅n`
(the face values of [`viscous_force`](@ref) per unit area and density; zero on `Slip` and
`Symmetry` patches), as a `FaceVectorField` of the patch length, and the face centres as a
vector.

# Input arguments

- `patch::Symbol` name of the boundary of interest (as a `Symbol`)
- `model` instance of `Physics` object needs to be passed 
- `config` need to pass `Configuration` object as this contains the boundary conditions

# Optional arguments

- `time` the time at which the velocity condition of the patch is evaluated (default `0`), as
  in [`viscous_force`](@ref), which uses the same face values.

[docstring: stress_tensor (src/Postprocess/Postprocess_functions.jl, line 318)]
signature: stress_tensor(U, ν, νt, config; time=0)

    stress_tensor(U::VectorField, ν, νt, config; time=0)

Function to calculate the stress tensor.

# Input arguments

- `U::VectorField` velocity field
- `ν` laminar viscosity of the fluid
- `νt` eddy viscosity from turbulence models. Pass ConstantScalar(0) for laminar flows
- `config` need to pass `Configuration` object as this contains the boundary conditions

# Optional arguments

- `time` the time at which the velocity boundary conditions are evaluated (default `0`), as in
  [`viscous_force`](@ref)

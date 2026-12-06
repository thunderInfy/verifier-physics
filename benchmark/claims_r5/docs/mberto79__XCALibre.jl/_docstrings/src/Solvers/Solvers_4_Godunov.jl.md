# Docstrings from src/Solvers/Solvers_4_Godunov.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: Rusanov (src/Solvers/Solvers_4_Godunov.jl, line 8)]
signature: struct Rusanov end

Rusanov (Local Lax-Friedrichs) flux scheme.

[docstring: HLLC (src/Solvers/Solvers_4_Godunov.jl, line 11)]
signature: struct HLLC end

HLLC (Harten-Lax-van Leer Contact) flux scheme.

[docstring: VanLeer (src/Solvers/Solvers_4_Godunov.jl, line 18)]
signature: struct VanLeer end

Van Leer smooth limiter: ψ(r) = (r + |r|) / (1 + |r|)

[docstring: MinMod (src/Solvers/Solvers_4_Godunov.jl, line 21)]
signature: struct MinMod end

MinMod limiter (most diffusive TVD): ψ(r) = max(0, min(1, r))

[docstring: Superbee (src/Solvers/Solvers_4_Godunov.jl, line 24)]
signature: struct Superbee end

Superbee limiter (least diffusive TVD): ψ(r) = max(0, min(2r, 1), min(r, 2))

[docstring: MUSCL (src/Solvers/Solvers_4_Godunov.jl, line 32)]
signature: struct MUSCL{L}

    MUSCL{L}()

2nd-order MUSCL reconstruction with slope limiter `L` (VanLeer, MinMod, or Superbee).
Set via `reconstruction = MUSCL{VanLeer}()` in the schemes NamedTuple.

[docstring: FEuler (src/Solvers/Solvers_4_Godunov.jl, line 41)]
signature: struct FEuler end

Forward Euler (1st order) explicit time stepping.

[docstring: RK2 (src/Solvers/Solvers_4_Godunov.jl, line 49)]
signature: struct RK2 end

SSP-RK2 / Heun's method (2nd order) explicit time stepping.
  W^(1)   = W^n   - (dt/V)*R(W^n)
  W^(2)   = W^(1) - (dt/V)*R(W^(1))
  W^{n+1} = 0.5*(W^n + W^(2))

[docstring: RKJST (src/Solvers/Solvers_4_Godunov.jl, line 59)]
signature: struct RKJST{N} end

Multistage Runge-Kutta schemes of Jameson (low storage, optimised for steady-state convergence):
  W^(0) = W^n,  W^(k) = W^n - α_k*(dt/V)*R(W^(k-1)),  W^{n+1} = W^(N)
with `RK3()` α = (0.1481, 0.4, 1), `RK4()` α = (1/4, 1/3, 1/2, 1) and `RK5()`
α = (1/4, 1/6, 3/8, 1/2, 1). They extend the stability limit (CFL up to ≈ N-1) and are meant for
steady problems together with `LocalTimeStepping`; they are not time accurate. Viscous fluxes and
turbulence are evaluated with the fields at the start of the step in every stage.

[docstring: reconstruct (src/Solvers/Solvers_4_Godunov.jl, line 92)]
signature: @inline function reconstruct(

1st-order reconstruction — returns cell-centred values unchanged.

[docstring: reconstruct (src/Solvers/Solvers_4_Godunov.jl, line 105)]
signature: @inline function reconstruct(

2nd-order MUSCL reconstruction with slope limiter `L`.
Slope ratio (Darwish & Moukalled): r = 2*(∇φ·dLR)/Δ − 1.
Velocity components reconstructed via gradU * dLR (matrix–vector product).
ρ and p clamped to positive floor to prevent NaN in sqrt(γp/ρ).

[docstring: godunov! (src/Solvers/Solvers_4_Godunov.jl, line 1232)]
signature: function godunov!(model, config; output=VTK(), progress=true, forces=nothing)

    godunov!(model, config; output=VTK())

Explicit Godunov-type density-based solver for compressible flows, including supersonic flows with shockwaves. Solves the Euler/Navier-Stokes equations in conservative form [ρ, ρU, ρE] using finite-volume flux reconstruction. Dispatched from `run!` when `model.fluid isa SupersonicFlow`.

# Input arguments

- `model` reference to a `Physics` model defined by the user with `fluid = Fluid{SupersonicFlow}(...)`.
- `config` Configuration structure defined by the user with solvers, schemes, runtime and hardware structures configuration details.
- `output` select the format used for simulation results from `VTK()` or `OpenFOAM` (default = `VTK()`)

# Scheme options (set via `schemes` in `Configuration`)

- `flux` — Riemann solver: `Rusanov()` (default) or `HLLC()`
- `reconstruction` — spatial reconstruction: `Upwind()` (1st order, default) or `MUSCL{L}()` (2nd order) where `L` is a slope limiter: `VanLeer`, `MinMod`, or `Superbee`
- `time_stepping` — explicit time integration: `FEuler()` (1st order, default) or `RK2()` (2nd order SSP) or the steady multistage schemes `RK3()`, `RK4()`, `RK5()`

`Runtime(time_step=LocalTimeStepping(maxCo=..., ramp=...))` enables per-cell pseudo-time stepping (steady problems).

`forces=(patches=[:wall], interval=10)` records pressure and viscous force histories in `residuals.forces`.

On a distributed mesh (see `distribute`) each rank advances its own cells; residuals, time steps
and forces are reduced over all ranks. Write results with `output=OpenFOAM()` (3D meshes) or set
`write_interval=-1`.

# Output

This function returns a `NamedTuple` for accessing the residuals (e.g. `residuals.rho`) with the following entries:

- `rho` Vector of density residuals for each time step.

[docstring: step! (src/Solvers/Solvers_4_Godunov.jl, line 1414)]
signature: function step!(

Forward-Euler step: W^{n+1} = W^n - (dt/V)*R(W^n). Call recover_primitives! after.

[docstring: step! (src/Solvers/Solvers_4_Godunov.jl, line 1488)]
signature: function step!(

SSP-RK2 step: W^(1)=W^n-(dt/V)*R(W^n), W^(2)=W^(1)-(dt/V)*R(W^(1)), W^{n+1}=0.5*(W^n+W^(2)).
R(W^n) must be pre-computed. Call recover_primitives! after.

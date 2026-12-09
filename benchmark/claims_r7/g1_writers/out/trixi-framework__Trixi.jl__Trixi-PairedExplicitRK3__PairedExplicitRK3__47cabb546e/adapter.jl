# Round 6 adapter (Julia), round 7 G1 member channel. Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): Trixi.PairedExplicitRK3
# Scheme string (SCHEME.txt, verbatim): PairedExplicitRK3
# Step site (path:line of the code that executes one step):
#   src/src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:241 (step!(integrator::PairedExplicitRK3Integrator))
# Call path, one line per hop from the function string to the step site, each with path:line:
#   src/src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:142 struct PairedExplicitRK3 (the algorithm type)
#   src/src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:164 constructor PairedExplicitRK3(num_stages, tspan, semi) (docs :192)
#   src/src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:173 constructor from eigenvalues -> a_matrix, c
#   src/src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:212 init(ode::ODEProblem, alg::PairedExplicitRK3; dt, ...)
#   src/src/time_integration/paired_explicit_runge_kutta/methods_PERK3.jl:241 step!(integrator::PairedExplicitRK3Integrator)
# Non-forced choices (each also in resolution.json "choices"): member from docs (8 stages, docs semi/tspan);
#   SHAPE (1,) (the integrator needs an AbstractVector); end time t + 2h; callback = nothing; p left at the
#   ODEProblem default; COEF_TYPE Float64 (the member's a_matrix and c are Matrix{Float64}/Vector{Float64}).

# Docs lines docs/src/time_integration.md:92-93
using Convex, ECOS, NLsolve
using Trixi

const CONTRACT = "state"
const SHAPE = (1,)

const COEF_TYPE = Float64

# Call from a `catch e` around building the repository's objects (not around the step call).
function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

# Member channel: docs/src/time_integration.md:99-118 (mesh, equations, solver, semi), :144 (tspan),
# :192 (the constructor), text copied verbatim.
const MEMBER = try
    # Define the mesh
    cells_per_dimension = 100
    coordinates_min = 0.0
    coordinates_max = 1.0
    mesh = StructuredMesh(cells_per_dimension,
                          coordinates_min, coordinates_max,
                          periodicity = true)

    # Define the equation and initial condition
    advection_velocity = 1.0
    equations = LinearScalarAdvectionEquation1D(advection_velocity)

    initial_condition = initial_condition_convergence_test

    # Define the solver
    solver = DGSEM(polydeg = 3, surface_flux = flux_lax_friedrichs)

    # Define the semidiscretization
    semi = SemidiscretizationHyperbolic(mesh, equations, initial_condition,
                                        solver; boundary_conditions = boundary_condition_periodic)

    # Define the time span
    tspan = (0.0, 1.0)

    Trixi.PairedExplicitRK3(8, tspan, semi)
catch e
    _construction_failed(e)
end

function step(t, y, h, f)
    integrator = try
        # Right-hand side in the code's in-place convention f(du, u, p, t); calling convention only.
        rhs! = (du, u, p, tt) -> (du .= f(tt, u); nothing)
        u0 = copy(y)
        # End time t + 2h: far enough that neither modify_dt_for_tstops! nor limit_dt! shortens h.
        ode = Trixi.ODEProblem(rhs!, u0, (t, t + 2 * h))
        Trixi.init(ode, MEMBER; dt = h, callback = nothing)
    catch e
        _construction_failed(e)
    end
    Trixi.step!(integrator)
    return integrator.u
end

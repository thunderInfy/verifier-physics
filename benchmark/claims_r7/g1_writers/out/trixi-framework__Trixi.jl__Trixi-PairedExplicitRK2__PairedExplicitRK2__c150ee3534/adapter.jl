# Round 6/7 adapter (Julia). Read CONTRACT.md first.
#
# Function string (FUNCTION.txt, verbatim): Trixi.PairedExplicitRK2
# Scheme string (SCHEME.txt, verbatim): PairedExplicitRK2
# Step site (path:line of the code that executes one step): src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244
# Call path:
#   src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:139 struct PairedExplicitRK2 (the function string)
#   src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:166 constructor PairedExplicitRK2(num_stages, tspan, semi) (docs line 165)
#   src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:177 constructor from eigenvalues
#   src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:34 compute_PairedExplicitRK2_butcher_tableau
#   src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:217 init(ode::ODEProblem, alg::PairedExplicitRK2; dt)
#   src/time_integration/paired_explicit_runge_kutta/methods_PERK2.jl:244 step!(integrator::PairedExplicitRK2Integrator)
# Non-forced choices (each also in resolution.json "choices"): SHAPE (1,), end time t + 10h, p = nothing,
#   coefficient type Float64, constructor defaults bS = 1.0, cS = 0.5, verbose = false.

# Docs lines docs/src/time_integration.md:92-93
using Convex, ECOS, NLsolve
using Trixi

const CONTRACT = "state"
const SHAPE = (1,)

# The code stores its coefficients in Float64 fields (methods_PERK2.jl:142-146) computed by a numerical
# optimisation; the state's element type never enters them.
const COEF_TYPE = Float64

# Call from a `catch e` around building the repository's objects (not around the step call).
function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

# Member channel: docs lines docs/src/time_integration.md:99-118 (mesh, equations, solver, semi), :144 (tspan),
# :165 (the constructor), evaluated verbatim to build MEMBER.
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

    Trixi.PairedExplicitRK2(6, tspan, semi)
catch e
    _construction_failed(e)
end

function step(t, y, h, f)
    integrator = try
        # End time far beyond t + h so that neither modify_dt_for_tstops! nor limit_dt! changes dt.
        tspan_step = promote(t, t + 10 * h)
        # Calling-convention wrapper only: in-place output, unused parameter p.
        rhs! = (du, u, p, tt) -> (du .= f(tt, u); nothing)
        ode = Trixi.ODEProblem(rhs!, y, tspan_step, nothing)
        # init copies ode.u0 and builds its work arrays with zero(u0) (methods_PERK2.jl:219-223)
        Trixi.init(ode, MEMBER; dt = h)
    catch e
        _construction_failed(e)
    end
    Trixi.step!(integrator)
    return integrator.u
end

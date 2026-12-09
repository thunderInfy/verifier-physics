# Hand-made test adapter for the member channel plumbing (NOT a writer's adapter, never probed for a verdict): builds
# the docs member of Trixi.jl #1 from the docs lines (time_integration.md:92-93, 100-118, 144, 192, copied) and steps
# it with Trixi's own PERK step. Used by the real run of run_probe_g1.jl (g1_writers/README.md, "Plumbing check").
using Convex, ECOS, NLsolve
using Trixi

cells_per_dimension = 100
coordinates_min = 0.0
coordinates_max = 1.0
mesh = StructuredMesh(cells_per_dimension,
                      coordinates_min, coordinates_max,
                      periodicity = true)
advection_velocity = 1.0
equations = LinearScalarAdvectionEquation1D(advection_velocity)
initial_condition = initial_condition_convergence_test
solver = DGSEM(polydeg = 3, surface_flux = flux_lax_friedrichs)
semi = SemidiscretizationHyperbolic(mesh, equations, initial_condition,
                                    solver; boundary_conditions = boundary_condition_periodic)
tspan = (0.0, 1.0)

const CONTRACT = "state"
const SHAPE = (2,)
const COEF_TYPE = Float64
const MEMBER = Trixi.PairedExplicitRK3(8, tspan, semi)

function step(t, y, h, f)
    rhs! = (du, u, p, tau) -> (du .= f(tau, u); nothing)
    ode = Trixi.ODEProblem(rhs!, copy(y), (t, t + 1000 * h))
    integ = Trixi.init(ode, MEMBER; dt = h)
    Trixi.step!(integ)
    return integ.u
end

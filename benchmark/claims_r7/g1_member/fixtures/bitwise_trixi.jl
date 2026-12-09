# Round 7, G1: the member hooks do not change the stepping arithmetic (real Trixi.jl, round 7 project). Usage, under
# sb_g1.sh (OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=1, r7 depot):
#   bash benchmark/claims_r7/g1_member/sb_g1.sh OUT /tmp/w0708/julia/bin/julia --startup-file=no \
#     --project=/tmp/w0708/h3/r7/trixi-framework__Trixi.jl/jl benchmark/claims_r7/g1_member/fixtures/bitwise_trixi.jl OUT
# Builds the docs semi and both docs members (time_integration.md:100-118, 144, 165, 192, copied), takes one step of
# the docs ODE (semidiscretize(semi, tspan), dt = 1e-3) with each member BEFORE member_hook.jl's methods exist, then
# installs them and takes the same step again from a fresh integrator. Writes OUT/bitwise_trixi.json: per member its
# member_sha256, whether the two results are equal bit for bit, and what the hooks observed in the second step.
using LinearAlgebra, SHA
using Convex, ECOS, NLsolve
using Trixi
include(joinpath(@__DIR__, "..", "member_hash.jl"))
include(joinpath(@__DIR__, "..", "member_hook.jl"))
include(normpath(joinpath(@__DIR__, "..", "..", "..", "stepmap", "julia", "StepProbe.jl")))

const OUT = ARGS[1]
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
ode = semidiscretize(semi, tspan)

const ALGS = (("perk2_6", Trixi.PairedExplicitRK2(6, tspan, semi)), ("perk3_8", Trixi.PairedExplicitRK3(8, tspan, semi)))

function one_step(alg)
    integ = Trixi.init(ode, alg; dt = 1.0e-3)
    Trixi.step!(integ)
    return copy(integ.u)
end

before = Dict(tag => one_step(alg) for (tag, alg) in ALGS)
install_member_hooks!(Trixi)
doc = Dict{String,Any}()
for (tag, alg) in ALGS
    reset_member_observed!()
    after = Base.invokelatest(one_step, alg)
    b = before[tag]
    doc[tag] = Dict{String,Any}("member_sha256" => member_sha256(alg), "type" => member_type_name(alg),
                                "num_stages" => alg.num_stages, "values" => length(b),
                                "bitwise_equal" => reinterpret(UInt64, b) == reinterpret(UInt64, after),
                                "max_abs_diff" => maximum(abs.(b .- after)),
                                "observed" => member_observed_summary(alg))
end
doc["blas_threads"] = BLAS.get_num_threads()
doc["julia_threads"] = Threads.nthreads()
open(io -> println(io, StepProbe.trace_json(doc)), joinpath(OUT, "bitwise_trixi.json"), "w")
println(StepProbe.trace_json(doc))

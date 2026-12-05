# Probe the Julia mutants (benchmark/stepmap/mutants/mutate_jl.py) and write their traces. Usage:
#   julia --startup-file=no run_mutants.jl OUT.jsonl MUTDIR ID:MAP ...
# Each MUTDIR/ID.jl (a base copy of ClimaTimeSteppers' 2N low-storage step, possibly mutated) is included into a
# fresh module; MAP is the algorithm type (LSRK54CarpenterKennedy or LSRKEulerMethod). The integrator plumbing is
# stubbed here (this file is glue: no raise site is placed in it):
#   int = (u = copy(y), p = nothing, t = t, dt = h, sol = (prob = (f = f!,),)), with f!(du, u, p, t, a, b) the
#   repository's incrementing call, du .= a .* f(t, u) .+ b .* du, on the probe's f;
#   cache = LowStorageRungeKutta2NIncCache(tableau(alg(), Float64), zero(int.u)), what init_cache builds for a
#   Float64 problem; step_u!(int, cache); the map returns int.u (contract 'state').
# State: a vector of 2 components. A file that fails to parse or load gives a line with "load_error" and no trace.
include(joinpath(@__DIR__, "StepProbe.jl"))
using .StepProbe

const SHAPE = (2,)

function make_step(m, alg)
    function step(t, y, h, f)
        fbang = function (du, u, p, tt, a, b)
            k = f(tt, u)
            du .= a .* k .+ b .* du
            return nothing
        end
        int = (u = copy(y), p = nothing, t = t, dt = h, sol = (prob = (f = fbang,),))
        # the mutant's definitions are newer than this function: look up AND call them in the latest world
        getm(name) = Base.invokelatest(getfield, m, name)
        tab = Base.invokelatest(getm(:tableau), Base.invokelatest(getm(alg)), Float64)
        cache = Base.invokelatest(getm(:LowStorageRungeKutta2NIncCache), tab, zero(int.u))
        Base.invokelatest(getm(:step_u!), int, cache)
        return int.u
    end
    return step
end

function main(args)
    out, dir = args[1], args[2]
    mods = Dict{String,Any}()
    open(out, "w") do io
        for task in args[3:end]
            id, alg = split(task, ":")
            path = abspath(joinpath(dir, id * ".jl"))
            if !haskey(mods, id)
                m = Module(Symbol(id))
                mods[id] = try
                    Base.include(m, path)
                    m
                catch e
                    StepProbe.errtext(e)
                end
            end
            m = mods[id]
            line = Dict{String,Any}("id" => id, "map" => alg, "file" => path, "contract" => "state")
            if m isa String
                line["load_error"] = m
            else
                line["trace"] = StepProbe.collect_trace(make_step(m, Symbol(alg)); shape=SHAPE,
                                                        glue=String[abspath(@__FILE__)])
            end
            println(io, StepProbe.trace_json(line))
            flush(io)
        end
    end
end

main(ARGS)

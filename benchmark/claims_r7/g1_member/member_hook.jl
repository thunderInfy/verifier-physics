# Round 7, G1 (PREREG_R7.md, 2026-12-09 entry "Round 7, G1: adapter writers ...", item 3): the "member used" observer.
# Harness code, loaded by run_probe_g1.jl in the probe process; never part of an adapter. Needs member_hash.jl.
#
# install_member_hooks!(TR) adds three methods to the module TR (Trixi.jl at the record commit, or a test double with the
# same names), each strictly more specific than the code's own:
#   PERK_k1!(integrator::AbstractPairedExplicitRKSingleIntegrator, p)          the code's: (AbstractPairedExplicitRKIntegrator, p)
#   PERK_k2!(integrator::AbstractPairedExplicitRKSingleIntegrator, p, alg::AbstractPairedExplicitRK)        the code's: alg untyped
#   PERK_ki!(integrator::AbstractPairedExplicitRKSingleIntegrator, p, alg::AbstractPairedExplicitRK, stage) the code's: alg untyped
# (paired_explicit_runge_kutta.jl:90, :96, :108 at the record commit). step! of PairedExplicitRK2 / PairedExplicitRK3
# calls them with the PERK object it runs with (`@unpack alg = integrator`; k1 gets the integrator, whose `alg` field is
# const). Each added method records that object (member_observe!) and then calls the code's own method with `invoke`,
# with the same arguments: the code that runs, and so the arithmetic, is the code's. The step's final update reads the
# same local `alg`. Nothing is recorded while MEMBER_HOOK_ON[] is false.

const MEMBER_HOOK_FILE = @__FILE__
const MEMBER_HOOK_ON = Ref(true)
# (site, type name, sha256 or nothing, objectid) -> [count, one object, error or nothing]
const MEMBER_OBSERVED = Dict{Tuple{String,String,Union{String,Nothing},UInt},Vector{Any}}()

function member_observe!(site::String, alg)
    MEMBER_HOOK_ON[] || return nothing
    h, err = try
        member_sha256(alg), nothing
    catch e
        nothing, first(split(sprint(showerror, e), '\n'))
    end
    key = (site, member_type_name(alg), h, objectid(alg))
    e = get!(MEMBER_OBSERVED, key) do
        Any[0, alg, err]
    end
    e[1] += 1
    return nothing
end

reset_member_observed!() = empty!(MEMBER_OBSERVED)

"""The type as MEMBER.txt writes it: <module>.<name>, e.g. Trixi.PairedExplicitRK2."""
member_type_name(x) = string(nameof(parentmodule(typeof(x))), ".", nameof(typeof(x)))

const MEMBER_HOOKED = Set{Module}()

function install_member_hooks!(TR::Module)
    TR in MEMBER_HOOKED && return nothing
    push!(MEMBER_HOOKED, TR)
    S, A, R = TR.AbstractPairedExplicitRKSingleIntegrator, TR.AbstractPairedExplicitRKIntegrator, TR.AbstractPairedExplicitRK
    k1, k2, ki = TR.PERK_k1!, TR.PERK_k2!, TR.PERK_ki!
    @eval function $TR.PERK_k1!(integrator::$S, p)
        member_observe!("PERK_k1!", getfield(integrator, :alg))
        return invoke($k1, Tuple{$A, Any}, integrator, p)
    end
    @eval function $TR.PERK_k2!(integrator::$S, p, alg::$R)
        member_observe!("PERK_k2!", alg)
        return invoke($k2, Tuple{$S, Any, Any}, integrator, p, alg)
    end
    @eval function $TR.PERK_ki!(integrator::$S, p, alg::$R, stage)
        member_observe!("PERK_ki!", alg)
        return invoke($ki, Tuple{$S, Any, Any, Any}, integrator, p, alg, stage)
    end
    return nothing
end

"""The observations as JSON-ready dicts; same_object: the object is === member (nothing when no member is given)."""
function member_observed_summary(member)
    out = Dict{String,Any}[]
    for ((site, tname, h, _), (n, obj, err)) in MEMBER_OBSERVED
        push!(out, Dict{String,Any}("site" => site, "type" => tname, "sha256" => h, "calls" => n, "error" => err,
                                    "num_stages" => hasfield(typeof(obj), :num_stages) ? getfield(obj, :num_stages) : nothing,
                                    "same_object" => member === nothing ? nothing : obj === member))
    end
    sort!(out; by = d -> (d["site"], d["type"], something(d["sha256"], "")))
    return out
end

"""What the loaded adapter module m exposes as MEMBER: (record dict, the object or nothing, its hashed bytes or nothing).
The record has exposed, type, num_stages, sha256 (member_sha256, the same function as member.jl) and error."""
function member_record(m::Module)
    rec = Dict{String,Any}("exposed" => false, "type" => nothing, "num_stages" => nothing, "sha256" => nothing,
                           "error" => nothing)
    Base.invokelatest(isdefined, m, :MEMBER) || return rec, nothing, nothing
    obj = Base.invokelatest(getfield, m, :MEMBER)
    rec["exposed"] = true
    rec["type"] = member_type_name(obj)
    rec["num_stages"] = hasfield(typeof(obj), :num_stages) ? getfield(obj, :num_stages) : nothing
    bytes = try
        member_bytes(obj)
    catch e
        rec["error"] = first(split(sprint(showerror, e), '\n'))
        nothing
    end
    bytes === nothing || (rec["sha256"] = member_sha256(obj))
    return rec, obj, bytes
end

"""Write <dir>/member_g1.json (and <dir>/member_adapter.bin when bytes are given); tojson: a JSON writer."""
function member_write(dir, rec, bytes, stage, observed, tojson)
    bytes === nothing || write(joinpath(dir, "member_adapter.bin"), bytes)
    doc = Dict{String,Any}("schema" => "claims_r7/g1 member channel v1", "stage" => stage, "member" => rec,
                           "observed" => observed)
    open(io -> println(io, tojson(doc)), joinpath(dir, "member_g1.json"), "w")
    return nothing
end

# SYNTHETIC FIXTURE (benchmark/adapters_r6/fixtures/coef_type; no repository): a toy one-stage low-storage step whose
# set-up builds its coefficients in the state's element type, the pattern recorded in round 5 (a tableau built as
# tableau(alg, eltype(du)) inside the code's set-up). The library part is identical in old_pattern.jl and
# new_pattern.jl; only the adapter part at the end differs.
module ToyLSRK
struct EulerLS end
tableau(::EulerLS, RT) = (A = (RT(0),), B = (RT(1),))
struct Integrator{U,T,F,Tab}
    u::U
    t::T
    dt::T
    f::F
    tab::Tab
    du::U
end
integrator(u0, f, t, dt, tab) = Integrator(copy(u0), t, dt, f, tab, zero(u0))
# the code's own set-up: coefficients in the state's element type
init(u0, f, alg, t, dt) = integrator(u0, f, t, dt, tableau(alg, eltype(zero(u0))))
function step!(I::Integrator)
    for i in eachindex(I.tab.A)
        I.du .= I.tab.A[i] .* I.du .+ I.f(I.t, I.u)
        I.u .+= (I.dt * I.tab.B[i]) .* I.du
    end
    return nothing
end
end

const CONTRACT = "state"
const SHAPE = (1,)

function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

# NEW PATTERN (round 6 template): coefficients in COEF_TYPE through the code's own coefficient constructor, handed to
# the code's next set-up step; the state keeps whatever element type the caller supplies.
const COEF_TYPE = Rational{BigInt}

function step(t, y, h, f)
    I = try
        ToyLSRK.integrator(y, f, t, h, ToyLSRK.tableau(ToyLSRK.EulerLS(), COEF_TYPE))
    catch e
        _construction_failed(e)
    end
    ToyLSRK.step!(I)
    return copy(I.u)
end

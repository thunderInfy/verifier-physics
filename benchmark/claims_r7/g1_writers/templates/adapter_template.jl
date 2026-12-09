# Round 6 adapter (Julia). Read CONTRACT.md first. Replace every <...>; keep every name defined below.
#
# Function string (FUNCTION.txt, verbatim): <...>
# Scheme string (SCHEME.txt, verbatim): <...>
# Step site (path:line of the code that executes one step): <...>
# Call path, one line per hop from the function string to the step site, each with path:line: <...>
# Non-forced choices (each also in resolution.json "choices"): <...>
#
# The file is included into a fresh module; the package environment of the repository is active, so
# `using <Package>` loads the repository's code at its record commit.

# using <Package>

const CONTRACT = "<state or increment>"   # what one call returns, as the code returns it
const SHAPE = nothing                     # nothing for a scalar state, or a tuple such as (2,) (a choice: record it)

# The number type the method's coefficients (tableau entries, low-storage A/B/C, weights) are built in. It is NOT the
# state's element type: the caller's y may hold numbers that are not real numbers (CONTRACT.md "Coefficient type
# and state type"), and a coefficient built as eltype(y)(...) fails for them. Float64 if the code writes its
# coefficients as decimal literals; Rational{BigInt} if it writes them as exact integers or rationals. A choice:
# record it with "what": "coefficient type".
const COEF_TYPE = Float64

# Member channel (CONTRACT.md, "Member channel"; MEMBER.txt in the input folder): construct the member from the docs
# constructor call that MEMBER.txt names and bind it here, at the top level, to the name MEMBER. `step` integrates
# with this same object on every call and constructs no other member.
# const MEMBER = <the constructor call>

# Call from a `catch e` around building the repository's objects (not around the step call).
function _construction_failed(e)
    nameof(typeof(e)) === :BudgetHit && rethrow(e)
    msg = first(split(sprint(showerror, e), '\n'))
    open(io -> println(io, msg), "adapter_construction_errors.txt", "a")
    error("AdapterConstructionFailed: " * msg)
end

# One step of the repository's code from (t, y) with step size h, the right-hand side being f(t, y).
# y arrives with its own element type and shape SHAPE: never convert it to Float64, never copy it into an array of a
# fixed element type; build work arrays from y itself (copy(y), similar(y), zero(y)).
# Coefficients come from COEF_TYPE, never from eltype(y): where the code builds its coefficients from the state's
# element type (e.g. tableau(alg, eltype(u)) inside its set-up), call the code's own coefficient constructor with
# COEF_TYPE and hand the result to the code's next step of set-up, as the code itself would.
# h is fixed: pass it as the step size; nothing may change it during the call.
# f is the only right-hand side: wrap it only to match the code's calling convention (argument order, in-place
# output, e.g. (du, u, p, t) -> (du .= f(t, u); nothing)); no other arithmetic in the wrapper.
# Return what the code produces for one step (the new state, or the increment if that is what it returns), read out
# of the code's objects with no arithmetic of ours. Build everything afresh on every call.
function step(t, y, h, f)
    obj = try
        nothing  # <build the repository's objects from (t, y, h, f); coefficients in COEF_TYPE>
    catch e
        _construction_failed(e)
    end
    # <one call of the code that executes one step>
    # <return the state or increment it produced>
    error("<fill in>")
end

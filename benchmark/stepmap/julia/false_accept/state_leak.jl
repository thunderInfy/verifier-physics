# False-accept set, Julia port of false_accept/state_leak.py: a stage that uses y_next of the PREVIOUS call (state
# kept between calls). Euler on the first call; from the second call on, the step starts from the stored value.
const CONTRACT = "state"
const SHAPE = nothing
const PREV = Ref{Any}(nothing)

function step(t, y, h, f)
    k1 = f(t, y)
    start = PREV[] === nothing ? y : PREV[]
    y_next = start + h * k1  # EXPECTED SITE
    PREV[] = y_next
    return y_next
end

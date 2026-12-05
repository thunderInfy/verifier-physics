# Equivalent-tableau set, Julia port of equivalent/richardson_euler.py: Richardson extrapolation of forward Euler,
# 2 * (two Euler steps of h/2) - (one Euler step of h), f(t, y) called anew for each Euler step.
# By hand: A = [[0,0,0],[0,0,0],[0,1/2,0]], b = (-1, 1, 1), c = (0, 0, 1/2).
const CONTRACT = "state"
const SHAPE = (3,)

euler(t, y, h, f) = y .+ h .* f(t, y)

function step(t, y, h, f)
    full = euler(t, y, h, f)
    half = euler(t + h / 2, euler(t, y, h / 2, f), h / 2, f)
    return 2 .* half .- full
end

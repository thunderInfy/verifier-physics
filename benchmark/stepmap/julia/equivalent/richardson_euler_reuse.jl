# Equivalent-tableau set, Julia port of equivalent/richardson_euler_reuse.py: Richardson extrapolation of forward
# Euler reusing k1 = f(t, y) for the first half step: the explicit midpoint method.
# By hand: A = [[0,0],[1/2,0]], b = (0, 1), c = (0, 1/2).
const CONTRACT = "state"
const SHAPE = nothing

function step(t, y, h, f)
    k1 = f(t, y)
    full = y + h * k1
    mid = y + h / 2 * k1
    half = mid + h / 2 * f(t + h / 2, mid)
    return 2 * half - full
end

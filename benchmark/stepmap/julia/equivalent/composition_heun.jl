# Equivalent-tableau set, Julia port of equivalent/composition_heun.py: two Heun steps of h/2.
# By hand: A = [[0,0,0,0],[1/2,0,0,0],[1/4,1/4,0,0],[1/4,1/4,1/2,0]], b = (1/4, 1/4, 1/4, 1/4), c = (0, 1/2, 1/2, 1).
const CONTRACT = "state"
const SHAPE = nothing

function heun(t, y, h, f)
    k1 = f(t, y)
    k2 = f(t + h, y + h * k1)
    return y + h / 2 * (k1 + k2)
end

step(t, y, h, f) = heun(t + h / 2, heun(t, y, h / 2, f), h / 2, f)

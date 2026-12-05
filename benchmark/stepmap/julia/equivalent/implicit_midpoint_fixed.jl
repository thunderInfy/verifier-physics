# Equivalent-tableau set, Julia port of equivalent/implicit_midpoint_fixed.py: implicit midpoint by fixed-point
# iteration with a FIXED count (3), no convergence test.
# By hand: A = [[0,0,0],[1/2,0,0],[0,1/2,0]], b = (0, 0, 1), c = (1/2, 1/2, 1/2).
const CONTRACT = "state"
const SHAPE = (2,)
const ITERATIONS = 3

function step(t, y, h, f)
    z = y
    for _ in 1:ITERATIONS
        z = y .+ h .* f(t + h / 2, (y .+ z) ./ 2)
    end
    return z
end

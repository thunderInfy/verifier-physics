# False-accept set (s13.5 (ii)), Julia port of false_accept/limiter.py: a positivity limiter between the two stages
# of SSPRK(2,2). Nonlinear (max).
const CONTRACT = "state"
const SHAPE = (3,)

function step(t, y, h, f)
    k1 = f(t, y)
    y1 = max.(y .+ h .* k1, 0.0)  # EXPECTED SITE
    k2 = f(t + h, y1)
    return 0.5 .* y .+ 0.5 .* (y1 .+ h .* k2)
end

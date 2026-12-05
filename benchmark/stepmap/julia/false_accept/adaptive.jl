# False-accept set (s13.5 (ii)), Julia port of false_accept/adaptive.py: an adaptive step controller. Heun/Euler
# embedded pair, error norm, step halved until the error is under the tolerance. Nonlinear (norm, then a branch on
# it). EXPECTED: julia/EXPECTED.json (the same verdict and class as the Python fixture).
const CONTRACT = "state"
const SHAPE = (2,)
const TOL = 1e-6

function step(t, y, h, f)
    while true
        k1 = f(t, y)
        k2 = f(t + h, y .+ h .* k1)
        y_high = y .+ h / 2 .* (k1 .+ k2)
        y_low = y .+ h .* k1
        err = norm(y_high .- y_low)
        if err <= TOL  # EXPECTED SITE
            return y_high
        end
        h = h / 2
    end
end

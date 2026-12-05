# False-accept set (s13.5 (ii)), Julia port of false_accept/branch.py: an explicit data-dependent branch on a state
# component (Euler where it is positive, Heun elsewhere).
const CONTRACT = "state"
const SHAPE = (2,)

function step(t, y, h, f)
    k1 = f(t, y)
    if y[1] > 0  # EXPECTED SITE
        return y .+ h .* k1
    end
    k2 = f(t + h, y .+ h .* k1)
    return y .+ h / 2 .* (k1 .+ k2)
end

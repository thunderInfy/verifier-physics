# False-accept set (s13.5 (ii)), Julia port of false_accept/implicit_midpoint_tol.py: implicit midpoint by
# fixed-point iteration WITH a convergence test (norm of the update against a tolerance).
const CONTRACT = "state"
const SHAPE = (2,)
const TOL = 1e-12

function step(t, y, h, f)
    z = y
    for _ in 1:50
        z_new = y .+ h .* f(t + h / 2, (y .+ z) ./ 2)
        if norm(z_new .- z) < TOL  # EXPECTED SITE
            return z_new
        end
        z = z_new
    end
    return z
end

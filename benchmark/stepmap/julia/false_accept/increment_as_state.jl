# False-accept set (s13.5 (ii)), Julia port of false_accept/increment_as_state.py: Heun's method returning the
# INCREMENT y_next - y, declared with the 'state' contract (output y-coefficient 0, not 1).
const CONTRACT = "state"
const SHAPE = nothing

function step(t, y, h, f)
    k1 = f(t, y)
    k2 = f(t + h, y + h * k1)
    return h / 2 * (k1 + k2)
end

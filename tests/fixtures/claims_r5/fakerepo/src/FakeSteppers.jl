module FakeSteppers

"""
    SSPRK33()

The three-stage strong-stability-preserving Runge-Kutta method.

```julia
function helper(x)
    x + 1  # JL_DOCSTRING_DEF_SENTINEL
end
```
"""
struct SSPRK33 end

"""
    step!(integrator)

Advance by one step.
"""
function step!(integrator)
    integrator.u .+= 1  # JL_BODY_SENTINEL
end

"Short docstring."
rate(x) = 2x  # JL_SHORT_BODY_SENTINEL

const MSG = """
not a docstring
"""

end

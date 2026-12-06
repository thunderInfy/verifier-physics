# FakeSteppers

A synthetic package for the round-5 docs-bundle tests.

Call-only snippet (kept):

```julia
sol = solve(prob, SSPRK33(); dt = 0.1)
```

Definition snippet (removed):

```julia
function rhs!(du, u, p, t)
    du .= -u   # DEFINITION_SENTINEL_README
end
```

Short-form definition (removed):

```julia
f(u, p, t) = -u  # SHORTFORM_SENTINEL
```

    for each stage in the method the solver updates the state

The indented paragraph above is prose and stays.

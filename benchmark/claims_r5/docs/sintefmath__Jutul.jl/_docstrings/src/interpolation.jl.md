# Docstrings from src/interpolation.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: interpolation_constant_lookup (src/interpolation.jl, line 62)]
signature: function interpolation_constant_lookup(X, constant_dx = missing)

    interpolation_constant_lookup(X, constant_dx = missing)

Generate a lookup table for linear interpolation when dx is evenly spaced.

Note: Setting `constant_dx=true` can lead to incorrect interpolations if the
data is not evenly spaced.

[docstring: get_1d_interpolator (src/interpolation.jl, line 128)]
signature: function get_1d_interpolator(

    get_1d_interpolator(xs, ys; <keyword arguments>)

Get a 1D interpolator `F(x) ≈ y` for a table `xs, ys` that by default does constant extrapolation

# Arguments

- `xs`: sorted list of parameter points.
- `ys`: list of function values with equal length to `xs`
- `method=LinearInterpolant`: constructor for the interpolation. Defaults to `LinearInterpolant` which does simple linear interpolation.
- `cap_endpoints = true`: Add values so that the endpoints are capped (constant extrapolation). Otherwise, the extrapolation will match the method.
- `cap_start = cap_endpoints`: Fine-grained version of cap_endpoints for the start of the interval only (extrapolation for `x < xs[1]`)
- `cap_end = cap_endpoints`:Fine-grained version of cap_endpoints for the end of the interval only (extrapolation for `x > xs[end]`)

Additional keyword arguments are passed onto the interpolator constructor.

[docstring: get_2d_interpolator (src/interpolation.jl, line 239)]
signature: function get_2d_interpolator(

    get_2d_interpolator(xs, ys, fs; method = BilinearInterpolant, cap_endpoints = true)

For `xs` of length `nx` and `ys` of length `ny` generate a 2D interpolation for
values given as a `nx` by `ny` matrix. By default `cap_endpoints=true`, and
constant extrapolation is used. Fine-grined control over extrapolation can be
achieved by setting the keywords arguments `cap_x = (cap_low_x, cap_high_x)` and
analogously for `cap_y`.

[docstring: BlendingVariable (src/interpolation.jl, line 350)]
signature: function BlendingVariable(

    BlendingVariable(names)

Create a blending function for a set of variables. The blending function is
a weighted sum of the variables, where the weights are determined by a
sigmoid function.

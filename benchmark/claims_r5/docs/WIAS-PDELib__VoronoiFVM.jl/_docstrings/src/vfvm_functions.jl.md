# Docstrings from src/vfvm_functions.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: bernoulli_horner (src/vfvm_functions.jl, line 15)]
signature: function bernoulli_horner(x)

$(SIGNATURES)

Calculation of Bernoulli function via Horner scheme based on Taylor
coefficients around 0.

[docstring: fbernoulli (src/vfvm_functions.jl, line 49)]
signature: function fbernoulli(x)

$(SIGNATURES)

Bernoulli function ``B(x)=\\frac{x}{e^x-1}`` for exponentially fitted upwinding.

The name `fbernoulli` has been chosen to avoid confusion with `Bernoulli` from JuliaStats/Distributions.jl

Returns a real number containing the result.

While `x/expm1(x)`  appears to be sufficiently accurate for all `x!=0`, 
it's derivative calculated via `ForwardDiff.jl` is not, 
so we use the polynomial approximation in the  
interval `(-bernoulli_small_threshold, bernoulli_small_threshold)`. 

Also, see the discussion in [#117](https://github.com/WIAS-PDELib/VoronoiFVM.jl/issues/117).

[docstring: fbernoulli_pm (src/vfvm_functions.jl, line 78)]
signature: function fbernoulli_pm(x)

$(SIGNATURES)

Bernoulli function ``B(x)=\\frac{x}{e^x-1}`` for exponentially
fitted upwind, joint evaluation for positive and negative
argument

Usually, we need ``B(x), B(-x)`` together, 
and it is cheaper to calculate them together.

Returns two real numbers containing the result for argument
`x` and argument `-x`. 

For the general approach to the implementation, see the discussion in [`fbernoulli`](@ref).

[docstring: doolittle_ludecomp! (src/vfvm_functions.jl, line 98)]
signature: @inline function doolittle_ludecomp!(LU)

    $(SIGNATURES)

Non-pivoting inplace LU factorization using Doolittle's method.
Adapted from https://en.wikipedia.org/wiki/LU_decomposition#MATLAB_code_example.

[docstring: doolittle_lusolve! (src/vfvm_functions.jl, line 123)]
signature: @inline function doolittle_lusolve!(LU, b)

$(SIGNATURES)

Non-pivoting inplace  upper and lower triangular solve of matrix
factorized with `doolittle_ludecomp!`.
Adapted from https://en.wikipedia.org/wiki/LU_decomposition#MATLAB_code_example.

[docstring: inplace_linsolve! (src/vfvm_functions.jl, line 152)]
signature: @inline function inplace_linsolve!(A, b)

$(SIGNATURES)

Non-allocating, non-pivoting inplace solution of square linear system of equations `A*x=b`
using [Doolittle's method](https://en.wikipedia.org/wiki/LU_decomposition#Doolittle_algorithm).

After solution, `A` will contain the LU factorization, and `b` the result.

A pivoting version is available with Julia v1.9.

[docstring: inplace_linsolve! (src/vfvm_functions.jl, line 166)]
signature: @inline function inplace_linsolve!(A, b, ipiv)

$(SIGNATURES)

Non-allocating, pivoting, inplace solution of square linear system of equations `A*x=b`
using LU factorization from RecursiveFactorizations.jl.  

After solution, `A` will contain the LU factorization, and `b` the result.
`ipiv` must be an Int64 vector of the same length as `b`.

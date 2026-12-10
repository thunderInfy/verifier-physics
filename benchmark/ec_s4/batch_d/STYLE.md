# Batch D style sheet: Julia package idioms seen in real flux code

This sheet was written from what one earlier run taught us; batch D therefore mostly tests known failure modes.

Input sheet for the author of batch D (decision: `benchmark/prereg/20261210T153143Z-ec-s4-batch-d-decision.md`).
These are idioms that real Julia packages for hyperbolic PDEs use around their two-point flux functions. Use some of
them in each key, mixed. Do not use all of them in every key, and vary the mix between keys. Every example below is
deliberately NOT a flux body (it is a struct, a helper, a declaration or a signature); the flux bodies are yours to
write from FORMULAS.md. Every file must be valid Julia 1.10 that loads with Base only: no `using` of any registered
package.

## 1. Equation structs with a type parameter

A struct per system and dimension, parametrised by the number type, usually a subtype of an abstract equations type.
Headers come on one line or split over two.

```julia
abstract type AbstractEquations{NDIMS, NVARS} end
abstract type AbstractCompressibleEulerEquations{NDIMS, NVARS} <: AbstractEquations{NDIMS, NVARS} end

struct CompressibleEulerEquations2D{RealT <: Real} <: AbstractCompressibleEulerEquations{2, 4}
    gamma::RealT
    inv_gamma_minus_one::RealT

    function CompressibleEulerEquations2D(gamma)
        gamma_, inv_gamma_minus_one = promote(gamma, inv(gamma - 1))
        new{typeof(gamma_)}(gamma_, inv_gamma_minus_one)
    end
end

struct CompressibleEulerEquations3D{RealT <: Real} <:
       AbstractCompressibleEulerEquations{3, 5}
    gamma::RealT
    inv_gamma_minus_one::RealT
end

struct InviscidBurgersEquation1D <: AbstractEquations{1, 1} end
```

Cached derived fields (like `inv_gamma_minus_one`) are common; the flux then uses the field instead of `1 / (gamma - 1)`.

## 2. `@inline` and `@muladd`

Almost every small function is `@inline`. Many files wrap whole blocks in `@muladd begin ... end` (a macro from a
small package that turns `a * b + c` into fused multiply-adds). Since no package may be loaded, define a stand-in in
the package itself:

```julia
# stand-in for MuladdMacro.@muladd, so the file loads with Base only
macro muladd(ex)
    return esc(ex)
end

@muladd begin
@inline function density_pressure(u, equations::CompressibleEulerEquations2D)
    rho, rho_v1, rho_v2, rho_e = u
    rho_times_p = (equations.gamma - 1) * (rho * rho_e - 0.5 * (rho_v1^2 + rho_v2^2))
    return rho_times_p
end
end # @muladd
```

## 3. Mean helpers: ln_mean, inv_ln_mean and promote-and-forward methods

Packages define the logarithmic mean and its reciprocal as helpers, with a series branch near x = y, plus a method
that promotes mixed argument types and forwards to the typed one.

```julia
@inline function ln_mean(x::RealT, y::RealT) where {RealT <: Real}
    t = ((x - y) / (x + y))^2
    if t < convert(RealT, 2.5e-5)
        # (x - y) / log(x / y) = (x + y) / (2 + 2t/3 + 2t^2/5 + 2t^3/7 + ...)
        return (x + y) / (2 + t * (2 / 3 + t * (2 / 5 + t * (2 / 7))))
    end
    return (x - y) / log(x / y)
end
@inline ln_mean(x::Real, y::Real) = ln_mean(promote(x, y)...)

@inline function inv_ln_mean(x::RealT, y::RealT) where {RealT <: Real}
    t = ((x - y) / (x + y))^2
    if t < convert(RealT, 2.5e-5)
        return (2 + t * (2 / 3 + t * (2 / 5 + t * (2 / 7)))) / (x + y)
    end
    return log(x / y) / (x - y)
end
@inline inv_ln_mean(x::Real, y::Real) = inv_ln_mean(promote(x, y)...)
```

Helpers may live in another file of the package (for example `src/auxiliary/math.jl`) and be `include`d.

## 4. Package-level sqrt / log overloads gated by a preference

Some packages define their own `sqrt` and `log` inside the package module (shadowing Base's), e.g. to return NaN
instead of throwing on a negative argument, with a constant that switches back to Base. In a real package the
constant comes from a preferences file; here a plain `const` stands in for it.

```julia
# stand-in for a value read with Preferences.jl at load time
const NATIVE_MATH = false

@inline function sqrt(x::Real)
    NATIVE_MATH && return Base.sqrt(x)
    return x < zero(x) ? oftype(float(x), NaN) : Base.sqrt(x)
end

@inline function log(x::Real)
    NATIVE_MATH && return Base.log(x)
    return x < zero(x) ? oftype(float(x), NaN) : Base.log(x)
end
```

Inside that module, every unqualified `sqrt(...)` and `log(...)` (including in helpers) now calls these methods.

## 5. Several methods of one function

One flux name usually has several methods: one taking an integer `orientation::Integer` (1, 2, 3 for x, y, z),
another taking a `normal_direction::AbstractVector`, sometimes separate methods per system or per number-type
annotation. Example with a helper:

```julia
@inline function velocity(u, orientation::Integer, equations::CompressibleEulerEquations2D)
    rho = u[1]
    return orientation == 1 ? u[2] / rho : u[3] / rho
end

@inline function velocity(u, normal_direction::AbstractVector, equations::CompressibleEulerEquations2D)
    rho = u[1]
    return (u[2] * normal_direction[1] + u[3] * normal_direction[2]) / rho
end

@inline half(x::Float64) = 0.5 * x
@inline half(x::Real) = x / 2
```

## 6. Forward declarations

A generic function is declared, documented, and its methods defined later (or in other files):

```julia
"""
    cons2prim(u, equations)

Convert conserved variables to primitive variables.
"""
function cons2prim end
```

Docstrings can also be attached to one method only, or to the bare function name before the methods.

## 7. Positional signatures

Two-point fluxes take positional arguments only, in this order: `flux_name(u_ll, u_rr, orientation_or_normal,
equations)`. The states are vectors of conserved variables; the last argument is the equations struct (gamma comes
from it). The return value is a tuple or a small vector with one entry per conserved variable. Example of the
signature shape on a non-flux function:

```julia
@inline function max_abs_speed_naive(u_ll, u_rr, orientation::Integer, equations::CompressibleEulerEquations1D)
    # body omitted
end
```

## 8. cons2prim helpers

States arrive as conserved variables; fluxes usually start by converting both sides.

```julia
@inline function cons2prim(u, equations::CompressibleEulerEquations3D)
    rho, rho_v1, rho_v2, rho_v3, rho_e = u
    v1 = rho_v1 / rho
    v2 = rho_v2 / rho
    v3 = rho_v3 / rho
    p = (equations.gamma - 1) * (rho_e - 0.5 * (rho_v1 * v1 + rho_v2 * v2 + rho_v3 * v3))
    return SVector(rho, v1, v2, v3, p)
end
```

There is no StaticArrays here: if you write `SVector(...)`, define a stand-in (`SVector(xs...) = (xs...,)` or a small
struct) in the package, as with `@muladd`.

## 9. Package layout

```
MyEulerFluxes/
  src/
    MyEulerFluxes.jl          # module MyEulerFluxes ... include("equations.jl") ... end
    equations.jl
    auxiliary/math.jl
```

Files `include` each other; the module file defines the module and includes the rest. Exports are optional.

"""
    unused(x)

An unused helper with a docstring.
"""
unused(x) = 2 * x

const SCALE = 2.0

abstract type AbstractToy end

struct Other <: AbstractToy
    a::Float64
end

export flux_toy

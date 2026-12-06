# Docstrings from src/conservation/flux.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: TPFA (src/conservation/flux.jl, line 16)]
signature: struct TPFA{T} <: KGradDiscretization

Two-point flux approximation.

[docstring: SPU (src/conservation/flux.jl, line 35)]
signature: struct SPU{T} <: UpwindDiscretization

Single-point upwinding.

[docstring: two_point_potential_drop (src/conservation/flux.jl, line 336)]
signature: @inline function two_point_potential_drop(p_self::Real, p_other::Real, gΔz::Real, ρ_self::Real, ρ_other::Real)

Two-point potential drop with gravity (generic)

[docstring: gradient (src/conservation/flux.jl, line 346)]
signature: @inline function gradient(X::AbstractVector, tpfa::TPFA)

    gradient(X::AbstractVector, tpfa::TPFA)

Compute the gradient of cell-centered values `X` across a face: `X[right] - X[left]`.

[docstring: gradient (src/conservation/flux.jl, line 355)]
signature: @inline function gradient(X::AbstractMatrix, i, tpfa::TPFA)

    gradient(X::AbstractMatrix, i, tpfa::TPFA)

Compute the gradient of row `i` of cell-centered matrix `X` across a face.

[docstring: gradient (src/conservation/flux.jl, line 364)]
signature: @inline function gradient(F, tpfa::TPFA)

    gradient(F, tpfa::TPFA)

Compute the gradient using a function handle `F(cell)` across a face.

[docstring: face_average (src/conservation/flux.jl, line 373)]
signature: @inline function face_average(F, tpfa)

    face_average(F, tpfa)

Compute the arithmetic average of `F(left)` and `F(right)` across a face.

[docstring: upwind (src/conservation/flux.jl, line 383)]
signature: @inline function upwind(upw::SPU, F, q)

    upwind(upw::SPU, F, q)

Single-point upwinding: evaluate `F(cell)` at the upwind cell.

[docstring: upwind (src/conservation/flux.jl, line 398)]
signature: @inline function upwind(upw::SPU, X::AbstractArray, q)

    upwind(upw::SPU, X::AbstractArray, q)

Single-point upwinding: index into array `X` at the upwind cell.

[docstring: upwind (src/conservation/flux.jl, line 414)]
signature: @inline function upwind(upw::SPU, m::AbstractArray{T}, q) where {T <: SCT.Dual}

    upwind(upw::SPU, m::AbstractArray{<:SCT.Dual}, q)

Adjoint pattern tracking overload: touches both cells so the sparsity tracker
sees the full dependency pattern.

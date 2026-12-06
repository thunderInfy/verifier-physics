# Docstrings from src/VoronoiFVM.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: module (src/VoronoiFVM.jl, line 6)]
signature: module VoronoiFVM

    VoronoiFVM

$(read(joinpath(@__DIR__, "..", "README.md"), String))

[docstring: check_allocs (src/VoronoiFVM.jl, line 69)]
signature: function check_allocs()

    check_allocs()

Should allocations be checked ?

[docstring: check_allocs! (src/VoronoiFVM.jl, line 80)]
signature: function check_allocs!(v::Bool)

    check_allocs!(bool)

Control allocation checks. 
To be used in CI due to https://github.com/JuliaLang/julia/issues/58634

[docstring: AbstractGeometryItem (src/VoronoiFVM.jl, line 93)]
signature: abstract type AbstractGeometryItem{Tc <: Number, Ti <: Integer} end

   $(TYPEDEF)

Abstract type for geometry items (node,bnode,edge, bedge)

[docstring: AbstractSolutionArray (src/VoronoiFVM.jl, line 101)]
signature: abstract type AbstractSolutionArray{T, N} <: AbstractArray{T, N} end

   $(TYPEDEF)

Abstract type for stationary solution. Subtype of `AbstractArray`.

[docstring: AbstractSystem (src/VoronoiFVM.jl, line 139)]
signature: abstract type AbstractSystem{Tv <: Number, Tc <: Number, Ti <: Integer, Tm <: Integer} end

$(TYPEDEF)

Abstract type for finite volume system structure.

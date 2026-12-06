# Docstrings from src/solvers/dgsem/dgsem.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: DGSEM (src/solvers/dgsem/dgsem.jl, line 25)]
signature: const DGSEM

    DGSEM(; RealT=Float64,
            polydeg::Integer,
            basis_type = LobattoLegendreBasis,
            surface_flux=flux_central,
            surface_integral=SurfaceIntegralWeakForm(surface_flux),
            volume_integral=VolumeIntegralWeakForm())

Create a discontinuous Galerkin spectral element method (DGSEM) using a
[`LobattoLegendreBasis`](@ref) or a [`GaussLegendreBasis`](@ref) with polynomials of degree `polydeg`.

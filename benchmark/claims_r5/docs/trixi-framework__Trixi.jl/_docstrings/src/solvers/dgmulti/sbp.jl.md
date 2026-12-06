# Docstrings from src/solvers/dgmulti/sbp.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: DGMulti (src/solvers/dgmulti/sbp.jl, line 19)]
signature: function DGMulti(approximation_type::AbstractDerivativeOperator;

    DGMulti(approximation_type::AbstractDerivativeOperator;
            element_type::AbstractElemShape,
            surface_flux=flux_central,
            surface_integral=SurfaceIntegralWeakForm(surface_flux),
            volume_integral=VolumeIntegralWeakForm(),
            kwargs...)

Create a summation by parts (SBP) discretization on the given `element_type`
using a tensor product structure based on the 1D SBP derivative operator
passed as `approximation_type`.

For more info, see the documentation of
[StartUpDG.jl](https://jlchan.github.io/StartUpDG.jl/dev/)
and
[SummationByPartsOperators.jl](https://ranocha.de/SummationByPartsOperators.jl/stable/).

[docstring: DGMultiMesh (src/solvers/dgmulti/sbp.jl, line 73)]
signature: function DGMultiMesh(dg::DGMultiPeriodicFDSBP{NDIMS};

    DGMultiMesh(dg::DGMulti)

Constructs a single-element [`DGMultiMesh`](@ref) for a single periodic element given
a DGMulti with `approximation_type` set to a periodic (finite difference) SBP operator from
SummationByPartsOperators.jl.

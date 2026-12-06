# Docstrings from src/Calculate/Calculate_2_interpolation.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: interpolate! (src/Calculate/Calculate_2_interpolation.jl, line 250)]
signature: function interpolate!(phif::FaceScalarField, phi::ScalarField, mdotf::FaceScalarField, scheme::Divergence, config)

    interpolate!(phif::FaceScalarField, phi::ScalarField, mdotf::FaceScalarField, scheme::Divergence, config)

Internal face values of `phi` convected by the face flux `mdotf` with the face interpolation of the
divergence scheme `scheme`, e.g. `Divergence{LUST}()`, so that `mdotf*phif` is the face flux the
implicit operator `Divergence{LUST}(mdotf, phi)` assembles. `Upwind` and `BoundedUpwind` take the
upwind cell value, `Linear` the linear interpolation, and `LUST` and `LUSTDC` 75% linear and 25% upwind.
Boundary face values are left unchanged. Any other scheme throws an `ArgumentError`; the energy
equation reconstructs K for `LinearUpwind` and `LimitedLinearUpwind` itself, with the gradient of K.

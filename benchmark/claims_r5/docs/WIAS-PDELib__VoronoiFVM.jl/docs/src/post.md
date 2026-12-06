# Postprocessing

## Plotting

Plotting can be performed using the package [GridVisualize.jl](https://github.com/WIAS-PDELib/GridVisualize.jl).
This package extends the API with a couple of methods for systems:
    
[docstring: gridplot (src/gridvisualize.jl, line 6)]
signature: GridVisualize.gridplot(sys::AbstractSystem; kwargs...)

    gridplot(sys; kwargs...)

Plot grid behind system.

[docstring: gridplot! (src/gridvisualize.jl, line 13)]
signature: GridVisualize.gridplot!(vis, sys::AbstractSystem; kwargs...)

    gridplot!(vis, sys; kwargs...)

Plot grid behind system in visualizer `vis`.

[docstring: scalarplot (src/gridvisualize.jl, line 20)]
signature: function GridVisualize.scalarplot(sys::AbstractSystem, sol::AbstractMatrix; species = 1, scale = 1.0, kwargs...)

    $(TYPEDSIGNATURES)

Plot one species from solution

[docstring: scalarplot (src/gridvisualize.jl, line 38)]
signature: function GridVisualize.scalarplot(

    $(TYPEDSIGNATURES)

Plot one species from transient solution

[docstring: scalarplot! (src/gridvisualize.jl, line 29)]
signature: function GridVisualize.scalarplot!(vis, sys::AbstractSystem, sol::AbstractMatrix; species = 1, scale = 1.0, kwargs...)

    $(TYPEDSIGNATURES)

Plot one species from solution

[docstring: scalarplot! (src/gridvisualize.jl, line 54)]
signature: function GridVisualize.scalarplot!(

    $(TYPEDSIGNATURES)

Plot one species from transient solution

[docstring: plothistory (src/gridvisualize.jl, line 95)]
signature: function plothistory(

    plothistory(tsol; 
                plots=[:timestepsizes,
                       :timestepupdates,
                       :newtonsteps,
                       :newtonupdates], 
                size=(700,600), 
                logmin=1.0e-20,
                Plotter=GridVisualize.default_plotter(),
                kwargs...)

Plot solution history stored in `tsol`. The `plots` argument allows to choose which plots are shown.

## Grid verification

[docstring: nondelaunay (src/vfvm_postprocess.jl, line 429)]
signature: function nondelaunay(grid; tol = 1.0e-16, verbose = false)

    nondelaunay(grid;tol=1.0e-14, verbose=true)

Return non-Delaunay edges. Returns a vector of tuples:
Each tuple consists of `(node1, node2, edge factor, region)`

If the vector has length 0, the grid is boundary conforming Delaunay
with respect to each cell region. This means that up to `tol`, all
edge form factors are nonnegative.


## Norms & volumes
[docstring: norm (src/vfvm_postprocess.jl, line 260)]
signature: function LinearAlgebra.norm(system::DenseSystem, u::DenseSolutionArray, p::Number = 2)

    $(SIGNATURES)

Calculate Euklidean norm of the degree of freedom vector.

[docstring: norm (src/vfvm_postprocess.jl, line 277)]
signature: LinearAlgebra.norm(system::SparseSystem, u::SparseSolutionArray, p::Number = 2)

    $(SIGNATURES)

Calculate Euklidean norm of the degree of freedom vector.

[docstring: lpnorm (src/vfvm_postprocess.jl, line 284)]
signature: function lpnorm(sys, u, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^p`` norm of a solution vector.

[docstring: l2norm (src/vfvm_postprocess.jl, line 296)]
signature: function l2norm(sys, u, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^2(\\Omega)`` norm of a solution vector.

[docstring: w1pseminorm (src/vfvm_postprocess.jl, line 306)]
signature: function w1pseminorm(sys, u, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``W^{1,p}(\\Omega)`` seminorm of a solution vector.

[docstring: h1seminorm (src/vfvm_postprocess.jl, line 326)]
signature: function h1seminorm(sys, u, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``H^1(\\Omega)`` seminorm of a solution vector.

[docstring: w1pnorm (src/vfvm_postprocess.jl, line 336)]
signature: function w1pnorm(sys, u, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``W^{1,p}(\\Omega)`` norm of a solution vector.

[docstring: h1norm (src/vfvm_postprocess.jl, line 346)]
signature: function h1norm(sys, u, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``H^1(\\Omega)`` norm of a solution vector.

[docstring: lpw1pseminorm (src/vfvm_postprocess.jl, line 376)]
signature: function lpw1pseminorm(sys, u::TransientSolution, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^p([0,T];W^{1,p}(\\Omega))`` seminorm of a transient solution.

[docstring: l2h1seminorm (src/vfvm_postprocess.jl, line 385)]
signature: function l2h1seminorm(sys, u::TransientSolution, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^2([0,T];H^1(\\Omega))`` seminorm of a transient solution.

[docstring: lpw1pnorm (src/vfvm_postprocess.jl, line 367)]
signature: function lpw1pnorm(sys, u::TransientSolution, p, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^p([0,T];W^{1,p}(\\Omega))`` norm of a transient solution.

[docstring: l2h1norm (src/vfvm_postprocess.jl, line 394)]
signature: function l2h1norm(sys, u::TransientSolution, species_weights = ones(num_species(sys)))

    $(SIGNATURES)

Calculate weighted discrete ``L^2([0,T];H^1(\\Omega))`` norm of a transient solution.

[docstring: nodevolumes (src/vfvm_postprocess.jl, line 403)]
signature: function nodevolumes(system)

    $(SIGNATURES)

Calculate volumes of Voronoi cells.


## Solution integrals
[docstring: integrate (src/vfvm_formfactors.jl, line 347)]
signature: function integrate(::Type{<:Cartesian2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function to integrate `velofunc` along the edge ``\\sigma=\\overline{\\mathtt{coordl}\\,\\mathtt{coordr}}``
between the ``x_K`` and ``x_L`` where ``\\mathtt{hnormal}=x_K-x_L`` using [Simpson's Rule](https://en.wikipedia.org/wiki/Simpson%27s_rule).
To be precise, compute for a cartesian coordinate system:
``\\int_{\\sigma} \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\lvert\\sigma\\rvert``.

[docstring: integrate (src/vfvm_formfactors.jl, line 365)]
signature: function integrate(::Type{<:Cylindrical2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function similar to `integrate(::Type{<:Cartesian2D},...)`, but computes instead
``\\int_{\\sigma} r \\, \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\left ( \\lvert\\sigma\\rvert r(\\mathrm{mid}(\\sigma)) \\right )``
where ``r(\\mathrm{mid}(\\sigma))`` is the ``r``-coordinate of the mid-point of ``\\sigma``.

[docstring: integrate (src/vfvm_postprocess.jl, line 18)]
signature: function integrate(

    integrate(system,F,U; boundary=false, data=system.physics.data)

Integrate node function (same signature as reaction or storage)
 `F` of  solution vector `U` region-wise over domain or boundary.
The result is an `nspec x nregion` matrix
``\\int_{\\Omega_j} F_i(U)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 80)]
signature: function integrate(

    integrate(system,F, Ut; boundary=false, data=system.physics.data)

Integrate transient solution vector region-wise over domain or boundary.
The result is an `nspec x nregion x nsteps` DiffEqArray
``\\int_{\\Omega_j} F_i(U_k)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U_k)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 98)]
signature: function integrate(system::AbstractSystem, U::AbstractMatrix; kwargs...)

    integrate(system,U; boundary=false)

Integrate solution vector region-wise over domain or boundary.
The result is an `nspec x nregion ` matrix
``\\int_{\\Omega_j} U_i\\, dx`` or ``\\int_{\\Gamma_j} U_i\\, ds``.

[docstring: integrate (src/vfvm_formfactors.jl, line 347)]
signature: function integrate(::Type{<:Cartesian2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function to integrate `velofunc` along the edge ``\\sigma=\\overline{\\mathtt{coordl}\\,\\mathtt{coordr}}``
between the ``x_K`` and ``x_L`` where ``\\mathtt{hnormal}=x_K-x_L`` using [Simpson's Rule](https://en.wikipedia.org/wiki/Simpson%27s_rule).
To be precise, compute for a cartesian coordinate system:
``\\int_{\\sigma} \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\lvert\\sigma\\rvert``.

[docstring: integrate (src/vfvm_formfactors.jl, line 365)]
signature: function integrate(::Type{<:Cylindrical2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function similar to `integrate(::Type{<:Cartesian2D},...)`, but computes instead
``\\int_{\\sigma} r \\, \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\left ( \\lvert\\sigma\\rvert r(\\mathrm{mid}(\\sigma)) \\right )``
where ``r(\\mathrm{mid}(\\sigma))`` is the ``r``-coordinate of the mid-point of ``\\sigma``.

[docstring: integrate (src/vfvm_postprocess.jl, line 18)]
signature: function integrate(

    integrate(system,F,U; boundary=false, data=system.physics.data)

Integrate node function (same signature as reaction or storage)
 `F` of  solution vector `U` region-wise over domain or boundary.
The result is an `nspec x nregion` matrix
``\\int_{\\Omega_j} F_i(U)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 80)]
signature: function integrate(

    integrate(system,F, Ut; boundary=false, data=system.physics.data)

Integrate transient solution vector region-wise over domain or boundary.
The result is an `nspec x nregion x nsteps` DiffEqArray
``\\int_{\\Omega_j} F_i(U_k)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U_k)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 98)]
signature: function integrate(system::AbstractSystem, U::AbstractMatrix; kwargs...)

    integrate(system,U; boundary=false)

Integrate solution vector region-wise over domain or boundary.
The result is an `nspec x nregion ` matrix
``\\int_{\\Omega_j} U_i\\, dx`` or ``\\int_{\\Gamma_j} U_i\\, ds``.

[docstring: integrate (src/vfvm_formfactors.jl, line 347)]
signature: function integrate(::Type{<:Cartesian2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function to integrate `velofunc` along the edge ``\\sigma=\\overline{\\mathtt{coordl}\\,\\mathtt{coordr}}``
between the ``x_K`` and ``x_L`` where ``\\mathtt{hnormal}=x_K-x_L`` using [Simpson's Rule](https://en.wikipedia.org/wiki/Simpson%27s_rule).
To be precise, compute for a cartesian coordinate system:
``\\int_{\\sigma} \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\lvert\\sigma\\rvert``.

[docstring: integrate (src/vfvm_formfactors.jl, line 365)]
signature: function integrate(::Type{<:Cylindrical2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function similar to `integrate(::Type{<:Cartesian2D},...)`, but computes instead
``\\int_{\\sigma} r \\, \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\left ( \\lvert\\sigma\\rvert r(\\mathrm{mid}(\\sigma)) \\right )``
where ``r(\\mathrm{mid}(\\sigma))`` is the ``r``-coordinate of the mid-point of ``\\sigma``.

[docstring: integrate (src/vfvm_postprocess.jl, line 18)]
signature: function integrate(

    integrate(system,F,U; boundary=false, data=system.physics.data)

Integrate node function (same signature as reaction or storage)
 `F` of  solution vector `U` region-wise over domain or boundary.
The result is an `nspec x nregion` matrix
``\\int_{\\Omega_j} F_i(U)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 80)]
signature: function integrate(

    integrate(system,F, Ut; boundary=false, data=system.physics.data)

Integrate transient solution vector region-wise over domain or boundary.
The result is an `nspec x nregion x nsteps` DiffEqArray
``\\int_{\\Omega_j} F_i(U_k)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U_k)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 98)]
signature: function integrate(system::AbstractSystem, U::AbstractMatrix; kwargs...)

    integrate(system,U; boundary=false)

Integrate solution vector region-wise over domain or boundary.
The result is an `nspec x nregion ` matrix
``\\int_{\\Omega_j} U_i\\, dx`` or ``\\int_{\\Gamma_j} U_i\\, ds``.

[docstring: edgeintegrate (src/vfvm_postprocess.jl, line 113)]
signature: function edgeintegrate(

    edgeintegrate(system,F,U; boundary=false)

Integrate edge function (same signature as flux function)
 `F` of  solution vector region-wise over domain or boundary.
The result is an `nspec x nregion` matrix.


## Boundary fluxes

### Continuum level motivation 
For  the calculation  of boundary  fluxes, we  use a method inspired by H. Gajewski, WIAS Report No 6, 1993:
"The regularity of the (weak) solutions of the drift-diffusion equations, which are guaranteed by existence statements,
is not sufficient to justify a naive calculation of the currents as boundary integrals. 
Rather, it has also proven to be practical and necessary to reduce contact currents to volume integrals in accordance with the definition of weak solutions using suitable test functions."

We start with  the  continuous  case for a problem
```math
    \partial_t s(u) + \nabla\cdot \vec j(u)  + r(u) - f  =0

```
defined in a domain ``\Omega`` with a boundary ``Γ=⋃_{i\in B}Γ_i`` subdivided into non-overlapping parts
where the set of boundary regions ``B`` is subdivided into ``B=B_N\cup B_0 \cup B_1``.
Assume that ``\vec  j\cdot \vec n=0`` on  ``\Gamma_i`` for ``i\in B_N``.

Let  ``T(x)`` be  a smooth test function  such that
- ``\nabla  T \cdot  \vec  n|_{Γ_i}=  0`` for ``i\in B_N``,
- ``T|_{Γ_i} = 0`` for  ``i\in B_0``,
- ``T|_{Γ_i} = 1`` for  ``i\in B_1``.
Here, we obtain it by solving the Laplace equation 
```math
   -\Delta T =0 \quad \text{in}\; \Omega
```

To obtain as a quantity of interest the  flux ``Q`` through the boundaries ``\Gamma_i`` for ``i\in B_1`` of, calculate:
```math
  \begin{aligned}
    Q=Q(t)&=\sum_{i \in B_1}\int\limits_{\Gamma_i} T\vec j(u)\cdot\vec n \,d\gamma\\
    &=\sum_{i \in B_1}\int\limits_{\Gamma_i} T\vec j(u)\cdot\vec n \,d\gamma 
      + \sum_{i \in B_N}\int\limits_{\Gamma_i} T\vec j(u)\cdot\vec n \,d\gamma 
      + \sum_{i \in B_0}\int\limits_{\Gamma_l} T\vec j(u)\cdot\vec n \,d\gamma\\
    &=\int\limits_{\Gamma} T\vec j(u)\cdot\vec n \,d\gamma\\
    &=\int\limits_{\Omega}\nabla\cdot(T\vec j(u))\,d\omega\\
    &=\int\limits_{\Omega}\nabla T \cdot \vec{j(u)} \,d\omega + \int\limits_{\Omega}T \nabla\cdot \vec{j(u)} \,d\omega\\
    &=\int\limits_{\Omega}\nabla T \cdot \vec{j}(u) \,d\omega - \int\limits_{\Omega}T r(u) \,d\omega +  \int\limits_{\Omega}T f \,d\omega - \int\limits_{\Omega}T \partial_ts(u) \,d\omega
  \end{aligned}
```

### [Discrete approximations of the integrals](@id discrete_appr)
The discete versions of these integrals for evaluation at ``t=t^n`` are as follows:
```math
  \begin{aligned}
    \int\limits_{\Omega}T r(u) \,d\omega &\approx \sum_{k\in N} T_kr(u^n_k)|\omega_k| =: I_{func}(r, T,u^n)\\
    \int\limits_{\Omega}T f \,d\omega &\approx \sum_{k\in N} T_k f_k|\omega_k| =: I_{src}(f, T)\\
    \int\limits_{\Omega}T \partial_ts(u) \,d\omega &\approx \frac{ I_{func}(s,T,u^n) -I_{func}(s,T,u^{n-1})}{t^n-t^{n-1}}\\
    \int\limits_{\Omega}\nabla T \cdot \vec{j}(u^n) d\omega &\approx
    \sum\limits_{\stackrel{k,l}{\partial \omega_k \cup \partial \omega_l\neq\emptyset}} (T_{k}-T_{l})\frac{\sigma_{kl}}{h_{kl}}g(u^n_k, u^n_l) =: I_{flux}(j,T,u)
  \end{aligned}
```

### General flux calculation API

[code block removed]
[code block removed]
[code block removed]
[docstring: integrate (src/vfvm_formfactors.jl, line 347)]
signature: function integrate(::Type{<:Cartesian2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function to integrate `velofunc` along the edge ``\\sigma=\\overline{\\mathtt{coordl}\\,\\mathtt{coordr}}``
between the ``x_K`` and ``x_L`` where ``\\mathtt{hnormal}=x_K-x_L`` using [Simpson's Rule](https://en.wikipedia.org/wiki/Simpson%27s_rule).
To be precise, compute for a cartesian coordinate system:
``\\int_{\\sigma} \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\lvert\\sigma\\rvert``.

[docstring: integrate (src/vfvm_formfactors.jl, line 365)]
signature: function integrate(::Type{<:Cylindrical2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function similar to `integrate(::Type{<:Cartesian2D},...)`, but computes instead
``\\int_{\\sigma} r \\, \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\left ( \\lvert\\sigma\\rvert r(\\mathrm{mid}(\\sigma)) \\right )``
where ``r(\\mathrm{mid}(\\sigma))`` is the ``r``-coordinate of the mid-point of ``\\sigma``.

[docstring: integrate (src/vfvm_postprocess.jl, line 18)]
signature: function integrate(

    integrate(system,F,U; boundary=false, data=system.physics.data)

Integrate node function (same signature as reaction or storage)
 `F` of  solution vector `U` region-wise over domain or boundary.
The result is an `nspec x nregion` matrix
``\\int_{\\Omega_j} F_i(U)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 80)]
signature: function integrate(

    integrate(system,F, Ut; boundary=false, data=system.physics.data)

Integrate transient solution vector region-wise over domain or boundary.
The result is an `nspec x nregion x nsteps` DiffEqArray
``\\int_{\\Omega_j} F_i(U_k)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U_k)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 98)]
signature: function integrate(system::AbstractSystem, U::AbstractMatrix; kwargs...)

    integrate(system,U; boundary=false)

Integrate solution vector region-wise over domain or boundary.
The result is an `nspec x nregion ` matrix
``\\int_{\\Omega_j} U_i\\, dx`` or ``\\int_{\\Gamma_j} U_i\\, ds``.

[docstring: integrate (src/vfvm_formfactors.jl, line 347)]
signature: function integrate(::Type{<:Cartesian2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function to integrate `velofunc` along the edge ``\\sigma=\\overline{\\mathtt{coordl}\\,\\mathtt{coordr}}``
between the ``x_K`` and ``x_L`` where ``\\mathtt{hnormal}=x_K-x_L`` using [Simpson's Rule](https://en.wikipedia.org/wiki/Simpson%27s_rule).
To be precise, compute for a cartesian coordinate system:
``\\int_{\\sigma} \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\lvert\\sigma\\rvert``.

[docstring: integrate (src/vfvm_formfactors.jl, line 365)]
signature: function integrate(::Type{<:Cylindrical2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function similar to `integrate(::Type{<:Cartesian2D},...)`, but computes instead
``\\int_{\\sigma} r \\, \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\left ( \\lvert\\sigma\\rvert r(\\mathrm{mid}(\\sigma)) \\right )``
where ``r(\\mathrm{mid}(\\sigma))`` is the ``r``-coordinate of the mid-point of ``\\sigma``.

[docstring: integrate (src/vfvm_postprocess.jl, line 18)]
signature: function integrate(

    integrate(system,F,U; boundary=false, data=system.physics.data)

Integrate node function (same signature as reaction or storage)
 `F` of  solution vector `U` region-wise over domain or boundary.
The result is an `nspec x nregion` matrix
``\\int_{\\Omega_j} F_i(U)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 80)]
signature: function integrate(

    integrate(system,F, Ut; boundary=false, data=system.physics.data)

Integrate transient solution vector region-wise over domain or boundary.
The result is an `nspec x nregion x nsteps` DiffEqArray
``\\int_{\\Omega_j} F_i(U_k)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U_k)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 98)]
signature: function integrate(system::AbstractSystem, U::AbstractMatrix; kwargs...)

    integrate(system,U; boundary=false)

Integrate solution vector region-wise over domain or boundary.
The result is an `nspec x nregion ` matrix
``\\int_{\\Omega_j} U_i\\, dx`` or ``\\int_{\\Gamma_j} U_i\\, ds``.


### Special purpose cases
[docstring: integrate (src/vfvm_formfactors.jl, line 347)]
signature: function integrate(::Type{<:Cartesian2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function to integrate `velofunc` along the edge ``\\sigma=\\overline{\\mathtt{coordl}\\,\\mathtt{coordr}}``
between the ``x_K`` and ``x_L`` where ``\\mathtt{hnormal}=x_K-x_L`` using [Simpson's Rule](https://en.wikipedia.org/wiki/Simpson%27s_rule).
To be precise, compute for a cartesian coordinate system:
``\\int_{\\sigma} \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\lvert\\sigma\\rvert``.

[docstring: integrate (src/vfvm_formfactors.jl, line 365)]
signature: function integrate(::Type{<:Cylindrical2D}, coordl, coordr, hnormal, velofunc; kwargs...)

$(SIGNATURES)

This is an internal function similar to `integrate(::Type{<:Cartesian2D},...)`, but computes instead
``\\int_{\\sigma} r \\, \\mathbf{v} \\cdot \\mathbf{n} \\,\\mathrm{ds} \\lvert x_K - x_L \\rvert / \\left ( \\lvert\\sigma\\rvert r(\\mathrm{mid}(\\sigma)) \\right )``
where ``r(\\mathrm{mid}(\\sigma))`` is the ``r``-coordinate of the mid-point of ``\\sigma``.

[docstring: integrate (src/vfvm_postprocess.jl, line 18)]
signature: function integrate(

    integrate(system,F,U; boundary=false, data=system.physics.data)

Integrate node function (same signature as reaction or storage)
 `F` of  solution vector `U` region-wise over domain or boundary.
The result is an `nspec x nregion` matrix
``\\int_{\\Omega_j} F_i(U)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 80)]
signature: function integrate(

    integrate(system,F, Ut; boundary=false, data=system.physics.data)

Integrate transient solution vector region-wise over domain or boundary.
The result is an `nspec x nregion x nsteps` DiffEqArray
``\\int_{\\Omega_j} F_i(U_k)\\, dx`` or ``\\int_{\\Gamma_j} F_i(U_k)\\, ds``.

[docstring: integrate (src/vfvm_postprocess.jl, line 98)]
signature: function integrate(system::AbstractSystem, U::AbstractMatrix; kwargs...)

    integrate(system,U; boundary=false)

Integrate solution vector region-wise over domain or boundary.
The result is an `nspec x nregion ` matrix
``\\int_{\\Omega_j} U_i\\, dx`` or ``\\int_{\\Gamma_j} U_i\\, ds``.

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]


## Nodal flux reconstruction
[docstring: nodeflux (src/vfvm_postprocess.jl, line 173)]
signature: function nodeflux(

    nodeflux(system, F,U; data)

Reconstruction of an edge function as  vector function  on the nodes  of the
triangulation.  The result  can be seen as a  piecewiesw linear vector
function in the FEM space spanned by the discretization nodes exhibiting
the flux density.

The reconstruction is based on the  "magic formula"
R. Eymard, T. Gallouët, R. Herbin, IMA Journal of Numerical Analysis (2006)
26, 326−353, Lemma 2.4  (also: [hal.science/hal-00004840](https://hal.science/hal-00004840) ).

The return value is a `dim x nspec x nnodes` vector.

CAVEAT: there is a possible unsolved problem with the values at domain
corners in the code. Please see any potential boundary artifacts as a manifestation
of this issue and report them.

[docstring: nodeflux (src/vfvm_postprocess.jl, line 247)]
signature: function nodeflux(

    nodeflux(system, U; data)

Reconstruction of the edge flux as vector function  on the nodes  of the
triangulation. See [`nodeflux(system,F,U;data)`](@ref).

 The flux of species i
can  e.g. plotted via GridVisualize.vectorplot.

Example:
```julia
    ispec=3
    vis=GridVisualizer(Plotter=Plotter)
    scalarplot!(vis,grid,solution[ispec,:],clear=true,colormap=:summer)
    vectorplot!(vis,grid,nf[:,ispec,:],clear=false)
    reveal(vis)
```



## Impedance calculatiom
Impedance calculation can be seen as a postprocessing step
after the solution of the unexcited stationary system.


[code block removed]

# Docstrings from src/solvers/dgmulti/types.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: DGMulti (src/solvers/dgmulti/types.jl, line 113)]
signature: function DGMulti(; polydeg = nothing,

    DGMulti(; polydeg::Integer,
              element_type::AbstractElemShape,
              approximation_type=Polynomial(),
              surface_flux=flux_central,
              surface_integral=SurfaceIntegralWeakForm(surface_flux),
              volume_integral=VolumeIntegralWeakForm(),
              RefElemData_kwargs...)

Create a discontinuous Galerkin method which uses
- Approximations of polynomial degree `polydeg`.
- Element type `element_type` (`Tri()`, `Quad()`, `Tet()`, `Hex()`, and `Wedge()` are
  currently supported)

Optional:
- `approximation_type` (default is `Polynomial()`; `SBP()` also supported for `Tri()`,
  `Quad()`, and `Hex()` element types).
- `RefElemData_kwargs` are additional keyword arguments for `RefElemData`, such as
  `quad_rule_vol`.

For more info, see the [StartUpDG.jl docs](https://jlchan.github.io/StartUpDG.jl/dev/).

!!! note "Wedge elements"
    For `Wedge` elements (i.e. triangular prisms), the polynomial degree may optionally be
    specified as a tuple of the form `polydeg = (polydeg_tri, polydeg_line)`.

[docstring: DGMultiBasis (src/solvers/dgmulti/types.jl, line 193)]
signature: const DGMultiBasis{NDIMS, element_type, approximation_type}

    DGMultiBasis(element_type, polydeg; approximation_type = Polynomial(), kwargs...)

Constructs a basis for DGMulti solvers. Returns a "StartUpDG.RefElemData" object.
  The `kwargs` arguments are additional keyword arguments for `RefElemData`, such as `quad_rule_vol`.
  These are the same as the `RefElemData_kwargs` used in [`DGMulti`](@ref).
  For more info, see the [StartUpDG.jl docs](https://jlchan.github.io/StartUpDG.jl/dev/).

[docstring: DGMultiMesh (src/solvers/dgmulti/types.jl, line 252)]
signature: function DGMultiMesh(dg::DGMulti{NDIMS}, vertex_coordinates, EToV::AbstractArray;

    DGMultiMesh(dg::DGMulti{NDIMS}, vertex_coordinates, EToV;
                is_on_boundary=nothing,
                periodicity=ntuple(_->false, NDIMS)) where {NDIMS}

- `dg::DGMulti` contains information associated with to the reference element (e.g., quadrature,
  basis evaluation, differentiation, etc).
- `vertex_coordinates` is a tuple of vectors containing x,y,... components of the vertex coordinates
- `EToV` is a 2D array containing element-to-vertex connectivities for each element
- `is_on_boundary` specifies boundary using a `NamedTuple`
- `periodicity` is a tuple of booleans specifying if the domain is periodic `true`/`false` in the
  (x,y,z) direction.

[docstring: DGMultiMesh (src/solvers/dgmulti/types.jl, line 274)]
signature: function DGMultiMesh(dg::DGMulti{2, Tri}, triangulateIO,

    DGMultiMesh(dg::DGMulti{2, Tri}, triangulateIO, boundary_dict::Dict{Symbol, Int})

- `dg::DGMulti` contains information associated with to the reference element (e.g., quadrature,
  basis evaluation, differentiation, etc).
- `triangulateIO` is a `TriangulateIO` mesh representation
- `boundary_dict` is a `Dict{Symbol, Int}` which associates each integer `TriangulateIO` boundary
  tag with a `Symbol`.

[docstring: DGMultiMesh (src/solvers/dgmulti/types.jl, line 296)]
signature: function DGMultiMesh(dg::DGMulti{NDIMS}, cells_per_dimension;

    DGMultiMesh(dg::DGMulti, cells_per_dimension;
                coordinates_min=(-1.0, -1.0), coordinates_max=(1.0, 1.0),
                is_on_boundary=nothing,
                periodicity=ntuple(_ -> false, NDIMS))

Constructs a Cartesian [`DGMultiMesh`](@ref) with element type `dg.basis.element_type`. The domain is
the tensor product of the intervals `[coordinates_min[i], coordinates_max[i]]`.
- `is_on_boundary` specifies boundary using a `NamedTuple`
- `periodicity` is a tuple of `Bool`s specifying periodicity = `true`/`false` in the (x,y,z) direction.

[docstring: DGMultiMesh (src/solvers/dgmulti/types.jl, line 343)]
signature: function DGMultiMesh(dg::DGMulti{NDIMS};

    DGMultiMesh(dg::DGMulti{NDIMS}; coordinates_min, coordinates_max,
                refinement_level,
                is_on_boundary=nothing,
                periodicity=ntuple(_->false, NDIMS))

Create a rectangular `DGMultiMesh` using keyword arguments only, for easy mesh-type swapping
with [`TreeMesh`](@ref), [`StructuredMesh`](@ref), [`P4estMesh`](@ref), and
[`T8codeMesh`](@ref).

The number of cells per dimension is `2^refinement_level`.

- `dg::DGMulti` contains information associated with the reference element (e.g., quadrature,
  basis evaluation, differentiation, etc).
- `coordinates_min` is a vector or tuple of the coordinates of the corner in the negative direction of each dimension.
  Must have the same length as `coordinates_max`.
- `coordinates_max` is a vector or tuple of the coordinates of the corner in the positive direction of each dimension.
  Must have the same length as `coordinates_min`.
- `refinement_level` sets the number of cells per dimension to `2^refinement_level`.
- `is_on_boundary` specifies boundary using a `NamedTuple`. Default: `nothing`.
- `periodicity` is a tuple of booleans specifying if the domain is periodic `true`/`false` in the
  (x,y,z) direction. Default: non-periodic in all dimensions.

[docstring: DGMultiMesh (src/solvers/dgmulti/types.jl, line 370)]
signature: function DGMultiMesh(dg::DGMulti{NDIMS}, cells_per_dimension, mapping::Func;

    DGMultiMesh(dg::DGMulti{NDIMS}, cells_per_dimension, mapping;
                is_on_boundary=nothing,
                periodicity=ntuple(_ -> false, NDIMS), kwargs...) where {NDIMS}

Constructs a `Curved()` [`DGMultiMesh`](@ref) with element type `dg.basis.element_type`.
- `mapping` is a function which maps from a reference [-1, 1]^NDIMS domain to a mapped domain,
   e.g., `xy = mapping(x, y)` in 2D.
- `is_on_boundary` specifies boundary using a `NamedTuple`
- `periodicity` is a tuple of `Bool`s specifying periodicity = `true`/`false` in the (x,y,z) direction.

[docstring: DGMultiMesh (src/solvers/dgmulti/types.jl, line 399)]
signature: function DGMultiMesh(dg::DGMulti{NDIMS}, filename::String;

    DGMultiMesh(dg::DGMulti, filename::String)

- `dg::DGMulti` contains information associated with the reference element (e.g., quadrature,
  basis evaluation, differentiation, etc).
- `filename` is a path specifying a `.mesh` file generated by
  [HOHQMesh](https://github.com/trixi-framework/HOHQMesh).

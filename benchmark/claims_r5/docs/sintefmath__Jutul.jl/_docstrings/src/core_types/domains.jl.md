# Docstrings from src/core_types/domains.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: JutulDomain (src/core_types/domains.jl, line 4)]
signature: abstract type JutulDomain end

Abstract type for domains where equations can be defined

[docstring: physical_representation (src/core_types/domains.jl, line 13)]
signature: physical_representation(x)

    physical_representation(x)

Get the physical representation of an object. The physical representation is
usually some kind of mesh or domain that represents a physical domain.

[docstring: EntityCounter (src/core_types/domains.jl, line 16)]
signature: struct EntityCounter{E, N}

Immutable entity-count lookup used by backend-adapted domains.

[docstring: physical_representation (src/core_types/domains.jl, line 58)]
signature: physical_representation(x::DiscretizedDomain)

    physical_representation(x::DiscretizedDomain)

Get the underlying physical representation (domain or mesh) that was discretized.

[docstring: DiscretizedDomain (src/core_types/domains.jl, line 76)]
signature: function DiscretizedDomain(domain::JutulDomain, disc = nothing; global_map = TrivialGlobalMap())

    DiscretizedDomain(domain, disc = nothing)

A type for a discretized domain of some other domain or mesh. May contain one or
more discretizations as-needed to write equations.

[docstring: transfer_entities! (src/core_types/domains.jl, line 107)]
signature: function transfer_entities!(disc::DiscretizedDomain, data::DataDomain)

    transfer_entities!(disc::DiscretizedDomain, data::DataDomain)

Add any entities present in `data` but missing from `disc` into `disc.entities`.
Entities already present must have matching counts.

[docstring: physical_representation (src/core_types/domains.jl, line 124)]
signature: physical_representation(x::DataDomain)

    physical_representation(x::DataDomain)

Get the underlying physical representation (domain or mesh) that is wrapped.

[docstring: DataDomain (src/core_types/domains.jl, line 190)]
signature: function DataDomain(domain::JutulDomain; geometry = missing, kwarg...)

    DataDomain(domain::JutulDomain; property1 = p1, property2 = p2, ...)

A wrapper around a domain that allows for storing of entity-associated data.

Example:
```julia
# Grid with 6 cells and 7 interior faces
g = CartesianMesh((2, 3))
d = DataDomain(g)
d[:cell_vec] = rand(6) #ok, same as:
d[:cell_vec, Cells()] = rand(6) #ok
d[:cell_vec, Faces()] = rand(6) #not ok!
d[:face_vec, Faces()] = rand(7) #ok!
# Can also add general arrays if last dimension == entity dimension
d[:cell_vec, Cells()] = rand(10, 3, 6) #ok
# Can add general data too, but needs to be specified
d[:not_on_face_or_cell, nothing] = rand(3) # also ok
```

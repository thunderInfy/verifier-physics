# Docstrings from src/UNV2/UNV2_3_builder.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: UNV2D_mesh (src/UNV2/UNV2_3_builder.jl, line 21)]
signature: function UNV2D_mesh(meshFile; scale=1, integer_type=Int32, float_type=Float64)

    UNV2D_mesh(meshFile; scale=1, integer_type=Int32, float_type=Float64)

Read and convert 2D UNV mesh file into XCALibre.jl

### Input

- `meshFile` -- path to mesh file.

### Optional arguments

- `scale` -- used to scale mesh file e.g. scale=0.001 will convert mesh from mm to metres defaults to 1 i.e. no scaling

- `integer_type` - integer type of the mesh indices; `Int64` is needed only when a mesh has more than 2^31 faces, face-node entries or matrix entries, and reading such a mesh as `Int32` stops with an error saying so

- `float_type` - select interger type to use in the mesh (Float32 may be useful on GPU runs) 

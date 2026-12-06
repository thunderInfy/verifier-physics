# Docstrings from src/FoamMesh/FoamMesh_5_build.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: FOAM3D_mesh (src/FoamMesh/FoamMesh_5_build.jl, line 21)]
signature: function FOAM3D_mesh(mesh_file; scale=1, integer_type=Int32, float_type=Float64)

    FOAM3D_mesh(mesh_file; scale=1, integer_type=Int32, float_type=Float64)

Read and convert 3D OpenFOAM mesh file into XCALibre.jl. Note that, at present, it is not recommended to run 2D cases using meshes imported using this function.

### Input

- `mesh_file` -- path to mesh file.

### Optional arguments

- `scale` -- used to scale mesh file e.g. scale=0.001 will convert mesh from mm to metres defaults to 1 i.e. no scaling

- `integer_type` - integer type of the mesh indices; `Int64` is needed only when a mesh has more than 2^31 faces, face-node entries or matrix entries, and reading such a mesh as `Int32` stops with an error saying so

- `float_type` - select interger type to use in the mesh (Float32 may be useful on GPU runs) 

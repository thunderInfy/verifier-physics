# Docstrings from src/meshes/fast_assembly.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: FastAssemblyData (src/meshes/fast_assembly.jl, line 81)]
signature: function FastAssemblyData(

    FastAssemblyData(mesh::UnstructuredMesh)

Set up data structures for fast assembly of of discretizations. This includes
geometric information such as cell volumes, face areas, and normals, as well as
connectivity information such as which faces belong to which cells and which
nodes belong to which faces. The data is stored in a way that is optimized for
fast access with statically sized vectors for vectors and points.

# Docstrings from src/solvers/dgmulti/dg.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: eachdim (src/solvers/dgmulti/dg.jl, line 70)]
signature: @inline eachdim(mesh)

    eachdim(mesh)

Return an iterator over the indices that specify the location in relevant data structures
for the dimensions in `AbstractTree`.
In particular, not the dimensions themselves are returned.

[docstring: eachelement (src/solvers/dgmulti/dg.jl, line 83)]
signature: @inline function eachelement(mesh::DGMultiMesh, dg::DGMulti, other_args...)

    eachelement(mesh::DGMultiMesh, dg::DGMulti, other_args...)

Return an iterator over the indices that specify the location in relevant data structures
for the elements in `mesh`.
In particular, not the elements themselves are returned.

[docstring: each_face_node (src/solvers/dgmulti/dg.jl, line 97)]
signature: @inline function each_face_node(mesh::DGMultiMesh, dg::DGMulti, other_args...)

    each_face_node(mesh::DGMultiMesh, dg::DGMulti, other_args...)

Return an iterator over the indices that specify the location in relevant data structures
for the face nodes in `dg`.
In particular, not the face_nodes themselves are returned.

[docstring: each_quad_node (src/solvers/dgmulti/dg.jl, line 108)]
signature: @inline function each_quad_node(mesh::DGMultiMesh, dg::DGMulti, other_args...)

    each_quad_node(mesh::DGMultiMesh, dg::DGMulti, other_args...)

Return an iterator over the indices that specify the location in relevant data structures
for the quadrature nodes in `dg`.
In particular, not the quadrature nodes themselves are returned.

[docstring: each_dof_global (src/solvers/dgmulti/dg.jl, line 120)]
signature: @inline function each_dof_global(mesh::DGMultiMesh, dg::DGMulti, other_args...)

    each_dof_global(mesh::DGMultiMesh, dg::DGMulti, other_args...)

Return an iterator over the indices that specify the location in relevant data structures
for the degrees of freedom (DOF) in `dg`.
In particular, not the DOFs themselves are returned.

[docstring: each_quad_node_global (src/solvers/dgmulti/dg.jl, line 131)]
signature: @inline function each_quad_node_global(mesh::DGMultiMesh, dg::DGMulti, other_args...)

    each_quad_node_global(mesh::DGMultiMesh, dg::DGMulti, other_args...)

Return an iterator over the indices that specify the location in relevant data structures
for the global quadrature nodes in `mesh`.
In particular, not the quadrature nodes themselves are returned.

[docstring: each_face_node_global (src/solvers/dgmulti/dg.jl, line 142)]
signature: @inline function each_face_node_global(mesh::DGMultiMesh, dg::DGMulti, other_args...)

    each_face_node_global(mesh::DGMultiMesh, dg::DGMulti, other_args...)

Return an iterator over the indices that specify the location in relevant data structures
for the face nodes in `mesh`.
In particular, not the face nodes themselves are returned.

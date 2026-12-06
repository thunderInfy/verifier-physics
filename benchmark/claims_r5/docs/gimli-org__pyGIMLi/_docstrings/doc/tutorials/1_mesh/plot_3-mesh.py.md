# Docstrings from doc/tutorials/1_mesh/plot_3-mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.1_mesh.plot_3-mesh (doc/tutorials/1_mesh/plot_3-mesh.py, line 1)]
signature: module doc.tutorials.1_mesh.plot_3-mesh

The mesh class
--------------

The mesh class holds either geometric definitions (piece-wise linear complex -
PLC) or discretizations of the subsurface. It contains of nodes,
boundaries (edges in 2D, faces in 3D) and cells (triangles, quadrangles in 2D,
hexahedra or tetrahedra in 3D) with associated markers and arbitrary data for
nodes or cells.

https://www.pygimli.org/_tutorials_auto/1_mesh/plot_2-anatomy_of_a_mesh.html
gives a good overview on the properties of a mesh. Here we demonstrate how to
create and manipulate meshes from the scratch.

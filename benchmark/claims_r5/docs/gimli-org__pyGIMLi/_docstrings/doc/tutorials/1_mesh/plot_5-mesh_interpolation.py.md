# Docstrings from doc/tutorials/1_mesh/plot_5-mesh_interpolation.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.1_mesh.plot_5-mesh_interpolation (doc/tutorials/1_mesh/plot_5-mesh_interpolation.py, line 1)]
signature: module doc.tutorials.1_mesh.plot_5-mesh_interpolation

Mesh interpolation
==================

In this tutorial, we look at the mesh interpolation options in GIMLi. Although
the example shown here is in 2D, the same routines can be applied when
converting 3D data to a 2D mesh for instance.

[docstring: doc.tutorials.1_mesh.plot_5-mesh_interpolation.nearest_neighbor_interpolation (doc/tutorials/1_mesh/plot_5-mesh_interpolation.py, line 41)]
signature: def nearest_neighbor_interpolation(inmesh, indata, outmesh, nan=99.9):

Nearest neighbor interpolation. 

[docstring: doc.tutorials.1_mesh.plot_5-mesh_interpolation.linear_interpolation (doc/tutorials/1_mesh/plot_5-mesh_interpolation.py, line 53)]
signature: def linear_interpolation(inmesh, indata, outmesh):

Linear interpolation using `pg.interpolate()` 

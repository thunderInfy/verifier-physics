# Docstrings from doc/tutorials/1_mesh/plot_6-mesh-quality-inspection.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.1_mesh.plot_6-mesh-quality-inspection (doc/tutorials/1_mesh/plot_6-mesh-quality-inspection.py, line 1)]
signature: module doc.tutorials.1_mesh.plot_6-mesh-quality-inspection

Quality of unstructured meshes
==============================

**Problem:**

    Accurate numerical solutions require high quality meshes. In the case of
    unstructured triangular meshes (or tetrahedral meshes in 3D), relatively
    large and small angles can lead to discretization errors. Large angles can
    cause interpolation errors, while small angles can lead to ill-conditioned
    stiffness matrices.

**Identification:**

    Some common 2D quality measures are
    implemented in :mod:`pygimli.meshtools` and will be used in this tutorial.
    In 3D, we recommend to export the mesh in VTK format and inspect mesh
    quality with ParaView (Filters -> Alphabetical -> Mesh quality).

**Solution:**

    Meshes can be improved by adjusting cell sizes (`area` keyword) and the
    minimum allowed angle (`quality` keyword). :term:`Gmsh` and other more
    advanced meshing tools also provide powerful mesh optimization algorithms.
    However, the numerical accuracy may be improved at the expense of increased
    cell counts and thus longer computation times.

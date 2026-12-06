# Docstrings from discretize/__init__.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize (discretize/__init__.py, line 1)]
signature: module discretize

=====================================
Discretize Meshes (:mod:`discretize`)
=====================================
.. currentmodule:: discretize

The ``discretize`` package contains four types of meshes for soliving partial differential
equations using the finite volume method.

Mesh Classes
============
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]

Mesh Cells
==========
The :class:`~discretize.tensor_cell.TensorCell` and
:class:`~discretize.tree_mesh.TreeCell` classes were designed specifically to
define the cells within tensor and tree meshes, respectively.
Instances of :class:`~discretize.tree_mesh.TreeCell` and
:class:`~discretize.tensor_cell.TensorCell` are not meant to be created on
their own.
However, they can be returned directly by indexing a particular cell within
a tensor or tree mesh.

[code block removed]
[code block removed]

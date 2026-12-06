# Docstrings from doc/tutorials/1_mesh/plot_2-anatomy_of_a_mesh.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.1_mesh.plot_2-anatomy_of_a_mesh (doc/tutorials/1_mesh/plot_2-anatomy_of_a_mesh.py, line 1)]
signature: module doc.tutorials.1_mesh.plot_2-anatomy_of_a_mesh

The anatomy of a pyGIMLi mesh
=============================

In this tutorial we look at the anatomy of a :gimliapi:`GIMLI::Mesh`. Although
the example is simplisitic and two-dimensional, the individual members of the
Mesh class and their methods can be inspected similarly for more complex meshes
in 2D and 3D. This example is heavily inspired by the `anatomy of a matplotlib
plot <https://matplotlib.org/examples/showcase/anatomy.html>`_, which we can
also highly recommend for visualization with the :py:mod:`pygimli.viewer.mpl`.

We start by importing matplotlib and defining some helper functions for
plotting.

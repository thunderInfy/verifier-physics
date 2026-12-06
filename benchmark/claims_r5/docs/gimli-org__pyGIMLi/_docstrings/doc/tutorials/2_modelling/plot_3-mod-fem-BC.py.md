# Docstrings from doc/tutorials/2_modelling/plot_3-mod-fem-BC.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.2_modelling.plot_3-mod-fem-BC (doc/tutorials/2_modelling/plot_3-mod-fem-BC.py, line 1)]
signature: module doc.tutorials.2_modelling.plot_3-mod-fem-BC

.. _tut:modelling_bc:

Modelling with Boundary Conditions
----------------------------------

We use the preceding example (Poisson equation on the unit square) but want to
specify different boundary conditions on the four sides.

Again, we first import numpy and pyGIMLi, the solver and post processing
functionality.

[docstring: doc.tutorials.2_modelling.plot_3-mod-fem-BC.uDirichlet (doc/tutorials/2_modelling/plot_3-mod-fem-BC.py, line 42)]
signature: def uDirichlet(boundary):

Return a solution value for a given boundary.
Scalar values are applied to all nodes of the boundary.

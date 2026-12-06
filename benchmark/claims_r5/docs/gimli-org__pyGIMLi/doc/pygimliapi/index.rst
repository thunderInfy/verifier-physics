:html_theme.sidebar_secondary.remove: true

.. _sec:pygimliapi:

=========
Reference
=========

.. currentmodule:: pygimli

.. rubric:: Module overview

[docstring: pygimli.frameworks (pygimli/frameworks/__init__.py, line 1)]
signature: module pygimli.frameworks

Unified and method independent inversion frameworks.

[docstring: pygimli.core.math (pygimli/core/math.py, line 1)]
signature: module pygimli.core.math

Collection of mathematical functions.

[docstring: pygimli.meshtools (pygimli/meshtools/__init__.py, line 1)]
signature: module pygimli.meshtools

Mesh generation and modification.

.. note::

    Although we discriminate here between grids (structured meshes) and meshes
    (unstructured), both objects are treated the same internally.

[docstring: pygimli.physics (pygimli/physics/__init__.py, line 1)]
signature: module pygimli.physics

Module containing submodules for various geophysical methods.

[docstring: pygimli.solver (pygimli/solver/__init__.py, line 1)]
signature: module pygimli.solver

General physics independent solver interface.

[code block removed]
[docstring: pygimli.physics.traveltime.utils (pygimli/physics/traveltime/utils.py, line 1)]
signature: module pygimli.physics.traveltime.utils

Tools for traveltime/refraction tomography.

[docstring: pygimli.viewer (pygimli/viewer/__init__.py, line 1)]
signature: module pygimli.viewer

Interface for 2D and 3D visualizations.


.. note::

  This documentation is valid for the version printed in the footer.
  Check your installed version with

  .. code-block:: python

    import pygimli as pg
    print(pg.__version__)

  and consider updating (e.g., via the conda package manager). If you have a
  newer version, the current documentation of the development version (*dev*
  branch) before the next release is available at: http://dev.pygimli.org.

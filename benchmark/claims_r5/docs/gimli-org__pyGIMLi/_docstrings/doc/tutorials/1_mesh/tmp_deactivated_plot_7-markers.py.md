# Docstrings from doc/tutorials/1_mesh/tmp_deactivated_plot_7-markers.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.1_mesh.tmp_deactivated_plot_7-markers (doc/tutorials/1_mesh/tmp_deactivated_plot_7-markers.py, line 1)]
signature: module doc.tutorials.1_mesh.tmp_deactivated_plot_7-markers

Region markers
==============

**Author:** *Maximilian Weigand, University of Bonn*

A mesh can have different regions, which are defined by region markers for each
cell. Region markers can be used to assign properties for forward modelling as
well as to control the inversion behavior. This tutorial highlights the usage of
regionMarkers, as well as some properties of regions if the
**pygimli.meshtools** package is used to create complex compound meshes.

When constructing complex geometries out of basic geometric shapes (e.g.,
circle, rectangle, ...) we need to be careful with the region markers and their
positions. This example shows how to use markerPositions to properly set region
markers.

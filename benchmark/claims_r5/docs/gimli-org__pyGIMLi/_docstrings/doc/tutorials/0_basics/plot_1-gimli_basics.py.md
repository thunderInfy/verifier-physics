# Docstrings from doc/tutorials/0_basics/plot_1-gimli_basics.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.0_basics.plot_1-gimli_basics (doc/tutorials/0_basics/plot_1-gimli_basics.py, line 1)]
signature: module doc.tutorials.0_basics.plot_1-gimli_basics

GIMLi basics
============

This is the first tutorial where we demonstrate the general use of
`pyGIMLi`.

The modelling as well as the inversion part of `pyGIMLi` often requires a
spatial discretization for the domain of interest, the so called
:gimliapi:`GIMLI::Mesh`.
This tutorial shows some basic aspects of handling a mesh.

First, the library needs to be imported.
To avoid name clashes with other libraries we suggest to ``import pygimli`` and
alias it to the simple abbreviation ``pg``: CR

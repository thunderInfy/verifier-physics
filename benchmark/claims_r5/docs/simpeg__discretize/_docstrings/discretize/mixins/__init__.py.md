# Docstrings from discretize/mixins/__init__.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.mixins (discretize/mixins/__init__.py, line 1)]
signature: module discretize.mixins

==================================
Mixins (:mod:`discretize.mixins`)
==================================
.. currentmodule:: discretize.mixins

The ``mixins`` module provides a set of tools for interfacing ``discretize``
with external libraries such as VTK, OMF, and matplotlib. These modules are only
imported if those external packages are available in the active Python environment and
provide extra functionality that different finite volume meshes can inherit.

Mixin Classes
-------------
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]

Other Optional Classes
----------------------
[code block removed]

[docstring: discretize.mixins.InterfaceMixins (discretize/mixins/__init__.py, line 56)]
signature: class InterfaceMixins(*AVAILABLE_MIXIN_CLASSES):

Class to handle all the avaialble mixins that can be inherrited
directly onto ``discretize.base.BaseMesh``

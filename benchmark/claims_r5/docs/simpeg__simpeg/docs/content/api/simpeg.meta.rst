[docstring: simpeg.meta (simpeg/meta/__init__.py, line 1)]
signature: module simpeg.meta

========================================================
Meta SimPEG Classes (:mod:`simpeg.meta`)
========================================================
.. currentmodule:: simpeg.meta

SimPEG's meta module defines tools for working with simulations representing
many smaller simulations working together to solve a geophysical problem.
A meta simulation is a simulation of simulations!

.. warning::

    These classes are under active development. Their conventions might change
    in the future in backward compatibility breaking ways.


Serial Simulations
==================

These classes implement the serial versions of the ``meta`` simulations.
As they do not have any extra dependencies they will be available
by default. They are also useful to check the setup of the problem before
moving on to the parallel implementations, as the calling structure will
match the parallel versions.

[code block removed]
[code block removed]
[code block removed]

Parallel Simulations
====================

There will be several version of meta simulations with different flavors
of parallelism used. Other than the multiprocessing based implementation,
they all will require extra packages beyond the standard SimPEG
requirements.

Multiprocessing
---------------

[code block removed]
[code block removed]
[code block removed]

Dask
----
[code block removed]
[code block removed]
[code block removed]

MPI
---
Coming soon!

Ray
---
Coming soon!

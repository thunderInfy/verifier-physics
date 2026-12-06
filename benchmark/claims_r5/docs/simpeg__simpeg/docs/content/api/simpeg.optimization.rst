[docstring: simpeg.optimization (simpeg/optimization.py, line 1)]
signature: module simpeg.optimization

========================================================
SimPEG Optimizers (:mod:`simpeg.optimization`)
========================================================
.. currentmodule:: simpeg.optimization

Optimizers
==========

These optimizers are available within SimPEG for use during inversion.

Unbound Optimizers
------------------

These optimizers all work on unbound minimization functions.

[code block removed]
[code block removed]
[code block removed]
[code block removed]

Box Bounded Optimizers
----------------------
These optimizers support box bound constraints on the model parameters

[code block removed]
[code block removed]

Root Finding
------------
[code block removed]

Minimization Base Classes
===========================

These classes are usually inherited or used by the optimization algorithms
above to control their execution.

Base Minimizer
--------------
[code block removed]


Minimizer Mixins
----------------
[code block removed]
[code block removed]
[code block removed]

Iteration Printers and Stoppers
-------------------------------
[code block removed]
[code block removed]

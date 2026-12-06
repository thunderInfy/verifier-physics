# Docstrings from simpeg/electromagnetics/time_domain/__init__.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.time_domain (simpeg/electromagnetics/time_domain/__init__.py, line 1)]
signature: module simpeg.electromagnetics.time_domain

==============================================================================
Time-Domain EM (:mod:`simpeg.electromagnetics.time_domain`)
==============================================================================
.. currentmodule:: simpeg.electromagnetics.time_domain

The ``time_domain`` module contains functionality for solving Maxwell's equations
in the time-domain for controlled sources. Here, electric displacement is ignored,
and functionality is used to solve:

.. math::

    \begin{aligned}
    \nabla \times \vec{e} + \frac{\partial \vec{b}}{\partial t} &= -\frac{\partial \vec{s}_m}{\partial t} \\
    \nabla \times \vec{h} - \vec{j} &= \vec{s}_e
    \end{aligned}

where the constitutive relations between fields and fluxes are given by:

* :math:`\vec{j} = \sigma \vec{e}`
* :math:`\vec{b} = \mu \vec{h}`

and:

* :math:`\vec{s}_m` represents a magnetic source term
* :math:`\vec{s}_e` represents a current source term

Simulations
===========
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]

Receivers
=========

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]


Waveforms
=========

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]

Sources
=======

[code block removed]
[code block removed]
[code block removed]
[code block removed]

Surveys
=======
[code block removed]

Fields
======
[code block removed]
[code block removed]
[code block removed]
[code block removed]

Base Classes
============

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]

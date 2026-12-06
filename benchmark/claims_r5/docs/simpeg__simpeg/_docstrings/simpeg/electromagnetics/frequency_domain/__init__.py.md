# Docstrings from simpeg/electromagnetics/frequency_domain/__init__.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.frequency_domain (simpeg/electromagnetics/frequency_domain/__init__.py, line 1)]
signature: module simpeg.electromagnetics.frequency_domain

==============================================================================
Frequency-Domain EM (:mod:`simpeg.electromagnetics.frequency_domain`)
==============================================================================
.. currentmodule:: simpeg.electromagnetics.frequency_domain

The ``frequency_domain`` module contains functionality for solving Maxwell's equations
in the frequency-domain for controlled sources. Where a :math:`+i\omega t`
Fourier convention is used, this module is used to solve problems of the form:

.. math::
    \begin{aligned}
    \nabla \times \vec{E} + i\omega \vec{B} &= \vec{S}_m \\
    \nabla \times \vec{H} - \vec{J} &= \vec{S}_e
    \end{aligned}

where the constitutive relations between fields and fluxes are given by:

* :math:`\vec{J} = (\sigma + i \omega \varepsilon) \vec{E}`
* :math:`\vec{B} = \mu \vec{H}`

and:

* :math:`\vec{S}_m` represents a magnetic source term
* :math:`\vec{S}_e` represents a current source term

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

Sources
=======
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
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

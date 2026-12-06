# Docstrings from fipy/__init__.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy (fipy/__init__.py, line 1)]
signature: module fipy

An object oriented, partial differential equation (PDE) solver

:term:`FiPy` is based on a standard finite volume (FV) approach.  The
framework has been developed in the Materials Science and Engineering
Division (MSED_) and Center for Theoretical and Computational Materials
Science (CTCMS_), in the Material Measurement Laboratory (MML_) at the
National Institute of Standards and Technology (NIST_).

The solution of coupled sets of PDEs is ubiquitous to the numerical
simulation of science problems.  Numerous PDE solvers exist, using a
variety of languages and numerical approaches. Many are proprietary,
expensive and difficult to customize.  As a result, scientists spend
considerable resources repeatedly developing limited tools for
specific problems.  Our approach, combining the FV method and :term:`Python`,
provides a tool that is extensible, powerful and freely available. A
significant advantage to :term:`Python` is the existing suite of tools for
array calculations, sparse matrices and data rendering.

The :term:`FiPy` framework includes terms for transient diffusion,
convection and standard sources, enabling the solution of arbitrary
combinations of coupled elliptic, hyperbolic and parabolic PDEs.  Currently
implemented models include phase field :cite:`BoettingerReview:2002`
:cite:`ChenReview:2002` :cite:`McFaddenReview:2002` treatments of
polycrystalline, dendritic, and electrochemical phase transformations, as
well as drug eluting stents :cite:`Saylor:2011p2794`, reactive wetting
:cite:`PhysRevE.82.051601`, photovoltaics :cite:`Hangarter:2011p2795` and a
level set treatment of the electrodeposition process
:cite:`NIST:damascene:2001`.

.. _MML:                  http://www.nist.gov/mml/
.. _CTCMS:                http://www.ctcms.nist.gov/
.. _MSED:                 http://www.nist.gov/mml/msed/
.. _NIST:                 http://www.nist.gov/

[docstring: fipy.mpi_input (fipy/__init__.py, line 100)]
signature: def mpi_input(prompt=''):

Replacement for `input` for multiple processes
        

[docstring: fipy._serial_doctest_raw_input (fipy/__init__.py, line 118)]
signature: def _serial_doctest_raw_input(prompt):

Replacement for `raw_input()` that works in doctests
    

[docstring: fipy.doctest_raw_input (fipy/__init__.py, line 127)]
signature: def doctest_raw_input(prompt):

Replacement for `raw_input()` that works in doctests

This routine attempts to be savvy about running in parallel.

[docstring: fipy.test (fipy/__init__.py, line 145)]
signature: def test(*args, **kwargs):

Test :term:`Fipy`. Equivalent to::

    $ fipy_test --modules

Use::

    $ fipy_test --help

for a full list of options. Options can be passed in the same way
as they are appended at the command line. For example, to test
:term:`FiPy` with :ref:`Trilinos` and inlining switched on, use

>>> fipy.test(trilinos=True, inline=True)

At the command line this would be::

    $ fipy_test --modules --trilinos --inline

.. note::

    A :command:`fipy_test` option like :option:`--deprecation-errors`
    is equivalent to the :func:`~fipy.test` argument
    ``deprecation_errors``.

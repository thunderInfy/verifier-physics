[docstring: simpeg.directives (simpeg/directives/__init__.py, line 1)]
signature: module simpeg.directives

=============================================
Directives (:mod:`simpeg.directives`)
=============================================

.. currentmodule:: simpeg.directives

Directives are classes that allow us to control the inversion, perform tasks
between iterations, save information about our inversion process and more.
Directives are passed to the ``simpeg.inversion.BaseInversion`` class through
the ``directiveList`` argument. The tasks specified through the directives are
executed after each inversion iteration, following the same order as in which
they are passed in the ``directiveList``.

Although you can write your own directive classes and plug them into your
inversion, we provide a set of useful directive classes that cover a wide range
of applications:


General purpose directives
==========================

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]


Directives to save inversion results
====================================

[code block removed]
[code block removed]
[code block removed]
[code block removed]


Directives related to sparse inversions
=======================================

[code block removed]
[code block removed]
[code block removed]


Directives related to PGI
=========================

[code block removed]
[code block removed]
[code block removed]


Directives related to joint inversions
======================================

[code block removed]
[code block removed]
[code block removed]
[code block removed]
[code block removed]


Base directive classes
======================
The ``InversionDirective`` class defines the basic class for all directives.
Inherit from this class when writing your own directive. The ``DirectiveList``
is used under the hood to handle the execution of all directives passed to the
``simpeg.inversion.BaseInversion``.

[code block removed]
[code block removed]

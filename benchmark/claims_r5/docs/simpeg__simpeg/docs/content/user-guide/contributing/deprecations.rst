.. _deprecations:

Deprecating code
================

During the development of SimPEG we might run into situations in which we would like to change the way users interact with a particular piece of code, for example:

* renaming a function or class,
* renaming an argument or attribute,
* reorganizing objects into another submodule.

Applying such changes at once would introduce a *breaking change*, i.e. a change that breaks backward compatibility. This means that users' code written with a previous version of SimPEG will fail when they update to the next version.

Encoutering breaking changes can be frustrating. For this reason, any breaking change that removes a piece of code will be introduced through a **deprecation cycle**. Any deprecation cycle consists broadly in the following steps:

1. **Deprecate** the bit of code where the breaking change will be introduced.
2. Wait **two minor releases**.
3. **Remove** the deprecated bit of code (introduce a *breaking change*).

The goal is for users to get warnings on a future breaking change and instructions on how to update their code before the breaking change is finally introduced.

Deprecation
-----------

*Deprecation* is the act of discouraging the use of a particular bit of code, argument, attribute, property, etc.

We keep deprecated code in our code base during a sensible amount of time (usually two minor releases), make sure that it behaves in the same way as before, and keep its tests to guarantee that its behavior won't change until the breaking change is introduced.

We raise a ``warnings.FutureWarning`` any time that bit of code is accessed or used. Such warning should:

* warn them about its future removal or change,
* let them know in which future version the breaking change will get introduced,
* provide instructions on how to update their code.

.. hint::

    We use  ``warnings.FutureWarning`` to warn users about deprecations and future removals because this type of warnings are shown by default.
    Python also ships a :class:`warnings.DeprecationWarning`, which is intended for Python developers.
    By default, all :class:`warnings.DeprecationWarning` are filtered and not shown.


Deprecating functions or classes
[code block removed]

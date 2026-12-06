# Docstrings from doc/tutorials/3_inversion/plot_1-polyfit.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.3_inversion.plot_1-polyfit (doc/tutorials/3_inversion/plot_1-polyfit.py, line 1)]
signature: module doc.tutorials.3_inversion.plot_1-polyfit

Polyfit
=======

This tutorial shows a flexible inversion with an own forward calculation that
includes an own jacobian. We start with fitting a polynomial of degree
:math:`P`

.. math::

    f(x) = p_0 + p_1 x + \ldots + p_P x^P = \sum\limits_{i=0}^{P} p_i x^i

to given data :math:`y`.
The unknown model is the coefficient vector :math:`{\bf m}=[p_0,\ldots,p_P]`.
The vectorized function for a vector
:math:`{\bf x}=[x_1,\ldots,x_N]^T`
can be written as matrix-vector product

.. _eq:yAx:
.. math::

  {\bf f} ({\bf x}) = {\bf A} {\bf x} \quad\mbox{with}\quad {\bf A}=
  \left[
    \begin{array}{cccc}
        1 & x_1    & \ldots & x_1^P \\
   \vdots & \vdots & \ddots & \vdots \\
        1 & x_N    & \ldots & x_N^P
  \end{array}
  \right] =
  [ {\bf 1}\quad {\bf x} \quad {\bf x}^2 \ldots {\bf x}^P ] \;.

We set up the modelling operator, i.e. to return :math:`{\bf f}({\bf x})` for
given :math:`p_i`, as a class derived from the modelling base class.
The latter holds the main mimic of generating Jacobian, gradients by brute
force. The only function to overwrite is \cw{response()}.

Python is a very flexible language for programming and scripting and has many
packages for numerical computing and graphical visualization.
For this reason, we built Python bindings and compiled the library pygimli.
As a main advantage, all classes can be used and derived.
This makes the use of GIMLi very easy for non-programmers.
All existing modelling classes can be used, but it is also easy to create new
modelling classes.

We exemplify this by the preceding example.

First, the library must be imported.

To avoid name clashes with other libraries we suggest to import `pygimli` and
alias it to an easy name (as usually done for numpy or matplotlib), e.g. by

[docstring: doc.tutorials.3_inversion.plot_1-polyfit.FunctionModelling (doc/tutorials/3_inversion/plot_1-polyfit.py, line 70)]
signature: class FunctionModelling(pg.Modelling):

Forward operator for polynomial interpolation.

[docstring: doc.tutorials.3_inversion.plot_1-polyfit.FunctionModelling.response (doc/tutorials/3_inversion/plot_1-polyfit.py, line 83)]
signature: def response(self, model):

Return forward response by multiplying with kernel matrix.

[docstring: doc.tutorials.3_inversion.plot_1-polyfit.FunctionModelling.responseDirect (doc/tutorials/3_inversion/plot_1-polyfit.py, line 87)]
signature: def responseDirect(self, model):

Forward response step by step.

[docstring: doc.tutorials.3_inversion.plot_1-polyfit.FunctionModelling.createJacobian (doc/tutorials/3_inversion/plot_1-polyfit.py, line 96)]
signature: def createJacobian(self, model):

Do nothing (avoid default brute-force Jacobian).

[docstring: doc.tutorials.3_inversion.plot_1-polyfit.FunctionModelling.createStartModel (doc/tutorials/3_inversion/plot_1-polyfit.py, line 100)]
signature: def createStartModel(self, data):

Create some starting model in the order of the data.

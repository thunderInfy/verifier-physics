# Docstrings from doc/tutorials/3_inversion/plot_5_Regularization.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.3_inversion.plot_5_Regularization (doc/tutorials/3_inversion/plot_5_Regularization.py, line 1)]
signature: module doc.tutorials.3_inversion.plot_5_Regularization

Regularization - concepts explained
===================================

In geophysical inversion, we minimize the data objective functional as
the L2 norm of the misfit between data :math:`d` and the forward
response :math:`f(m)` of the model :math:`m`, weighted by the data error
:math:`\epsilon`:

.. math:: \Phi_d = \sum\limits_i^N \left(\frac{d_i-f_i(m)}{\epsilon_i}\right)^2=\|W_d(d-f(m))\|^2

As this minimization problem is non-unique and ill-posed, we introduce a
regularization term :math:`\Phi`, weighted by a regularization parameter
:math:`\lambda`:

.. math:: \Phi = \Phi_d + \lambda \Phi_m

The regularization strength :math:`\lambda` should be chosen so that the
data are fitted within noise, i.e. :math:`\chi^2=\Phi_d/N=1`.

In the term :math:`\Phi_m` we put our expectations to the model, e.g. to
be close to any prior model. In many cases we do not have much
information and aim for the smoothest model that is able to fit our
data. We describe it by the operator :math:`W_m`:

.. math:: \Phi_m=\|W_m (m-m_{ref})\|^2

The regularization operator is defined by some constraint operator
:math:`C` weighted by some weighting function :math:`w` so that
:math:`W_m=\mbox{diag}(w) C`. The operator :math:`C` can be a discrete
smoothness operator, or the identity to keep the model close to the
reference model :math:`m_{ref}`.

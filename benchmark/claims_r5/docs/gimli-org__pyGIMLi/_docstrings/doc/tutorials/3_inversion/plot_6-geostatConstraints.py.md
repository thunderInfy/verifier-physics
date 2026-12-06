# Docstrings from doc/tutorials/3_inversion/plot_6-geostatConstraints.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.tutorials.3_inversion.plot_6-geostatConstraints (doc/tutorials/3_inversion/plot_6-geostatConstraints.py, line 1)]
signature: module doc.tutorials.3_inversion.plot_6-geostatConstraints

Geostatistical regularization
=============================

In this example we illustrate the use of geostatistical constraints on
irregular meshes as presented by :cite:`Jordi2018`, compared to
classical smoothness operators of first or second kind.

The elements of the covariance matrix :math:`\textbf{C}_{\text{M}}` are defined
by the distances H between the model cells i and j into the three directions

.. math::

    \textbf{C}_{\text{M},ij}=\sigma^{2}\exp{\left(
        -3\sqrt{\left(\frac{\textbf{H}^x_{ij}}{I_{x}}\right)^{2}+
                \left(\frac{\textbf{H}^y_{ij}}{I_{y}}\right)^{2}+
                \left(\frac{\textbf{H}^z_{ij}}{I_{z}}\right)^{2}}\right)}.

It defines the correlation between model cells as a function of correlation
lengths (ranges) :math:`I_x`, :math:`I_y`, and :math:`I_z`. Of course, the
orientation of the coordinate axes is arbitrary and can be chosen by rotation.
Let us illustrate this by a simple mesh:

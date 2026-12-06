# Docstrings from tutorials/pde/1_poisson.py (Python; signature line and docstring only, code bodies not shown)

[docstring: tutorials.pde.1_poisson (tutorials/pde/1_poisson.py, line 1)]
signature: module tutorials.pde.1_poisson

Gauss' Law of Electrostatics
============================

Here we use the discretize package to solve for the electric potential
(:math:`\phi`) and electric fields (:math:`\mathbf{e}`) in 2D that result from
a static charge distribution. Starting with Gauss' law and Faraday's law:

.. math::
    &\nabla \cdot \mathbf{E} = \frac{\rho}{\epsilon_0} \\
    &\nabla \times \mathbf{E} = \mathbf{0} \;\;\; \Rightarrow \;\;\; \mathbf{E} = -\nabla \phi \\
    &\textrm{s.t.} \;\;\; \phi \Big |_{\partial \Omega} = 0

where :math:`\sigma` is the charge density and :math:`\epsilon_0` is the
permittivity of free space. We will consider the case where there is both a
positive and a negative charge of equal magnitude within our domain. Thus:

.. math::
    \rho = \rho_0 \big [ \delta ( \mathbf{r_+}) - \delta (\mathbf{r_-} ) \big ]

To solve this problem numerically, we use the weak formulation; that is, we
take the inner product of each equation with an appropriate test function.
Where :math:`\psi` is a scalar test function and :math:`\mathbf{f}` is a
vector test function:

.. math::
    \int_\Omega \psi (\nabla \cdot \mathbf{E}) dV = \frac{1}{\epsilon_0} \int_\Omega \psi \rho dV \\
    \int_\Omega \mathbf{f \cdot E} \, dV = - \int_\Omega \mathbf{f} \cdot (\nabla \phi ) dV


In the case of Gauss' law, we have a volume integral containing the Dirac delta
function, thus:

.. math::
    \int_\Omega \psi (\nabla \cdot \mathbf{E}) dV = \frac{1}{\epsilon_0} \psi \, q

where :math:`q` represents an integrated charge density. By applying the finite
volume approach to this expression we obtain:

.. math::
    \mathbf{\psi^T M_c D e} = \frac{1}{\epsilon_0} \mathbf{\psi^T q}

where :math:`\mathbf{q}` denotes the total enclosed charge for each cell. Thus
:math:`\mathbf{q_i}=\rho_0` for the cell containing the positive charge and
:math:`\mathbf{q_i}=-\rho_0` for the cell containing the negative charge. It
is zero for every other cell.

:math:`\mathbf{\psi}` and :math:`\mathbf{q}` live at cell centers and
:math:`\mathbf{e}` lives on cell faces. :math:`\mathbf{D}` is the discrete
divergence operator. :math:`\mathbf{M_c}` is an inner product matrix for cell
centered quantities.

For the second weak form equation, we make use of the divergence theorem as
follows:

.. math::
    \int_\Omega \mathbf{f \cdot E} \, dV &= - \int_\Omega \mathbf{f} \cdot (\nabla \phi ) dV \\
    & = - \frac{1}{\epsilon_0} \int_\Omega \nabla \cdot (\mathbf{f} \phi ) dV
    + \frac{1}{\epsilon_0} \int_\Omega ( \nabla \cdot \mathbf{f} ) \phi \, dV \\
    & = - \frac{1}{\epsilon_0} \int_{\partial \Omega} \mathbf{n} \cdot (\mathbf{f} \phi ) da
    + \frac{1}{\epsilon_0} \int_\Omega ( \nabla \cdot \mathbf{f} ) \phi \, dV \\
    & = 0 + \frac{1}{\epsilon_0} \int_\Omega ( \nabla \cdot \mathbf{f} ) \phi \, dV

where the surface integral is zero due to the boundary conditions we imposed.
Evaluating this expression according to the finite volume approach we obtain:

.. math::
    \mathbf{f^T M_f e} = \mathbf{f^T D^T M_c \phi}

where :math:`\mathbf{f}` lives on cell faces and :math:`\mathbf{M_f}` is the
inner product matrix for quantities that live on cell faces. By canceling terms
and combining the set of discrete equations we obtain:

.. math::
    \big [ \mathbf{M_c D M_f^{-1} D^T M_c} \big ] \mathbf{\phi} = \frac{1}{\epsilon_0} \mathbf{q}

from which we can solve for :math:`\mathbf{\phi}`. The electric field can be
obtained by computing:

.. math::
    \mathbf{e} = \mathbf{M_f^{-1} D^T M_c \phi}

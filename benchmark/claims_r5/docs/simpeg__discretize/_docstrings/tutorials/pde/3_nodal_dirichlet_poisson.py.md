# Docstrings from tutorials/pde/3_nodal_dirichlet_poisson.py (Python; signature line and docstring only, code bodies not shown)

[docstring: tutorials.pde.3_nodal_dirichlet_poisson (tutorials/pde/3_nodal_dirichlet_poisson.py, line 1)]
signature: module tutorials.pde.3_nodal_dirichlet_poisson

Nodal Dirichlet Poisson solution
================================
In this example, we demonstrate how to solve a Poisson equation where the
solution lives on nodes, and we want to impose Dirichlet conditions on the
boundary.

Solve a nodal Poisson's equation with Dirichlet boundary conditions
-------------------------------------------------------------------
The PDE we want to solve is Poisson's equation with a variable
conductivity, where we know the value of the solution on the boundary.

.. math::
    - \nabla \cdot \sigma \nabla u = f \\
    u = q \textrm{ on } \partial\Omega

We express this in a weak form, where we multiply by an arbitrary test function
and integrate over the volume:

.. math::
    \left<w,\nabla \cdot -\sigma \nabla u \right> = \left<w,f \right>

The left hand side can be changed to avoid taking the divergence of
:math:`-\sigma \nabla u` using a higher dimension integration by parts, instead
transfering the differentiability to :math:`w`.

.. math::
    \left<\nabla w,\sigma \nabla u \right>
    - \int_{\partial\Omega}w \left(\sigma \nabla u \right) \cdot \hat{n} dA
    = \left<w,f\right>

We are interested in solving this where :math:`u`, :math:`f`, and :math:`w` are
defined on cell nodes, :math:`\sigma` is defined on cell centers. Also of note
is that in the finite volume formulation we approximate the solution as
integrals of averages over each cell and the test functions and basis functions
are piecewise constant. Thus our discrete form goes to:

.. math::
    w^T G^T M_{e,\sigma} G u - w_b^T b_c = w^T M_n f

with :math:`b_c` representing the boundary condition on
:math:`\left(\sigma \nabla u \right) \cdot \hat{n}`. Where :math:`G` is a nodal
gradient operator that estimates the gradient at the edge centers,
:math:`M_{e, \sigma}` represents the inner product of vectors that live on mesh
edges taken with respect to :math:`\sigma`, and :math:`M_{n}` is
correspondingly the inner product operator for scalars that live on mesh nodes.

Taking care of the boundaries
-----------------------------

Set :math:`u_b`, and :math:`w_b` as the values of :math:`u` and :math:`w` on
the boundary, and :math:`u_f` and :math:`w_f` the values of :math:`u` and
:math:`w` on the interior. We have that

.. math::
    w = P_f w_f + P_b w_b \\
    u = P_f u_f + P_b u_b

Where :math:`P_b` and :math:`P_f` are the matrices which project the values
on the boundary and free interior nodes, respectively, to all of the nodes.

There is much freedom in what we choose to be our test functions, and to avoid
the integral on the boundary without assuming a value for
:math:`\left(\sigma \nabla u \right) \cdot \hat{n}`, we set that our test
functions are zero on the boundary, :math:`w_b = 0`

Thus the full system is

.. math::
    w_f^T P_f^T G^T M_{e,\sigma} G (P_f u_f + P_b u_b) = w_f^T P_f^T M_n f

Our final system of equations
-----------------------------

The above scalar equality must be true for all vectors :math:`w`, thus the
vectors are also equal:

.. math::
    P_f^T G^T M_{e,\sigma} G (P_f u_f + P_b u_b) = P_f^T M_n f

We then collect the unknowns :math:`u_f` on the left hand side, and move
everything else to the right.

.. math::
    P_f^T G^T M_{e,\sigma} G P_f u_f = P_f^T M_n f
    - P_f^T G^T M_{e,\sigma} G P_b u_b

Now lets actually code this solution up using these matrices!

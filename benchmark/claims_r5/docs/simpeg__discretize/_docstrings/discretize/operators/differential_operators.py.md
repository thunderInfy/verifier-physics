# Docstrings from discretize/operators/differential_operators.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.operators.differential_operators (discretize/operators/differential_operators.py, line 1)]
signature: module discretize.operators.differential_operators

Differential operators for meshes.

[docstring: discretize.operators.differential_operators._validate_BC (discretize/operators/differential_operators.py, line 21)]
signature: def _validate_BC(bc):

Check if boundary condition 'bc' is valid.

Each bc must be either 'dirichlet' or 'neumann'

[docstring: discretize.operators.differential_operators._ddxCellGrad (discretize/operators/differential_operators.py, line 41)]
signature: def _ddxCellGrad(n, bc):

Create 1D derivative operator from cell-centers to nodes.

This means we go from n to n+1

For Cell-Centered **Dirichlet**, use a ghost point::

    (u_1 - u_g)/hf = grad

        u_g       u_1      u_2
         *    |    *   |    *     ...
              ^
              0

    u_g = - u_1
    grad = 2*u1/dx
    negitive on the other side.

For Cell-Centered **Neumann**, use a ghost point::

    (u_1 - u_g)/hf = 0

        u_g       u_1      u_2
         *    |    *   |    *     ...

    u_g = u_1
    grad = 0;  put a zero in.

[docstring: discretize.operators.differential_operators._ddxCellGradBC (discretize/operators/differential_operators.py, line 85)]
signature: def _ddxCellGradBC(n, bc):

Create 1D derivative operator from cell-centers to nodes.

This means we go from n to n+1.

For Cell-Centered **Dirichlet**, use a ghost point::

    (u_1 - u_g)/hf = grad

     u_g       u_1      u_2
      *    |    *   |    *     ...
           ^
          u_b

We know the value at the boundary (u_b)::

    (u_g+u_1)/2 = u_b               (the average)
    u_g = 2*u_b - u_1

    So plug in to gradient:

    (u_1 - (2*u_b - u_1))/hf = grad
    2*(u_1-u_b)/hf = grad

Separate, because BC are known (and can move to RHS later)::

    ( 2/hf )*u_1 + ( -2/hf )*u_b = grad

                   (   ^   ) JUST RETURN THIS

[docstring: discretize.operators.differential_operators.DiffOperators (discretize/operators/differential_operators.py, line 134)]
signature: class DiffOperators(BaseMesh):

Class used for creating differential and averaging operators.

``DiffOperators`` is a class for managing the construction of
differential and averaging operators at the highest level.
The ``DiffOperator`` class is inherited by every ``discretize``
mesh class. In practice, differential and averaging operators are
not constructed by creating instances of ``DiffOperators``.
Instead, the operators are constructed (and sometimes stored)
when called as a property of the mesh.

[docstring: discretize.operators.differential_operators.DiffOperators._face_x_divergence_stencil (discretize/operators/differential_operators.py, line 162)]
signature: def _face_x_divergence_stencil(self):

Stencil for face divergence operator in the x-direction (x-faces to cell centers).

[docstring: discretize.operators.differential_operators.DiffOperators._face_y_divergence_stencil (discretize/operators/differential_operators.py, line 177)]
signature: def _face_y_divergence_stencil(self):

Stencil for face divergence operator in the y-direction (y-faces to cell centers).

[docstring: discretize.operators.differential_operators.DiffOperators._face_z_divergence_stencil (discretize/operators/differential_operators.py, line 192)]
signature: def _face_z_divergence_stencil(self):

Stencil for face divergence operator in the z-direction (z-faces to cell centers).

[docstring: discretize.operators.differential_operators.DiffOperators._face_divergence_stencil (discretize/operators/differential_operators.py, line 205)]
signature: def _face_divergence_stencil(self):

Full stencil for face divergence operator (faces to cell centers).

[docstring: discretize.operators.differential_operators.DiffOperators.face_x_divergence (discretize/operators/differential_operators.py, line 238)]
signature: def face_x_divergence(self):

X-derivative operator (x-faces to cell-centres).

This property constructs a 2nd order x-derivative operator which maps
from x-faces to cell centers. The operator is a sparse matrix
:math:`\mathbf{D_x}` that can be applied as a matrix-vector product
to a discrete scalar quantity :math:`\boldsymbol{\phi}` that lives on
x-faces; i.e.::

    dphi_dx = Dx @ phi

For a discrete vector whose x-component lives on x-faces, this operator
can also be used to compute the contribution of the x-component toward
the divergence.

Returns
-------
(n_cells, n_faces_x) scipy.sparse.csr_matrix
    The numerical x-derivative operator from x-faces to cell centers

Examples
--------
Below, we demonstrate 1) how to apply the face-x divergence operator,
and 2) the mapping of the face-x divergence operator and its sparsity.
Our example is carried out on a 2D mesh but it can
be done equivalently for a 3D mesh.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

For a discrete scalar quantity :math:`\boldsymbol{\phi}` defined on the
x-faces, we take the x-derivative by constructing the face-x divergence
operator and multiplying as a matrix-vector product.

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], "CC")

Create a discrete quantity on x-faces

>>> faces_x = mesh.faces_x
>>> phi = np.exp(-(faces_x[:, 0] ** 2) / 8** 2)

Construct the x-divergence operator and apply to vector

>>> Dx = mesh.face_x_divergence
>>> dphi_dx = Dx @ phi

Plot the original function and the x-divergence

>>> fig = plt.figure(figsize=(13, 6))
>>> ax1 = fig.add_subplot(121)
>>> w = np.r_[phi, np.ones(mesh.nFy)]  # Need vector on all faces for image plot
>>> mesh.plot_image(w, ax=ax1, v_type="Fx")
>>> ax1.set_title("Scalar on x-faces", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_image(dphi_dx, ax=ax2)
>>> ax2.set_yticks([])
>>> ax2.set_ylabel("")
>>> ax2.set_title("X-derivative at cell center", fontsize=14)
>>> plt.show()

The discrete x-face divergence operator is a sparse matrix that maps
from x-faces to cell centers. To demonstrate this, we construct
a small 2D mesh. We then show the ordering of the elements in
the original discrete quantity :math:`\boldsymbol{\phi}}` and its
x-derivative :math:`\partial \boldsymbol{\phi}}/ \partial x` as well as a
spy plot.

>>> mesh = TensorMesh([[(1, 6)], [(1, 3)]])
>>> fig = plt.figure(figsize=(10, 10))
>>> ax1 = fig.add_subplot(211)
>>> mesh.plot_grid(ax=ax1)
>>> ax1.plot(
...     mesh.faces_x[:, 0], mesh.faces_x[:, 1], "g>", markersize=8
... )
>>> for ii, loc in zip(range(mesh.nFx), mesh.faces_x):
...     ax1.text(loc[0]+0.05, loc[1]+0.02, "{0:d}".format(ii), color="g")
>>> ax1.plot(
...     mesh.cell_centers[:, 0], mesh.cell_centers[:, 1], "ro", markersize=8
... )
>>> for ii, loc in zip(range(mesh.nC), mesh.cell_centers):
...     ax1.text(loc[0]+0.05, loc[1]+0.02, "{0:d}".format(ii), color="r")
>>> ax1.set_xticks([])
>>> ax1.set_yticks([])
>>> ax1.spines['bottom'].set_color('white')
>>> ax1.spines['top'].set_color('white')
>>> ax1.spines['left'].set_color('white')
>>> ax1.spines['right'].set_color('white')
>>> ax1.set_xlabel('X', fontsize=16, labelpad=-5)
>>> ax1.set_ylabel('Y', fontsize=16, labelpad=-15)
>>> ax1.set_title("Mapping of Face-X Divergence", fontsize=14, pad=15)
>>> ax1.legend(
...     ['Mesh', r'$\mathbf{\phi}$ (x-faces)', r'$\partial \mathbf{phi}/\partial x$ (centers)'],
...     loc='upper right', fontsize=14
... )
>>> ax2 = fig.add_subplot(212)
>>> ax2.spy(mesh.face_x_divergence)
>>> ax2.set_title("Spy Plot", fontsize=14, pad=5)
>>> ax2.set_ylabel("Cell Index", fontsize=12)
>>> ax2.set_xlabel("X-Face Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.face_y_divergence (discretize/operators/differential_operators.py, line 350)]
signature: def face_y_divergence(self):

Y-derivative operator (y-faces to cell-centres).

This property constructs a 2nd order y-derivative operator which maps
from y-faces to cell centers. The operator is a sparse matrix
:math:`\mathbf{D_y}` that can be applied as a matrix-vector product
to a discrete scalar quantity :math:`\boldsymbol{\phi}` that lives on
y-faces; i.e.::

    dphi_dy = Dy @ phi

For a discrete vector whose y-component lives on y-faces, this operator
can also be used to compute the contribution of the y-component toward
the divergence.

Returns
-------
(n_cells, n_faces_y) scipy.sparse.csr_matrix
    The numerical y-derivative operator from y-faces to cell centers

Examples
--------
Below, we demonstrate 1) how to apply the face-y divergence operator,
and 2) the mapping of the face-y divergence operator and its sparsity.
Our example is carried out on a 2D mesh but it can
be done equivalently for a 3D mesh.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

For a discrete scalar quantity :math:`\boldsymbol{\phi}` defined on the
y-faces, we take the y-derivative by constructing the face-y divergence
operator and multiplying as a matrix-vector product.

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], "CC")

Create a discrete quantity on x-faces

>>> faces_y = mesh.faces_y
>>> phi = np.exp(-(faces_y[:, 1] ** 2) / 8** 2)

Construct the y-divergence operator and apply to vector

>>> Dy = mesh.face_y_divergence
>>> dphi_dy = Dy @ phi

Plot original function and the y-divergence

>>> fig = plt.figure(figsize=(13, 6))
>>> ax1 = fig.add_subplot(121)
>>> w = np.r_[np.ones(mesh.nFx), phi]  # Need vector on all faces for image plot
>>> mesh.plot_image(w, ax=ax1, v_type="Fy")
>>> ax1.set_title("Scalar on y-faces", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_image(dphi_dy, ax=ax2)
>>> ax2.set_yticks([])
>>> ax2.set_ylabel("")
>>> ax2.set_title("Y-derivative at cell center", fontsize=14)
>>> plt.show()

The discrete y-face divergence operator is a sparse matrix that maps
from y-faces to cell centers. To demonstrate this, we construct
a small 2D mesh. We then show the ordering of the elements in
the original discrete quantity :math:`\boldsymbol{\phi}` and its
y-derivative :math:`\partial \boldsymbol{\phi}/ \partial y` as well as a
spy plot.

>>> mesh = TensorMesh([[(1, 6)], [(1, 3)]])
>>> fig = plt.figure(figsize=(10, 10))
>>> ax1 = fig.add_subplot(211)
>>> mesh.plot_grid(ax=ax1)
>>> ax1.plot(
...     mesh.faces_y[:, 0], mesh.faces_y[:, 1], "g^", markersize=8
... )
>>> for ii, loc in zip(range(mesh.nFy), mesh.faces_y):
...     ax1.text(loc[0]+0.05, loc[1]+0.02, "{0:d}".format(ii), color="g")
>>> ax1.plot(
...     mesh.cell_centers[:, 0], mesh.cell_centers[:, 1], "ro", markersize=8
... )
>>> for ii, loc in zip(range(mesh.nC), mesh.cell_centers):
...     ax1.text(loc[0]+0.05, loc[1]+0.02, "{0:d}".format(ii), color="r")
>>> ax1.set_xticks([])
>>> ax1.set_yticks([])
>>> ax1.spines['bottom'].set_color('white')
>>> ax1.spines['top'].set_color('white')
>>> ax1.spines['left'].set_color('white')
>>> ax1.spines['right'].set_color('white')
>>> ax1.set_xlabel('X', fontsize=16, labelpad=-5)
>>> ax1.set_ylabel('Y', fontsize=16, labelpad=-15)
>>> ax1.set_title("Mapping of Face-Y Divergence", fontsize=14, pad=15)
>>> ax1.legend(
...     ['Mesh',r'$\mathbf{\phi}$ (y-faces)',r'$\partial_y \mathbf{\phi}/\partial y$ (centers)'],
...     loc='upper right', fontsize=14
... )
>>> ax2 = fig.add_subplot(212)
>>> ax2.spy(mesh.face_y_divergence)
>>> ax2.set_title("Spy Plot", fontsize=14, pad=5)
>>> ax2.set_ylabel("Cell Index", fontsize=12)
>>> ax2.set_xlabel("Y-Face Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.face_z_divergence (discretize/operators/differential_operators.py, line 464)]
signature: def face_z_divergence(self):

Z-derivative operator (z-faces to cell-centres).

This property constructs a 2nd order z-derivative operator which maps
from z-faces to cell centers. The operator is a sparse matrix
:math:`\mathbf{D_z}` that can be applied as a matrix-vector product
to a discrete scalar quantity :math:`\boldsymbol{\phi}` that lives on
z-faces; i.e.::

    dphi_dz = Dz @ phi

For a discrete vector whose z-component lives on z-faces, this operator
can also be used to compute the contribution of the z-component toward
the divergence.

Returns
-------
(n_cells, n_faces_z) scipy.sparse.csr_matrix
    The numerical z-derivative operator from z-faces to cell centers

Examples
--------
Below, we demonstrate 2) how to apply the face-z divergence operator,
and 2) the mapping of the face-z divergence operator and its sparsity.
Our example is carried out on a 3D mesh.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

For a discrete scalar quantity :math:`\boldsymbol{\phi}` defined on the
z-faces, we take the z-derivative by constructing the face-z divergence
operator and multiplying as a matrix-vector product.

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h, h], "CCC")

Create a discrete quantity on z-faces

>>> faces_z = mesh.faces_z
>>> phi = np.exp(-(faces_z[:, 2] ** 2) / 8** 2)

Construct the z-divergence operator and apply to vector

>>> Dz = mesh.face_z_divergence
>>> dphi_dz = Dz @ phi

Plot the original function and the z-divergence

>>> fig = plt.figure(figsize=(13, 6))
>>> ax1 = fig.add_subplot(121)
>>> w = np.r_[np.ones(mesh.nFx+mesh.nFz), phi]  # Need vector on all faces for image plot
>>> mesh.plot_slice(w, ax=ax1, v_type="Fz", normal='Y', ind=20)
>>> ax1.set_title("Scalar on z-faces (y-slice)", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_slice(dphi_dz, ax=ax2, normal='Y', ind=20)
>>> ax2.set_yticks([])
>>> ax2.set_ylabel("")
>>> ax2.set_title("Z-derivative at cell center (y-slice)", fontsize=14)
>>> plt.show()

The discrete z-face divergence operator is a sparse matrix that maps
from z-faces to cell centers. To demonstrate this, we construct
a small 3D mesh. We then show the ordering of the elements in
the original discrete quantity :math:`\boldsymbol{\phi}` and its
z-derivative :math:`\partial \boldsymbol{\phi}/ \partial z` as well as a
spy plot.

>>> mesh = TensorMesh([[(1, 3)], [(1, 2)], [(1, 2)]])
>>> fig = plt.figure(figsize=(9, 12))
>>> ax1 = fig.add_axes([0, 0.35, 1, 0.6], projection='3d', elev=10, azim=-82)
>>> mesh.plot_grid(ax=ax1)
>>> ax1.plot(
...     mesh.faces_z[:, 0], mesh.faces_z[:, 1], mesh.faces_z[:, 2], "g^", markersize=10
... )
>>> for ii, loc in zip(range(mesh.nFz), mesh.faces_z):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.05, loc[2], "{0:d}".format(ii), color="g")
>>> ax1.plot(
...    mesh.cell_centers[:, 0], mesh.cell_centers[:, 1], mesh.cell_centers[:, 2],
...    "ro", markersize=10
... )
>>> for ii, loc in zip(range(mesh.nC), mesh.cell_centers):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.05, loc[2], "{0:d}".format(ii), color="r")
>>> ax1.legend(
...     ['Mesh',r'$\mathbf{\phi}$ (z-faces)',r'$\partial \mathbf{\phi}/\partial z$ (centers)'],
...     loc='upper right', fontsize=14
... )

    Manually make axis properties invisible

    >>> ax1.set_xticks([])
    >>> ax1.set_yticks([])
    >>> ax1.set_zticks([])
    >>> ax1.xaxis.set_pane_color((1.0, 1.0, 1.0, 0.0))
    >>> ax1.yaxis.set_pane_color((1.0, 1.0, 1.0, 0.0))
    >>> ax1.zaxis.set_pane_color((1.0, 1.0, 1.0, 0.0))
    >>> ax1.xaxis.line.set_color((1.0, 1.0, 1.0, 0.0))
    >>> ax1.yaxis.line.set_color((1.0, 1.0, 1.0, 0.0))
    >>> ax1.zaxis.line.set_color((1.0, 1.0, 1.0, 0.0))
    >>> ax1.set_xlabel('X', labelpad=-15, fontsize=16)
    >>> ax1.set_ylabel('Y', labelpad=-20, fontsize=16)
    >>> ax1.set_zlabel('Z', labelpad=-20, fontsize=16)
    >>> ax1.set_title("Mapping of Face-Z Divergence", fontsize=16, pad=-15)

    Spy plot the operator,

    >>> ax2 = fig.add_axes([0.05, 0.05, 0.9, 0.3])
    >>> ax2.spy(mesh.face_z_divergence)
    >>> ax2.set_title("Spy Plot", fontsize=16, pad=5)
    >>> ax2.set_ylabel("Cell Index", fontsize=12)
    >>> ax2.set_xlabel("Z-Face Index", fontsize=12)
    >>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_gradient_x_stencil (discretize/operators/differential_operators.py, line 594)]
signature: def _nodal_gradient_x_stencil(self):

Stencil for the nodal gradient in the x-direction (nodes to x-edges).

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_gradient_y_stencil (discretize/operators/differential_operators.py, line 609)]
signature: def _nodal_gradient_y_stencil(self):

Stencil for the nodal gradient in the y-direction (nodes to y-edges).

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_gradient_z_stencil (discretize/operators/differential_operators.py, line 624)]
signature: def _nodal_gradient_z_stencil(self):

Stencil for the nodal gradient in the z-direction (nodes to z-edges).

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_gradient_stencil (discretize/operators/differential_operators.py, line 637)]
signature: def _nodal_gradient_stencil(self):

Full stencil for the nodal gradient (nodes to edges).

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_laplacian_x_stencil (discretize/operators/differential_operators.py, line 667)]
signature: def _nodal_laplacian_x_stencil(self):

Stencil for the nodal Laplacian in the x-direction (nodes to nodes).

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_laplacian_y_stencil (discretize/operators/differential_operators.py, line 684)]
signature: def _nodal_laplacian_y_stencil(self):

Stencil for the nodal Laplacian in the y-direction (nodes to nodes).

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_laplacian_z_stencil (discretize/operators/differential_operators.py, line 704)]
signature: def _nodal_laplacian_z_stencil(self):

Stencil for the nodal Laplacian in the z-direction (nodes to nodes).

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_laplacian_x (discretize/operators/differential_operators.py, line 719)]
signature: def _nodal_laplacian_x(self):

Construct the nodal Laplacian in the x-direction (nodes to nodes).

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_laplacian_y (discretize/operators/differential_operators.py, line 729)]
signature: def _nodal_laplacian_y(self):

Construct the nodal Laplacian in the y-direction (nodes to nodes).

[docstring: discretize.operators.differential_operators.DiffOperators._nodal_laplacian_z (discretize/operators/differential_operators.py, line 741)]
signature: def _nodal_laplacian_z(self):

Construct the nodal Laplacian in the z-direction (nodes to nodes).

[docstring: discretize.operators.differential_operators.DiffOperators.edge_divergence_weak_form_robin (discretize/operators/differential_operators.py, line 772)]
signature: def edge_divergence_weak_form_robin(self, alpha=0.0, beta=1.0, gamma=0.0):

Create Robin conditions pieces for weak form of the edge divergence operator (edges to nodes).

This method returns the pieces required to impose Robin boundary conditions
for the discrete weak form divergence operator that maps from edges to nodes.
These pieces are needed when constructing the discrete representation
of the inner product :math:`\langle \psi , \nabla \cdot \vec{u} \rangle`
according to the finite volume method.

To implement the boundary conditions, we assume

.. math::
    \vec{u} = \nabla \phi

for some scalar function :math:`\phi`. Boundary conditions are imposed
on the scalar function according to the Robin condition:

.. math::
    \alpha \phi + \beta \frac{\partial \phi}{\partial n} = \gamma

The user supplies values for :math:`\alpha`, :math:`\beta` and :math:`\gamma`
for all boundary nodes or faces. For the values supplied,
**edge_divergence_weak_form_robin** returns the matrix :math:`\mathbf{B}`
and vector :math:`\mathbf{b}` required for the discrete representation
of :math:`\langle \psi , \nabla \cdot \vec{u} \rangle`.
*See the notes section for a comprehensive description.*

Parameters
----------
alpha : scalar or array_like
    Defines :math:`\alpha` for Robin boundary condition. Can be defined as a
    scalar or array_like. If array_like, the length of the array must be equal
    to the number of boundary faces or boundary nodes.
beta : scalar or array_like
    Defines :math:`\beta` for Robin boundary condition. Can be defined as a
    scalar or array_like. If array_like, must have the same length as *alpha*.
    Cannot be zero.
gamma : scalar or array_like
    Defines :math:`\gamma` for Robin boundary condition. If array like, *gamma*
    can have shape (n_boundary_xxx,). Can also have shape (n_boundary_xxx, n_rhs)
    if multiple systems have the same *alpha* and *beta* parameters.

Returns
-------
B : (n_nodes, n_nodes) scipy.sparse.dia_matrix
    A sparse matrix dependent on the values of *alpha*, *beta* and *gamma* supplied
b : (n_nodes) numpy.ndarray or (n_nodes, n_rhs) numpy.ndarray
    A vector dependent on the values of *alpha*, *beta* and *gamma* supplied

Notes
-----
For the divergence of a vector :math:`\vec{u}`, the weak form is implemented by taking
the inner product with a piecewise-constant test function :math:`\psi` and integrating
over the domain:

.. math::
    \langle \psi , \nabla \cdot \vec{u} \rangle \; = \int_\Omega \psi \, (\nabla \cdot \vec{u}) \, dv

For a discrete representation of the vector :math:`\vec{u}` that lives on mesh edges,
the divergence operator must map from edges to nodes. To implement boundary conditions in this
case, we must use the integration by parts to re-express the inner product as:

.. math::
    \langle \psi , \nabla \cdot \vec{u} \rangle \, = - \int_V \vec{u} \cdot \nabla \psi \, dV
    + \oint_{\partial \Omega} \psi \, (\hat{n} \cdot \vec{u}) \, da

Assuming :math:`\vec{u} = \nabla \phi`, the above equation becomes:

.. math::
    \langle \psi , \nabla \cdot \vec{u} \rangle \, = - \int_V \nabla \phi \cdot \nabla \psi \, dV
    + \oint_{\partial \Omega} \psi \, \frac{\partial \phi}{\partial n} \, da

Substituting in the Robin conditions:

.. math::
    \langle \psi , \nabla \cdot \vec{u} \rangle \, = - \int_V \nabla \phi \cdot \nabla \psi \, dV
    + \oint_{\partial \Omega} \psi \, \frac{(\gamma - \alpha \Phi)}{\beta} \, da

therefore, `beta` cannot be zero.

The discrete approximation to the above expression is given by:

.. math::
    \langle \psi , \nabla \cdot \vec{u} \rangle \,
    \approx - \boldsymbol{\psi^T \big ( G_n^T M_e G_n - B \big ) \phi + \psi^T b}

where

.. math::
    \boldsymbol{u} = \boldsymbol{G_n \, \phi}

:math:`\mathbf{G_n}` is the :py:attr:`~discretize.operators.DiffOperators.nodal_gradient`
and :math:`\mathbf{M_e}` is the edge inner product matrix
(see :py:attr:`~discretize.operators.InnerProducts.get_edge_inner_product`).
**edge_divergence_weak_form_robin** returns the matrix :math:`\mathbf{B}`
and vector :math:`\mathbf{b}` based on the parameters *alpha* , *beta*
and *gamma* provided.

Examples
--------
Here we construct all of the pieces required for the discrete
representation of :math:`\langle \psi , \nabla \cdot \vec{u} \rangle`
for specified Robin boundary conditions. We define
:math:`\mathbf{u}` on the edges, and :math:`\boldsymbol{\psi}`
and :math:`\boldsymbol{\psi}` on the nodes.
We begin by creating a small 2D tensor mesh:

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import scipy.sparse as sp
>>> h = np.ones(32)
>>> mesh = TensorMesh([h, h])

We then define `alpha`, `beta`, and `gamma` parameters for a zero Neumann
condition on the boundary faces. This corresponds to setting:

>>> alpha = 0.0
>>> beta = 1.0
>>> gamma = 0.0

Next, we construct all of the necessary pieces required to take
the discrete inner product:

>>> B, b = mesh.edge_divergence_weak_form_robin(alpha, beta, gamma)
>>> Me = mesh.get_edge_inner_product()
>>> Gn = mesh.nodal_gradient

In practice, these pieces are usually re-arranged when used to
solve PDEs with the finite volume method. Because the boundary
conditions are applied to the scalar potential :math:`\phi`,
we create a function which computes the discrete inner product for any
:math:`\boldsymbol{\psi}` and :math:`\boldsymbol{\phi}` where
:math:`\mathbf{u} = \boldsymbol{G \, \phi}`:

[code block removed]

[docstring: discretize.operators.differential_operators.DiffOperators.set_cell_gradient_BC (discretize/operators/differential_operators.py, line 975)]
signature: def set_cell_gradient_BC(self, BC):

Set boundary conditions for derivative operators acting on cell-centered quantities.

This method is used to set zero Dirichlet and/or zero Neumann boundary
conditions for differential operators that act on cell-centered quantities.
The user may apply the same boundary conditions to all boundaries, or
define the boundary conditions of boundary face (x, y and z) separately.
The user may also apply boundary conditions to the lower and upper boundary
face separately.

Cell gradient boundary conditions are enforced when constructing
the following properties:

    - :py:attr:`~discretize.operators.DiffOperators.cell_gradient`
    - :py:attr:`~discretize.operators.DiffOperators.cell_gradient_x`
    - :py:attr:`~discretize.operators.DiffOperators.cell_gradient_y`
    - :py:attr:`~discretize.operators.DiffOperators.cell_gradient_z`
    - :py:attr:`~discretize.operators.DiffOperators.stencil_cell_gradient`
    - :py:attr:`~discretize.operators.DiffOperators.stencil_cell_gradient_x`
    - :py:attr:`~discretize.operators.DiffOperators.stencil_cell_gradient_y`
    - :py:attr:`~discretize.operators.DiffOperators.stencil_cell_gradient_z`

By default, the mesh assumes a zero Neumann boundary condition on the
entire boundary. To define robin boundary conditions, see
:py:attr:`~discretize.operators.DiffOperators.cell_gradient_weak_form_robin`.

Parameters
----------
BC : str or list [dim,]
    Define the boundary conditions using the string 'dirichlet' for zero
    Dirichlet conditions and 'neumann' for zero Neumann conditions. See
    *examples* for several implementations.

Examples
--------
Here we demonstrate how to apply zero Dirichlet and/or Neumann boundary
conditions for cell-centers differential operators.

>>> from discretize import TensorMesh
>>> mesh = TensorMesh([[(1, 20)], [(1, 20)], [(1, 20)]])

Define zero Neumann conditions for all boundaries

>>> BC = 'neumann'
>>> mesh.set_cell_gradient_BC(BC)

Define zero Dirichlet on y boundaries and zero Neumann otherwise

>>> BC = ['neumann', 'dirichlet', 'neumann']
>>> mesh.set_cell_gradient_BC(BC)

Define zero Neumann on the bottom x-boundary and zero Dirichlet otherwise

>>> BC = [['neumann', 'dirichlet'], 'dirichlet', 'dirichlet']
>>> mesh.set_cell_gradient_BC(BC)

[docstring: discretize.operators.differential_operators.DiffOperators.stencil_cell_gradient_x (discretize/operators/differential_operators.py, line 1049)]
signature: def stencil_cell_gradient_x(self):

Differencing operator along x-direction (cell centers to x-faces).

This property constructs a differencing operator along the x-axis
that acts on cell centered quantities; i.e. the stencil for the
x-component of the cell gradient. The operator computes the
differences between the values at adjacent cell centers along the
x-direction, and places the result on the x-faces. The operator is a sparse
matrix :math:`\mathbf{G_x}` that can be applied as a matrix-vector
product to a cell centered quantity :math:`\boldsymbol{\phi}`, i.e.::

    diff_phi_x = Gx @ phi

By default, the operator assumes zero-Neumann boundary conditions
on the scalar quantity. Before calling **stencil_cell_gradient_x** however,
the user can set a mix of zero Dirichlet and zero Neumann boundary
conditions using :py:attr:`~discretize.operators.DiffOperators.set_cell_gradient_BC`.
When **stencil_cell_gradient_x** is called, the boundary conditions are
enforced for the differencing operator.

Returns
-------
(n_faces_x, n_cells) scipy.sparse.csr_matrix
    The stencil for the x-component of the cell gradient

Examples
--------
Below, we demonstrate how to set boundary conditions for the
x-component cell gradient stencil, construct the operator and apply it
to a discrete scalar quantity. The mapping of the operator and
its sparsity is also illustrated. Our example is carried out on a 2D
mesh but it can be done equivalently for a 3D mesh.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

We then construct a mesh and define a scalar function at cell
centers. In this case, the scalar represents some block within
a homogeneous medium.

Create a uniform grid

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], "CC")

Create a discrete scalar at cell centers

>>> centers = mesh.cell_centers
>>> phi = np.zeros(mesh.nC)
>>> k = (np.abs(mesh.cell_centers[:, 0]) < 10.) & (np.abs(mesh.cell_centers[:, 1]) < 10.)
>>> phi[k] = 1.

Before constructing the stencil gradient operator, we must define
the boundary conditions; zero Neumann for our example. Even though
we are only computing the difference along x, we define boundary
conditions for all boundary faces. Once the
operator is created, it is applied as a matrix-vector product.

>>> mesh.set_cell_gradient_BC(['neumann', 'neumann'])
>>> Gx = mesh.stencil_cell_gradient_x
>>> diff_phi_x = Gx @ phi

Now we plot the original scalar, and the differencing taken along the
x axes.

>>> fig = plt.figure(figsize=(13, 5))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_image(phi, ax=ax1)
>>> ax1.set_title("Scalar at cell centers", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> v = np.r_[diff_phi_x, np.zeros(mesh.nFy)]  # Define vector for plotting fun
>>> mesh.plot_image(v, ax=ax2, v_type="Fx")
>>> ax2.set_yticks([])
>>> ax2.set_ylabel("")
>>> ax2.set_title("Difference (x-axis)", fontsize=14)
>>> plt.show()

The x-component cell gradient stencil is a sparse differencing matrix
that maps from cell centers to x-faces. To demonstrate this, we construct
a small 2D mesh. We then show the ordering of the elements
and a spy plot.

>>> mesh = TensorMesh([[(1, 3)], [(1, 4)]])
>>> mesh.set_cell_gradient_BC('neumann')

>>> fig = plt.figure(figsize=(12, 8))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_grid(ax=ax1)
>>> ax1.set_title("Mapping of Stencil", fontsize=14, pad=15)
>>> ax1.plot(mesh.cell_centers[:, 0], mesh.cell_centers[:, 1], "ro", markersize=8)
>>> for ii, loc in zip(range(mesh.nC), mesh.cell_centers):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii), color="r")
>>> ax1.plot(mesh.faces_x[:, 0], mesh.faces_x[:, 1], "g>", markersize=8)
>>> for ii, loc in zip(range(mesh.nFx), mesh.faces_x):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii), color="g")
>>> ax1.set_xticks([])
>>> ax1.set_yticks([])
>>> ax1.spines['bottom'].set_color('white')
>>> ax1.spines['top'].set_color('white')
>>> ax1.spines['left'].set_color('white')
>>> ax1.spines['right'].set_color('white')
>>> ax1.set_xlabel('X', fontsize=16, labelpad=-5)
>>> ax1.set_ylabel('Y', fontsize=16, labelpad=-15)
>>> ax1.legend(
...     ['Mesh', r'$\mathbf{\phi}$ (centers)', r'$\mathbf{Gx^* \phi}$ (x-faces)'],
...     loc='upper right', fontsize=14
... )
>>> ax2 = fig.add_subplot(122)
>>> ax2.spy(mesh.stencil_cell_gradient_x)
>>> ax2.set_title("Spy Plot", fontsize=14, pad=5)
>>> ax2.set_ylabel("X-Face Index", fontsize=12)
>>> ax2.set_xlabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.stencil_cell_gradient_y (discretize/operators/differential_operators.py, line 1183)]
signature: def stencil_cell_gradient_y(self):

Differencing operator along y-direction (cell centers to y-faces).

This property constructs a differencing operator along the x-axis
that acts on cell centered quantities; i.e. the stencil for the
y-component of the cell gradient. The operator computes the
differences between the values at adjacent cell centers along the
y-direction, and places the result on the y-faces. The operator is a sparse
matrix :math:`\mathbf{G_y}` that can be applied as a matrix-vector
product to a cell centered quantity :math:`\boldsymbol{\phi}`, i.e.::

    diff_phi_y = Gy @ phi

By default, the operator assumes zero-Neumann boundary conditions
on the scalar quantity. Before calling **stencil_cell_gradient_y** however,
the user can set a mix of zero Dirichlet and zero Neumann boundary
conditions using :py:attr:`~discretize.operators.DiffOperators.set_cell_gradient_BC`.
When **stencil_cell_gradient_y** is called, the boundary conditions are
enforced for the differencing operator.

Returns
-------
(n_faces_y, n_cells) scipy.sparse.csr_matrix
    The stencil for the y-component of the cell gradient

Examples
--------
Below, we demonstrate how to set boundary conditions for the
y-component cell gradient stencil, construct the operator and apply it
to a discrete scalar quantity. The mapping of the operator and
its sparsity is also illustrated. Our example is carried out on a 2D
mesh but it can be done equivalently for a 3D mesh.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

We then construct a mesh and define a scalar function at cell
centers. In this case, the scalar represents some block within
a homogeneous medium.

Create a uniform grid

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], "CC")

Create a discrete scalar at cell centers

>>> centers = mesh.cell_centers
>>> phi = np.zeros(mesh.nC)
>>> k = (np.abs(mesh.cell_centers[:, 0]) < 10.) & (np.abs(mesh.cell_centers[:, 1]) < 10.)
>>> phi[k] = 1.

Before constructing the operator, we must define
the boundary conditions; zero Neumann for our example. Even though
we are only computing the difference along y, we define boundary
conditions for all boundary faces. Once the
operator is created, it is applied as a matrix-vector product.

>>> mesh.set_cell_gradient_BC(['neumann', 'neumann'])
>>> Gy = mesh.stencil_cell_gradient_y
>>> diff_phi_y = Gy @ phi

Now we plot the original scalar, and the differencing taken along the
y-axis.

>>> fig = plt.figure(figsize=(13, 5))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_image(phi, ax=ax1)
>>> ax1.set_title("Scalar at cell centers", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> v = np.r_[np.zeros(mesh.nFx), diff_phi_y]  # Define vector for plotting fun
>>> mesh.plot_image(v, ax=ax2, v_type="Fy")
>>> ax2.set_yticks([])
>>> ax2.set_ylabel("")
>>> ax2.set_title("Difference (y-axis)", fontsize=14)
>>> plt.show()

The y-component cell gradient stencil is a sparse differencing matrix
that maps from cell centers to y-faces. To demonstrate this, we construct
a small 2D mesh. We then show the ordering of the elements
and a spy plot.

>>> mesh = TensorMesh([[(1, 3)], [(1, 4)]])
>>> mesh.set_cell_gradient_BC('neumann')
>>> fig = plt.figure(figsize=(12, 8))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_grid(ax=ax1)
>>> ax1.set_title("Mapping of Stencil", fontsize=14, pad=15)
>>> ax1.plot(mesh.cell_centers[:, 0], mesh.cell_centers[:, 1], "ro", markersize=8)
>>> for ii, loc in zip(range(mesh.nC), mesh.cell_centers):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii), color="r")
>>> ax1.plot(mesh.faces_y[:, 0], mesh.faces_y[:, 1], "g^", markersize=8)
>>> for ii, loc in zip(range(mesh.nFy), mesh.faces_y):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii + mesh.nFx), color="g")
>>> ax1.set_xticks([])
>>> ax1.set_yticks([])
>>> ax1.spines['bottom'].set_color('white')
>>> ax1.spines['top'].set_color('white')
>>> ax1.spines['left'].set_color('white')
>>> ax1.spines['right'].set_color('white')
>>> ax1.set_xlabel('X', fontsize=16, labelpad=-5)
>>> ax1.set_ylabel('Y', fontsize=16, labelpad=-15)
>>> ax1.legend(
...     ['Mesh', r'$\mathbf{\phi}$ (centers)', r'$\mathbf{Gy^* \phi}$ (y-faces)'],
...     loc='upper right', fontsize=14
... )
>>> ax2 = fig.add_subplot(122)
>>> ax2.spy(mesh.stencil_cell_gradient_y)
>>> ax2.set_title("Spy Plot", fontsize=14, pad=5)
>>> ax2.set_ylabel("Y-Face Index", fontsize=12)
>>> ax2.set_xlabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.stencil_cell_gradient_z (discretize/operators/differential_operators.py, line 1311)]
signature: def stencil_cell_gradient_z(self):

Differencing operator along z-direction (cell centers to z-faces).

This property constructs a differencing operator along the z-axis
that acts on cell centered quantities; i.e. the stencil for the
z-component of the cell gradient. The operator computes the
differences between the values at adjacent cell centers along the
z-direction, and places the result on the z-faces. The operator is a sparse
matrix :math:`\mathbf{G_z}` that can be applied as a matrix-vector
product to a cell centered quantity :math:`\boldsymbol{\phi}`, i.e.::

    diff_phi_z = Gz @ phi

By default, the operator assumes zero-Neumann boundary conditions
on the scalar quantity. Before calling **stencil_cell_gradient_z** however,
the user can set a mix of zero Dirichlet and zero Neumann boundary
conditions using :py:attr:`~discretize.operators.DiffOperators.set_cell_gradient_BC`.
When **stencil_cell_gradient_z** is called, the boundary conditions are
enforced for the differencing operator.

Returns
-------
(n_faces_z, n_cells) scipy.sparse.csr_matrix
    The stencil for the z-component of the cell gradient

Examples
--------
Below, we demonstrate how to set boundary conditions for the
z-component cell gradient stencil, construct the operator and apply it
to a discrete scalar quantity. The mapping of the operator and
its sparsity is also illustrated.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

We then construct a mesh and define a scalar function at cell
centers. In this case, the scalar represents some block within
a homogeneous medium.

Create a uniform grid

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h, h], "CCC")

Create a discrete scalar at cell centers

>>> centers = mesh.cell_centers
>>> phi = np.zeros(mesh.nC)
>>> k = (
...     (np.abs(mesh.cell_centers[:, 0]) < 10.) &
...     (np.abs(mesh.cell_centers[:, 1]) < 10.) &
...     (np.abs(mesh.cell_centers[:, 2]) < 10.)
... )
>>> phi[k] = 1.

Before constructing the operator, we must define
the boundary conditions; zero Neumann for our example. Even though
we are only computing the difference along z, we define boundary
conditions for all boundary faces. Once the
operator is created, it is applied as a matrix-vector product.

>>> mesh.set_cell_gradient_BC(['neumann', 'neumann', 'neumann'])
>>> Gz = mesh.stencil_cell_gradient_z
>>> diff_phi_z = Gz @ phi

Now we plot the original scalar, and the differencing taken along the
z-axis for a slice at y = 0.

>>> fig = plt.figure(figsize=(13, 5))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_slice(phi, ax=ax1, normal='Y', slice_loc=0)
>>> ax1.set_title("Scalar at cell centers", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> v = np.r_[np.zeros(mesh.nFx+mesh.nFy), diff_phi_z]  # Define vector for plotting fun
>>> mesh.plot_slice(v, ax=ax2, v_type='Fz', normal='Y', slice_loc=0)
>>> ax2.set_title("Difference (z-axis)", fontsize=14)
>>> plt.show()

The z-component cell gradient stencil is a sparse differencing matrix
that maps from cell centers to z-faces. To demonstrate this, we provide
a spy plot

>>> fig = plt.figure(figsize=(9, 9))
>>> ax1 = fig.add_subplot(111)
>>> ax1.spy(mesh.stencil_cell_gradient_z, ms=1)
>>> ax1.set_title("Spy Plot", fontsize=16, pad=5)
>>> ax1.set_xlabel("Cell Index", fontsize=12)
>>> ax1.set_ylabel("Z-Face Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.cell_gradient (discretize/operators/differential_operators.py, line 1446)]
signature: def cell_gradient(self):

Cell gradient operator (cell centers to faces).

This property constructs the 2nd order numerical gradient operator
that maps from cell centers to faces. The operator is a sparse matrix
:math:`\mathbf{G_c}` that can be applied as a matrix-vector product
to a discrete scalar quantity :math:`\boldsymbol{\phi}` that lives
at the cell centers; i.e.::

    grad_phi = Gc @ phi

By default, the operator assumes zero-Neumann boundary conditions
on the scalar quantity. Before calling **cell_gradient** however,
the user can set a mix of zero Dirichlet and zero Neumann boundary
conditions using :py:attr:`~discretize.operators.DiffOperators.set_cell_gradient_BC`.
When **cell_gradient** is called, the boundary conditions are
enforced for the gradient operator. Once constructed, the operator is
stored as a property of the mesh. *See notes*.

This operator is defined mostly as a helper property, and is not necessarily
recommended to use when solving PDE's.

Returns
-------
(n_faces, n_cells) scipy.sparse.csr_matrix
    The numerical gradient operator from cell centers to faces


Notes
-----
In continuous space, the gradient operator is defined as:

.. math::
    \vec{u} = \nabla \phi = \frac{\partial \phi}{\partial x}\hat{x}
    + \frac{\partial \phi}{\partial y}\hat{y}
    + \frac{\partial \phi}{\partial z}\hat{z}

Where :math:`\boldsymbol{\phi}` is the discrete representation of the continuous variable
:math:`\phi` at cell centers and :math:`\mathbf{u}` is the discrete
representation of :math:`\vec{u}` on the faces, **cell_gradient** constructs a
discrete linear operator :math:`\mathbf{G_c}` such that:

.. math::
    \mathbf{u} = \mathbf{G_c} \, \boldsymbol{\phi}

Second order ghost points are used to enforce boundary conditions and map
appropriately to boundary faces. Along each axes direction, we are
effectively computing the derivative by taking the difference between the
values at adjacent cell centers and dividing by their distance.

Examples
--------
Below, we demonstrate how to set boundary conditions for the cell gradient
operator, construct the cell gradient operator and apply it to a discrete
scalar quantity. The mapping of the operator and its sparsity is also
illustrated. Our example is carried out on a 2D mesh but it can
be done equivalently for a 3D mesh.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

We then construct a mesh and define a scalar function at cell
centers which is zero on the boundaries (zero Dirichlet).

Create a uniform grid

>>> h = np.ones(20)
>>> mesh = TensorMesh([h, h], "CC")

Create a discrete scalar on nodes

>>> centers = mesh.cell_centers
>>> phi = np.exp(-(centers[:, 0] ** 2 + centers[:, 1] ** 2) / 4 ** 2)

Once the operator is created, the gradient is performed as a
matrix-vector product.

Construct the gradient operator and apply to vector

>>> Gc = mesh.cell_gradient
>>> grad_phi = Gc @ phi

Plot the results

>>> fig = plt.figure(figsize=(13, 6))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_image(phi, ax=ax1)
>>> ax1.set_title("Scalar at cell centers", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_image(
...     grad_phi, ax=ax2, v_type="F", view="vec",
...     stream_opts={"color": "w", "density": 1.0}
... )
>>> ax2.set_yticks([])
>>> ax2.set_ylabel("")
>>> ax2.set_title("Gradient at faces", fontsize=14)
>>> plt.show()

The cell gradient operator is a sparse matrix that maps
from cell centers to faces. To demonstrate this, we construct
a small 2D mesh. We then show the ordering of the elements in
the original discrete quantity :math:`\boldsymbol{\phi}` and its
discrete gradient as well as a spy plot.

>>> mesh = TensorMesh([[(1, 3)], [(1, 6)]])
>>> mesh.set_cell_gradient_BC('dirichlet')
>>> fig = plt.figure(figsize=(12, 10))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_grid(ax=ax1)
>>> ax1.set_title("Mapping of Gradient Operator", fontsize=14, pad=15)
>>> ax1.plot(mesh.cell_centers[:, 0], mesh.cell_centers[:, 1], "ro", markersize=8)
>>> for ii, loc in zip(range(mesh.nC), mesh.cell_centers):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii), color="r")
>>> ax1.plot(mesh.faces_x[:, 0], mesh.faces_x[:, 1], "g^", markersize=8)
>>> for ii, loc in zip(range(mesh.nFx), mesh.faces_x):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii), color="g")
>>> ax1.plot(mesh.faces_y[:, 0], mesh.faces_y[:, 1], "g>", markersize=8)
>>> for ii, loc in zip(range(mesh.nFy), mesh.faces_y):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format((ii + mesh.nFx)), color="g")
>>> ax1.set_xticks([])
>>> ax1.set_yticks([])
>>> ax1.spines['bottom'].set_color('white')
>>> ax1.spines['top'].set_color('white')
>>> ax1.spines['left'].set_color('white')
>>> ax1.spines['right'].set_color('white')
>>> ax1.set_xlabel('X', fontsize=16, labelpad=-5)
>>> ax1.set_ylabel('Y', fontsize=16, labelpad=-15)
>>> ax1.legend(
...     ['Mesh', r'$\mathbf{\phi}$ (centers)', r'$\mathbf{u}$ (faces)'],
...     loc='upper right', fontsize=14
... )
>>> ax2 = fig.add_subplot(122)
>>> ax2.spy(mesh.cell_gradient)
>>> ax2.set_title("Spy Plot", fontsize=14, pad=5)
>>> ax2.set_ylabel("Face Index", fontsize=12)
>>> ax2.set_xlabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.cell_gradient_weak_form_robin (discretize/operators/differential_operators.py, line 1597)]
signature: def cell_gradient_weak_form_robin(self, alpha=0.0, beta=1.0, gamma=0.0):

Create Robin conditions pieces for weak form of the cell gradient operator (cell centers to faces).

This method returns the pieces required to impose Robin boundary conditions
for the discrete weak form gradient operator that maps from cell centers to faces.
These pieces are needed when constructing the discrete representation
of the inner product :math:`\langle \vec{u} , \nabla \phi \rangle`
according to the finite volume method.

Where general boundary conditions are defined on :math:`\phi`
according to the Robin condition:

.. math::
    \alpha \phi + \beta \frac{\partial \phi}{\partial n} = \gamma

the user supplies values for :math:`\alpha`, :math:`\beta` and :math:`\gamma`
for all boundary faces. **cell_gradient_weak_form_robin** returns the matrix
:math:`\mathbf{B}` and vector :math:`\mathbf{b}` required for the discrete
representation of :math:`\langle \vec{u} , \nabla \phi \rangle`.
*See the notes section for a comprehensive description.*

Parameters
----------
alpha : scalar or (n_boundary_faces) array_like
    Defines :math:`\alpha` for Robin boundary condition. Can be defined as a
    scalar or array_like. If array_like, the length of the array must be equal
    to the number of boundary faces.
beta : scalar or (n_boundary_faces) array_like
    Defines :math:`\beta` for Robin boundary condition. Can be defined as a
    scalar or array_like. If array_like, must have the same length as *alpha* .
gamma: scalar or (n_boundary_faces) array_like or (n_boundary_faces, n_rhs) array_like
    Defines :math:`\gamma` for Robin boundary condition. If array like, *gamma*
    can have shape (n_boundary_face,). Can also have shape (n_boundary_faces, n_rhs)
    if multiple systems have the same *alpha* and *beta* parameters.

Returns
-------
B : (n_faces, n_cells) scipy.sparse.csr_matrix
    A sparse matrix dependent on the values of *alpha*, *beta* and *gamma* supplied
b : (n_faces) numpy.ndarray or (n_faces, n_rhs) numpy.ndarray
    A vector dependent on the values of *alpha*, *beta* and *gamma* supplied

Notes
-----
For the gradient of a scalar :math:`\phi`, the weak form is implemented by taking
the inner product with a piecewise-constant test function :math:`\vec{u}` and integrating
over the domain:

.. math::
    \langle \vec{u} , \nabla \phi \rangle \; = \int_\Omega \vec{u} \cdot (\nabla \phi) \, dv

For a discrete representation of :math:`\phi` at cell centers, the gradient operator
maps from cell centers to faces. To implement the boundary conditions in this
case, we must use integration by parts and re-express the inner product as:

.. math::
    \langle \vec{u} , \nabla \phi \rangle \; = - \int_V \phi \, (\nabla \cdot \vec{u} ) \, dV
    + \oint_{\partial \Omega} \phi \hat{n} \cdot \vec{u} \, da

where the Robin condition is applied to :math:`\phi` on the
boundary. The discrete approximation to the above expression is given by:

.. math::
    \langle \vec{u} , \nabla \phi \rangle \; \approx - \boldsymbol{u^T \big ( D^T M_c - B \big ) \phi + u^T b}

where :math:`\mathbf{D}` is the :py:attr:`~discretize.operators.DiffOperators.face_divergence`
and :math:`\mathbf{M_c}` is the cell center inner product matrix
(just a diagonal matrix comprised of the cell volumes).
**cell_gradient_weak_form_robin** returns the matrix :math:`\mathbf{B}`
and vector :math:`\mathbf{b}` based on the parameters *alpha* , *beta*
and *gamma* provided.

Examples
--------
Here we form all of pieces required to construct the discrete representation
of the inner product between :math:`\mathbf{u}` for specified Robin boundary
conditions. We define :math:`\boldsymbol{\phi}` at cell centers and
:math:`\mathbf{u}` on the faces. We begin by creating a small 2D tensor mesh:

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import scipy.sparse as sp

>>> h = np.ones(32)
>>> mesh = TensorMesh([h, h])

We then define `alpha`, `beta`, and `gamma` parameters for a zero Dirichlet
condition on the boundary faces. This corresponds to setting:

>>> alpha = 1.0
>>> beta = 0.0
>>> gamma = 0.0

Next, we construct all of the necessary pieces required to take
the discrete inner product:

>>> B, b = mesh.cell_gradient_weak_form_robin(alpha, beta, gamma)
>>> Mc = sp.diags(mesh.cell_volumes)
>>> Df = mesh.face_divergence

In practice, these pieces are usually re-arranged when used to
solve PDEs with the finite volume method. However, if you wanted
to create a function which computes the discrete inner product for any
:math:`\mathbf{u}` and :math:`\boldsymbol{\phi}`:

[code block removed]

[docstring: discretize.operators.differential_operators.DiffOperators.cell_gradient_BC (discretize/operators/differential_operators.py, line 1734)]
signature: def cell_gradient_BC(self):

Boundary conditions matrix for the cell gradient operator (Deprecated).

[docstring: discretize.operators.differential_operators.DiffOperators.cell_gradient_x (discretize/operators/differential_operators.py, line 1763)]
signature: def cell_gradient_x(self):

X-derivative operator (cell centers to x-faces).

This property constructs an x-derivative operator that acts on
cell centered quantities; i.e. the x-component of the cell gradient operator.
When applied, the x-derivative is mapped to x-faces. The operator is a
sparse matrix :math:`\mathbf{G_x}` that can be applied as a matrix-vector
product to a cell centered quantity :math:`\boldsymbol{\phi}`, i.e.::

    grad_phi_x = Gx @ phi

By default, the operator assumes zero-Neumann boundary conditions
on the scalar quantity. Before calling **cell_gradient_x** however,
the user can set a mix of zero Dirichlet and zero Neumann boundary
conditions using :py:attr:`~discretize.operators.DiffOperators.set_cell_gradient_BC`.
When **cell_gradient_x** is called, the boundary conditions are
enforced for the differencing operator.

Returns
-------
(n_faces_x, n_cells) scipy.sparse.csr_matrix
    X-derivative operator (x-component of the cell gradient)

Examples
--------
Below, we demonstrate how to set boundary conditions for the
x-component cell gradient, construct the operator and apply it
to a discrete scalar quantity. The mapping of the operator and
its sparsity is also illustrated. Our example is carried out on a 2D
mesh but it can be done equivalently for a 3D mesh.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

We then construct a mesh and define a scalar function at cell
centers.

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], "CC")
>>> centers = mesh.cell_centers
>>> phi = np.exp(-(centers[:, 0] ** 2) / 8** 2)

Before constructing the operator, we must define
the boundary conditions; zero Neumann for our example. Even though
we are only computing the derivative along x, we define boundary
conditions for all boundary faces. Once the
operator is created, it is applied as a matrix-vector product.

>>> mesh.set_cell_gradient_BC(['neumann', 'neumann'])
>>> Gx = mesh.stencil_cell_gradient_x
>>> grad_phi_x = Gx @ phi

Now we plot the original scalar, and the x-derivative.

>>> fig = plt.figure(figsize=(13, 5))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_image(phi, ax=ax1)
>>> ax1.set_title("Scalar at cell centers", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> v = np.r_[grad_phi_x, np.zeros(mesh.nFy)]  # Define vector for plotting fun
>>> mesh.plot_image(v, ax=ax2, v_type="Fx")
>>> ax2.set_yticks([])
>>> ax2.set_ylabel("")
>>> ax2.set_title("X-derivative at x-faces", fontsize=14)
>>> plt.show()

The operator is a sparse x-derivative matrix
that maps from cell centers to x-faces. To demonstrate this, we construct
a small 2D mesh. We then show the ordering of the elements
and a spy plot.

>>> mesh = TensorMesh([[(1, 3)], [(1, 4)]])
>>> mesh.set_cell_gradient_BC('neumann')

>>> fig = plt.figure(figsize=(12, 8))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_grid(ax=ax1)
>>> ax1.set_title("Mapping of Operator", fontsize=14, pad=15)
>>> ax1.plot(mesh.cell_centers[:, 0], mesh.cell_centers[:, 1], "ro", markersize=8)
>>> for ii, loc in zip(range(mesh.nC), mesh.cell_centers):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii), color="r")
>>> ax1.plot(mesh.faces_x[:, 0], mesh.faces_x[:, 1], "g>", markersize=8)
>>> for ii, loc in zip(range(mesh.nFx), mesh.faces_x):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii), color="g")
>>> ax1.set_xticks([])
>>> ax1.set_yticks([])
>>> ax1.spines['bottom'].set_color('white')
>>> ax1.spines['top'].set_color('white')
>>> ax1.spines['left'].set_color('white')
>>> ax1.spines['right'].set_color('white')
>>> ax1.set_xlabel('X', fontsize=16, labelpad=-5)
>>> ax1.set_ylabel('Y', fontsize=16, labelpad=-15)
>>> ax1.legend(
...     ['Mesh', r'$\mathbf{\phi}$ (centers)', r'$\mathbf{Gx^* \phi}$ (x-faces)'],
...     loc='upper right', fontsize=14
... )
>>> ax2 = fig.add_subplot(122)
>>> ax2.spy(mesh.cell_gradient_x)
>>> ax2.set_title("Spy Plot", fontsize=14, pad=5)
>>> ax2.set_ylabel("X-Face Index", fontsize=12)
>>> ax2.set_xlabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.cell_gradient_y (discretize/operators/differential_operators.py, line 1879)]
signature: def cell_gradient_y(self):

Y-derivative operator (cell centers to y-faces).

This property constructs a y-derivative operator that acts on
cell centered quantities; i.e. the y-component of the cell gradient operator.
When applied, the y-derivative is mapped to y-faces. The operator is a
sparse matrix :math:`\mathbf{G_y}` that can be applied as a matrix-vector
product to a cell centered quantity :math:`\boldsymbol{\phi}`, i.e.::

    grad_phi_y = Gy @ phi

By default, the operator assumes zero-Neumann boundary conditions
on the scalar quantity. Before calling **cell_gradient_y** however,
the user can set a mix of zero Dirichlet and zero Neumann boundary
conditions using :py:attr:`~discretize.operators.DiffOperators.set_cell_gradient_BC`.
When **cell_gradient_y** is called, the boundary conditions are
enforced for the differencing operator.

Returns
-------
(n_faces_y, n_cells) scipy.sparse.csr_matrix
    Y-derivative operator (y-component of the cell gradient)

Examples
--------
Below, we demonstrate how to set boundary conditions for the
y-component cell gradient, construct the operator and apply it
to a discrete scalar quantity. The mapping of the operator and
its sparsity is also illustrated. Our example is carried out on a 2D
mesh but it can be done equivalently for a 3D mesh.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

We then construct a mesh and define a scalar function at cell
centers.

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], "CC")
>>> centers = mesh.cell_centers
>>> phi = np.exp(-(centers[:, 1] ** 2) / 8** 2)

Before constructing the operator, we must define
the boundary conditions; zero Neumann for our example. Even though
we are only computing the derivative along y, we define boundary
conditions for all boundary faces. Once the
operator is created, it is applied as a matrix-vector product.

>>> mesh.set_cell_gradient_BC(['neumann', 'neumann'])
>>> Gy = mesh.cell_gradient_y
>>> grad_phi_y = Gy @ phi

Now we plot the original scalar is y-derivative.

>>> fig = plt.figure(figsize=(13, 5))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_image(phi, ax=ax1)
>>> ax1.set_title("Scalar at cell centers", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> v = np.r_[np.zeros(mesh.nFx), grad_phi_y]  # Define vector for plotting fun
>>> mesh.plot_image(v, ax=ax2, v_type="Fy")
>>> ax2.set_yticks([])
>>> ax2.set_ylabel("")
>>> ax2.set_title("Y-derivative at y-faces", fontsize=14)
>>> plt.show()

The operator is a sparse y-derivative matrix
that maps from cell centers to y-faces. To demonstrate this, we construct
a small 2D mesh. We then show the ordering of the elements
and a spy plot.

>>> mesh = TensorMesh([[(1, 3)], [(1, 4)]])
>>> mesh.set_cell_gradient_BC('neumann')
>>> fig = plt.figure(figsize=(12, 8))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_grid(ax=ax1)
>>> ax1.set_title("Mapping of Operator", fontsize=14, pad=15)
>>> ax1.plot(mesh.cell_centers[:, 0], mesh.cell_centers[:, 1], "ro", markersize=8)
>>> for ii, loc in zip(range(mesh.nC), mesh.cell_centers):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii), color="r")
>>> ax1.plot(mesh.faces_y[:, 0], mesh.faces_y[:, 1], "g^", markersize=8)
>>> for ii, loc in zip(range(mesh.nFy), mesh.faces_y):
...     ax1.text(loc[0] + 0.05, loc[1] + 0.02, "{0:d}".format(ii + mesh.nFx), color="g")
>>> ax1.set_xticks([])
>>> ax1.set_yticks([])
>>> ax1.spines['bottom'].set_color('white')
>>> ax1.spines['top'].set_color('white')
>>> ax1.spines['left'].set_color('white')
>>> ax1.spines['right'].set_color('white')
>>> ax1.set_xlabel('X', fontsize=16, labelpad=-5)
>>> ax1.set_ylabel('Y', fontsize=16, labelpad=-15)
>>> ax1.legend(
...     ['Mesh', r'$\mathbf{\phi}$ (centers)', r'$\mathbf{Gy^* \phi}$ (y-faces)'],
...     loc='upper right', fontsize=14
... )
>>> ax2 = fig.add_subplot(122)
>>> ax2.spy(mesh.stencil_cell_gradient_y)
>>> ax2.set_title("Spy Plot", fontsize=14, pad=5)
>>> ax2.set_ylabel("Y-Face Index", fontsize=12)
>>> ax2.set_xlabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.cell_gradient_z (discretize/operators/differential_operators.py, line 1996)]
signature: def cell_gradient_z(self):

Z-derivative operator (cell centers to z-faces).

This property constructs an z-derivative operator that acts on
cell centered quantities; i.e. the z-component of the cell gradient operator.
When applied, the z-derivative is mapped to z-faces. The operator is a
sparse matrix :math:`\mathbf{G_z}` that can be applied as a matrix-vector
product to a cell centered quantity :math:`\boldsymbol{\phi}`, i.e.::

    grad_phi_z = Gz @ phi

By default, the operator assumes zero-Neumann boundary conditions
on the scalar quantity. Before calling **cell_gradient_z** however,
the user can set a mix of zero Dirichlet and zero Neumann boundary
conditions using :py:attr:`~discretize.operators.DiffOperators.set_cell_gradient_BC`.
When **cell_gradient_z** is called, the boundary conditions are
enforced for the differencing operator.

Returns
-------
(n_faces_z, n_cells) scipy.sparse.csr_matrix
    Z-derivative operator (z-component of the cell gradient)

Examples
--------
Below, we demonstrate how to set boundary conditions for the
z-component of the cell gradient, construct the operator and apply it
to a discrete scalar quantity. The mapping of the operator and
its sparsity is also illustrated.

We start by importing the necessary packages and modules.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> import matplotlib as mpl

We then construct a mesh and define a scalar function at cell
centers.

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h, h], "CCC")
>>> centers = mesh.cell_centers
>>> phi = np.exp(-(centers[:, 2] ** 2) / 8** 2)

Before constructing the operator, we must define
the boundary conditions; zero Neumann for our example. Even though
we are only computing the derivative along z, we define boundary
conditions for all boundary faces. Once the
operator is created, it is applied as a matrix-vector product.

>>> mesh.set_cell_gradient_BC(['neumann', 'neumann', 'neumann'])
>>> Gz = mesh.cell_gradient_z
>>> grad_phi_z = Gz @ phi

Now we plot the original scalar and the z-derivative for a slice at y = 0.

>>> fig = plt.figure(figsize=(13, 5))
>>> ax1 = fig.add_subplot(121)
>>> mesh.plot_slice(phi, ax=ax1, normal='Y', slice_loc=0)
>>> ax1.set_title("Scalar at cell centers", fontsize=14)
>>> ax2 = fig.add_subplot(122)
>>> v = np.r_[np.zeros(mesh.nFx+mesh.nFy), grad_phi_z]  # Define vector for plotting fun
>>> mesh.plot_slice(v, ax=ax2, v_type='Fz', normal='Y', slice_loc=0)
>>> ax2.set_title("Z-derivative (z-faces)", fontsize=14)
>>> plt.show()

The z-component cell gradient is a sparse derivative matrix
that maps from cell centers to z-faces. To demonstrate this, we provide
a spy plot

>>> fig = plt.figure(figsize=(9, 9))
>>> ax1 = fig.add_subplot(111)
>>> ax1.spy(mesh.cell_gradient_z, ms=1)
>>> ax1.set_title("Spy Plot", fontsize=16, pad=5)
>>> ax1.set_xlabel("Cell Index", fontsize=12)
>>> ax1.set_ylabel("Z-Face Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators._edge_x_curl_stencil (discretize/operators/differential_operators.py, line 2092)]
signature: def _edge_x_curl_stencil(self):

Stencil for the edge curl operator in the x-direction.

[docstring: discretize.operators.differential_operators.DiffOperators._edge_y_curl_stencil (discretize/operators/differential_operators.py, line 2104)]
signature: def _edge_y_curl_stencil(self):

Stencil for the edge curl operator in the y-direction.

[docstring: discretize.operators.differential_operators.DiffOperators._edge_z_curl_stencil (discretize/operators/differential_operators.py, line 2116)]
signature: def _edge_z_curl_stencil(self):

Stencil for the edge curl operator in the z-direction.

[docstring: discretize.operators.differential_operators.DiffOperators._edge_curl_stencil (discretize/operators/differential_operators.py, line 2128)]
signature: def _edge_curl_stencil(self):

Full stencil for the edge curl operator.

[docstring: discretize.operators.differential_operators.DiffOperators.boundary_edge_vector_integral (discretize/operators/differential_operators.py, line 2199)]
signature: def boundary_edge_vector_integral(self):

Integrate a vector function on the boundary.

This matrix represents the boundary surface integral of a vector function
multiplied with a finite volume test function on the mesh.

In 1D and 2D, the operation assumes that the right array contains only a single
component of the vector ``u``. In 3D, however, we must assume that ``u`` will
contain each of the three vector components, and it must be ordered as,
``[edges_1_x, ... ,edge_N_x, edge_1_y, ..., edge_N_y, edge_1_z, ..., edge_N_z]``
, where ``N`` is the number of boundary edges.

Returns
-------
scipy.sparse.csr_matrix
    Sparse matrix of shape (n_edges, n_boundary_edges) for 1D or 2D mesh,
    (n_edges, 3*n_boundary_edges) for a 3D mesh.

Notes
-----
The integral we are representing on the boundary of the mesh is

.. math:: \int_{\Omega} \vec{w} \cdot (\vec{u} \times \hat{n}) \partial \Omega

In discrete form this is:

.. math:: w^T * P @ u_b

where `w` is defined on all edges, and `u_b` is all three components defined on
boundary edges.

[docstring: discretize.operators.differential_operators.DiffOperators.boundary_node_vector_integral (discretize/operators/differential_operators.py, line 2257)]
signature: def boundary_node_vector_integral(self):

Integrate a vector function dotted with the boundary normal.

This matrix represents the boundary surface integral of a vector function
dotted with the boundary normal and multiplied with a scalar finite volume
test function on the mesh.

Returns
-------
(n_nodes, dim * n_boundary_nodes) scipy.sparse.csr_matrix
    Sparse matrix of shape.

Notes
-----
The integral we are representing on the boundary of the mesh is

.. math:: \int_{\Omega} (w \vec{u}) \cdot \hat{n} \partial \Omega

In discrete form this is:

.. math:: w^T * P @ u_b

where `w` is defined on all nodes, and `u_b` is all three components defined on
boundary nodes.

[docstring: discretize.operators.differential_operators.DiffOperators.get_BC_projections (discretize/operators/differential_operators.py, line 2303)]
signature: def get_BC_projections(self, BC, discretization='CC'):

Create the weak form boundary condition projection matrices.

Examples
--------
.. code:: python

    # Neumann in all directions
    BC = 'neumann'

    # 3D, Dirichlet in y Neumann else
    BC = ['neumann', 'dirichlet', 'neumann']

    # 3D, Neumann in x on bottom of domain, Dirichlet else
    BC = [['neumann', 'dirichlet'], 'dirichlet', 'dirichlet']

[docstring: discretize.operators.differential_operators.DiffOperators.get_BC_projections_simple (discretize/operators/differential_operators.py, line 2410)]
signature: def get_BC_projections_simple(self, discretization='CC'):

Create weak form boundary condition projection matrices for mixed boundary condition.

[docstring: discretize.operators.differential_operators.DiffOperators.average_face_x_to_cell (discretize/operators/differential_operators.py, line 2511)]
signature: def average_face_x_to_cell(self):

Averaging operator from x-faces to cell centers (scalar quantities).

This property constructs a 2nd order averaging operator that maps scalar
quantities from x-faces to cell centers. This averaging operator is
used when a discrete scalar quantity defined on x-faces must be
projected to cell centers. Once constructed, the operator is stored
permanently as a property of the mesh. *See notes*.

Returns
-------
(n_cells, n_faces_x) scipy.sparse.csr_matrix
    The scalar averaging operator from x-faces to cell centers

Notes
-----
Let :math:`\boldsymbol{\phi_x}` be a discrete scalar quantity that
lives on x-faces. **average_face_x_to_cell** constructs a discrete
linear operator :math:`\mathbf{A_{xc}}` that projects
:math:`\boldsymbol{\phi_x}` to cell centers, i.e.:

.. math::
    \boldsymbol{\phi_c} = \mathbf{A_{xc}} \, \boldsymbol{\phi_x}

where :math:`\boldsymbol{\phi_c}` approximates the value of the scalar
quantity at cell centers. For each cell, we are simply averaging
the values defined on its x-faces. The operation is implemented as a
matrix vector product, i.e.::

    phi_c = Axc @ phi_x

Examples
--------
Here we compute the values of a scalar function on the x-faces. We then create
an averaging operator to approximate the function at cell centers. We choose
to define a scalar function that is strongly discontinuous in some places to
demonstrate how the averaging operator will smooth out discontinuities.

We start by importing the necessary packages and defining a mesh.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], x0="CC")

Create a scalar variable on x-faces:

>>> phi_x = np.zeros(mesh.nFx)
>>> xy = mesh.faces_x
>>> phi_x[(xy[:, 1] > 0)] = 25.0
>>> phi_x[(xy[:, 1] < -10.0) & (xy[:, 0] > -10.0) & (xy[:, 0] < 10.0)] = 50.0

Next, we construct the averaging operator and apply it to
the discrete scalar quantity to approximate the value at cell centers.

>>> Axc = mesh.average_face_x_to_cell
>>> phi_c = Axc @ phi_x

And plot the results:

>>> fig = plt.figure(figsize=(11, 5))
>>> ax1 = fig.add_subplot(121)
>>> v = np.r_[phi_x, np.zeros(mesh.nFy)]  # create vector for plotting function
>>> mesh.plot_image(v, ax=ax1, v_type="Fx")
>>> ax1.set_title("Variable at x-faces", fontsize=16)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_image(phi_c, ax=ax2, v_type="CC")
>>> ax2.set_title("Averaged to cell centers", fontsize=16)
>>> plt.show()

Below, we show a spy plot illustrating the sparsity and mapping
of the operator

>>> fig = plt.figure(figsize=(9, 9))
>>> ax1 = fig.add_subplot(111)
>>> ax1.spy(Axc, ms=1)
>>> ax1.set_title("X-Face Index", fontsize=12, pad=5)
>>> ax1.set_ylabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.average_face_y_to_cell (discretize/operators/differential_operators.py, line 2604)]
signature: def average_face_y_to_cell(self):

Averaging operator from y-faces to cell centers (scalar quantities).

This property constructs a 2nd order averaging operator that maps scalar
quantities from y-faces to cell centers. This averaging operator is
used when a discrete scalar quantity defined on x-faces must be
projected to cell centers. Once constructed, the operator is stored
permanently as a property of the mesh. *See notes*.

Returns
-------
(n_cells, n_faces_y) scipy.sparse.csr_matrix
    The scalar averaging operator from y-faces to cell centers

Notes
-----
Let :math:`\boldsymbol{\phi_y}` be a discrete scalar quantity that
lives on y-faces. **average_face_y_to_cell** constructs a discrete
linear operator :math:`\mathbf{A_{yc}}` that projects
:math:`\boldsymbol{\phi_y}` to cell centers, i.e.:

.. math::
    \boldsymbol{\phi_c} = \mathbf{A_{yc}} \, \boldsymbol{\phi_y}

where :math:`\boldsymbol{\phi_c}` approximates the value of the scalar
quantity at cell centers. For each cell, we are simply averaging
the values defined on its y-faces. The operation is implemented as a
matrix vector product, i.e.::

    phi_c = Ayc @ phi_y

Examples
--------
Here we compute the values of a scalar function on the y-faces. We then create
an averaging operator to approximate the function at cell centers. We choose
to define a scalar function that is strongly discontinuous in some places to
demonstrate how the averaging operator will smooth out discontinuities.

We start by importing the necessary packages and defining a mesh.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], x0="CC")

Create a scalar variable on y-faces,

>>> phi_y = np.zeros(mesh.nFy)
>>> xy = mesh.faces_y
>>> phi_y[(xy[:, 1] > 0)] = 25.0
>>> phi_y[(xy[:, 1] < -10.0) & (xy[:, 0] > -10.0) & (xy[:, 0] < 10.0)] = 50.0

Next, we construct the averaging operator and apply it to
the discrete scalar quantity to approximate the value at cell centers.

>>> Ayc = mesh.average_face_y_to_cell
>>> phi_c = Ayc @ phi_y

And finally, plot the results:

>>> fig = plt.figure(figsize=(11, 5))
>>> ax1 = fig.add_subplot(121)
>>> v = np.r_[np.zeros(mesh.nFx), phi_y]  # create vector for plotting function
>>> mesh.plot_image(v, ax=ax1, v_type="Fy")
>>> ax1.set_title("Variable at y-faces", fontsize=16)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_image(phi_c, ax=ax2, v_type="CC")
>>> ax2.set_title("Averaged to cell centers", fontsize=16)
>>> plt.show()

Below, we show a spy plot illustrating the sparsity and mapping
of the operator

>>> fig = plt.figure(figsize=(9, 9))
>>> ax1 = fig.add_subplot(111)
>>> ax1.spy(Ayc, ms=1)
>>> ax1.set_title("Y-Face Index", fontsize=12, pad=5)
>>> ax1.set_ylabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.average_face_z_to_cell (discretize/operators/differential_operators.py, line 2697)]
signature: def average_face_z_to_cell(self):

Averaging operator from z-faces to cell centers (scalar quantities).

This property constructs a 2nd order averaging operator that maps scalar
quantities from z-faces to cell centers. This averaging operator is
used when a discrete scalar quantity defined on z-faces must be
projected to cell centers. Once constructed, the operator is stored
permanently as a property of the mesh. *See notes*.

Returns
-------
(n_cells, n_faces_z) scipy.sparse.csr_matrix
    The scalar averaging operator from z-faces to cell centers

Notes
-----
Let :math:`\boldsymbol{\phi_z}` be a discrete scalar quantity that
lives on z-faces. **average_face_z_to_cell** constructs a discrete
linear operator :math:`\mathbf{A_{zc}}` that projects
:math:`\boldsymbol{\phi_z}` to cell centers, i.e.:

.. math::
    \boldsymbol{\phi_c} = \mathbf{A_{zc}} \, \boldsymbol{\phi_z}

where :math:`\boldsymbol{\phi_c}` approximates the value of the scalar
quantity at cell centers. For each cell, we are simply averaging
the values defined on its z-faces. The operation is implemented as a
matrix vector product, i.e.::

    phi_c = Azc @ phi_z

Examples
--------
Here we compute the values of a scalar function on the z-faces. We then create
an averaging operator to approximate the function at cell centers. We choose
to define a scalar function that is strongly discontinuous in some places to
demonstrate how the averaging operator will smooth out discontinuities.

We start by importing the necessary packages and defining a mesh.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt

>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h, h], x0="CCC")

Create a scalar variable on z-faces

>>> phi_z = np.zeros(mesh.nFz)
>>> xyz = mesh.faces_z
>>> phi_z[(xyz[:, 2] > 0)] = 25.0
>>> phi_z[(xyz[:, 2] < -10.0) & (xyz[:, 0] > -10.0) & (xyz[:, 0] < 10.0)] = 50.0

Next, we construct the averaging operator and apply it to
the discrete scalar quantity to approximate the value at cell centers.
We plot the original scalar and its average at cell centers for a
slice at y=0.

>>> Azc = mesh.average_face_z_to_cell
>>> phi_c = Azc @ phi_z

And plot the results:

>>> fig = plt.figure(figsize=(11, 5))
>>> ax1 = fig.add_subplot(121)
>>> v = np.r_[np.zeros(mesh.nFx+mesh.nFy), phi_z]  # create vector for plotting
>>> mesh.plot_slice(v, ax=ax1, normal='Y', slice_loc=0, v_type="Fz")
>>> ax1.set_title("Variable at z-faces", fontsize=16)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_image(phi_c, ax=ax2, normal='Y', slice_loc=0, v_type="CC")
>>> ax2.set_title("Averaged to cell centers", fontsize=16)
>>> plt.show()

Below, we show a spy plot illustrating the sparsity and mapping
of the operator

>>> fig = plt.figure(figsize=(9, 9))
>>> ax1 = fig.add_subplot(111)
>>> ax1.spy(Azc, ms=1)
>>> ax1.set_title("Z-Face Index", fontsize=12, pad=5)
>>> ax1.set_ylabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.average_edge_x_to_cell (discretize/operators/differential_operators.py, line 2927)]
signature: def average_edge_x_to_cell(self):

Averaging operator from x-edges to cell centers (scalar quantities).

This property constructs a 2nd order averaging operator that maps scalar
quantities from x-edges to cell centers. This averaging operator is
used when a discrete scalar quantity defined on x-edges must be
projected to cell centers. Once constructed, the operator is stored
permanently as a property of the mesh. *See notes*.

Returns
-------
(n_cells, n_edges_x) scipy.sparse.csr_matrix
    The scalar averaging operator from x-edges to cell centers

Notes
-----
Let :math:`\boldsymbol{\phi_x}` be a discrete scalar quantity that
lives on x-edges. **average_edge_x_to_cell** constructs a discrete
linear operator :math:`\mathbf{A_{xc}}` that projects
:math:`\boldsymbol{\phi_x}` to cell centers, i.e.:

.. math::
    \boldsymbol{\phi_c} = \mathbf{A_{xc}} \, \boldsymbol{\phi_x}

where :math:`\boldsymbol{\phi_c}` approximates the value of the scalar
quantity at cell centers. For each cell, we are simply averaging
the values defined on its x-edges. The operation is implemented as a
matrix vector product, i.e.::

    phi_c = Axc @ phi_x

Examples
--------
Here we compute the values of a scalar function on the x-edges. We then create
an averaging operator to approximate the function at cell centers. We choose
to define a scalar function that is strongly discontinuous in some places to
demonstrate how the averaging operator will smooth out discontinuities.

We start by importing the necessary packages and defining a mesh.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], x0="CC")

Then we create a scalar variable on x-edges,

>>> phi_x = np.zeros(mesh.nEx)
>>> xy = mesh.edges_x
>>> phi_x[(xy[:, 1] > 0)] = 25.0
>>> phi_x[(xy[:, 1] < -10.0) & (xy[:, 0] > -10.0) & (xy[:, 0] < 10.0)] = 50.0

Next, we construct the averaging operator and apply it to
the discrete scalar quantity to approximate the value at cell centers.

>>> Axc = mesh.average_edge_x_to_cell
>>> phi_c = Axc @ phi_x

And plot the results,

>>> fig = plt.figure(figsize=(11, 5))
>>> ax1 = fig.add_subplot(121)
>>> v = np.r_[phi_x, np.zeros(mesh.nEy)]  # create vector for plotting function
>>> mesh.plot_image(v, ax=ax1, v_type="Ex")
>>> ax1.set_title("Variable at x-edges", fontsize=16)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_image(phi_c, ax=ax2, v_type="CC")
>>> ax2.set_title("Averaged to cell centers", fontsize=16)
>>> plt.show()

Below, we show a spy plot illustrating the sparsity and mapping
of the operator

>>> fig = plt.figure(figsize=(9, 9))
>>> ax1 = fig.add_subplot(111)
>>> ax1.spy(Axc, ms=1)
>>> ax1.set_title("X-Edge Index", fontsize=12, pad=5)
>>> ax1.set_ylabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.average_edge_y_to_cell (discretize/operators/differential_operators.py, line 3020)]
signature: def average_edge_y_to_cell(self):

Averaging operator from y-edges to cell centers (scalar quantities).

This property constructs a 2nd order averaging operator that maps scalar
quantities from y-edges to cell centers. This averaging operator is
used when a discrete scalar quantity defined on y-edges must be
projected to cell centers. Once constructed, the operator is stored
permanently as a property of the mesh. *See notes*.

Returns
-------
(n_cells, n_edges_y) scipy.sparse.csr_matrix
    The scalar averaging operator from y-edges to cell centers

Notes
-----
Let :math:`\boldsymbol{\phi_y}` be a discrete scalar quantity that
lives on y-edges. **average_edge_y_to_cell** constructs a discrete
linear operator :math:`\mathbf{A_{yc}}` that projects
:math:`\boldsymbol{\phi_y}` to cell centers, i.e.:

.. math::
    \boldsymbol{\phi_c} = \mathbf{A_{yc}} \, \boldsymbol{\phi_y}

where :math:`\boldsymbol{\phi_c}` approximates the value of the scalar
quantity at cell centers. For each cell, we are simply averaging
the values defined on its y-edges. The operation is implemented as a
matrix vector product, i.e.::

    phi_c = Ayc @ phi_y

Examples
--------
Here we compute the values of a scalar function on the y-edges. We then create
an averaging operator to approximate the function at cell centers. We choose
to define a scalar function that is strongly discontinuous in some places to
demonstrate how the averaging operator will smooth out discontinuities.

We start by importing the necessary packages and defining a mesh.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h], x0="CC")

Then we create a scalar variable on y-edges,

>>> phi_y = np.zeros(mesh.nEy)
>>> xy = mesh.edges_y
>>> phi_y[(xy[:, 1] > 0)] = 25.0
>>> phi_y[(xy[:, 1] < -10.0) & (xy[:, 0] > -10.0) & (xy[:, 0] < 10.0)] = 50.0

Next, we construct the averaging operator and apply it to
the discrete scalar quantity to approximate the value at cell centers.

>>> Ayc = mesh.average_edge_y_to_cell
>>> phi_c = Ayc @ phi_y

And plot the results,

>>> fig = plt.figure(figsize=(11, 5))
>>> ax1 = fig.add_subplot(121)
>>> v = np.r_[np.zeros(mesh.nEx), phi_y]  # create vector for plotting function
>>> mesh.plot_image(v, ax=ax1, v_type="Ey")
>>> ax1.set_title("Variable at y-edges", fontsize=16)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_image(phi_c, ax=ax2, v_type="CC")
>>> ax2.set_title("Averaged to cell centers", fontsize=16)
>>> plt.show()

Below, we show a spy plot illustrating the sparsity and mapping
of the operator

>>> fig = plt.figure(figsize=(9, 9))
>>> ax1 = fig.add_subplot(111)
>>> ax1.spy(Ayc, ms=1)
>>> ax1.set_title("Y-Edge Index", fontsize=12, pad=5)
>>> ax1.set_ylabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators.average_edge_z_to_cell (discretize/operators/differential_operators.py, line 3113)]
signature: def average_edge_z_to_cell(self):

Averaging operator from z-edges to cell centers (scalar quantities).

This property constructs a 2nd order averaging operator that maps scalar
quantities from z-edges to cell centers. This averaging operator is
used when a discrete scalar quantity defined on z-edges must be
projected to cell centers. Once constructed, the operator is stored
permanently as a property of the mesh. *See notes*.

Returns
-------
(n_cells, n_edges_z) scipy.sparse.csr_matrix
    The scalar averaging operator from z-edges to cell centers

Notes
-----
Let :math:`\boldsymbol{\phi_z}` be a discrete scalar quantity that
lives on z-edges. **average_edge_z_to_cell** constructs a discrete
linear operator :math:`\mathbf{A_{zc}}` that projects
:math:`\boldsymbol{\phi_z}` to cell centers, i.e.:

.. math::
    \boldsymbol{\phi_c} = \mathbf{A_{zc}} \, \boldsymbol{\phi_z}

where :math:`\boldsymbol{\phi_c}` approximates the value of the scalar
quantity at cell centers. For each cell, we are simply averaging
the values defined on its z-edges. The operation is implemented as a
matrix vector product, i.e.::

    phi_c = Azc @ phi_z

Examples
--------
Here we compute the values of a scalar function on the z-edges. We then create
an averaging operator to approximate the function at cell centers. We choose
to define a scalar function that is strongly discontinuous in some places to
demonstrate how the averaging operator will smooth out discontinuities.

We start by importing the necessary packages and defining a mesh.

>>> from discretize import TensorMesh
>>> import numpy as np
>>> import matplotlib.pyplot as plt
>>> h = np.ones(40)
>>> mesh = TensorMesh([h, h, h], x0="CCC")

The we create a scalar variable on z-edges,

>>> phi_z = np.zeros(mesh.nEz)
>>> xyz = mesh.edges_z
>>> phi_z[(xyz[:, 2] > 0)] = 25.0
>>> phi_z[(xyz[:, 2] < -10.0) & (xyz[:, 0] > -10.0) & (xyz[:, 0] < 10.0)] = 50.0

Next, we construct the averaging operator and apply it to
the discrete scalar quantity to approximate the value at cell centers.
We plot the original scalar and its average at cell centers for a
slice at y=0.

>>> Azc = mesh.average_edge_z_to_cell
>>> phi_c = Azc @ phi_z

Plot the results,

>>> fig = plt.figure(figsize=(11, 5))
>>> ax1 = fig.add_subplot(121)
>>> v = np.r_[np.zeros(mesh.nEx+mesh.nEy), phi_z]  # create vector for plotting
>>> mesh.plot_slice(v, ax=ax1, normal='Y', slice_loc=0, v_type="Ez")
>>> ax1.set_title("Variable at z-edges", fontsize=16)
>>> ax2 = fig.add_subplot(122)
>>> mesh.plot_image(phi_c, ax=ax2, normal='Y', slice_loc=0, v_type="CC")
>>> ax2.set_title("Averaged to cell centers", fontsize=16)
>>> plt.show()

Below, we show a spy plot illustrating the sparsity and mapping
of the operator

>>> fig = plt.figure(figsize=(9, 9))
>>> ax1 = fig.add_subplot(111)
>>> ax1.spy(Azc, ms=1)
>>> ax1.set_title("Z-Edge Index", fontsize=12, pad=5)
>>> ax1.set_ylabel("Cell Index", fontsize=12)
>>> plt.show()

[docstring: discretize.operators.differential_operators.DiffOperators._average_node_to_edge_x (discretize/operators/differential_operators.py, line 3256)]
signature: def _average_node_to_edge_x(self):

Averaging operator on cell nodes to x-edges.

[docstring: discretize.operators.differential_operators.DiffOperators._average_node_to_edge_y (discretize/operators/differential_operators.py, line 3271)]
signature: def _average_node_to_edge_y(self):

Averaging operator on cell nodes to y-edges.

[docstring: discretize.operators.differential_operators.DiffOperators._average_node_to_edge_z (discretize/operators/differential_operators.py, line 3286)]
signature: def _average_node_to_edge_z(self):

Averaging operator on cell nodes to z-edges.

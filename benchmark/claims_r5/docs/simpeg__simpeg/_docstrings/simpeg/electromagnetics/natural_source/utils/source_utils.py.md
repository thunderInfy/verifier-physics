# Docstrings from simpeg/electromagnetics/natural_source/utils/source_utils.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.natural_source.utils.source_utils (simpeg/electromagnetics/natural_source/utils/source_utils.py, line 1)]
signature: module simpeg.electromagnetics.natural_source.utils.source_utils

Utility functions for NSEM sources.

[docstring: simpeg.electromagnetics.natural_source.utils.source_utils.primary_e_1d_solution (simpeg/electromagnetics/natural_source/utils/source_utils.py, line 15)]
signature: def primary_e_1d_solution(mesh, sigma_1d, freq, top_bc='dirichlet', bot_bc='robin', skin_depth_factor=3.0):

Compute 1D electric field solution on nodes.

Parameters
----------
mesh : discretize.base.BaseTensorMesh
    A 1d, 2d or 3d tensor mesh or tree mesh.
sigma_1d : array
    1D conductivity model defined along the vertical discretization.
    Conductivities are defined from the bottom cell upwards.
freq : float
    Operating frequency in Hz.
top_bc : string {"dirichlet", "neumann"}
    Use "dirichlet" for a solution where the electric field is equal
    to 1 at the top of the mesh. Use "neumann" to implement a boundary
    condition such that the magnetic field is equal to 1 at the top of
    the mesh.
bot_bc : string {"dirichlet", "robin"}
    Assumes only a downgoing wave at the bottom boundary. Use "dirichlet"
    to set the value directly from the semi-analytic propagator matrix
    solution. Use "robin" to set the boundary condition discretely.
skin_depth_factor : float
    Number of additional skin depths added to the bottom of the 1D mesh
    where the discrete solution is solved.

Returns
-------
numpy.ndarray (n_edges,)
    Total electric field solution on the nodes of the 1D vertical
    discretization.

Notes
-----
For the 1D electric field solution, Maxwell's equations take the form:

.. math::
    \begin{align}
    &\frac{\partial e_x}{\partial z} + i\omega b_y = 0 \\
    &\frac{\partial (\mu^{-1}b_y}{\partial z} + \sigma e_x = 0
    \end{align}

We take the inner product of Faraday's law with a test function $\phi$,
and the inner product of Ampere's law with a test function $\psi$.

.. math::
    \begin{align}
    &\langle \phi , \partial_z e_x \rangle
    + i\omega \langle \phi , b_y \rangle = 0 \\
    &\langle \psi , \partial_z (\mu^{-1}b_y) \rangle
    + \langle \psi, \sigma e \rangle = 0
    \end{align}

We multiply Ampere's law by :math:`i\omega` and integrate by parts. Using
Faraday's law to express the surface integral in terms of the electric field
we obtain:

.. math::
    - i\omega \langle \partial_z \psi , \mu^{-1}b_y \rangle
    - \int_{\partial \Omega }\psi \mu^{-1} \partial_z \, e_x \, da
    + i\omega \langle \psi, \sigma e_x \rangle = 0

In discrete form, we obtain the following equations:

.. math::
    \begin{align}
    & \boldsymbol{\phi}^T \mathbf{M_f G_n e}
    = - i\omega \phi^T \mathbf{M_f b} \\
    &-i \omega \boldsymbol{\psi}^T \mathbf{G_n^T M_{\frac{1}{\mu}} b}
    + i \omega \boldsymbol{\psi}^T \mathbf{M_\sigma e}
    - \boldsymbol{\psi}^T (\mathbf{B \, e + q}) = 0
    \end{align}

Combining these equations, we obtain the following linear system for
computing the electric fields on mesh nodes:

.. math::
    \big [ \mathbf{G_n^T M_{\frac{1}{\mu}} G_n}
    + i \omega \mathbf{M_\sigma - B }\big ] \mathbf{e}
    = \mathbf{q}

where matrix :math:`\mathbf{B}` and vector :math:`\mathbf{q}` are used to
impose boundary conditions.

[docstring: simpeg.electromagnetics.natural_source.utils.source_utils.primary_h_1d_solution (simpeg/electromagnetics/natural_source/utils/source_utils.py, line 178)]
signature: def primary_h_1d_solution(mesh, sigma_1d, freq, top_bc='dirichlet', bot_bc='robin', skin_depth_factor=3.0):

Compute 1D magnetic field solution on nodes.

Parameters
----------
mesh : discretize.base.BaseTensorMesh
    A 1d, 2d or 3d tensor mesh or tree mesh.
sigma_1d : array
    1D conductivity model defined along the vertical discretization.
    Conductivities are defined from the bottom cell upwards.
freq : float
    Operating frequency in Hz.
top_bc : string {"dirichlet", "neumann"}
    Use "dirichlet" for a solution where the magnetic field is equal
    to 1 at the top of the mesh. Use "neumann" to implement a boundary
    condition such that the electric field is equal to 1 at the top of
    the mesh.
bot_bc : string {"dirichlet", "robin"}
    Assumes only a downgoing wave at the bottom boundary. Use "dirichlet"
    to set the value directly from the semi-analytic propagator matrix
    solution. Use "robin" to set the boundary condition discretely.
skin_depth_factor : float
    Number of additional skin depths added to the bottom of the 1D mesh
    where the discrete solution is solved.

Returns
-------
numpy.ndarray (n_edges,)
    Total magnetic field solution on the nodes of the 1D vertical
    discretization.

Notes
-----
For the 1D magnetic field solution, Maxwell's equations take the form:

.. math::
    \begin{align}
    &\frac{\partial (\rho j_y)}{\partial z} - i\omega \mu h_x = 0 \\
    &\frac{\partial h_x}{\partial z} - j_y = 0
    \end{align}

We take the inner product of Faraday's law with a test function $\phi$,
and the inner product of Ampere's law with a test function $\psi$.

.. math::
    \begin{align}
    &\langle \phi , \partial_z (\rho j_y) \rangle
    - i\omega \langle \phi , \mu h_x \rangle = 0 \\
    &\langle \psi , \partial_z h_x \rangle
    - \langle \psi, j_y \rangle = 0
    \end{align}

We integrate Ampere's law by parts, the use Faraday's law to represent the
surface integral in terms of the magnetic field:

.. math::
    -\langle \partial_z \phi , \rho \, j_y \rangle
    + \int_{\partial \Omega} \, \phi \rho \partial_z h_x \, da
    - i\omega \langle \phi , \mu h_x \rangle = 0

In discrete form, we obtain the following equations:

.. math::
    \begin{align}
    & \mathbf{\phi^T G_n^T \, M_\rho \, j}
    + i\omega \phi^T \mathbf{M_\mu \, h}
    - \phi^T (\mathbf{B \, h + q}) = 0 \\
    & \mathbf{\psi^T M_f G_n \, h} = \mathbf{\psi^T M_f j}
    \end{align}

Combining these equations, we obtain the following linear system for
computing the electric fields on mesh nodes:

.. math::
    \big [ \mathbf{G_n^T M_\rho G_n}
    + i \omega\mathbf{M_\mu}
    - \mathbf{B} \big ] \mathbf{h}
    = \mathbf{q}

where matrix :math:`\mathbf{B}` and vector :math:`\mathbf{q}` are used to
impose boundary conditions.

[docstring: simpeg.electromagnetics.natural_source.utils.source_utils.project_1d_fields_to_mesh_edges (simpeg/electromagnetics/natural_source/utils/source_utils.py, line 340)]
signature: def project_1d_fields_to_mesh_edges(mesh, u_1d):

Project 1D nodal field solution to edges of a mesh.

Parameters
----------
mesh : discretize.base.BaseTensorMesh
    A 1d, 2d or 3d tensor mesh or tree mesh.
u_1d : np.ndarray
    1D field solution along the vertical discretization of the input mesh.

Returns
-------
numpy.ndarray (n_edges, n_polarization)
    Fields on the edges of the mesh for each polarization.

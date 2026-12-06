# Docstrings from tutorials/operators/2_differential.py (Python; signature line and docstring only, code bodies not shown)

[docstring: tutorials.operators.2_differential (tutorials/operators/2_differential.py, line 1)]
signature: module tutorials.operators.2_differential

Differential Operators
======================

For discretized quantities living on a mesh, sparse matricies can be used to
approximate the following differential operators:

    - gradient: :math:`\nabla \phi`
    - divergence: :math:`\nabla \cdot \mathbf{v}`
    - curl: :math:`\nabla \times \mathbf{v}`
    - scalar Laplacian: :math:`\Delta \mathbf{v}`

Numerical differential operators exist for 1D, 2D and 3D meshes. For each mesh
class (*Tensor mesh*, *Tree mesh*, *Curvilinear mesh*), the set of numerical
differential operators are properties that are only constructed when called.

Here we demonstrate:

    - How to construct and apply numerical differential operators
    - Mapping and dimensions
    - Applications for the transpose

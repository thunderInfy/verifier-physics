# Docstrings from discretize/operators/inner_products.py (Python; signature line and docstring only, code bodies not shown)

[docstring: discretize.operators.inner_products (discretize/operators/inner_products.py, line 1)]
signature: module discretize.operators.inner_products

Construct inner product operators for tensor like meshes.

[docstring: discretize.operators.inner_products.InnerProducts (discretize/operators/inner_products.py, line 23)]
signature: class InnerProducts(BaseMesh):

Class for constructing inner product matrices.

``InnerProducts`` is a mixin class for constructing inner product matrices,
their inverses and their derivatives with respect to model parameters.
The ``InnerProducts`` class is inherited by all ``discretize`` mesh classes.
In practice, we don't create instances of the ``InnerProducts`` class in
order to construct inner product matrices, their inverses or their derivatives.
These quantities are instead constructed from instances of ``discretize``
meshes using the appropriate method.

[docstring: discretize.operators.inner_products.InnerProducts._getInnerProduct (discretize/operators/inner_products.py, line 147)]
signature: def _getInnerProduct(self, projection_type, model=None, invert_model=False, invert_matrix=False, do_fast=True, **kwargs):

Get the inner product matrix.

Parameters
----------
str : projection_type
    'F' for faces 'E' for edges
numpy.ndarray : model
    material property (tensor properties are possible) at each cell center (nC, (1, 3, or 6))
bool : invert_model
    inverts the material property
bool : invert_matrix
    inverts the matrix
bool : do_fast
    do a faster implementation if available.

Returns
-------
scipy.sparse.csr_matrix
    M, the inner product matrix (nE, nE)

[docstring: discretize.operators.inner_products.InnerProducts._getInnerProductProjectionMatrices (discretize/operators/inner_products.py, line 221)]
signature: def _getInnerProductProjectionMatrices(self, projection_type, tensorType):

Get the inner product projection matrices.

Parameters
----------
projection_type : str
    'F' for faces 'E' for edges
tensorType : TensorType
    type of the tensor: TensorType(mesh, sigma)

Returns
-------
scipy.sparse.csr_matrix

[docstring: discretize.operators.inner_products.InnerProducts._getInnerProductDeriv (discretize/operators/inner_products.py, line 405)]
signature: def _getInnerProductDeriv(self, model, projection_type, do_fast=True, invert_model=False, invert_matrix=False):

Get the inner product projection derivative function.

Parameters
----------
model : numpy.ndarray
    material property (tensor properties are possible) at each cell center (nC, (1, 3, or 6))
projection_type : str
    'F' for faces 'E' for edges
do_fast : bool
    do a faster implementation if available.
invert_model : bool
    inverts the material property
invert_matrix : bool
    inverts the matrix

Returns
-------
callable
    dMdm, the derivative of the inner product matrix (nE, nC*nA)

[docstring: discretize.operators.inner_products.InnerProducts._getInnerProductDerivFunction (discretize/operators/inner_products.py, line 459)]
signature: def _getInnerProductDerivFunction(self, tensorType, P, projection_type, v):

Get the inner product projection derivative function depending on the tensor type.

Parameters
----------
model : numpy.ndarray
    material property (tensor properties are possible) at each cell center (nC, (1, 3, or 6))
v : numpy.ndarray
    vector to multiply (required in the general implementation)
P : list
    list of projection matrices
projection_type : str
    'F' for faces 'E' for edges

Returns
-------
scipy.sparse.csr_matrix
    dMdm, the derivative of the inner product matrix (n, nC*nA)

[docstring: discretize.operators.inner_products.InnerProducts._getFacePx (discretize/operators/inner_products.py, line 586)]
signature: def _getFacePx(M):

Return a function for creating face projection matrices in 1D.

[docstring: discretize.operators.inner_products.InnerProducts._getFacePxx (discretize/operators/inner_products.py, line 599)]
signature: def _getFacePxx(M):

Return a function for creating face projection matrices in 2D.

[docstring: discretize.operators.inner_products.InnerProducts._getFacePxxx (discretize/operators/inner_products.py, line 671)]
signature: def _getFacePxxx(M):

Return a function for creating face projection matrices in 3D.

Mats takes you from faces a subset of all faces on only the
faces that you ask for.

These are centered around a single nodes.

[docstring: discretize.operators.inner_products.InnerProducts._getEdgePx (discretize/operators/inner_products.py, line 740)]
signature: def _getEdgePx(M):

Return a function for creating edge projection matrices in 1D.

[docstring: discretize.operators.inner_products.InnerProducts._getEdgePxx (discretize/operators/inner_products.py, line 750)]
signature: def _getEdgePxx(M):

Return a function for creating edge projection matrices in 2D.

[docstring: discretize.operators.inner_products.InnerProducts._getEdgePxxx (discretize/operators/inner_products.py, line 792)]
signature: def _getEdgePxxx(M):

Return a function for creating edge projection matrices in 3D.

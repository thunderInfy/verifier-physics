# Docstrings from pygimli/solver/utils.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.solver.utils (pygimli/solver/utils.py, line 1)]
signature: module pygimli.solver.utils

Utility functions for the FE/FV solver.

[docstring: pygimli.solver.utils.createAnisotropyMatrix (pygimli/solver/utils.py, line 9)]
signature: def createAnisotropyMatrix(lon, trans, theta):

Create anisotropy matrix with desired properties.

Anisotropy tensor from longitudinal value lon,
transverse value trans and the angle theta of the symmetry axis relative to the vertical after  cite:WieseGreZho2015
https://www.researchgate.net/publication/249866312_Explicit_expressions_for_the_Frechet_derivatives_in_3D_anisotropic_resistivity_inversion

TODO
----
    * 3D

[docstring: pygimli.solver.utils.createConstitutiveMatrix (pygimli/solver/utils.py, line 50)]
signature: def createConstitutiveMatrix(lam=None, mu=None, E=None, nu=None, dim=2, voigtNotation=False):

Create constitutive matrix for 2 or 3D isotropic media.

Either give lam and mu or E and nu.

TODO
----
    * dim == 1
    * Tests
    * Examples
    * comparison Voigts/Kelvin notation

Parameters
----------
lam: float [None]
    1. Lame' constant
mu: float [None]
    2. Lame' constant = G = Schubmodul
E: float [None]
    Young's Modulus
nu: float [None]
    Poisson's ratio
voigtNotation: bool [False]
    Return in Voigt's notation instead of Kelvin's notation [default].

Returns
-------
C: mat
    Either 3x3 or 6x6 matrix depending on the dimension

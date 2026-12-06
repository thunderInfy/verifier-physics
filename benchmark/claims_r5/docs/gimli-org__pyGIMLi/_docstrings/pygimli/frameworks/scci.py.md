# Docstrings from pygimli/frameworks/scci.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.frameworks.scci (pygimli/frameworks/scci.py, line 1)]
signature: module pygimli.frameworks.scci

Framework for structural coupled cooperative inversion (SCCI).

Cooperative of several geophysical methods by structural coupling of
model roughnesses. The methodology goes back to the following papers:

* Günther & Rücker (2006): https://doi.org/10.4133/1.2923578
* Günther et al. (2010): https://doi.org/10.4133/1.3445447
* Hellman et al. (2017): http://dx.doi.org/10.1016/j.jappgeo.2017.06.008
* Ronczka et al. (2017): http://dx.doi.org/10.5194/se-8-671-2017

and was reimplemented in the project
COMET - COupled Magnetic resonance Electrical resistivity Tomography
by Nico Skibbe et al. (2020), and applied in the papers

* Skibbe et al. (2018): http://dx.doi.org/10.1190/geo2018-0046.1
* Skibbe et al. (2020): http://dx.doi.org/10.1190/geo2019-0484.1
* Skibbe et al. (2021): http://dx.doi.org/10.1190/geo2020-0593.1

It uses managers holding data and inversion instances.

[docstring: pygimli.frameworks.scci.SCCI (pygimli/frameworks/scci.py, line 26)]
signature: class SCCI(object):

Structurally coupled cooperative inversion class.

[docstring: pygimli.frameworks.scci.SCCI.__init__ (pygimli/frameworks/scci.py, line 29)]
signature: def __init__(self, managers=[], **kwargs):

Structurally coupled cooperative inversion framework.

[docstring: pygimli.frameworks.scci.SCCI.setCouplingPara (pygimli/frameworks/scci.py, line 49)]
signature: def setCouplingPara(self, a=0.1, b=0.1, c=1.0, cmin=None, cmax=1.0):

Set coupling parameter.

[docstring: pygimli.frameworks.scci.SCCI.invs (pygimli/frameworks/scci.py, line 58)]
signature: def invs(self):

Return inversions.

[docstring: pygimli.frameworks.scci.SCCI.fops (pygimli/frameworks/scci.py, line 63)]
signature: def fops(self):

Return forward operators.

[docstring: pygimli.frameworks.scci.SCCI.npara (pygimli/frameworks/scci.py, line 68)]
signature: def npara(self):

Number of total model parameters.

[docstring: pygimli.frameworks.scci.SCCI.nparas (pygimli/frameworks/scci.py, line 76)]
signature: def nparas(self):

Return model parameters for the individual methods.

[docstring: pygimli.frameworks.scci.SCCI.roughnesses (pygimli/frameworks/scci.py, line 82)]
signature: def roughnesses(self):

Return roughness vectors from individual models.

[docstring: pygimli.frameworks.scci.SCCI.singleCWeights (pygimli/frameworks/scci.py, line 101)]
signature: def singleCWeights(self):

Constraint weight vectors of the individual models.

[docstring: pygimli.frameworks.scci.SCCI.updateConstraintWeights (pygimli/frameworks/scci.py, line 113)]
signature: def updateConstraintWeights(self):

Set new constraint weights based on the model roughnesses.

[docstring: pygimli.frameworks.scci.SCCI.run (pygimli/frameworks/scci.py, line 156)]
signature: def run(self, save=False, **kwargs):

Run coupled inversion.

[docstring: pygimli.frameworks.scci.SCCI._gather (pygimli/frameworks/scci.py, line 182)]
signature: def _gather(self, attribute, raise_error=False, default=None):

Gather variables from underlying managers for convenience.

[docstring: pygimli.frameworks.scci.SCCI._gather_from_cpp (pygimli/frameworks/scci.py, line 197)]
signature: def _gather_from_cpp(self, call, raise_error=False, default=None):

Gather variables from given callable from underlying managers.

[docstring: pygimli.frameworks.scci.roughness2CWeight (pygimli/frameworks/scci.py, line 222)]
signature: def roughness2CWeight(vec, a=0.1, b=0.1, c=1.0, Max=1.0, Min=0.2):

Structural constraint weight as function of roughness.

See Günther et al. (2010, SAGEEP extended abstract) (case a>0) for details.

[docstring: pygimli.frameworks.scci.getNormalizedRoughness (pygimli/frameworks/scci.py, line 236)]
signature: def getNormalizedRoughness(mesh, model, trans='log', tmin=None, tmax=None):

Return normalized roughness of the model given mesh and transformation.

The roughness is defined on each cell boundary with connection to another
cell (so not for cells at the boundary of the mesh), so the number of
values is not number of nodes nor number of cells or boundaries and
strongly depends on the mesh.

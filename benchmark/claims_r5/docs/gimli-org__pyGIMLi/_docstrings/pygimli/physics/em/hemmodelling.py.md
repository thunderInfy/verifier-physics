# Docstrings from pygimli/physics/em/hemmodelling.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.em.hemmodelling (pygimli/physics/em/hemmodelling.py, line 1)]
signature: module pygimli.physics.em.hemmodelling

Modelling helicopter electromagnetics (HEM) using VMD solvers.

[docstring: pygimli.physics.em.hemmodelling.HEMmodelling (pygimli/physics/em/hemmodelling.py, line 11)]
signature: class HEMmodelling(Block1DModelling):

HEM Airborne modelling class based on the BGR RESOLVE system.

[docstring: pygimli.physics.em.hemmodelling.HEMmodelling.__init__ (pygimli/physics/em/hemmodelling.py, line 21)]
signature: def __init__(self, nlay, height, f=None, r=None, **kwargs):

Initialize class with geometry.

Parameters
----------
nlay : int
    number of layers
height : float
    helicopter
f : array [BGR RESOLVE system 387Hz-133kHz]
    frequency vector
r : array [BGR RESOLVE system 7.91-7.94]
    distance vector
scaling : float
    scaling factor or string (ppm=1e6, percent=1e2)

[docstring: pygimli.physics.em.hemmodelling.HEMmodelling.response (pygimli/physics/em/hemmodelling.py, line 72)]
signature: def response(self, model):

Compute response vector by pasting in-phase and out-phase data.

[docstring: pygimli.physics.em.hemmodelling.HEMmodelling.response_mt (pygimli/physics/em/hemmodelling.py, line 79)]
signature: def response_mt(self, par, i=0):

Multi-threaded forward response.

[docstring: pygimli.physics.em.hemmodelling.HEMmodelling.calc_forward (pygimli/physics/em/hemmodelling.py, line 83)]
signature: def calc_forward(self, x, h, rho, d, epr, mur, quasistatic=False):

Calculate forward response.

[docstring: pygimli.physics.em.hemmodelling.HEMmodelling.downward (pygimli/physics/em/hemmodelling.py, line 103)]
signature: def downward(self, rho, d, z, epr, mur, lam):

Downward continuation of fields.

[docstring: pygimli.physics.em.hemmodelling.HEMmodelling.vmd_hem (pygimli/physics/em/hemmodelling.py, line 180)]
signature: def vmd_hem(self, h, rho, d, epr=1.0, mur=1.0, quasistatic=False):

Vertical magnetic dipole (VMD) response.

Parameters
----------
h : float
    flight height
rho : array
    resistivity vector
d : array
    thickness vector

[docstring: pygimli.physics.em.hemmodelling.HEMmodelling.vmd_total_Ef (pygimli/physics/em/hemmodelling.py, line 274)]
signature: def vmd_total_Ef(self, h, z, rho, d, epr, mur, tm):

VMD E-phi field (not used actively).

[docstring: pygimli.physics.em.hemmodelling.hankelfc (pygimli/physics/em/hemmodelling.py, line 308)]
signature: def hankelfc(order):

Filter coefficients for Hankel transformation.

[docstring: pygimli.physics.em.hemmodelling.HEMRhoModelling (pygimli/physics/em/hemmodelling.py, line 444)]
signature: class HEMRhoModelling(HEMmodelling):

Airborne EM (HEM) Forward modelling class for Occam inversion.

[docstring: pygimli.physics.em.hemmodelling.HEMRhoModelling.__init__ (pygimli/physics/em/hemmodelling.py, line 447)]
signature: def __init__(self, dvec, height=1.0, **kwargs):

Init class by specifying frequencies and distances (s. HEMMod).

[docstring: pygimli.physics.em.hemmodelling.HEMRhoModelling.response (pygimli/physics/em/hemmodelling.py, line 456)]
signature: def response(self, model):

Forward response as combined in-phase and out-of-phase.

[docstring: pygimli.physics.em.hemmodelling.FDEMResSusModelling (pygimli/physics/em/hemmodelling.py, line 462)]
signature: class FDEMResSusModelling(HEMmodelling):

FDEM block modelling class using both conductivity & permittivity.

[docstring: pygimli.physics.em.hemmodelling.FDEMResSusModelling.__init__ (pygimli/physics/em/hemmodelling.py, line 465)]
signature: def __init__(self, nlay, height=1, **kwargs):

Init class (see HEMmodelling).

[docstring: pygimli.physics.em.hemmodelling.FDEMResSusModelling.response (pygimli/physics/em/hemmodelling.py, line 473)]
signature: def response(self, model):

Response vector as combined in-phase and out-phase data.

[docstring: pygimli.physics.em.hemmodelling.HEMRhoSusModelling (pygimli/physics/em/hemmodelling.py, line 482)]
signature: class HEMRhoSusModelling(HEMmodelling):

Airborne EM (HEM) smooth forward modelling including susceptibility.

[docstring: pygimli.physics.em.hemmodelling.HEMRhoSusModelling.__init__ (pygimli/physics/em/hemmodelling.py, line 485)]
signature: def __init__(self, dvec, *args, **kwargs):

Initialize (not yet working).

[docstring: pygimli.physics.em.hemmodelling.HEMRhoSusModelling.response (pygimli/physics/em/hemmodelling.py, line 494)]
signature: def response(self, model):

Response vector as combined in-phase and out-phase data.

[docstring: pygimli.physics.em.hemmodelling.FDEMLCIFOP (pygimli/physics/em/hemmodelling.py, line 502)]
signature: class FDEMLCIFOP(pg.core.ModellingBase):

FDEM 2d-LCI modelling class based on Block matrices.

[docstring: pygimli.physics.em.hemmodelling.FDEMLCIFOP.__init__ (pygimli/physics/em/hemmodelling.py, line 505)]
signature: def __init__(self, data, nlay=2, verbose=False, f=None, r=None):

Parameters: FDEM data class and number of layers.

[docstring: pygimli.physics.em.hemmodelling.FDEMLCIFOP.response (pygimli/physics/em/hemmodelling.py, line 526)]
signature: def response(self, model):

Cut together forward responses of all soundings.

[docstring: pygimli.physics.em.hemmodelling.FDEMLCIFOP.createJacobian (pygimli/physics/em/hemmodelling.py, line 535)]
signature: def createJacobian(self, model):

Fill the individual blocks of the Block-Jacobi matrix.

[docstring: pygimli.physics.em.hemmodelling.FDEM2dFOP (pygimli/physics/em/hemmodelling.py, line 542)]
signature: class FDEM2dFOP(pg.core.ModellingBase):

FDEM 2d-LCI modelling class based on BlockMatrices.

[docstring: pygimli.physics.em.hemmodelling.FDEM2dFOP.__init__ (pygimli/physics/em/hemmodelling.py, line 545)]
signature: def __init__(self, data, nlay=2, verbose=False):

Parameters: FDEM data class and number of layers.

[docstring: pygimli.physics.em.hemmodelling.FDEM2dFOP.response (pygimli/physics/em/hemmodelling.py, line 568)]
signature: def response(self, model):

Response as pasted forward responses from all soundings.

[docstring: pygimli.physics.em.hemmodelling.FDEM2dFOP.createJacobian (pygimli/physics/em/hemmodelling.py, line 577)]
signature: def createJacobian(self, model):

Fill Jacobian (block) matrix by computing each block.

[docstring: pygimli.physics.em.hemmodelling.FDEMSmoothModelling (pygimli/physics/em/hemmodelling.py, line 584)]
signature: class FDEMSmoothModelling(MeshModelling):

Occam-style (smooth) inversion.

[docstring: pygimli.physics.em.hemmodelling.FDEMSmoothModelling.response (pygimli/physics/em/hemmodelling.py, line 595)]
signature: def response(self, par):

Model response (forward modelling).

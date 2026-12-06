# Docstrings from pygimli/physics/ert/ipModelling.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.ert.ipModelling (pygimli/physics/ert/ipModelling.py, line 1)]
signature: module pygimli.physics.ert.ipModelling

Tools for (time domain) IP modelling using chargeability.

[docstring: pygimli.physics.ert.ipModelling.IPSeigelModelling (pygimli/physics/ert/ipModelling.py, line 5)]
signature: class IPSeigelModelling(pg.frameworks.MeshModelling):

DC/IP modelling class using an FD-based approach.

[docstring: pygimli.physics.ert.ipModelling.IPSeigelModelling.__init__ (pygimli/physics/ert/ipModelling.py, line 8)]
signature: def __init__(self, f, mesh, rho, verbose=False, response=None):

Init class with DC forward operator and resistivity vector.

[docstring: pygimli.physics.ert.ipModelling.IPSeigelModelling.response (pygimli/physics/ert/ipModelling.py, line 27)]
signature: def response(self, m):

Return forward response as function of chargeability model.

[docstring: pygimli.physics.ert.ipModelling.IPSeigelModelling.createJacobian (pygimli/physics/ert/ipModelling.py, line 36)]
signature: def createJacobian(self, model):

Create jacobian matrix using unchanged DC jacobian and m model.

[docstring: pygimli.physics.ert.ipModelling.DCIPSeigelModelling (pygimli/physics/ert/ipModelling.py, line 44)]
signature: class DCIPSeigelModelling(pg.frameworks.MeshModelling):

DC/IP modelling class using an (FD-based) approach.

[docstring: pygimli.physics.ert.ipModelling.DCIPSeigelModelling.__init__ (pygimli/physics/ert/ipModelling.py, line 48)]
signature: def __init__(self, ERT, verbose=False):

Init class with DC forward operator and resistivity vector.

[docstring: pygimli.physics.ert.ipModelling.DCIPSeigelModelling.response (pygimli/physics/ert/ipModelling.py, line 61)]
signature: def response(self, m):

Return forward response as function of chargeability model.

[docstring: pygimli.physics.ert.ipModelling.DCIPSeigelModelling.createJacobian (pygimli/physics/ert/ipModelling.py, line 65)]
signature: def createJacobian(self, model):

Create jacobian matrix using unchanged DC jacobian and m model.

[docstring: pygimli.physics.ert.ipModelling.DCIPMModelling (pygimli/physics/ert/ipModelling.py, line 70)]
signature: class DCIPMModelling(pg.frameworks.MeshModelling):

DC/IP modelling class using an (FD-based) approach.

[docstring: pygimli.physics.ert.ipModelling.DCIPMModelling.__init__ (pygimli/physics/ert/ipModelling.py, line 73)]
signature: def __init__(self, f, mesh, rho, verbose=False, response=None):

Init class with DC forward operator and resistivity vector.

[docstring: pygimli.physics.ert.ipModelling.DCIPMModelling.response (pygimli/physics/ert/ipModelling.py, line 93)]
signature: def response(self, m):

Return forward response as function of chargeability model.

[docstring: pygimli.physics.ert.ipModelling.DCIPMModelling.createJacobian (pygimli/physics/ert/ipModelling.py, line 102)]
signature: def createJacobian(self, model):

Create jacobian matrix using unchanged DC jacobian and m model.

From the approximation
RhoAC = RhoDC * (1-m)
it follows
dRhoaAC / dm = dRhoaAC/dRhoAC * dRhoAC/m = JDC * (-RhoDC)

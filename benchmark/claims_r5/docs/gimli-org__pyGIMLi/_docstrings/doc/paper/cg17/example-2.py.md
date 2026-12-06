# Docstrings from doc/paper/cg17/example-2.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.paper.cg17.example-2 (doc/paper/cg17/example-2.py, line 1)]
signature: module doc.paper.cg17.example-2

Example for fully coupled hydrogeophysical Inversion.

[docstring: doc.paper.cg17.example-2.WorkSpace (doc/paper/cg17/example-2.py, line 16)]
signature: class WorkSpace(object):

Empty class to store some data.

[docstring: doc.paper.cg17.example-2.solveDarcy (doc/paper/cg17/example-2.py, line 21)]
signature: def solveDarcy(mesh, k=None, p0=1, verbose=False):

Darcy flow.

[docstring: doc.paper.cg17.example-2.solveAdvection (doc/paper/cg17/example-2.py, line 40)]
signature: def solveAdvection(mesh, vel, times, diffusion, verbose=False):

Solve Diffusion/Advection equation

[docstring: doc.paper.cg17.example-2.solveERT (doc/paper/cg17/example-2.py, line 69)]
signature: def solveERT(mesh, concentration, verbose=0):

Simulate resistivity distribution for given nonsteady concentration.

[docstring: doc.paper.cg17.example-2.HydroGeophysicalModelling (doc/paper/cg17/example-2.py, line 132)]
signature: class HydroGeophysicalModelling(pg.Modelling):

Forward Operator for fully coupled hydrogeophysical inversion.

[docstring: doc.paper.cg17.example-2.HydroGeophysicalModelling.__init__ (doc/paper/cg17/example-2.py, line 135)]
signature: def __init__(self, verbose=False, **kwargs):

Constructor.

[docstring: doc.paper.cg17.example-2.HydroGeophysicalModelling.init (doc/paper/cg17/example-2.py, line 144)]
signature: def init(self, mesh, tMax, satSteps, ertSteps):

Initialize some settings.

[docstring: doc.paper.cg17.example-2.HydroGeophysicalModelling.response (doc/paper/cg17/example-2.py, line 163)]
signature: def response(self, par):

Return response.

Simulate resistivity data for a given hydraulic conductivity.

[docstring: doc.paper.cg17.example-2.HydroGeophysicalModelling.response_mt (doc/paper/cg17/example-2.py, line 170)]
signature: def response_mt(self, par, i=0):

Return response (multi threaded).

[docstring: doc.paper.cg17.example-2.simulateSynth (doc/paper/cg17/example-2.py, line 196)]
signature: def simulateSynth(model, tMax=5000, satSteps=150, ertSteps=10, area=0.1, synthPath='synth/'):

Create synthetic example.

[docstring: doc.paper.cg17.example-2.createFopWithParaDomain (doc/paper/cg17/example-2.py, line 256)]
signature: def createFopWithParaDomain(paraRefine=0, ncpu=6):

Create Forward operator and synthetic data.

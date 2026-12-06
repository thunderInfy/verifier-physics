# Docstrings from pygimli/physics/sNMR/mrstools.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.sNMR.mrstools (pygimli/physics/sNMR/mrstools.py, line 1)]
signature: module pygimli.physics.sNMR.mrstools

Tools for magnetic resonance sounding (MRS).

[docstring: pygimli.physics.sNMR.mrstools.MRS1dBlockQTModelling (pygimli/physics/sNMR/mrstools.py, line 13)]
signature: class MRS1dBlockQTModelling(pg.core.ModellingBase):

MRS1dBlockQTModelling - pygimli modelling class for block-mono QT inversion
f=MRS1dBlockQTModelling(lay, kr, ki, zvec, t, verbose = False )

[docstring: pygimli.physics.sNMR.mrstools.MRS1dBlockQTModelling.__init__ (pygimli/physics/sNMR/mrstools.py, line 19)]
signature: def __init__(self, nlay, kr, ki, zvec, t, verbose=False):

Initialize modelling class.

Parameters
----------
nlay : int [3]
    number of layers
kr/ki : RMatrix
    real/imaginary kernel functions
zvec : array
    vertical discretization of the kernel
t : array
    time discretization

[docstring: pygimli.physics.sNMR.mrstools.MRS1dBlockQTModelling.response (pygimli/physics/sNMR/mrstools.py, line 43)]
signature: def response(self, par):

Compute response function.

[docstring: pygimli.physics.sNMR.mrstools.loadmrsproject (pygimli/physics/sNMR/mrstools.py, line 77)]
signature: def loadmrsproject(mydir):

load mrs project from given directory (zkernel.ve)

(datacube.dat, KR/KI.bmat, zkernel.vec)

[docstring: pygimli.physics.sNMR.mrstools.qtblockmodelling (pygimli/physics/sNMR/mrstools.py, line 102)]
signature: def qtblockmodelling(mydir, nlay, startvec=None, lowerbound=None, upperbound=None):

Loads data from dir, creates forward operator (old style)

Parameters
----------
mydir : string
    directory to load the files (kernel, data) from
nlay : int
    number of layers
startvec : array
    starting vector
lowerbound : tuple/list of 3 values
    lower bound for thickness, water content and relaxation time
upperbound : tuple/list of 3 values
    upper bound for thickness, water content and relaxation time

Returns
-------
t : array
    time vector
datvec : array
    data cube in a vector
f : pygimli modelling class
    forward operator

Examples
--------

t,datvec,f = qtblockmodelling(mydir,nlay,startvec=(10,0.3,0.2),
                              lowerbound=(0.1,0,0.02),
                              upperbound(100.,0.45,,0.5))

[docstring: pygimli.physics.sNMR.mrstools.showqtresultfit (pygimli/physics/sNMR/mrstools.py, line 157)]
signature: def showqtresultfit(thk, wc, t2, datvec, resp, t, islog=True, clim=None, nu=3, nv=2):

Show mrs qt result and data fit.

Parameters
----------
thk : array of length nlay-1
    thickness vector
wc : array of length nlay
    water content vector
t2 : array of length nlay
    relaxation time vector
datvec : array of length len(t)*len(Q)
    data vector
t : array
    time vector
islog : bool [True]
    use logarithms for colour scale
clim : tuple of 2 floats
    color scale of data cube (in nV)
nu/nv : int
    number of rows/columns for subplot

Returns
-------
ax : mpl.Axes object

Examples
--------
showqtresultfit(thk,wc,t2,datvec,resp,t,islog=True,clim=None,nu=3,nv=2)

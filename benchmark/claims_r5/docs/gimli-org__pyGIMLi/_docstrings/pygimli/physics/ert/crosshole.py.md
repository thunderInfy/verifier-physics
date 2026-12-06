# Docstrings from pygimli/physics/ert/crosshole.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.ert.crosshole (pygimli/physics/ert/crosshole.py, line 1)]
signature: module pygimli.physics.ert.crosshole

Crosshole ERT inversion.

[docstring: pygimli.physics.ert.crosshole.CrossholeERT (pygimli/physics/ert/crosshole.py, line 11)]
signature: class CrossholeERT(TimelapseERT):

Class for crosshole ERT data manipulation.

Note that this class is to be split into a hierarchy of classes for general
timelapse data management, timelapse ERT and crosshole ERT.
You can load data, filter them data in the temporal or measuring axis, plot
data, run inversion and export data and result files.

[docstring: pygimli.physics.ert.crosshole.CrossholeERT.__init__ (pygimli/physics/ert/crosshole.py, line 21)]
signature: def __init__(self, filename=None, **kwargs):

Initialize class and possibly load data.

Parameters
----------
filename : str
    filename to load data, times, RHOA and ERR from
data : DataContainerERT
    The data with quadrupoles for all
times : np.array of datetime objects
    measuring times
DATA : 2d np.array (data.size(), len(times))
    all apparent resistivities
ERR : 2d np.array (data.size(), len(times))
    all apparent relative errors
bhmap : array
    map electrode numbers to borehole numbers
mesh : array
    mesh for inversion

[docstring: pygimli.physics.ert.crosshole.CrossholeERT.__repr__ (pygimli/physics/ert/crosshole.py, line 46)]
signature: def __repr__(self):

Return string representation of the class.

[docstring: pygimli.physics.ert.crosshole.CrossholeERT.determineBHmap (pygimli/physics/ert/crosshole.py, line 53)]
signature: def determineBHmap(self):

Auto-determine borehole map from xy positions.

[docstring: pygimli.physics.ert.crosshole.CrossholeERT.load (pygimli/physics/ert/crosshole.py, line 60)]
signature: def load(self, filename, **kwargs):

Load or import data.

[docstring: pygimli.physics.ert.crosshole.CrossholeERT.showData (pygimli/physics/ert/crosshole.py, line 70)]
signature: def showData(self, v='rhoa', x='a', y='m', t=None, **kwargs):

Show data.

Show data as pseudosections (single-hole) or cross-plot (crosshole)

Parameters
----------
v : str|array ["rhoa]
    array or field to plot
x, y : str|array ["a", "m"]
    values to use for x and y axes
t : int|str|datetime
    time to choose
kwargs : dict
    forwarded to ert.show or showDataContainerAsMatrix

[docstring: pygimli.physics.ert.crosshole.CrossholeERT.extractSubset (pygimli/physics/ert/crosshole.py, line 107)]
signature: def extractSubset(self, nbh, plane=None, name=None):

Extract a subset (slice) by borehole number.

Returns a CrossholeERT instance with reduced boreholes

Parameters
----------
nbh : int|array
    borehole(s) to extract data from
name : str
    name to give the new instance
plane : bool [None]
    reduce to 2D (automatic if max. 2 boreholes are used)

[docstring: pygimli.physics.ert.crosshole.CrossholeERT.createMesh (pygimli/physics/ert/crosshole.py, line 150)]
signature: def createMesh(self, ibound=2, obound=10, quality=None, show=False, threeD=None, ref=0.25, area=1):

Create a 2D mesh around boreholes.

Parameters
----------
ibound : float
    inner boundary in m
ibound : float
    outer boundary in m
quality : float
    triangle or tetgen quality
threeD : bool|None
    create 3D model (None-automatic)
ref : float
    electrode refinement in m

# Docstrings from pygimli/physics/ert/timelapse.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.ert.timelapse (pygimli/physics/ert/timelapse.py, line 1)]
signature: module pygimli.physics.ert.timelapse

Timelapse ERT manager class.

[docstring: pygimli.physics.ert.timelapse.guessDateTime (pygimli/physics/ert/timelapse.py, line 19)]
signature: def guessDateTime(fname, delimiter='_', fmt='%Y%m%d-%H%M%S'):

Guess date and time from filename.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT (pygimli/physics/ert/timelapse.py, line 40)]
signature: class TimelapseERT:

Class for crosshole ERT data manipulation.

Note that this class is to be split into a hierarchy of classes for general
timelapse data management, timelapse ERT and crosshole ERT.
You can load data, filter them data in the temporal or measuring axis, plot
data, run inversion and export data and result files.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.__init__ (pygimli/physics/ert/timelapse.py, line 50)]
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

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.__repr__ (pygimli/physics/ert/timelapse.py, line 111)]
signature: def __repr__(self):

Return string representation of the class.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.load (pygimli/physics/ert/timelapse.py, line 122)]
signature: def load(self, filename, **kwargs):

Load or import data (or data files using '*').

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.saveData (pygimli/physics/ert/timelapse.py, line 145)]
signature: def saveData(self, filename=None, masknan=True):

Save all data as datacontainer, times, rhoa and error arrays.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.timeIndex (pygimli/physics/ert/timelapse.py, line 166)]
signature: def timeIndex(self, t):

Return index of closest timestep in times to t.

Parameters
----------
t : int|str|datetime
    datetime object or string

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.filter (pygimli/physics/ert/timelapse.py, line 185)]
signature: def filter(self, tmin=0, tmax=None, t=None, select=None, kmax=None):

Filter data set temporally or data-wise.

Parameters
----------
tmin, tmax : int|str|datetime
    minimum and maximum times to keep
t : int|str|datetime
    time to remove
select : list[int]
    times to select
kmax : float
    maximum geometric factor to allow

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.mask (pygimli/physics/ert/timelapse.py, line 231)]
signature: def mask(self, rmin=0.1, rmax=1000000.0, emax=None):

Mask data (i.e. remove them from inversion).

Parameters
----------
rmin, rmax : float
    minimum and maximum apparent resistivity
emax : float
    maximum error

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.automask (pygimli/physics/ert/timelapse.py, line 246)]
signature: def automask(self, dmax=0.3, nc=5, robustData=True):

Automatic outlier masking using dist to smoothed curve.

Parameters
----------
dmax : float
    maximum relative deviation
nc : int
    number of coefficient pairs

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.showData (pygimli/physics/ert/timelapse.py, line 266)]
signature: def showData(self, v='rhoa', t=None, **kwargs):

Show data as pseudosections (single-hole) or cross-plot (crosshole).

Parameters
----------
v : str|array ["rhoa]
    array or field to plot
t : int|str|datetime
    time to choose (can also be first argument)
x, y : str|array ["a", "m"]
    values to use for x and y axes
crossplot : bool [x and y given]
    force AB-MN crossplot
kwargs : dict
    forwarded to ert.show or showDataContainerAsMatrix

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.showTimeline (pygimli/physics/ert/timelapse.py, line 305)]
signature: def showTimeline(self, what='rho', ax=None, **kwargs):

Show data timeline.

Parameters
----------
ax : mpl.Axes|None
    matplotlib axes to plot (otherwise new)
what : str ["rhoa"]
    define what to plot
a, b, m, n : int
    tokens to extract data from

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.fitReciprocalErrorModel (pygimli/physics/ert/timelapse.py, line 353)]
signature: def fitReciprocalErrorModel(self, **kwargs):

Fit all data by analysing normal/reciprocal data.

Parameters
----------
show : bool
    show temporal behaviour of absolute & relative errors
kwargs passed on to ert.fitReciprocalErrorModel)
    nBins : int
        number of bins to subdivide data (4 < data.size()//30 < 30)
    rel : bool [False]
        fit relative instead of absolute errors

Returns
-------
p, a : array
    relative (p) and absolute (a) errors for every time step

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.generateDataPDF (pygimli/physics/ert/timelapse.py, line 401)]
signature: def generateDataPDF(self, **kwargs):

Generate a pdf with all data as timesteps in individual pages.

Iterates through times and calls showData into multi-page pdf

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.generateTimelinePDF (pygimli/physics/ert/timelapse.py, line 418)]
signature: def generateTimelinePDF(self, key='a', filename=None, **kwargs):

Generate multipage PDF with timeline data.

Parameters
----------
key : str ['a']
    data key to sort measurements after
filename : str [name+'time'+key+'.pdf']
    output pdf filename
kwargs : dict
    passed to showTimeline

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.chooseTime (pygimli/physics/ert/timelapse.py, line 441)]
signature: def chooseTime(self, t=None):

Return data for a specific time index or timestamp.

Parameters
----------
t : int, str, or datetime, optional
    The time index (int), time label (str), or datetime object specifying the desired time slice.
    If None, defaults to the first time index.

Returns
-------
data : DataContainerERT
    A copy of the data container with the 'rhoa' (apparent resistivity) and 'err' (error) fields
    updated for the selected time. If error data is missing or invalid, error is estimated.

Notes
-----
- If `t` is not an integer, it is converted to a time index using `self.timeIndex(t)`.
- Handles masked values in "rhoa" by replacing them with the median of the absolute values.
- If error data is missing or invalid, `data.estimateError()` is called to estimate errors.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.createMesh (pygimli/physics/ert/timelapse.py, line 481)]
signature: def createMesh(self, **kwargs):

Generate inversion mesh.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.invert (pygimli/physics/ert/timelapse.py, line 490)]
signature: def invert(self, t=None, reg=None, regTL=None, **kwargs):

Run inversion for a specific timestep or all subsequently.

Arguments
---------

t: int|datetime|str|array
    time index, string or datetime object, or array of any of these
reg: dict
    regularization options (setRegularization) for all inversions
regTL: dict
    regularization options for timesteps inversion only

Keyword Args
------------
**kwargs: dict
    keyword arguments passed to ERTManager.invert

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.fullInversion (pygimli/physics/ert/timelapse.py, line 546)]
signature: def fullInversion(self, scalef=1.0, **kwargs):

Full (4D) inversion.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.generateMisfitPDF (pygimli/physics/ert/timelapse.py, line 576)]
signature: def generateMisfitPDF(self, **kwargs):

Show misfits of all timesteps.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.showFit (pygimli/physics/ert/timelapse.py, line 592)]
signature: def showFit(self, **kwargs):

Show data, model response and misfit.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.showAllModels (pygimli/physics/ert/timelapse.py, line 604)]
signature: def showAllModels(self, ncols=2, **kwargs):

Show all models as subplots.

Parameters
----------
ncols : int [2]
    number of columns
**kwargs : dict
    keyword arguments passed to pg.show

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.generateModelPDF (pygimli/physics/ert/timelapse.py, line 643)]
signature: def generateModelPDF(self, **kwargs):

Generate a multi-page pdf with the model results.

Parameters
----------
**kwargs : keyword arguments passed to pg.show()

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.generateRatioPDF (pygimli/physics/ert/timelapse.py, line 664)]
signature: def generateRatioPDF(self, **kwargs):

Generate a multi-page pdf with the model results.

Parameters
----------
creep : bool [False]
    Use preceding time step as reference (default is baseline)
cMax : float [2]
    maximum of color scale
cMax : float [1/cMax]
    minimum of color scale
logScale : bool [True]
    logarithmic color scale
cMap : str ['bwr']
    colormap

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.exportVTK (pygimli/physics/ert/timelapse.py, line 702)]
signature: def exportVTK(self, name=None, oneforall=False):

Generate output vtk(s) for postprocessing.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.saveResults (pygimli/physics/ert/timelapse.py, line 719)]
signature: def saveResults(self, basename=None):

Save inversion results.

[docstring: pygimli.physics.ert.timelapse.TimelapseERT.loadResults (pygimli/physics/ert/timelapse.py, line 727)]
signature: def loadResults(self, basename=None):

Load inversion results.

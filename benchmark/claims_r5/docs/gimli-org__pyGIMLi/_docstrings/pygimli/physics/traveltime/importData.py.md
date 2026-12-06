# Docstrings from pygimli/physics/traveltime/importData.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.traveltime.importData (pygimli/physics/traveltime/importData.py, line 1)]
signature: module pygimli.physics.traveltime.importData

Import travel time data from various formats into DataContainerTT.

[docstring: pygimli.physics.traveltime.importData.load (pygimli/physics/traveltime/importData.py, line 10)]
signature: def load(fileName, verbose=False, **kwargs):

Shortcut to load TravelTime data.

Import Data and try to assume the file format.

Parameters
----------
fileName: str

Returns
-------
data: pg.DataContainer

[docstring: pygimli.physics.traveltime.importData.importGTT (pygimli/physics/traveltime/importData.py, line 35)]
signature: def importGTT(filename, return_header=False):

Import refraction data from Tomo+ GTT data file into DataContainer.

[docstring: pygimli.physics.traveltime.importData.importAsciiColumns (pygimli/physics/traveltime/importData.py, line 107)]
signature: def importAsciiColumns(filename, ndig=2, roundto=0, nS=None, nR=None, nT=None, nA=None):

Read in columns from ASCII file.

Parameters
----------
filename : str
    filename holding position and traveltime columns
nS : [int, int, int]
    columns for shot positions
nR : [int, int, int]
    columns for shot positions

[docstring: pygimli.physics.traveltime.importData.readTOMfile (pygimli/physics/traveltime/importData.py, line 148)]
signature: def readTOMfile(filename, ndig=2, roundto=0):

Read Reflex tomography (*.TOM) file.

[docstring: pygimli.physics.traveltime.importData.ReadAHL (pygimli/physics/traveltime/importData.py, line 176)]
signature: class ReadAHL:

Class reading seismic refraction format provided by Uppsala University.

Supply a filename and a delimiter character. The delimiter is used to
find the header string which in turn is used to label and extract the
columns.

[docstring: pygimli.physics.traveltime.importData.ReadAHL.__init__ (pygimli/physics/traveltime/importData.py, line 184)]
signature: def __init__(self, filename, maxsensorid, delimiter='|'):

Initialise the AHL reader.

Parameters
----------
filename : str
    Path to the AHL file.
maxsensorid : int
    Sensor IDs equal to or above this value are treated as shot
    positions rather than receivers.
delimiter : str
    Character used to locate the header line (default ``'|'``).

[docstring: pygimli.physics.traveltime.importData.ReadAHL.__call__ (pygimli/physics/traveltime/importData.py, line 209)]
signature: def __call__(self):

Call function.

[docstring: pygimli.physics.traveltime.importData.ReadAHL.__repr__ (pygimli/physics/traveltime/importData.py, line 223)]
signature: def __repr__(self):

Return string representation.

[docstring: pygimli.physics.traveltime.importData.ReadAHL._extractlabels (pygimli/physics/traveltime/importData.py, line 230)]
signature: def _extractlabels(self):

Extract the labels from the header line.

[docstring: pygimli.physics.traveltime.importData.ReadAHL._extractheader (pygimli/physics/traveltime/importData.py, line 244)]
signature: def _extractheader(self):

Search for the header and extract it.

[docstring: pygimli.physics.traveltime.importData.ReadAHL.load (pygimli/physics/traveltime/importData.py, line 258)]
signature: def load(self):

Process/read the data file.

[docstring: pygimli.physics.traveltime.importData.ReadAHL.convert (pygimli/physics/traveltime/importData.py, line 286)]
signature: def convert(self):

Extract sensors and build a list for pyGIMLi indexing.

Also determine relevant column numbers for the data.

[docstring: pygimli.physics.traveltime.importData.ReadAHL.save (pygimli/physics/traveltime/importData.py, line 357)]
signature: def save(self, data, desc):

Write the converted data to disk.

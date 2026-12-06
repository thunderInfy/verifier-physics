# Docstrings from pygimli/core/datacontainer.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core.datacontainer (pygimli/core/datacontainer.py, line 1)]
signature: module pygimli.core.datacontainer

Extensions to the core DataContainer class[es].

[docstring: pygimli.core.datacontainer.__DataContainer_str (pygimli/core/datacontainer.py, line 9)]
signature: def __DataContainer_str(self):

Return a short human-readable summary of the data container.

[docstring: pygimli.core.datacontainer.__DataContainer_setSensors (pygimli/core/datacontainer.py, line 21)]
signature: def __DataContainer_setSensors(self, sensors):

Set Sensor positions.

Set all sensor positions.
This is just syntactic sugar for setSensorPositions.

Parameters
----------
sensors: iterable
    Iterable that can be converted into a pg.Pos.

Tests
-----
>>> import pygimli as pg
>>> d = pg.DataContainerERT()
>>> d.setSensors(pg.utils.grange(0.0, 3, n=4))
>>> assert d.sensorCount() == 4

[docstring: pygimli.core.datacontainer.__DataContainer_copy (pygimli/core/datacontainer.py, line 53)]
signature: def __DataContainer_copy(self):

Return a copy of this data container, preserving its concrete type.

[docstring: pygimli.core.datacontainer.__DC_setVal (pygimli/core/datacontainer.py, line 61)]
signature: def __DC_setVal(self, key, val):

Set datacontainer values for specific token: data[token] = x.

[docstring: pygimli.core.datacontainer.__DC_getVal (pygimli/core/datacontainer.py, line 76)]
signature: def __DC_getVal(self, key):

Return data values for *key*, as integer array for sensor-index fields.

Parameters
----------
key : str
    Data token to retrieve.

Returns
-------
numpy.ndarray or pg.Vector
    Integer array for sensor-index tokens, otherwise the raw pg.Vector.

[docstring: pygimli.core.datacontainer.__DataContainer_ensure2D (pygimli/core/datacontainer.py, line 98)]
signature: def __DataContainer_ensure2D(self):

Swap Y and Z coordinates if sensors are arranged in the X-Z plane.

Corrects sensor positions when data were stored with depth in the Z
direction but the 2-D convention requires depth along Y.

[docstring: pygimli.core.datacontainer.__DataContainer_swapXY (pygimli/core/datacontainer.py, line 114)]
signature: def __DataContainer_swapXY(self):

Swap X and Y sensor coordinates in-place.

[docstring: pygimli.core.datacontainer.__DataContainerERT_addFourPointData (pygimli/core/datacontainer.py, line 124)]
signature: def __DataContainerERT_addFourPointData(self, *args, indexAsSensors=False, **kwargs):

Add a new data point to the end of the dataContainer.

Add a new 4 point measurement to the end of the dataContainer and increase
the data size by one. The index of the new data point is returned.

Parameters
----------
*args: [int]
    At least four index values for A, B, M and N.
indexAsSensors: bool [False]
    Indices A, B, M and N are interpreted as sensor position in [m, 0, 0].
**kwargs: dict
    Named values for the data configuration.

Returns
-------
ret: int
    Index of this new data point.

Examples
--------
>>> import pygimli as pg
>>> d = pg.DataContainerERT()
>>> d.setSensors(pg.utils.grange(0, 3, n=4))
>>> d.addFourPointData(0,1,2,3)
0
>>> d.addFourPointData([3,2,1,0], rhoa=1.0)
1
>>> print(d)
Data: Sensors: 4 data: 2, nonzero entries: ['a', 'b', 'm', 'n', 'rhoa', 'valid']
>>> print(d('rhoa'))
2 [0.0, 1.0]

[docstring: pygimli.core.datacontainer.__DataContainer_show (pygimli/core/datacontainer.py, line 186)]
signature: def __DataContainer_show(self, *args, **kwargs):

Use data.show(**) instead of pg.show(data, *) syntactic sugar.

[docstring: pygimli.core.datacontainer.__DataContainer_getIndices (pygimli/core/datacontainer.py, line 194)]
signature: def __DataContainer_getIndices(self, **kwargs):

Return indices for all data keys equalling values.

[docstring: pygimli.core.datacontainer.__DataContainer_removeData (pygimli/core/datacontainer.py, line 205)]
signature: def __DataContainer_removeData(self, **kwargs):

Remove data entries matching all supplied key=value conditions.

Parameters
----------
**kwargs :
    Token–value pairs; entries for which all conditions hold are removed.

[docstring: pygimli.core.datacontainer.__DataContainer_subset (pygimli/core/datacontainer.py, line 219)]
signature: def __DataContainer_subset(self, **kwargs):

Return a subset for which all kwarg conditions hold.

Parameters
----------
data : DataContainer
    pyGIMLi data container or derived class
kwargs : dict
    dictionary forwarded to getIndices marking validity
x/y/z : float
    positions are extended to all sensor indices

Returns
-------
out : DataContainer
    filtered data container (of the same class)

[docstring: pygimli.core.datacontainer.__DataContainer_markSensorInvalid (pygimli/core/datacontainer.py, line 258)]
signature: def __DataContainer_markSensorInvalid(self, idx):

Mark all measurements using a specific sensor invalid.

[docstring: pygimli.core.datacontainer.__DataContainer_removeSensorData (pygimli/core/datacontainer.py, line 266)]
signature: def __DataContainer_removeSensorData(self, idx):

Remove all measurements using a specific sensor.

[docstring: pygimli.core.datacontainer.__DataContainer_removeSensor (pygimli/core/datacontainer.py, line 275)]
signature: def __DataContainer_removeSensor(self, idx):

Remove a specific sensor.

# Docstrings from pygimli/physics/seismics/seismics.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.seismics.seismics (pygimli/physics/seismics/seismics.py, line 1)]
signature: module pygimli.physics.seismics.seismics

Full waveform seismics and utilities

[docstring: pygimli.physics.seismics.seismics.ricker (pygimli/physics/seismics/seismics.py, line 13)]
signature: def ricker(f, t, t0=0.0):

Create Ricker wavelet.

Create a Ricker wavelet with a desired frequency and signal length.

Parameters
----------
f : float
    Frequency of the wavelet in Hz

t : array [float]
    Time base definition

t0 : float
    Offset time. Use 1/f to move the wavelet to start nearly from zero.

Returns
-------
y : array_like
    Signal

Examples
--------
Create a 100 Hz Wavelet inside 1000 Hz sampled signal of length 0.1s.

>>> import matplotlib.pyplot as plt
>>> import numpy as np
>>> from pygimli.physics.seismics import ricker
>>> sampleFrequenz = 1000 #Hz
>>> t = np.arange(0, 0.1, 1./sampleFrequenz)
>>> r = ricker(100., t, 1./100)
>>> lines = plt.plot(t,r,'-x')
>>> plt.show()

[docstring: pygimli.physics.seismics.seismics.drawWiggle (pygimli/physics/seismics/seismics.py, line 54)]
signature: def drawWiggle(ax, x, t, xoffset=0.0, posColor='red', negColor='blue', alpha=0.5, **kwargs):

Draw signal in wiggle style into a given ax.

Parameters
----------
ax : matplotlib ax
    To plot into

x : array [float]
    Signal.

t : array
    Time base for x

xoffset : float
    Move wiggle plot along x axis

posColor : str
    Need to be convertible to matplotlib color. Fill positive areas with.

negColor : str
    Need to be convertible to matplotlib color. Fill negative areas with.

alpha : float
    Opacity for fill area.

**kwargs : dict()
    Will be forwarded to matplotlib.axes.fill

Examples
--------
>>> from pygimli.physics.seismics import ricker, drawWiggle
>>> import matplotlib.pyplot as plt
>>> import numpy as np
>>> t = np.arange(0, 0.02, 1./5000)
>>> r = ricker(t, 100., 1./100)
>>> fig = plt.figure()
>>> ax = fig.add_subplot(1,1,1)
>>> drawWiggle(ax, r, t, xoffset=0, posColor='red', negColor='blue',
...            alpha=0.2)
>>> drawWiggle(ax, r, t, xoffset=1)
>>> drawWiggle(ax, r, t, xoffset=2, posColor='black', negColor='white',
...            alpha=1.0)
>>> ax.invert_yaxis()
>>> plt.show()

[docstring: pygimli.physics.seismics.seismics.drawSeismogram (pygimli/physics/seismics/seismics.py, line 120)]
signature: def drawSeismogram(ax, mesh, u, dt, ids=None, pos=None, i=None):

Extract and show time series from wave field

Parameters
----------

ids: list
    List of node ids for the given mesh.
pos : list
    List of positions for the given mesh. We will look for the nearest node.

[docstring: pygimli.physics.seismics.seismics.solvePressureWave (pygimli/physics/seismics/seismics.py, line 166)]
signature: def solvePressureWave(mesh, velocities, times, sourcePos, uSource, verbose=False):

Solve pressure wave equation.

Solve pressure wave for a given source function

.. math::
    \frac{\partial^2 u}{\partial t^2} & = \diverg(a\grad u) + f\\
    finalize equation


Parameters
----------
mesh : :gimliapi:`GIMLI::Mesh`
    Mesh to solve on

velocities : array
    velocities for each cell of the mesh

time : array
    Time base definition

sourcePos : RVector3
    Source position

uSource : array
    u(t, sourcePos) source movement of length(times)
    Usually a Ricker wavelet of the desired seismic signal frequency.

Returns
-------
u : RMatrix

    Return

Examples
--------
See TODO write example

.. _adflow_pyADflow:

pyADflow API
============
[docstring: adflow.pyADflow.ADFLOW (adflow/pyADflow.py, line 60)]
signature: class ADFLOW(AeroSolver):

Create the ADflow object.

Parameters
----------
comm : MPI intra comm
    The communicator on which to create ADflow. If not given, defaults
    to MPI.COMM_WORLD.
options : dict
    The list of options to use with ADflow. This keyword argument
    is NOT OPTIONAL. It must always be provided. It must contain, at least
    the 'gridFile' entry for the filename of the grid to load
debug : bool
    Set this flag to true when debugging with a symbolic
    debugger. The MExt module deletes the copied .so file when not
    required which causes issues debugging.
dtype : str
    String type for float: 'd' or 'D'. Not needed to be used by user.

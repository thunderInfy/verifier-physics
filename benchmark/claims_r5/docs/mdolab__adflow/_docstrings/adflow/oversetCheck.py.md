# Docstrings from adflow/oversetCheck.py (Python; signature line and docstring only, code bodies not shown)

[docstring: adflow.oversetCheck (adflow/oversetCheck.py, line 1)]
signature: module adflow.oversetCheck

Overset Check: A minimal interface for checking overset connectivity

Copyright (c) 2016 by Dr. G. K. W. Kenway
All rights reserved. Not to be used for commercial purposes.

Developers:
-----------
- Dr. Gaetan K.W. Kenway (GKK)

[docstring: adflow.oversetCheck.OversetCheck (adflow/oversetCheck.py, line 28)]
signature: class OversetCheck(ADFLOW):

Create the OversetCheck object.

Parameters
----------
comm : MPI intra comm
    The communicator on which to create ADflow. If not given, defaults
    to MPI.COMM_WORLD.
options : dictionary
    The list of options to use with ADflow. This keyword arguement
    is NOT OPTIONAL. It must always be provided. It must contain, at least
    the 'gridFile' entry for the filename of the grid to load
debug : bool
    Set this flag to true when debugging with a symbolic
    debugger. The MExt module deletes the copied .so file when not
    required which causes issues debugging.

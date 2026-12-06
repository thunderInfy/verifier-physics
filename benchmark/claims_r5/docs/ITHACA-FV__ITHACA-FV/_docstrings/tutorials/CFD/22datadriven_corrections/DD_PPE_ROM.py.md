# Docstrings from tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py (Python; signature line and docstring only, code bodies not shown)

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.readFile (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 34)]
signature: def readFile(fileName):

Function that converts a file of path 'fileName' into a list.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.read_txt (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 45)]
signature: def read_txt(file):

Function that converts a text file of path 'file' into a numpy array.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.read_foam_vec (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 56)]
signature: def read_foam_vec(folder):

Function that reads a vector field from a Foam file and converts it
in a numpy array.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.read_foam_scal (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 71)]
signature: def read_foam_scal(folder):

Function that reads a scalar field from a Foam file and converts it
in a numpy array.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.read_vec_modes (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 86)]
signature: def read_vec_modes(folder, n_points, Nu_modes, field):

Function that reads the POD modes of a vector field from the folder created from ITHACA-FV.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.read_p_modes (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 97)]
signature: def read_p_modes(folder, n_points, Np_modes):

Function that reads the POD modes of a scalar field from the folder created from ITHACA-FV.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.PPE_ROM.__init__ (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 110)]
signature: def __init__(self, data_folder, _Nu, _Nsup, _Np, _Nnut, _Ru):

Class in which a reduced Poisson dynamical system can be solved, with
or without correction terms and/or turbulence modelling.
Input parameters: _Nu: number of velocity modes
                  _Nsup: number of supremizer modes
                  _Np: number of pressure modes
                  _Nnut: number of eddy viscosity modes
                  _Ru: number of singular values to retain for the construction
                  of the correction term.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.PPE_ROM.correction (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 307)]
signature: def correction(self):

Function that calculates the correction terms starting from data
of the first self.M1 snapshots.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.PPE_ROM.U_50modes (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 377)]
signature: def U_50modes(self):

Function which computes the full order velocity field retaining 50 modes,
at each time step and for each node of the grid.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.PPE_ROM.U_10modes (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 398)]
signature: def U_10modes(self):

Function which computes the full order velocity field retaining 10 modes,
at each time step and for each node of the grid.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.PPE_ROM.P_50modes (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 420)]
signature: def P_50modes(self):

Function which computes the full order pressure field retaining 50 modes,
at each time step and for each node of the grid.

[docstring: tutorials.CFD.22datadriven_corrections.DD_PPE_ROM.PPE_ROM.P_10modes (tutorials/CFD/22datadriven_corrections/DD_PPE_ROM.py, line 431)]
signature: def P_10modes(self):

Function which computes the full order pressure field retaining 10 modes,
at each time step and for each node of the grid.

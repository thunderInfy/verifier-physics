# Docstrings from anuga/file/mux.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.file.mux (anuga/file/mux.py, line 1)]
signature: module anuga.file.mux

Read a mux2 file.

[docstring: anuga.file.mux.read_mux2_py (anuga/file/mux.py, line 19)]
signature: def read_mux2_py(filenames, weights=None, permutation=None, verbose=False):

Access the mux files specified in the filenames list. Combine the
data found therin as a weighted linear sum as specifed by the weights.
If permutation is None or empty extract timeseries data for all gauges
within the files.

Input:
    filenames:   List of filenames specifiying the file containing the
                 timeseries data (mux2 format) for each source
    weights:     Weighs associated with each source
                 (defaults to 1 for each source)
    permutation: Specifies the gauge numbers that for which data is to be
                 extracted

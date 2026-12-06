# Docstrings from pygimli/physics/SIP/importData.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.SIP.importData (pygimli/physics/SIP/importData.py, line 1)]
signature: module pygimli.physics.SIP.importData

Import/Export for SIP data.

[docstring: pygimli.physics.SIP.importData.load (pygimli/physics/SIP/importData.py, line 12)]
signature: def load(fileName, verbose=False, **kwargs):

Shortcut to load SIP spectral data.

Import Data and try to assume the file format.

Parameters
----------
fileName: str

Returns
-------
freqs, amp, phi : np.array
    Frequencies, amplitudes and phases phi in neg. radiant

[docstring: pygimli.physics.SIP.importData.fstring (pygimli/physics/SIP/importData.py, line 73)]
signature: def fstring(fri):

Format frequency to human-readable (mHz or kHz).

[docstring: pygimli.physics.SIP.importData.readTXTSpectrum (pygimli/physics/SIP/importData.py, line 88)]
signature: def readTXTSpectrum(filename, nfr=0, namp=1, nphi=3, sphi=-1):

Read spectrum from ZEL device output (txt) data file.

[docstring: pygimli.physics.SIP.importData.readFuchs3File (pygimli/physics/SIP/importData.py, line 105)]
signature: def readFuchs3File(resfile, k=1.0, verbose=False, nfr=11, namp=12, nphi=13, nk=9):

Read Fuchs III (SIP spectrum) data file.

Parameters
----------
k : float
    Overwrite internal geometric factor from device.

[docstring: pygimli.physics.SIP.importData.readRadicSIPFuchs (pygimli/physics/SIP/importData.py, line 170)]
signature: def readRadicSIPFuchs(filename, readSecond=False, delLast=True):

Read SIP-Fuchs Software rev.: 070903.

Read Radic instrument res file containing a single spectrum.

Please note the apparent resistivity value might be scaled with the
real geometric factor. Default is 1.0.

Parameters
----------
filename : string

readSecond: bool [False]
    Read the first data block[default] or read the second that
    consists in the file.

delLast : bool [True]
    ??

Returns
-------
fr : array [float]
    Measured frequencies

rhoa : array [float]
    Measured apparent resistivties

phi : array [float]
    Measured phases

drhoa : array [float]
    Measured apparent resistivties error

phi : array [float]
    Measured phase error

[docstring: pygimli.physics.SIP.importData.toTime (pygimli/physics/SIP/importData.py, line 247)]
signature: def toTime(t, d):

Convert time format into timestamp 11:08:02, 21/02/2019.

[docstring: pygimli.physics.SIP.importData.readSIP256file (pygimli/physics/SIP/importData.py, line 266)]
signature: def readSIP256file(resfile, verbose=False):

Read SIP256 file (RES format) - mostly used for 2d SIP by pybert.sip.

Read SIP256 file (RES format) - mostly used for 2d SIP by pybert.sip.

Parameters
----------
filename: str
    *.RES file (SIP256 raw output file)
verbose: bool
    do some output [False]

Returns
-------
    header - dictionary of measuring setup
    DATA - data AB-list of MN-list of matrices with f, amp, phi, dAmp, dPhi
    AB - list of current injection
    RU - list of remote units

Examples
--------
    header, DATA, AB, RU = readSIP256file('myfile.res', True)

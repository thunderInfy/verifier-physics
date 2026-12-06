# Docstrings from pygimli/physics/ert/ertIPManager.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.ert.ertIPManager (pygimli/physics/ert/ertIPManager.py, line 1)]
signature: module pygimli.physics.ert.ertIPManager

ERT manager (derived) with FD or TD IP inversion.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager (pygimli/physics/ert/ertIPManager.py, line 9)]
signature: class ERTIPManager(ERTManager):

Method manager for ERT including induced polarization (IP).

This class should be use for any single IP data, which can
be a single-frequency frequency-domain (FD) amplitude and
phase, or a time-domain (TD) IP chargeability (one gate or an
integral value).

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.__init__ (pygimli/physics/ert/ertIPManager.py, line 18)]
signature: def __init__(self, *args, **kwargs):

Initialize DC part of it (parent class).

Parameters
----------
fd : bool
    Frequency-domain, otherwise time-domain

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.invertTDIP (pygimli/physics/ert/ertIPManager.py, line 29)]
signature: def invertTDIP(self, ipdata='ip', **kwargs):

IP inversion in time domain.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.invertFDIP (pygimli/physics/ert/ertIPManager.py, line 50)]
signature: def invertFDIP(self, ipdata='ip', **kwargs):

IP inversion in frequency domain.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.showDCModel (pygimli/physics/ert/ertIPManager.py, line 89)]
signature: def showDCModel(self, **kwargs):

Explicitly show absolute of complex-valued inversion.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.showIPModel (pygimli/physics/ert/ertIPManager.py, line 96)]
signature: def showIPModel(self, **kwargs):

"Show IP model.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.showResults (pygimli/physics/ert/ertIPManager.py, line 108)]
signature: def showResults(self, **kwargs):

Show DC and IP results.

Parameters
----------
reskw : dict
    keyword arguments for showing resistivity image
ipkw : dict
    keyword arguments for showing IP image
**kwargs : dict
    keyword arguments for showing resistivity image

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.invert (pygimli/physics/ert/ertIPManager.py, line 134)]
signature: def invert(self, *args, **kwargs):

Carry out DC and IP inversion.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.invertIP (pygimli/physics/ert/ertIPManager.py, line 139)]
signature: def invertIP(self, **kwargs):

Invert IP data according to FD/TD settings.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.invertDC (pygimli/physics/ert/ertIPManager.py, line 146)]
signature: def invertDC(self, *args, **kwargs):

Pure direct-current (DC) inversion.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.simulate (pygimli/physics/ert/ertIPManager.py, line 151)]
signature: def simulate(self, mesh, res, m, scheme=None, **kwargs):

Forward simulation (synthetic modelling).

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.saveResult (pygimli/physics/ert/ertIPManager.py, line 184)]
signature: def saveResult(self, folder=None, *args, **kwargs):

Save all results in given or date-based folder.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.showFit (pygimli/physics/ert/ertIPManager.py, line 188)]
signature: def showFit(self, **kwargs):

Show data fit for both app. res and IP.

Forwards to showDCFit and showIPFit

Parameters
----------
ipkw : dict
    dictionary forwarded to showIPFit

Keywords
--------
dictionary forwarded to showDCFit

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.showDCFit (pygimli/physics/ert/ertIPManager.py, line 206)]
signature: def showDCFit(self, **kw):

Show DC data fit.

[docstring: pygimli.physics.ert.ertIPManager.ERTIPManager.showIPFit (pygimli/physics/ert/ertIPManager.py, line 210)]
signature: def showIPFit(self, **kw):

Show fit of IP data.

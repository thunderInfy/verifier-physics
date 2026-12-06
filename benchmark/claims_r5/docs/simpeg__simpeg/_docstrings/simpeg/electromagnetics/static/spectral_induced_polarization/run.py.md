# Docstrings from simpeg/electromagnetics/static/spectral_induced_polarization/run.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.run.spectral_ip_mappings (simpeg/electromagnetics/static/spectral_induced_polarization/run.py, line 13)]
signature: def spectral_ip_mappings(mesh, active_cells=None, inactive_eta=0.0001, inactive_tau=0.0001, inactive_c=0.0001, is_log_eta=True, is_log_tau=True, is_log_c=True, **kwargs):

Generates Mappings for Spectral Induced Polarization Simulation.
Three parameters are required to be input:
Chargeability (eta), Time constant (tau), and Frequency dependency (c).
If there is no topography (indActive is None),
model (m) can be either set to

m = np.r_[log(eta), log(tau), log(c)] or m = np.r_[eta, tau, c]

When indActive is not None, m is

m = np.r_[log(eta[indAcitve]), log(tau[indAcitve]), log(c[indAcitve])] or
m = np.r_[eta[indAcitve], tau[indAcitve], c[indAcitve]] or

TODO: Illustrate input and output variables

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.run.run_inversion (simpeg/electromagnetics/static/spectral_induced_polarization/run.py, line 86)]
signature: def run_inversion(m0, survey, actind, mesh, wires, std, eps, maxIter=15, beta0_ratio=1.0, coolingFactor=2, coolingRate=2, maxIterLS=20, maxIterCG=10, LSshorten=0.5, eta_lower=1e-05, eta_upper=1, tau_lower=1e-06, tau_upper=10.0, c_lower=0.01, c_upper=1.0, is_log_tau=True, is_log_c=True, is_log_eta=True, mref=None, alpha_s=0.0001, alpha_x=1.0, alpha_y=1.0, alpha_z=1.0):

Run Spectral Spectral IP inversion

# Docstrings from simpeg/electromagnetics/static/spectral_induced_polarization/survey.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.survey.Survey (simpeg/electromagnetics/static/spectral_induced_polarization/survey.py, line 8)]
signature: class Survey(BaseTimeSurvey):

Spectral IP survey class

Parameters
----------
source_list : list of simpeg.electromagnetic.static.spectral_induced_polarization.sources.BaseSrc
    List of SimPEG spectral IP sources
survey_geometry : {"surface", "borehole", "general"}
    Survey geometry.

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.survey.Survey.n_pulse (simpeg/electromagnetics/static/spectral_induced_polarization/survey.py, line 33)]
signature: def n_pulse(self):

Number of pulses

Returns
-------
int
    Number of pulses

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.survey.Survey.T (simpeg/electromagnetics/static/spectral_induced_polarization/survey.py, line 44)]
signature: def T(self):

Period

Returns
-------
float
    Period

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.survey.Survey.survey_geometry (simpeg/electromagnetics/static/spectral_induced_polarization/survey.py, line 55)]
signature: def survey_geometry(self):

Survey geometry

Returns
-------
str
    Survey geometry; one of {"surface", "borehole", "general"}

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.survey.Survey.survey_type (simpeg/electromagnetics/static/spectral_induced_polarization/survey.py, line 72)]
signature: def survey_type(self):

``survey_type`` has been removed.

.. important:

    The `survey_type` property has been removed. Types of sources and
    their corresponding receivers are obtained from their respective
    classes, without the need to specify the survey type.

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.survey.Survey.n_locations (simpeg/electromagnetics/static/spectral_induced_polarization/survey.py, line 89)]
signature: def n_locations(self):

Number of data locations

Returns
-------
int
    Number of data locations

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.survey.from_dc_to_sip_survey (simpeg/electromagnetics/static/spectral_induced_polarization/survey.py, line 100)]
signature: def from_dc_to_sip_survey(survey_dc, times):

Create SIP survey from DC survey geometry

Parameters
----------
dc_survey : simpeg.electromagnetics.static.resistivity.survey.Survey
    DC survey object
times : numpy.ndarray
    Time channels

Returns
-------
simpeg.electromagnetics.static.spectral_induced_polarization.survey.Survey
    An SIP survey object

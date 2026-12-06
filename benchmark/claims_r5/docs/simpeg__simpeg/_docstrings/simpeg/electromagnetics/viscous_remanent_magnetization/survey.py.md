# Docstrings from simpeg/electromagnetics/viscous_remanent_magnetization/survey.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.viscous_remanent_magnetization.survey.SurveyVRM (simpeg/electromagnetics/viscous_remanent_magnetization/survey.py, line 13)]
signature: class SurveyVRM(BaseSurvey):

Base VRM survey

Parameters
----------
source_list : list of simpeg.electromagnetic.viscous_remanent_magnetization.sources.BaseSrcVRM
    List of SimPEG VRM sources
t_active : numpy.ndarray of bool
    Active time channels used in inversion

[docstring: simpeg.electromagnetics.viscous_remanent_magnetization.survey.SurveyVRM.source_list (simpeg/electromagnetics/viscous_remanent_magnetization/survey.py, line 37)]
signature: def source_list(self):

List of VRM sources associated with the survey

Returns
-------
list of BaseSrcVRM
    List of VRM sources associated with the survey

[docstring: simpeg.electromagnetics.viscous_remanent_magnetization.survey.SurveyVRM.set_active_interval (simpeg/electromagnetics/viscous_remanent_magnetization/survey.py, line 59)]
signature: def set_active_interval(self, tmin, tmax):

Set active times using an interval

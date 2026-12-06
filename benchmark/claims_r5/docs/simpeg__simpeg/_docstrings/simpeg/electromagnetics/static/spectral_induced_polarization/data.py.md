# Docstrings from simpeg/electromagnetics/static/spectral_induced_polarization/data.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.data.Data (simpeg/electromagnetics/static/spectral_induced_polarization/data.py, line 7)]
signature: class Data(BaseData):

Data class for spectral induced polarization data

[docstring: simpeg.electromagnetics.static.spectral_induced_polarization.data.Data.index_dictionary (simpeg/electromagnetics/static/spectral_induced_polarization/data.py, line 13)]
signature: def index_dictionary(self):

Dictionary of data indices by sources and receivers. To set data using
survey parameters:

.. code::
    data = Data(survey)
    for src in survey.source_list:
        for rx in src.receiver_list:
            for t in rx.times:
                index = data.index_dictionary[src][rx][t]
                data.dobs[index] = datum

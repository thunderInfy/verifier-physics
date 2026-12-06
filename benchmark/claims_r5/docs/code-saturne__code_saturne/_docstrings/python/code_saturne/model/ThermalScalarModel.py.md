# Docstrings from python/code_saturne/model/ThermalScalarModel.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.model.ThermalScalarModel (python/code_saturne/model/ThermalScalarModel.py, line 1)]
signature: module python.code_saturne.model.ThermalScalarModel

This module defines the thermal scalar management.

This module contains the following classes and function:
- ThermalScalarModel
- ThermalScalarTestCase

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel (python/code_saturne/model/ThermalScalarModel.py, line 56)]
signature: class ThermalScalarModel(DefineUserScalarsModel, Variables, Model):

The thermal scalar could be temperature
(Celsius degrees or Kelvin) either enthalpy.

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel.__init__ (python/code_saturne/model/ThermalScalarModel.py, line 61)]
signature: def __init__(self, case):

Constructor.

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel._defaultThermalScalarValues (python/code_saturne/model/ThermalScalarModel.py, line 101)]
signature: def _defaultThermalScalarValues(self):

Return in a dictionnary which contains default values

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel._setNewThermalScalar (python/code_saturne/model/ThermalScalarModel.py, line 111)]
signature: def _setNewThermalScalar(self, thermal_scalar):

Put a new thermal scalar name on to the XML document and its dependances

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel._removeThermalTimeStep (python/code_saturne/model/ThermalScalarModel.py, line 136)]
signature: def _removeThermalTimeStep(self):

Private method : remove node 'thermal_time_step' in time_parameters
we call function from TimeStepModel

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel.thermalScalarModelsList (python/code_saturne/model/ThermalScalarModel.py, line 146)]
signature: def thermalScalarModelsList(self):

Create a tuple with the thermal scalar allowed by the calculation
features (multi-phases model, and reactive flow models).

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel.setThermalModelOutputs (python/code_saturne/model/ThermalScalarModel.py, line 162)]
signature: def setThermalModelOutputs(self, thermal_scalar):

Update the thermal model outputs in the XML document.

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel.setThermalModel (python/code_saturne/model/ThermalScalarModel.py, line 201)]
signature: def setThermalModel(self, thermal_scalar):

Update the thermal model and create the thermal scalar markup from the XML document.

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel.getThermalScalarModel (python/code_saturne/model/ThermalScalarModel.py, line 247)]
signature: def getThermalScalarModel(self):

Get name of thermal scalar (not label)

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarModel.getThermalScalarName (python/code_saturne/model/ThermalScalarModel.py, line 262)]
signature: def getThermalScalarName(self):

Get name for thermal scalar

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarTestCase (python/code_saturne/model/ThermalScalarModel.py, line 282)]
signature: class ThermalScalarTestCase(ModelTest):

    

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarTestCase.checkThermalInstantiation (python/code_saturne/model/ThermalScalarModel.py, line 285)]
signature: def checkThermalInstantiation(self):

Check whether the ThermalScalarModel class could be instantiated

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarTestCase.checkThermalScalarModelsList (python/code_saturne/model/ThermalScalarModel.py, line 293)]
signature: def checkThermalScalarModelsList(self):

Check whether the ThermalScalarModelsList could be get

[docstring: python.code_saturne.model.ThermalScalarModel.ThermalScalarTestCase.checkUpdateandGetThermalScalarModel (python/code_saturne/model/ThermalScalarModel.py, line 302)]
signature: def checkUpdateandGetThermalScalarModel(self):

Check whether a new thermal scalar could be set and get

# Docstrings from data_model/docs/generate_doc.py (Python; signature line and docstring only, code bodies not shown)

[docstring: data_model.docs.generate_doc (data_model/docs/generate_doc.py, line 1)]
signature: module data_model.docs.generate_doc

generate_doc.py - Generate documentation from XML rule files


Generates Sphinx documentation for:
- TurbulenceRules.xml
- ThermalRules.xml
- TimeSteppingRules.xml

[docstring: data_model.docs.generate_doc.TurbulenceDocGenerator._load_wall_functions (data_model/docs/generate_doc.py, line 262)]
signature: def _load_wall_functions(self):

Lire les wall functions depuis TurbulenceRules.xml

[docstring: data_model.docs.generate_doc.TurbulenceDocGenerator._get_wall_function (data_model/docs/generate_doc.py, line 274)]
signature: def _get_wall_function(self, model_name, wf_rules):

Obtenir la wall function pour un modele (modele ou groupe)

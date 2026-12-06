# Docstrings from src/ConvergenceMonitors/utils.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: get_multimodel_residuals (src/ConvergenceMonitors/utils.jl, line 12)]
signature: function get_multimodel_residuals(report)

    get_multimodel_residuals(report)

Get all residual norms for all equations of all models from a nonlinear
iteration report, scaled by their respective toelrances. The function returns a
dict of dicts with the residual norms for each equation on the form

    residuals[model][equation_type][equation][norm] = res/tol

[docstring: get_model_residuals (src/ConvergenceMonitors/utils.jl, line 37)]
signature: function get_model_residuals(report)

    get_model_residuals(report)


Get all residual norms for all equations of a model from a nonlinear
iteration report, scaled by their respective toelrances. The function returns a
dict of dicts with the residual norms for each equation on the form

    residuals[equation_type][equation][norm] = res/tol

[docstring: process_name (src/ConvergenceMonitors/utils.jl, line 79)]
signature: function process_name(name)

    process_name(name)

Process a names to be suibale as dictionary keys.

[docstring: flatten_dict (src/ConvergenceMonitors/utils.jl, line 94)]
signature: function flatten_dict(input_dict::Dict, separator::String = ".", trail = [])

    flatten_dict(input_dict::Dict, separator::String = ".", trail = [])

Flatten a dict of dicts into a vector of values and a vector of names. The names
are on the format `"key1<separator>key2<separator>key3"` and the values are the
corresponding values in the dict.

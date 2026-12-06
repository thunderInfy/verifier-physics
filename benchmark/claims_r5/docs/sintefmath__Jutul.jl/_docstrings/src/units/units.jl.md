# Docstrings from src/units/units.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: convert_to_si (src/units/units.jl, line 62)]
signature: function convert_to_si

    convert_to_si(value, unit_name::String)

Convert `value` to SI representation from value in the unit given by `unit_symbol`.

# Available units
You can get a list of all available units via `Jutul.available_units()`. The
values in Jutul itself are:

$(join(sort(collect(keys(Jutul.all_units(prefix = false)))), ", ")).

In addition units can be prefixed with standard SI prefixes. Available prefixes are:

$(join([string(k) for k in keys(Jutul.UNIT_PREFIXES)], ", ")).

This utility can also handle composite units, e.g. `"kilometer/hour"` or
`"meter/second^2"`. Note that relative temperature units (Celsius and Fahrenheit) must be
converted to absolute units (Kelvin or Rankine) before being used in composite units.

# Examples
```jldoctest
julia> convert_to_si(1.0, :hour) # Get 1 hour represented as seconds
3600.0
julia> convert_to_si(5.0, "kilometer/hour") # Get 5 kilometers per hour represented as seconds
1.3888888888888888
julia> convert_to_si(1.0, "milligram") # Get 1 milligram represented as kilograms
1.0e-6
```

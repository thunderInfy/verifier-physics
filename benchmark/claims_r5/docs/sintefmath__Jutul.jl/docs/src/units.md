# Units

Jutul assumes that all physical quantities are represented in SI units
internally (or another consistent system). To facilitate conversion between
different unit systems, Jutul provides utility functions to convert values to and
from SI units.

There are also Julia packages like
[Unitful.jl](https://github.com/JuliaPhysics/Unitful.jl) and
[DynamicQuantities.jl](https://github.com/JuliaPhysics/DynamicQuantities.jl)
that can be used to embed units in types, but these are not directly integrated
with Jutul at this time. Performing calculations with your unit system of choice
before striping units and passing values in SI to Jutul is the recommended
approach.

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

[docstring: convert_from_si (src/units/interface.jl, line 34)]
signature: function convert_from_si(value, unit_name::String)

    convert_from_si(value, unit_name::Union{Symbol, String})

Convert `value` from SI representation to the unit in `unit_symbol`.

# Examples
```jldoctest
julia> convert_from_si(3600.0, :hour) # Get 3600 s represented as hours
1.0
```

[docstring: si_unit (src/units/interface.jl, line 83)]
signature: function si_unit(uname::Symbol)

    si_unit(u::Union{String, Symbol})

Get the multiplicative SI unit conversion factor for a single unit. The return
value is given so that `x*si_unit(:name)` will convert `x` to the SI
representation of the unit with the given name. Composite units are also supported via
strings, e.g. `si_unit("feet^3/second")`.

# Examples
```jldoctest
julia> si_unit(:day) # Get days represented as seconds
86400.0
```

[docstring: @si_str (src/units/interface.jl, line 178)]
signature: macro si_str(p)

    si"kg/meter"

A string macro to convert unit strings to SI conversion factors. Convenience
function for `si_unit`.

# Examples
```jldoctest
julia> si"day" # Get days represented as seconds
86400.0
julia> si"kilometer/hour" # Get kilometers per hour represented as seconds
0.2777777777777778
julia> si"3.14*kilometer/hour" # Get 3.14 kilometers per hour represented as seconds
0.8722222222222222
julia> si"100gram + 0.1kilogram" # Get 100 grams + 0.1 kilogram represented as kilograms
0.2
```

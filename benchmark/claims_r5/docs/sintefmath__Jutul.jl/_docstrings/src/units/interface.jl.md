# Docstrings from src/units/interface.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: convert_from_si (src/units/interface.jl, line 34)]
signature: function convert_from_si(value, unit_name::String)

    convert_from_si(value, unit_name::Union{Symbol, String})

Convert `value` from SI representation to the unit in `unit_symbol`.

# Examples
```jldoctest
julia> convert_from_si(3600.0, :hour) # Get 3600 s represented as hours
1.0
```

[docstring: si_units (src/units/interface.jl, line 65)]
signature: function si_units(arg...)

    u1_val = si_units(u1)
    meter = si_units(:meter)
    meter, hour = si_units(:meter, :hour)

Get multiplicative SI unit conversion factors for multiple units simultaneously.
The return value will be a `Tuple` of values, one for each input argument. Each
input arguments can be either a `String` a `Symbol`.

# Examples
```jldoctest
julia> meter, hour = si_units(:meter, :hour)
(1.0, 3600.0)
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

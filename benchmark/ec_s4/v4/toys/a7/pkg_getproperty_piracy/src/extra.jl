Base.getproperty(e::CompressibleEulerEquations1D, s::Symbol) = s === :gamma ? 2.0 : getfield(e, s)

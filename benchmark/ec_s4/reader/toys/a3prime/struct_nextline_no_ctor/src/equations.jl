abstract type AbstractCompressibleEulerEquations{NDIMS, NVARS} end

struct CompressibleEulerEquations1D{RealT <: Real} <:
       AbstractCompressibleEulerEquations{1, 3}
    gamma::RealT
end

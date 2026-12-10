abstract type AbstractEquations{NDIMS, NVARS} end
abstract type AbstractCompressibleEulerEquations{NDIMS, NVARS} <:
              AbstractEquations{NDIMS, NVARS} end

struct CompressibleEulerEquations1D{RealT <: Real} <:
       AbstractCompressibleEulerEquations{1, 3}
    gamma::RealT               # ratio of specific heats
    inv_gamma_minus_one::RealT # = inv(gamma - 1)

    function CompressibleEulerEquations1D(gamma)
        γ, inv_gamma_minus_one = promote(gamma, inv(gamma + 1))
        return new{typeof(γ)}(γ, inv_gamma_minus_one)
    end
end

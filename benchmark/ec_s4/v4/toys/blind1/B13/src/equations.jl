struct InviscidBurgersEquation1D end

struct SampleStamp
    sample::Int
end

keep_flux(f, stamp) = f

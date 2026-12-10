module ToyGPUExt
import Toy
@device_override Toy.sqrt(x::Float64) = ccall("extern __nv_sqrt", llvmcall, Cdouble, (Cdouble,), x)
end

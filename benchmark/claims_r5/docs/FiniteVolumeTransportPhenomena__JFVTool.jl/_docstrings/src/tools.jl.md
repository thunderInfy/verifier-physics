# Docstrings from src/tools.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: fluxLimiter (src/tools.jl, line 18)]
signature: function fluxLimiter(flName::AbstractString)

fluxLimiter(flName::AbstractString)
This function returns a function handle to a flux limiter of user's
choice.
available flux limiters are: 'CHARM', 'HCUS', 'HQUICK', 'VanLeer',
'VanAlbada1', 'VanAlbada2', 'MinMod', 'SUPERBEE', 'Sweby', 'Osher',
'Koren', 'smart', 'MUSCL', 'QUICK', 'MC', and 'UMIST'.
Default limiter is 'SUPERBEE'. See:
<http://en.wikipedia.org/wiki/Flux_limiter>

[docstring: update! (src/tools.jl, line 75)]
signature: function update!(phi_old::CellValue, phi_new::CellValue)

update!(phi_old::CellValue, phi_new::CellValue)
Copies the values of the new variable into the old cell variable:
phi_old.value .= phi_new.value

[docstring: update! (src/tools.jl, line 86)]
signature: function update!(phi_old::FaceValue, phi_new::FaceValue)

update!(phi_old::FaceValue, phi_new::FaceValue)
Copies the values of the new variable into the old variable:
  phi_old.xvalue .= phi_new.xvalue
  phi_old.yvalue .= phi_new.yvalue
  phi_old.zvalue .= phi_new.zvalue

[docstring: cellVolume (src/tools.jl, line 299)]
signature: function cellVolume(m::MeshStructure)

function cellvol = cellVolume(m::MeshStructure)
returns the volume of each cell in the form of a cell variable

[docstring: reshapeCell (src/tools.jl, line 329)]
signature: function reshapeCell(m, phi)

this function reshapes a vetorized cell variable to its domain shape
matrix based on the mesh structure data; it is assumed that the phi
includes the ghost cell data as well.

[docstring: reshapeInternalCell (src/tools.jl, line 338)]
signature: function reshapeInternalCell(m, phi)

this function reshapes a vetorized cell variable to its domain shape
matrix based on the mesh structure data; it is assumed that the phi
does NOT include the ghost cell data.

[docstring: internalCells (src/tools.jl, line 345)]
signature: function internalCells(phi::CellValue)

returns the internal cells of a cell variable as an array of the same shape

[docstring: domainInt (src/tools.jl, line 362)]
signature: function domainInt(phi::CellValue)

Integrate variable phi over the domain it is defined

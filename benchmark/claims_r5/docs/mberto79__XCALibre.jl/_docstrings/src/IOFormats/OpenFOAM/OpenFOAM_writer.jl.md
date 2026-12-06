# Docstrings from src/IOFormats/OpenFOAM/OpenFOAM_writer.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: println (src/IOFormats/OpenFOAM/OpenFOAM_writer.jl, line 138)]
signature: println(io, npoints)

FoamFile
{
    version     2.0;
    format      ascii;
    class       vectorField;
    location    "constant/polyMesh";
    object      points;
}

[docstring: println (src/IOFormats/OpenFOAM/OpenFOAM_writer.jl, line 162)]
signature: println(io, length(faces))

FoamFile
{
    version     2.0;
    format      ascii;
    class       faceList;
    location    "constant/polyMesh";
    object      faces;
}

[docstring: println (src/IOFormats/OpenFOAM/OpenFOAM_writer.jl, line 204)]
signature: println(io, length(faces))

FoamFile
{
    version     2.0;
    format      ascii;
    class       labelList;
    note        "nPoints: $npoints nCells: $ncells nFaces: $nfaces nInternalFaces: $ifaces";
    location    "constant/polyMesh";
    object      owner;
}

[docstring: println (src/IOFormats/OpenFOAM/OpenFOAM_writer.jl, line 234)]
signature: println(io, ifaces)

FoamFile
{
    version     2.0;
    format      ascii;
    class       labelList;
    note        "nPoints: $npoints nCells: $ncells nFaces: $nfaces nInternalFaces: $ifaces";
    location    "constant/polyMesh";
    object      neighbour;
}

[docstring: println (src/IOFormats/OpenFOAM/OpenFOAM_writer.jl, line 257)]
signature: println(io, length(boundaries))

FoamFile
{
    version     2.0;
    format      ascii;
    class       polyBoundaryMesh;
    location    "constant/polyMesh";
    object      boundary;
}

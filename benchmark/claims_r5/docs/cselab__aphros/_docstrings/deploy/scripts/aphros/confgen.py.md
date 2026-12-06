# Docstrings from deploy/scripts/aphros/confgen.py (Python; signature line and docstring only, code bodies not shown)

[docstring: deploy.scripts.aphros.confgen.Domain (deploy/scripts/aphros/confgen.py, line 66)]
signature: class Domain:

Description of the domain size, the number of blocks and processors.
All arguments are optional but must provide enough
information to define th domain size and mesh size.

lx,ly,lz: `float`
    Domain length.
nx,ny,nz: `int`
    Number of cells in each direction.
h: `float`
    Cell length.
extent: `float`
    Maximum domain length over all directions.
bsx,bsy,bsz: `int`
    Block size in each direction.
bx,by,bz: `int`
    Number of blocks in each direction.
px,py,pz: `int`
    Number of processors in each direction.
nproc: `int`
    Number of processors.

[docstring: deploy.scripts.aphros.confgen.PartitionDomain (deploy/scripts/aphros/confgen.py, line 203)]
signature: def PartitionDomain(domain):

Partitions domain to subdomains for given number of processors
minimizing the communication area.
Returns new domain with updated px,py,pz and divided bx,by,bz.

[docstring: deploy.scripts.aphros.confgen.CheckDomain (deploy/scripts/aphros/confgen.py, line 275)]
signature: def CheckDomain(domain, fatal=True):

Reports statistics and performs quality checks of the domain:
    - number of blocks is divisible by `nproc`

Returns list of failed checks or aborts if fatal=True.

[docstring: deploy.scripts.aphros.confgen.AdjustDomainToProcessors (deploy/scripts/aphros/confgen.py, line 293)]
signature: def AdjustDomainToProcessors(domain, decrease_nproc=True, increase_size=False, nproc_factor=0.9, size_factor=1.1, verbose=True):

Adjusts the domain size and the number of processors
to make the number of blocks divisible by `domain.nproc`.

domain: `Domain`
    Domain to start from.
decrease_nproc: `bool`
    Allow less processors, down to `domain.nproc * nproc_factor`.
increase_size: `bool`
    Allow larger domain, multiply the number
    of blocks up to `size_factor`.
nproc_factor: `float`
    Factor for minimal allowed number of processors.

Returns:
newdomain: `Domain`
    Adjusted domain or None if not found.

[docstring: deploy.scripts.aphros.confgen.Geometry.Polygon (deploy/scripts/aphros/confgen.py, line 377)]
signature: def Polygon(self, origin, normal, right, normalrange, scale, polygon, **kwargs):

polygon: `list(list(float))`, polygon as list of 2D vertices
    If first and last vertices do not coincide,
    appended by the first vertex to make a loop

[docstring: deploy.scripts.aphros.confgen.Geometry.Polygon2 (deploy/scripts/aphros/confgen.py, line 395)]
signature: def Polygon2(self, origin, right, scale, polygon, **kwargs):

polygon: `list(list(float))`, polygon as list of 2D vertices
    If first and last vertices do not coincide,
    appended by the first vertex to make a loop

[docstring: deploy.scripts.aphros.confgen.Geometry.Ruled (deploy/scripts/aphros/confgen.py, line 411)]
signature: def Ruled(self, origin, normal, right, normalrange, scale0, scale1, polygon0, polygon1, **kwargs):

polygon0,polygon1: `list(list(float))`
    Polygon as lists of 2D vertices used on the opposite
    sides of the ruled surface scaled by `scale0` and `scale1`
    respectively.

[docstring: deploy.scripts.aphros.confgen.Parameters (deploy/scripts/aphros/confgen.py, line 512)]
signature: class Parameters:

Base class for parameters of a config generator.
Values of parameters are accessible as attributes:
>>> par = Parameters()
>>> par.extent = 1

[docstring: deploy.scripts.aphros.confgen.Parameters.execfile (deploy/scripts/aphros/confgen.py, line 527)]
signature: def execfile(self, path):

Executes a Python script and saves the local variables as attributes.
path: `str`
    Path to script.

[docstring: deploy.scripts.aphros.confgen.ReadConfig (deploy/scripts/aphros/confgen.py, line 541)]
signature: def ReadConfig(fpath):

Returns Config from configuration file (commands "set ...").
fpath: path to configuration file

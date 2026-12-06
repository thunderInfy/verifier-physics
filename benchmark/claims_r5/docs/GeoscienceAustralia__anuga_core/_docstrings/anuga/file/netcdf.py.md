# Docstrings from anuga/file/netcdf.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.file.netcdf (anuga/file/netcdf.py, line 1)]
signature: module anuga.file.netcdf

Read and write NetCDF NC files (netCDF4 only).

[docstring: anuga.file.netcdf.NetCDFFile (anuga/file/netcdf.py, line 22)]
signature: def NetCDFFile(file_name, netcdf_mode=netcdf_mode_r):

Return a netCDF4 Dataset handle for *file_name*.

Parameters
----------
file_name : str
    Path to the NetCDF file.
netcdf_mode : str
    Open mode: ``'r'`` (read), ``'w'`` (write), ``'a'`` (append), or the
    legacy alias ``'wl'`` which maps to write mode with NETCDF3_64BIT format.

Returns
-------
netCDF4.Dataset

[docstring: anuga.file.netcdf.Write_nc (anuga/file/netcdf.py, line 44)]
signature: class Write_nc:

Write an nc file.

Note, this should be checked to meet cdc netcdf conventions for gridded
data. http://www.cdc.noaa.gov/cdc/conventions/cdc_netcdf_standard.shtml

[docstring: anuga.file.netcdf.Write_nc.__init__ (anuga/file/netcdf.py, line 51)]
signature: def __init__(self, quantity_name, file_name, time_step_count, time_step, lon, lat):

Instantiate a Write_nc instance (NetCDF file writer).

time_step_count is the number of time steps.
time_step is the time step size

pre-condition: quantity_name must be 'HA', 'UA'or 'VA'.

[docstring: anuga.file.netcdf.Write_nc.store_timestep (anuga/file/netcdf.py, line 100)]
signature: def store_timestep(self, quantity_slice):

Write a time slice of quantity info

quantity_slice is the data to be stored at this time step

[docstring: anuga.file.netcdf.Write_nc.close (anuga/file/netcdf.py, line 117)]
signature: def close(self):

Close file underlying the class instance. 

[docstring: anuga.file.netcdf.write_elevation_nc (anuga/file/netcdf.py, line 123)]
signature: def write_elevation_nc(file_out, lon, lat, depth_vector):

Write an nc elevation file.

[docstring: anuga.file.netcdf.nc_lon_lat_header (anuga/file/netcdf.py, line 144)]
signature: def nc_lon_lat_header(outfile, lon, lat):

Write lat/lon headers to a NetCDF file.

outfile is the netcdf file handle.
lon - a list/array of the longitudes
lat - a list/array of the latitudes

# Docstrings from anuga/abstract_2d_finite_volumes/gauge.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.abstract_2d_finite_volumes.gauge (anuga/abstract_2d_finite_volumes/gauge.py, line 1)]
signature: module anuga.abstract_2d_finite_volumes.gauge

Gauge functions

High-level functions for converting gauge and sww files into timeseries plots.


Copyright 2010
Ole Nielsen, Stephen Roberts, Duncan Gray, Christopher Zoppou, James Hudson
Geoscience Australia

[docstring: anuga.abstract_2d_finite_volumes.gauge.sww2csv_gauges (anuga/abstract_2d_finite_volumes/gauge.py, line 78)]
signature: def sww2csv_gauges(sww_file, gauge_file, out_name='gauge_', quantities=None, verbose=False, use_cache=True, output_centroids=False):

Inputs:
    NOTE: if using csv2timeseries_graphs after creating csv file,
    it is essential to export quantities 'depth' and 'elevation'.
    'depth' is good to analyse gauges on land and elevation is used
    automatically by csv2timeseries_graphs in the legend.

    sww_file: path to any sww file

    gauge_file: Assumes that it follows this format
        name, easting, northing, elevation
        point1, 100.3, 50.2, 10.0
        point2, 10.3, 70.3, 78.0

    NOTE: order of column can change but names eg 'easting', 'elevation'
    must be the same! ALL lowercaps!

    out_name: prefix for output file name (default is 'gauge_')

Outputs:
    one file for each gauge/point location in the points file. They
    will be named with this format in the same directory as the 'sww_file'
        <out_name><name>.csv
    eg gauge_point1.csv if <out_name> not supplied
       myfile_2_point1.csv if <out_name> ='myfile_2_'

    They will all have a header

Usage: sww2csv_gauges(sww_file='test1.sww',
                      quantities = ['stage', 'elevation','depth','bearing'],
                      gauge_file='gauge.txt')

Interpolate the quantities at a given set of locations, given
an sww file.
The results are written to a csv file.

In the future let points be a points file.
And the user choose the quantities.

This is currently quite specific.
If it needs to be more general, change things.

This is really returning speed, not velocity.

[docstring: anuga.abstract_2d_finite_volumes.gauge.sww2timeseries (anuga/abstract_2d_finite_volumes/gauge.py, line 241)]
signature: def sww2timeseries(swwfiles, gauge_filename, production_dirs, report=None, reportname=None, plot_quantity=None, generate_fig=False, surface=None, time_min=None, time_max=None, time_thinning=1, time_unit=None, title_on=None, use_cache=False, verbose=False, output_centroids=False):

Read sww file and plot the time series for the
prescribed quantities at defined gauge locations and
prescribed time range.

Input variables:

swwfiles        - dictionary of sww files with label_ids (used in
                  generating latex output. It will be part of
                  the directory name of file_loc (typically the timestamp).
                  Helps to differentiate latex files for different
                  simulations for a particular scenario.
                - assume that all conserved quantities have been stored
                - assume each sww file has been simulated with same timestep

gauge_filename  - name of file containing gauge data
                    - easting, northing, name , elevation?
                - OR (this is not yet done)
                    - structure which can be converted to a numeric array,
                      such as a geospatial data object

production_dirs -  A list of list, example {20061101_121212: '1 in 10000',
                                            'boundaries': 'urs boundary'}
                  this will use the second part as the label and the
                  first part as the ?
                  #FIXME: Is it a list or a dictionary
                  # This is probably obsolete by now

report          - if True, then write figures to report_figures directory in
                  relevant production directory
                - if False, figures are already stored with sww file
                - default to False

reportname      - name for report if wishing to generate report

plot_quantity   - list containing quantities to plot, they must
                  be the name of an existing quantity or one of
                  the following possibilities
                - possibilities:
                    - stage; 'stage'
                    - depth; 'depth'
                    - speed; calculated as absolute momentum
                     (pointwise) divided by depth; 'speed'
                    - bearing; calculated as the angle of the momentum
                      vector (xmomentum, ymomentum) from the North; 'bearing'
                    - absolute momentum; calculated as
                      sqrt(xmomentum^2 + ymomentum^2); 'momentum'
                    - x momentum; 'xmomentum'
                    - y momentum; 'ymomentum'
                - default will be ['stage', 'speed', 'bearing']

generate_fig     - if True, generate figures as well as csv file
                 - if False, csv files created only

surface          - if True, then generate solution surface with 3d plot
                   and save to current working directory
                 - default = False

time_min         - beginning of user defined time range for plotting purposes
                    - default will be first available time found in swwfile

time_max         - end of user defined time range for plotting purposes
                    - default will be last available time found in swwfile

title_on        - if True, export standard graphics with title
                - if False, export standard graphics without title


Output:

- time series data stored in .csv for later use if required.
  Name = gauges_timeseries followed by gauge name
- latex file will be generated in same directory as where script is
  run (usually production scenario directory.
  Name = latexoutputlabel_id.tex

Other important information:

It is assumed that the used has stored all the conserved quantities
and elevation during the scenario run, i.e.
['stage', 'elevation', 'xmomentum', 'ymomentum']
If this has not occurred then sww2timeseries will not work.


Usage example
texname = sww2timeseries({project.boundary_name + '.sww': ''},
                         project.polygons_dir + sep + 'boundary_extent.csv',
                         project.anuga_dir,
                         report = False,
                         plot_quantity = ['stage', 'speed', 'bearing'],
                         time_min = None,
                         time_max = None,
                         title_on = True,
                         verbose = True)

[docstring: anuga.abstract_2d_finite_volumes.gauge.gauge_get_from_file (anuga/abstract_2d_finite_volumes/gauge.py, line 507)]
signature: def gauge_get_from_file(filename):

Read gauge locations from a CSV file.

The file must have a header row with columns ``easting``, ``northing``,
``name``, and ``elevation`` (order is flexible, case-insensitive).

Parameters
----------
filename : str
    Path to a CSV gauge file with columns: easting, northing, name,
    elevation (header row required; column order is flexible).

Returns
-------
gauges : list of [easting, northing]
locations : list of str
elev : list of float

[docstring: anuga.abstract_2d_finite_volumes.gauge._generate_figures (anuga/abstract_2d_finite_volumes/gauge.py, line 551)]
signature: def _generate_figures(plot_quantity, file_loc, report, reportname, surface, leg_label, f_list, gauges, locations, elev, gauge_index, production_dirs, time_min, time_max, time_unit, title_on, label_id, generate_fig, verbose):

Generate figures based on required quantities and gauges for each sww file.

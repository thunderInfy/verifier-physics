# Docstrings from anuga/abstract_2d_finite_volumes/util.py (Python; signature line and docstring only, code bodies not shown)

[docstring: anuga.abstract_2d_finite_volumes.util (anuga/abstract_2d_finite_volumes/util.py, line 1)]
signature: module anuga.abstract_2d_finite_volumes.util

This module contains various auxiliary function used by pyvolution.

It is also a clearing house for functions that may later earn a module
of their own.

[docstring: anuga.abstract_2d_finite_volumes.util.multiple_replace (anuga/abstract_2d_finite_volumes/util.py, line 41)]
signature: def multiple_replace(text, dictionary):

Multiple replace of words in text

text:       String to be modified
dictionary: Mapping of words that are to be substituted

Python Cookbook 3.14 page 88 and page 90
http://code.activestate.com/recipes/81330/

[docstring: anuga.abstract_2d_finite_volumes.util.apply_expression_to_dictionary (anuga/abstract_2d_finite_volumes/util.py, line 63)]
signature: def apply_expression_to_dictionary(expression, dictionary):

Apply arbitrary expression to values of dictionary

Given an expression in terms of the keys, replace key by the
corresponding values and evaluate.

expression: Arbitrary, e.g. arithmetric, expression relating keys
            from dictionary.

dictionary: Mapping between symbols in expression and objects that
            will be evaluated by expression.
            Values in dictionary must support operators given in
            expression e.g. by overloading

Due to a limitation with numeric, this can not evaluate 0/0
In general, the user can fix by adding 1e-30 to the numerator.
SciPy core can handle this situation.

[docstring: anuga.abstract_2d_finite_volumes.util.get_textual_float (anuga/abstract_2d_finite_volumes/util.py, line 107)]
signature: def get_textual_float(value, format='%.2f'):

Get textual representation of floating point numbers
and accept None as valid entry

format is a string - default = '%.2f'

[docstring: anuga.abstract_2d_finite_volumes.util.check_list (anuga/abstract_2d_finite_volumes/util.py, line 139)]
signature: def check_list(quantity):

Check that input quantities in quantity list are possible
    

[docstring: anuga.abstract_2d_finite_volumes.util.calc_bearing (anuga/abstract_2d_finite_volumes/util.py, line 158)]
signature: def calc_bearing(uh, vh):

Calculate velocity bearing from North
    

[docstring: anuga.abstract_2d_finite_volumes.util.add_directories (anuga/abstract_2d_finite_volumes/util.py, line 176)]
signature: def add_directories(root_directory, directories):

Add the first sub-directory in 'directories' to root_directory.
Then add the second sub-directory to the accumulating path and so on.

Return the path of the final directory.

This is handy for specifying and creating a directory where data will go.

[docstring: anuga.abstract_2d_finite_volumes.util.store_parameters (anuga/abstract_2d_finite_volumes/util.py, line 193)]
signature: def store_parameters(verbose=False, **kwargs):

Temporary Interface to new location

[docstring: anuga.abstract_2d_finite_volumes.util.remove_lone_verts (anuga/abstract_2d_finite_volumes/util.py, line 205)]
signature: def remove_lone_verts(verts, triangles, number_of_full_nodes=None):

Removes vertices that are not associated with any triangles.

verts is a list/array of points.
triangles is a list of 3 element tuples.  Each tuple represents a triangle.
number_of_full_nodes relate to parallelism when a mesh has an
    extra layer of ghost points.

[docstring: anuga.abstract_2d_finite_volumes.util.get_centroid_values (anuga/abstract_2d_finite_volumes/util.py, line 259)]
signature: def get_centroid_values(x, triangles):

Compute centroid values from vertex values

x: Values at vertices of triangular mesh
triangles: Nx3 integer array pointing to vertex information
for each of the N triangels. Elements of triangles are
indices into x

[docstring: anuga.abstract_2d_finite_volumes.util.csv2timeseries_graphs (anuga/abstract_2d_finite_volumes/util.py, line 303)]
signature: def csv2timeseries_graphs(directories_dic=None, output_dir='', base_name=None, plot_numbers='', quantities=None, extra_plot_name='', assess_all_csv_files=True, create_latex=False, verbose=False):

Read in csv files that have the right header information and
plot time series such as Stage, Speed, etc. Will also plot several
time series on one plot. Filenames must follow this convention,
<base_name><plot_number>.csv eg gauge_timeseries3.csv

NOTE: relies that 'elevation' is in the csv file!

Each file represents a location and within each file there are
time, quantity columns.

For example:
if "directories_dic" defines 4 directories and in each directories
there is a csv files corresponding to the right "plot_numbers",
this will create a plot with 4 lines one for each directory AND
one plot for each "quantities".  ??? FIXME: unclear.

Usage:
    csv2timeseries_graphs(directories_dic={'slide'+sep:['Slide',0, 0],
                                   'fixed_wave'+sep:['Fixed Wave',0,0]},
                        output_dir='fixed_wave'+sep,
                        base_name='gauge_timeseries_',
                        plot_numbers='',
                        quantities=['stage','speed'],
                        extra_plot_name='',
                        assess_all_csv_files=True,
                        create_latex=False,
                        verbose=True)
        this will create one plot for stage with both 'slide' and
        'fixed_wave' lines on it for stage and speed for each csv
        file with 'gauge_timeseries_' as the prefix. The graghs
        will be in the output directory 'fixed_wave' and the graph
        axis will be determined by assessing all the

ANOTHER EXAMPLE
    new_csv2timeseries_graphs(directories_dic={'slide'+sep:['Slide',0, 0],
                                   'fixed_wave'+sep:['Fixed Wave',0,0]},
                        output_dir='fixed_wave'+sep,
                        base_name='gauge_timeseries_',
                        plot_numbers=['1-3'],
                        quantities=['stage','speed'],
                        extra_plot_name='',
                        assess_all_csv_files=False,
                        create_latex=False,
                        verbose=True)
    This will plot csv files called gauge_timeseries_1.csv and
    gauge_timeseries3.csv from both 'slide' and 'fixed_wave' directories
    to 'fixed_wave'. There will be 4 plots created two speed and two stage
    one for each csv file. There will be two lines on each of these plots.
    And the axis will have been determined from only these files, had
    assess_all_csv_files = True all csv file with 'gauges_timeseries_' prefix
    would of been assessed.

ANOTHER EXAMPLE
     csv2timeseries_graphs({'J:'+sep+'anuga_validation'+sep:['new',20,-.1],
                               'J:'+sep+'conical_island'+sep:['test',0,0]},
                               output_dir='',
                               plot_numbers=['1','3'],
                               quantities=['stage','depth','bearing'],
                               base_name='gauge_b',
                               assess_all_csv_files=True,
                              verbose=True)

        This will produce one plot for each quantity (therefore 3) in the
        current directory, each plot will have 2 lines on them. The first
        plot named 'new' will have the time offseted by 20secs and the stage
        height adjusted by -0.1m

Inputs:
    directories_dic: dictionary of directory with values (plot
                     legend name for directory), (start time of
                     the time series) and the (value to add to
                     stage if needed). For example
                     {dir1:['Anuga_ons',5000, 0],
                      dir2:['b_emoth',5000,1.5],
                      dir3:['b_ons',5000,1.5]}
                     Having multiple directories defined will plot them on
                     one plot, therefore there will be 3 lines on each of
                     these plot. If you only want one line per plot call
                     csv2timeseries_graph separately for each directory,
                     eg only have one directory in the 'directories_dic' in
                     each call.

    output_dir: directory for the plot outputs. Only important to define when
                you have more than one directory in your directories_dic, if
                you have not defined it and you have multiple directories in
                'directories_dic' there will be plots in each directory,
                however only one directory will contain the complete
                plot/graphs.

    base_name: Is used a couple of times.
               1) to find the csv files to be plotted if there is no
                  'plot_numbers' then csv files with 'base_name' are plotted
               2) in the title of the plots, the length of base_name is
                  removed from the front of the filename to be used in the
                  title.
               This could be changed if needed.
               Note is ignored if assess_all_csv_files=True

    plot_numbers: a String list of numbers to plot. For example
                  [0-4,10,15-17] will read and attempt to plot
                  the follow 0,1,2,3,4,10,15,16,17
                  NOTE: if no plot numbers this will create one plot per
                        quantity, per gauge

    quantities: Will get available quantities from the header in the csv
                file.  Quantities must be one of these.
                NOTE: ALL QUANTITY NAMES MUST BE lower case!

    extra_plot_name: A string that is appended to the end of the
                     output filename.

    assess_all_csv_files: if true it will read ALL csv file with
                         "base_name", regardless of 'plot_numbers'
                          and determine a uniform set of axes for
                          Stage, Speed and Momentum. IF FALSE it
                          will only read the csv file within the
                         'plot_numbers'

    create_latex: NOT IMPLEMENTED YET!! sorry Jane....

OUTPUTS: saves the plots to
          <output_dir><base_name><plot_number><extra_plot_name>.png

[docstring: anuga.abstract_2d_finite_volumes.util.get_min_max_values (anuga/abstract_2d_finite_volumes/util.py, line 732)]
signature: def get_min_max_values(list=None):

Returns the min and max of the list it was provided.

[docstring: anuga.abstract_2d_finite_volumes.util.get_runup_data_for_locations_from_file (anuga/abstract_2d_finite_volumes/util.py, line 742)]
signature: def get_runup_data_for_locations_from_file(gauge_filename, sww_filename, runup_filename, size=10, verbose=False):

this will read a csv file with the header x,y. Then look in a square
'size'x2 around this position for the 'max_inundaiton_height' in the
'sww_filename' and report the findings in the 'runup_filename'.

WARNING: NO TESTS!

[docstring: anuga.abstract_2d_finite_volumes.util.sww2csv_gauges (anuga/abstract_2d_finite_volumes/util.py, line 788)]
signature: def sww2csv_gauges(sww_file, gauge_file, out_name='gauge_', quantities=['stage', 'depth', 'elevation', 'xmomentum', 'ymomentum'], verbose=False, use_cache=True):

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

[docstring: anuga.abstract_2d_finite_volumes.util.sww2timeseries (anuga/abstract_2d_finite_volumes/util.py, line 844)]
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

[docstring: anuga.abstract_2d_finite_volumes.util.greens_law (anuga/abstract_2d_finite_volumes/util.py, line 975)]
signature: def greens_law(d1, d2, h1, verbose=False):

Green's Law

Green's Law allows an approximation of wave amplitude at
a given depth based on the fourh root of the ratio of two depths
and the amplitude at another given depth.

Note, wave amplitude is equal to stage.

Inputs:

d1, d2 - the two depths
h1     - the wave amplitude at d1
h2     - the derived amplitude at d2

h2 = h1 (d1/d2)^(1/4), where d2 cannot equal 0.

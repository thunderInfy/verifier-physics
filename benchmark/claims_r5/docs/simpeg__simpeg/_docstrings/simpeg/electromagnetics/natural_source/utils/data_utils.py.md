# Docstrings from simpeg/electromagnetics/natural_source/utils/data_utils.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.electromagnetics.natural_source.utils.data_utils.rotate_data (simpeg/electromagnetics/natural_source/utils/data_utils.py, line 19)]
signature: def rotate_data(NSEMdata, rot_angle):

Function that rotates clockwise by rotation angle
    (- negative for a counter-clockwise rotation)

:param simpeg.electromagnetics.natural_source.Data NSEMdata: NSEM data object to process
:param float rot_angle: Rotation angel in degrees, positive for clockwise rotation

[docstring: simpeg.electromagnetics.natural_source.utils.data_utils.extract_data_info (simpeg/electromagnetics/natural_source/utils/data_utils.py, line 52)]
signature: def extract_data_info(NSEMdata):

Simple function that extracts data, frequency and receiver type lists.

Useful when assigning uncertainties to data based on frequencies and
receiver types.

:param simpeg.electromagnetics.natural_source.Data NSEMdata: NSEM data object to process

[docstring: simpeg.electromagnetics.natural_source.utils.data_utils.resample_data (simpeg/electromagnetics/natural_source/utils/data_utils.py, line 78)]
signature: def resample_data(NSEMdata, locs='All', freqs='All', rxs='All', verbose=False):

Function that selects locations from all the receivers in the survey
(uses the numerator location as a reference). Also gives the option
of selecting frequencies and receiver.

:param simpeg.electromagnetics.natural_source.Data NSEMdata: NSEM data object to process

:param locs: receiver locations to use (default is 'All' locations)
:type locs: numpy.ndarray, optional
:param freqs: frequencies to use (default is 'All' frequencies))
:type freqs: numpy.ndarray, optional
:param rxs: list of receiver sting types to use (default is 'All' types).
    Can be any componation of ['zxx','zxy','zyx','zyy','tzx','tzy']
:type rxs: str, optional

[docstring: simpeg.electromagnetics.natural_source.utils.data_utils.convert3Dto1Dobject (simpeg/electromagnetics/natural_source/utils/data_utils.py, line 218)]
signature: def convert3Dto1Dobject(NSEMdata, rxType3D='yx'):

Function that converts a 3D NSEMdata of a list of
1D NSEMdata objects for running 1D inversions for.

:param simpeg.electromagnetics.natural_source.Data NSEMdata: NSEM data object to process

:param rxType3D: component of the NSEMdata to use.
    Can be 'xy', 'yx' or 'det'
:type rxType3D: str, optional

[docstring: simpeg.electromagnetics.natural_source.utils.data_utils.skindepth (simpeg/electromagnetics/natural_source/utils/data_utils.py, line 304)]
signature: def skindepth(rho, freq):

Function to calculate the skindepth of EM waves

[docstring: simpeg.electromagnetics.natural_source.utils.data_utils.rec_to_ndarr (simpeg/electromagnetics/natural_source/utils/data_utils.py, line 309)]
signature: def rec_to_ndarr(rec_arr, data_type=float):

Function to transform a numpy record array to a nd array.

[docstring: simpeg.electromagnetics.natural_source.utils.data_utils.plotImpAppRes (simpeg/electromagnetics/natural_source/utils/data_utils.py, line 440)]
signature: def plotImpAppRes(dataArrays, plotLoc, textStr=None):

Plots amplitude impedance and phase

[docstring: simpeg.electromagnetics.natural_source.utils.data_utils.printTime (simpeg/electromagnetics/natural_source/utils/data_utils.py, line 522)]
signature: def printTime():

Small function to print the current time

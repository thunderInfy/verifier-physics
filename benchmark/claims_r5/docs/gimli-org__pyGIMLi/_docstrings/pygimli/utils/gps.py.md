# Docstrings from pygimli/utils/gps.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.utils.gps (pygimli/utils/gps.py, line 1)]
signature: module pygimli.utils.gps

Utility methods to read GPS data and convert them via pyproj.

[docstring: pygimli.utils.gps.findUTMZone (pygimli/utils/gps.py, line 14)]
signature: def findUTMZone(lon, lat):

Find utm zone for lon and lat values.

lon -180 -- -174 -> 1 ... 174 -- 180 -> 60
lat < 0 hemisphere = S, > 0 hemisphere = N

Parameters
----------
lon : float
lat : float

Returns
-------
str :
    zone + hemisphere

[docstring: pygimli.utils.gps.getUTMProjection (pygimli/utils/gps.py, line 37)]
signature: def getUTMProjection(zone, ellps='WGS84'):

Create and return the current coordinate projection.

This is a proxy for pyproj.

Parameters
----------
utmZone : str
    Zone for for UTM

ellipsoid : str
    ellipsoid based on ['wgs84']

Returns
-------
Pyproj Projection

[docstring: pygimli.utils.gps.getProjection (pygimli/utils/gps.py, line 59)]
signature: def getProjection(name, ref=None, **kwargs):

Syntactic sugar to get some default Projections.

[docstring: pygimli.utils.gps._getXMLData (pygimli/utils/gps.py, line 78)]
signature: def _getXMLData(ele, name, default):

Extract a named text value from an XML DOM element.

Parameters
----------
ele : xml.dom.Element
    DOM element to search within.
name : str
    Tag name whose text content is sought.
default :
    Value to return when the tag is absent.

Returns
-------
str or type(default)
    Text content of the first matching child element, or *default*.

[docstring: pygimli.utils.gps._extractWPTS (pygimli/utils/gps.py, line 101)]
signature: def _extractWPTS(wpts):

Handler for Waypoints in gpx xml-dom.

[docstring: pygimli.utils.gps.readGPX (pygimli/utils/gps.py, line 125)]
signature: def readGPX(fileName):

Extract GPS Waypoint from GPS Exchange Format (GPX).

Currently only simple waypoint extraction is supported.

<gpx version="1.0" creator="creator">

<metadata>
<name>Name</name>
</metadata>
<wpt lat="51." lon="11.">
<name>optional</name>
<time>optional</time>
<description>optional</description>
</wpt>

</gpx>

[docstring: pygimli.utils.gps.readSimpleLatLon (pygimli/utils/gps.py, line 159)]
signature: def readSimpleLatLon(filename, verbose=False):

Read Lat Lon coordinates from file.

Try converting automatic.
To be sure, provide format without "d" to ensure floating point format:

lon lat

or

marker lat lon

Returns
-------
list: []
    lon lat name time

[docstring: pygimli.utils.gps.GK2toUTM (pygimli/utils/gps.py, line 223)]
signature: def GK2toUTM(ea, no=None, zone=32):

Transform Gauss-Krueger zone 2 into UTM (for backward compatibility).

[docstring: pygimli.utils.gps.GK3toUTM (pygimli/utils/gps.py, line 228)]
signature: def GK3toUTM(ea, no=None, zone=32):

Transform Gauss-Krueger zone 3 into UTM (for backward compatibility).

[docstring: pygimli.utils.gps.GK4toUTM (pygimli/utils/gps.py, line 233)]
signature: def GK4toUTM(ea, no=None, zone=32):

Transform Gauss-Krueger zone 4 into UTM (for backward compatibility).

[docstring: pygimli.utils.gps.GK5toUTM (pygimli/utils/gps.py, line 237)]
signature: def GK5toUTM(ea, no=None, zone=32):

Transform Gauss-Krueger zone 5 into UTM (for backward compatibility).

[docstring: pygimli.utils.gps.GKtoUTM (pygimli/utils/gps.py, line 242)]
signature: def GKtoUTM(ea, no=None, zone=32, gk=None, gkzone=None):

Transform any Gauss-Krueger to UTM autodetect GK zone from offset.

[docstring: pygimli.utils.gps.convddmm (pygimli/utils/gps.py, line 275)]
signature: def convddmm(num):

Convert numeric position into degree and minute.

[docstring: pygimli.utils.gps.readGeoRefTIF (pygimli/utils/gps.py, line 282)]
signature: def readGeoRefTIF(file_name):

Read geo-referenced TIFF file and return image and bbox.

plt.imshow(im, ext = bbox.ravel()), bbox might need transform.

[docstring: pygimli.utils.gps.readCoordsFromKML (pygimli/utils/gps.py, line 306)]
signature: def readCoordsFromKML(xmlfile, zone=32, ellps='WGS84'):

Read coordinates from KML file and return UTM coordinates.

Parameters
----------
xmlfile : str
    XML or KML file
zone : int [32]
    UTM zone

Returns
-------
pos : np.array (Nx3)
    matrix of x, y, z positions

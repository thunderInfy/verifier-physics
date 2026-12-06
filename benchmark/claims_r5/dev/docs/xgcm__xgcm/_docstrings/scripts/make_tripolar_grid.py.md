# Docstrings from scripts/make_tripolar_grid.py (Python; signature line and docstring only, code bodies not shown)

[docstring: scripts.make_tripolar_grid (scripts/make_tripolar_grid.py, line 1)]
signature: module scripts.make_tripolar_grid

Generate the tripolar-grid hero figure for ``docs/grid_topology.md``.

A single publication-quality figure is written to ``docs/images``:

* ``tripolar_grid.png`` -- an *idealized* tripolar grid rendered on a shaded
  3-D globe (hand-rolled orthographic projection, pure numpy + matplotlib).
  South of a join latitude the mesh is an ordinary spherical lat-lon grid;
  north of it a **bipolar Arctic cap** carries the grid's two displaced
  northern poles, joined by the **bipolar seam**. Together with the ordinary
  South Pole those are the three singularities that make the grid *tripolar*.

The cap is a faithful port of the Murray (1996) / MOM6 bipolar projection
(``ocean_grid_generator.py``, Niki Zadeh, NOAA-GFDL). A *logical* regular
spherical cap -- columns at the very same longitudes as the regular meridians,
rows running from the join latitude ``PHI_J`` up to the logical North Pole --
is carried conformally onto the sphere so that the map is the **identity on
the join parallel** (a point at ``PHI_J`` maps to itself). Consequently every
cap meridian continues its southern meridian with no gap, the join circle is a
single shared grid line, and the single logical North-Pole point opens into the
**bipolar seam** running between the two displaced poles. No map data, cartopy
or basemap is used -- the globe is shaded and projected by hand so the script
has only numpy + matplotlib as dependencies.

    python scripts/make_tripolar_grid.py

[docstring: scripts.make_tripolar_grid.sphere_xyz (scripts/make_tripolar_grid.py, line 79)]
signature: def sphere_xyz(lon, lat):

(lon, lat) in degrees -> unit-sphere Cartesian, stacked on last axis.

[docstring: scripts.make_tripolar_grid.project (scripts/make_tripolar_grid.py, line 94)]
signature: def project(lon, lat):

Orthographic screen coords; back-hemisphere points become NaN so that
polylines are split at the horizon and hidden lines drop out.

[docstring: scripts.make_tripolar_grid._mdist (scripts/make_tripolar_grid.py, line 121)]
signature: def _mdist(x1, x2):

Positive angular distance modulo 360 deg.

[docstring: scripts.make_tripolar_grid.bipolar_projection (scripts/make_tripolar_grid.py, line 126)]
signature: def bipolar_projection(lamg, phig, lon_bp=LON_BP, rp=RP):

Map logical cap coords (lamg, phig) [deg] -> geographic (lon, lat) [deg].

``lamg`` spans a full 360 deg starting at ``lon_bp``; ``phig`` runs from the
join latitude ``PHI_J`` up to 90. On the join parallel the map is the
identity, so cap grid lines join the regular grid with no discontinuity.

[docstring: scripts.make_tripolar_grid.cap_meridians (scripts/make_tripolar_grid.py, line 162)]
signature: def cap_meridians(n_pts=400):

Cap pseudo-meridians: constant-``lamg`` curves from the join up to a
pole. Uses the *same* longitudes as the regular meridians so each one
continues its southern partner. The two pole longitudes are degenerate
(they collapse to the displaced poles) and so are skipped.

[docstring: scripts.make_tripolar_grid.cap_parallels (scripts/make_tripolar_grid.py, line 177)]
signature: def cap_parallels(phigs=(70.5, 76.0, 81.0, 85.0, 88.0), n_pts=800):

Cap pseudo-parallels: constant-``phig`` curves (the nested bipolar ovals
around the two displaced poles). ``phig = PHI_J`` is the join circle itself
and is drawn separately, so it is excluded here.

[docstring: scripts.make_tripolar_grid.seam_curve (scripts/make_tripolar_grid.py, line 188)]
signature: def seam_curve(n_pts=300):

The bipolar seam: the fold of the logical North-Pole row. It runs up the
LON_BP meridian from PHI_J to the geographic North Pole and back down the
LON_BP + 180 meridian to PHI_J.

[docstring: scripts.make_tripolar_grid.shaded_globe_image (scripts/make_tripolar_grid.py, line 226)]
signature: def shaded_globe_image(n=900):

Lambert-shaded ocean disk as an RGBA image on screen coords [-1, 1].

[docstring: scripts.make_tripolar_grid.verify_join_continuity (scripts/make_tripolar_grid.py, line 249)]
signature: def verify_join_continuity():

Assert C0 continuity of every cap meridian with its southern partner at
the join latitude, and that the outermost cap parallel is exactly PHI_J.
Prints the worst mismatch (must be ~0).

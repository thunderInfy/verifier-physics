# Docstrings from python/code_saturne/gui/case/MeshViewerDialog.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.gui.case.MeshViewerDialog (python/code_saturne/gui/case/MeshViewerDialog.py, line 1)]
signature: module python.code_saturne.gui.case.MeshViewerDialog

MeshViewerDialog — Mesh visualization window integrated into the GUI
====================================================================

This module provides a 3D Code_Saturne mesh visualization window
based on pyvista/pyvistaqt, integrated into the PyQt GUI.

Optional dependencies (buttons disabled if unavailable):
    pip install pyvista pyvistaqt

Supported mesh format:
    Code_Saturne native .csm file (Big Endian binary format)
    Advantage over .med: directly exposes all boundary faces
    via face_cells[i][1]==0, including polyhedron faces.

Three usage modes
-----------------
1. Boundary face groups mode (SolutionDomainView)
   - Displays colored boundary face groups
   - Click to highlight, automatic legend
   - List of boundary zones if case is provided

2. Boundary zones mode (LocalizationView)
   - OR/AND/NOT expression parser on group names
   - Selected zone highlighted, rest translucent

3. Probes mode (OutputControlView)
   - 3D spheres per probe, red highlight on click
   - Add/remove probes dialog
   - Save to setup.xml + GUI sync via probes_updated signal

Important technical points
--------------------------
- QTimer.singleShot(300, ...): avoids white screen by letting exec_()
  open the window before the first VTK render
- MeshLoaderThread: CSM parsing + subsets/group_pairs/spheres precomputation
  in a background thread to keep GUI responsive
- Pre-extracted subsets and group_pairs: max 2 add_mesh calls on click
- Individual actors per probe: required for add/delete/highlight
- Signal disconnection in closeEvent: prevents VTK crashes on teardown

[docstring: python.code_saturne.gui.case.MeshViewerDialog.eval_profile_formula (python/code_saturne/gui/case/MeshViewerDialog.py, line 80)]
signature: def eval_profile_formula(formula, nb_points, notebook_vars=None):

Evaluate mathematical formula for 1D profile where parameter s in [0, 1].

Parameters
----------
formula : str
    Formula defining x, y, z as a function of s.
    Supports C/Python syntax, semicolons, comments (# or //), and power (^).
nb_points : int, optional
    Number of points along the segment, default 200 (minimum 2).
notebook_vars : dict, optional
    Dictionary of notebook variables/constants.

Returns
-------
np.ndarray of shape (nb_points, 3)
    Array of (x, y, z) coordinates.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshLoaderThread (python/code_saturne/gui/case/MeshViewerDialog.py, line 181)]
signature: class MeshLoaderThread(QThread):

Asynchronous loader thread for CSM mesh.

Performs in the background thread (without blocking the GUI):
1. Binary .csm file parsing
2. PyVista grid construction
3. Pre-extraction of subsets and group_pairs per group
4. Precomputation of pyvista spheres for probes

Signals
-------
finished(grid, gc_to_name, name_to_tags, subsets, group_pairs, probe_spheres)
error(traceback_str)

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshLoaderThread.__init__ (python/code_saturne/gui/case/MeshViewerDialog.py, line 203)]
signature: def __init__(self, csm_file, probes=None):

Parameters
----------
csm_file : str
    Path to the .csm file
probes : list of (str, float, float, float) or None
    List of probes (label, x, y, z) for sphere precomputation

[docstring: python.code_saturne.gui.case.MeshViewerDialog.AddProbeDialog (python/code_saturne/gui/case/MeshViewerDialog.py, line 245)]
signature: class AddProbeDialog(QDialog):

Input dialog for adding a new monitoring probe.

Fields: Label (str), X (float), Y (float), Z (float)
Validation: numeric coordinates, non-empty label

[docstring: python.code_saturne.gui.case.MeshViewerDialog.AddProbeDialog._on_accept (python/code_saturne/gui/case/MeshViewerDialog.py, line 280)]
signature: def _on_accept(self):

Validate inputs before accepting.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.AddProbeDialog.get_probe (python/code_saturne/gui/case/MeshViewerDialog.py, line 295)]
signature: def get_probe(self):

Return (label, x, y, z) after validation.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog (python/code_saturne/gui/case/MeshViewerDialog.py, line 327)]
signature: class MeshViewerDialog(QDialog):

3D floating visualization window for Code_Saturne mesh.

Uses native .csm format for boundary face extraction.
Three modes based on constructor parameters.

Signals
-------
probes_updated : pyqtSignal
    Emitted after saving probes → triggers refresh in
    OutputControlView._refresh_monitoring_table()

Constructor Parameters
----------------------
parent : QWidget
    Parent widget (calling GUI view)
csm_file : str
    Path to the .csm file to visualize
zone_label : str or None
    Boundary zone label to pre-select (zones mode)
zone_expr : str or None
    Boundary zone expression (zones mode)
case : QtCase or None
    Code_Saturne case object (required to load zones and save probes)
probes : list of (str, float, float, float) or None
    List of probes (label, x, y, z) — activates probes mode

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._build_loading_ui (python/code_saturne/gui/case/MeshViewerDialog.py, line 455)]
signature: def _build_loading_ui(self):

Display a message while loading mesh.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_mesh_loaded (python/code_saturne/gui/case/MeshViewerDialog.py, line 463)]
signature: def _on_mesh_loaded(self, grid, gc_to_name, name_to_tags, subsets, group_pairs, probe_spheres):

Callback called when thread has finished loading mesh.
Stores data and builds UI.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_mesh_error (python/code_saturne/gui/case/MeshViewerDialog.py, line 481)]
signature: def _on_mesh_error(self, error_msg):

Callback on loading error.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._build_ui (python/code_saturne/gui/case/MeshViewerDialog.py, line 490)]
signature: def _build_ui(self):

Build main UI with left panel and 3D viewer.

Note on QTimer.singleShot:
    PyVista rendering must be triggered AFTER exec_() makes
    the window visible. Without this delay, rendering happens in
    an unmapped widget and the screen remains blank.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._build_stl_panel (python/code_saturne/gui/case/MeshViewerDialog.py, line 557)]
signature: def _build_stl_panel(self, left):

Build left panel in STL visualization mode.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._build_group_panel (python/code_saturne/gui/case/MeshViewerDialog.py, line 701)]
signature: def _build_group_panel(self, left):

Build left panel in boundary face groups / boundary zones mode.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._build_probe_panel (python/code_saturne/gui/case/MeshViewerDialog.py, line 734)]
signature: def _build_probe_panel(self, left):

Build left panel in probes mode.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._build_profile_panel (python/code_saturne/gui/case/MeshViewerDialog.py, line 793)]
signature: def _build_profile_panel(self, left):

Build left panel in profiles mode.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_wireframe_toggled (python/code_saturne/gui/case/MeshViewerDialog.py, line 851)]
signature: def _on_wireframe_toggled(self, checked):

Slot called when Show wireframe checkbox changes.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_volume_toggled (python/code_saturne/gui/case/MeshViewerDialog.py, line 862)]
signature: def _on_volume_toggled(self, checked):

Slot called when Translucent volume checkbox changes.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog.set_wireframe (python/code_saturne/gui/case/MeshViewerDialog.py, line 873)]
signature: def set_wireframe(self, enable):

Set wireframe display and re-render.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog.set_volume (python/code_saturne/gui/case/MeshViewerDialog.py, line 888)]
signature: def set_volume(self, enable):

Set translucent volume display and re-render.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_stl_toggled (python/code_saturne/gui/case/MeshViewerDialog.py, line 903)]
signature: def _on_stl_toggled(self, checked):

Slot called when Show STL object checkbox changes.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_stl_rep_changed (python/code_saturne/gui/case/MeshViewerDialog.py, line 909)]
signature: def _on_stl_rep_changed(self, index):

Slot called when STL representation combo changes.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_seeds_toggled (python/code_saturne/gui/case/MeshViewerDialog.py, line 916)]
signature: def _on_seeds_toggled(self, checked):

Slot called when Show seed points checkbox changes.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_profile_display_mode_changed (python/code_saturne/gui/case/MeshViewerDialog.py, line 922)]
signature: def _on_profile_display_mode_changed(self, index):

Slot called when profile display mode combo box changes.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog.set_profile_display_mode (python/code_saturne/gui/case/MeshViewerDialog.py, line 929)]
signature: def set_profile_display_mode(self, mode):

Set profile display mode ('line' or 'points') and re-render.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._build_fallback_ui (python/code_saturne/gui/case/MeshViewerDialog.py, line 942)]
signature: def _build_fallback_ui(self):

Fallback UI displayed if pyvista/pyvistaqt are not installed.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._build_error_ui (python/code_saturne/gui/case/MeshViewerDialog.py, line 954)]
signature: def _build_error_ui(self, error_msg):

UI displayed on mesh loading error.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._load_zones (python/code_saturne/gui/case/MeshViewerDialog.py, line 964)]
signature: def _load_zones(self):

Load boundary zones from setup.xml via LocalizationModel.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._get_camera_state (python/code_saturne/gui/case/MeshViewerDialog.py, line 981)]
signature: def _get_camera_state(self):

Save current camera state.
Returns None if plotter is not yet initialized.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._set_camera_state (python/code_saturne/gui/case/MeshViewerDialog.py, line 995)]
signature: def _set_camera_state(self, state):

Restore camera state saved by _get_camera_state.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._reset_camera (python/code_saturne/gui/case/MeshViewerDialog.py, line 1006)]
signature: def _reset_camera(self):

Reset camera to isometric view (connected to reset button).

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._probe_radius (python/code_saturne/gui/case/MeshViewerDialog.py, line 1013)]
signature: def _probe_radius(self):

Compute probe sphere radius.
Proportional to mesh bounding box diagonal (0.5%) to automatically
adapt to geometry scale.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._finalize_render (python/code_saturne/gui/case/MeshViewerDialog.py, line 1033)]
signature: def _finalize_render(self, cam):

Finalize render: reset clipping range, camera, then call render().

On first render (_first_render=True), forces view_isometric().
Afterwards, restores saved camera state to preserve viewpoint.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._show_all (python/code_saturne/gui/case/MeshViewerDialog.py, line 1052)]
signature: def _show_all(self):

Display all face groups in solid colors with legend.
Uses subsets pre-extracted in thread (1 add_mesh call per group).

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_group_selected (python/code_saturne/gui/case/MeshViewerDialog.py, line 1080)]
signature: def _on_group_selected(self, row):

Highlight selected group in the list.

Uses group_pairs pre-extracted in thread:
- group faces: solid color, black edges
- remaining faces: translucent gray (opacity 0.3)
→ Only 2 add_mesh calls, no extract_cells on click.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_zone_selected (python/code_saturne/gui/case/MeshViewerDialog.py, line 1122)]
signature: def _on_zone_selected(self, row):

Callback when user selects a boundary zone.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._show_zone (python/code_saturne/gui/case/MeshViewerDialog.py, line 1132)]
signature: def _show_zone(self, label, expr):

Display a boundary zone identified by its expression.

Parses the expression (OR/AND/NOT) and displays:
- zone faces: blue (#4e9af1), black edges
- remaining faces: translucent gray (opacity 0.3)

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._render_background_mesh (python/code_saturne/gui/case/MeshViewerDialog.py, line 1184)]
signature: def _render_background_mesh(self):

Render boundary mesh background according to self.show_wireframe
and self.show_volume settings.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._refresh_probe_list (python/code_saturne/gui/case/MeshViewerDialog.py, line 1207)]
signature: def _refresh_probe_list(self):

Update QListWidget from self.probes (local list).

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._show_probes (python/code_saturne/gui/case/MeshViewerDialog.py, line 1214)]
signature: def _show_probes(self):

Display mesh (wireframe and/or translucent volume) + all probes as spheres.

Uses spheres precomputed in thread (_probe_spheres).
Creates an individual actor per probe to support add/delete/highlight.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_probe_selected (python/code_saturne/gui/case/MeshViewerDialog.py, line 1246)]
signature: def _on_probe_selected(self, row):

Highlight selected probe (red sphere 2x larger).

Since existing VTK actor geometry cannot be modified in place,
remove and recreate the relevant spheres (previous selection → small blue,
new selection → large red).

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_add_probe (python/code_saturne/gui/case/MeshViewerDialog.py, line 1293)]
signature: def _on_add_probe(self):

Open AddProbeDialog and add probe to local list.
Updates plotter in real time (no full redraw).

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_delete_probe (python/code_saturne/gui/case/MeshViewerDialog.py, line 1318)]
signature: def _on_delete_probe(self):

Delete selected probe after confirmation.

Rebuilds _probe_actors dictionary so indices remain consecutive
without gaps after deletion.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_apply_probes (python/code_saturne/gui/case/MeshViewerDialog.py, line 1364)]
signature: def _on_apply_probes(self):

Save probes from self.probes to setup.xml.

Strategy: delete all existing probes then recreate from
local list (ensures consecutive numbering without gaps).

Emits probes_updated to trigger refresh in OutputControlView.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._show_profiles (python/code_saturne/gui/case/MeshViewerDialog.py, line 1411)]
signature: def _show_profiles(self, selected_idx=-1):

Display translucent mesh + all profiles as 3D curves/tubes inside volume.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_profile_selected (python/code_saturne/gui/case/MeshViewerDialog.py, line 1511)]
signature: def _on_profile_selected(self, row):

Highlight selected profile and update details panel.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._on_show_all_profiles (python/code_saturne/gui/case/MeshViewerDialog.py, line 1538)]
signature: def _on_show_all_profiles(self):

Reset profile selection to show all profiles uniformly.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog._show_stl (python/code_saturne/gui/case/MeshViewerDialog.py, line 1552)]
signature: def _show_stl(self):

Display background CFD mesh (wireframe and/or translucent volume) + STL object.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialog.closeEvent (python/code_saturne/gui/case/MeshViewerDialog.py, line 1621)]
signature: def closeEvent(self, event):

Handle clean dialog closure.

1. Warn if probe modifications are unsaved
2. Disconnect Qt signals to prevent calls to plotter.clear()
   after VTK teardown has started (→ AttributeError)
3. Wait for loading thread if still running
4. Cleanly close VTK plotter

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialogTestCase.testAxesWidgetConfiguration (python/code_saturne/gui/case/MeshViewerDialog.py, line 1685)]
signature: def testAxesWidgetConfiguration(self):

Verify that QtInteractor in MeshViewerDialog configures orientation axes
(X, Y, Z) in the lower left corner.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialogTestCase.testEvalProfileFormula (python/code_saturne/gui/case/MeshViewerDialog.py, line 1727)]
signature: def testEvalProfileFormula(self):

Verify evaluation of profile mathematical formulas with parameter s in [0, 1].

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialogTestCase.testProfileModeUI (python/code_saturne/gui/case/MeshViewerDialog.py, line 1755)]
signature: def testProfileModeUI(self):

Verify MeshViewerDialog UI initialization in profile visualization mode.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialogTestCase.testProfileModePointsUI (python/code_saturne/gui/case/MeshViewerDialog.py, line 1798)]
signature: def testProfileModePointsUI(self):

Verify MeshViewerDialog points representation mode for profiles.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialogTestCase.testProbeModeWireframeUI (python/code_saturne/gui/case/MeshViewerDialog.py, line 1866)]
signature: def testProbeModeWireframeUI(self):

Verify MeshViewerDialog UI and rendering controls in probe mode with wireframe.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialogTestCase.testProfileModeWireframeUI (python/code_saturne/gui/case/MeshViewerDialog.py, line 1919)]
signature: def testProfileModeWireframeUI(self):

Verify MeshViewerDialog UI and rendering controls in profile mode with wireframe.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialogTestCase.testSTLModeUI (python/code_saturne/gui/case/MeshViewerDialog.py, line 1974)]
signature: def testSTLModeUI(self):

Verify MeshViewerDialog UI controls in STL mode.

[docstring: python.code_saturne.gui.case.MeshViewerDialog.MeshViewerDialogTestCase.testSTLPositionCheck (python/code_saturne/gui/case/MeshViewerDialog.py, line 2038)]
signature: def testSTLPositionCheck(self):

Verify automated bounds check: inside vs outside mesh bounds.

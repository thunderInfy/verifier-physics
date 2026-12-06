# Docstrings from ext/JutulMakieExt/explorer_3d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: add_axis_cross! (ext/JutulMakieExt/explorer_3d.jl, line 960)]
signature: function add_axis_cross!(

    add_axis_cross!(lscene; visible = true, textcolor = :white, labels = ("X", "Y", "Z"))

Draw a small x/y/z orientation cross in the lower left corner of `lscene`. The
cross follows the rotation of the 3D camera and the scene transformation (e.g.
a flipped axis from `scale!`), but not zoom or panning, so it always shows how
the coordinate axes are oriented on screen. Axes pointing away from the viewer
are drawn faded.

`labels` are the names of the first, second and third coordinate axes, e.g.
`("E", "N", "Depth")` for map data. The corner margin grows with the longest
label unless `margin_px` is given.

# Docstrings from pygimli/physics/petro/velocity.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.physics.petro.velocity (pygimli/physics/petro/velocity.py, line 1)]
signature: module pygimli.physics.petro.velocity

For the manager look at BERT https://gitlab.com/resistivity-net/bert.

[docstring: pygimli.physics.petro.velocity.slownessWyllie (pygimli/physics/petro/velocity.py, line 18)]
signature: def slownessWyllie(phi, sat=1, vm=4000, vw=1484, va=343, mesh=None, meshI=None, fill=None):

Return slowness :math:`s` after Wyllie time-average equation.

.. math::
    s = (1-\phi) \cdot\frac{1}{v_m} + \phi \cdot S \cdot\frac{1}{v_w} +
    \phi \cdot(1 - S) \cdot\frac{1}{v_a}

* :math:`\phi` - porosity 0.0 --1.0
* :math:`S`    - fluid saturation 0.0 --1.0 [sat]
* :math:`v_m`  - velocity of matrix [4000 m/s]
* :math:`v_w`  - velocity of water [1484 m/s]
* :math:`v_a`  - velocity of air [343 m/s]

If mesh is not None the resulting values are calculated for each cell of
the mesh.
All parameter can be scalar, array of length mesh.cellCount()
or callable(pg.cell).
If meshI is not None the result is interpolated to meshI.cellCenters()
and prolonged (if fill ==1).

Examples
--------

WRITEME

[docstring: pygimli.physics.petro.velocity.wyllie (pygimli/physics/petro/velocity.py, line 59)]
signature: def wyllie(phi, sat=1, vm=4000, vw=1600, va=330):

Return slowness after Wyllie time-average equation.

[docstring: pygimli.physics.petro.velocity.transFwdWylliePhi (pygimli/physics/petro/velocity.py, line 64)]
signature: def transFwdWylliePhi(sat=1, vm=4000, vw=1600, va=330):

Wyllie transformation function porosity(slowness).

[docstring: pygimli.physics.petro.velocity.transInvWylliePhi (pygimli/physics/petro/velocity.py, line 71)]
signature: def transInvWylliePhi(sat=1, vm=4000, vw=1600, va=330):

Inverse Wyllie transformation function porosity(slowness).

[docstring: pygimli.physics.petro.velocity.transFwdWyllieS (pygimli/physics/petro/velocity.py, line 80)]
signature: def transFwdWyllieS(phi, vm=4000, vw=1600, va=330):

Wyllie transformation function slowness(saturation).

[docstring: pygimli.physics.petro.velocity.transInvWyllieS (pygimli/physics/petro/velocity.py, line 88)]
signature: def transInvWyllieS(phi, vm=4000, vw=1600, va=330):

Inverse Wyllie transformation function slowness(saturation).

[docstring: pygimli.physics.petro.velocity.test_Wyllie (pygimli/physics/petro/velocity.py, line 95)]
signature: def test_Wyllie():

Test Wyllie and Transformations.

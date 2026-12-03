"""EXPLORATORY adapter (execution-extraction spike, not a round-2 result): anuga_core Python RK step code.

Source: git archive of GeoscienceAustralia/anuga_core at the record's commit. The package needs its compiled
extensions (meson-python build of C/C++/Cython). The build at the commit failed on this VM: meson.build:9 needs a C++
compiler and none is installed (`uv pip install` log, RUN.md). The adapter therefore tries the import from the source
tree (which cannot load the extensions) and records each artifact with the reason the step could not run with exact
types even if the build had worked.

Planned call path, had the build worked (anuga/shallow_water/shallow_water_domain.py at the commit):
- evolve_one_rk3_step (7902): replace on the instance (allowed by the brief for anuga) distribute_to_vertices_and_edges,
  update_boundary, compute_fluxes, compute_forcing_terms, update_timestep, update_conserved_quantities,
  update_ghosts. The stage combinations self.saxpy_conserved_quantities(0.25, 0.75) (7993) and
  (2.0, 1.0, 3.0) (8030) would still run saxpy_conserved_quantities (8054): in OpenMP mode the compiled
  sw_domain_openmp_ext.saxpy_conserved_quantities (8060), in GPU mode the GPU kernels (8063-8067), otherwise
  Quantity.saxpy_centroid_values (anuga/abstract_2d_finite_volumes/quantity.py 2549-2552), itself the compiled
  quantity_openmp_ext.saxpy_centroid_values (quantity.py 2566). Every path is compiled code over float64 centroid
  arrays; replacing saxpy itself would mean supplying the coefficient arithmetic ourselves, which is not execution.
"""

REPOSITORY = 'GeoscienceAustralia/anuga_core'
COMMIT = '2eb1c9b8731cb3a9999128c81de49762d22be3e0'
SWD = 'anuga/shallow_water/shallow_water_domain.py'
TST = 'cdac_script/test_DE_gpu.py'

COMPILED = 'compiled extension holds the stage arithmetic'
NOT_CODE = 'not code'

ARTIFACTS = [
    ('T0050.1', COMPILED, [SWD + ':7130 _evolve_one_rk2_step_gpu', SWD + ':7315'],
     'the stage combination is saxpy_conserved_quantities_gpu(gpu_dom, 0.5, 0.5) (%s:7315), a compiled GPU/OpenMP-target '
     'kernel from sw_domain_gpu_ext (imported at %s:7142) acting on the device copy of float64 arrays' % (SWD, SWD)),
    ('T0054.1', COMPILED, [SWD + ':7639 _evolve_one_rk3_step_gpu', SWD + ':7771', SWD + ':7791'],
     'stage combinations saxpy_conserved_quantities_gpu(gpu_dom, 0.25, 0.75) (%s:7771) and '
     'saxpy3_conserved_quantities_gpu(gpu_dom, 2.0, 1.0, 3.0) (%s:7791) are compiled sw_domain_gpu_ext kernels '
     '(imported at %s:7651-7652) on float64 device arrays' % (SWD, SWD, SWD)),
    ('T0055.1', NOT_CODE + ': docstring prose', [SWD + ':7903-7905'],
     'docstring of evolve_one_rk3_step (%s:7903-7905), prose formulas, not a doctest' % SWD),
    ('T0056.1', COMPILED, [SWD + ':7902 evolve_one_rk3_step', SWD + ':7993', SWD + ':8030', SWD + ':8054-8070'],
     'stage combinations self.saxpy_conserved_quantities(0.25, 0.75) (%s:7993) and (2.0, 1.0, 3.0) (%s:8030) run '
     'saxpy_conserved_quantities (%s:8054): compiled sw_domain_openmp_ext (8060) or GPU kernels (8063-8067), else '
     'quantity_openmp_ext.saxpy_centroid_values (anuga/abstract_2d_finite_volumes/quantity.py:2549-2552, 2566); the '
     'Euler update update_conserved_quantities (%s:6204) is compiled too (6222-6224) and raises in any other mode (6226)'
     % (SWD, SWD, SWD, SWD)),
    ('T0056.2', NOT_CODE + ': commented out', [SWD + ':8026'],
     'commented-out call # self.saxpy_conserved_quantities(2.0/3.0, 1.0/3.0) (%s:8026); evaluating it needs an edit'
     % SWD),
    ('T0090.1', COMPILED, [TST + ':353-428'],
     'test script: the GPU stream calls compiled sw_domain_gpu_ext functions directly, ending with '
     'saxpy_conserved_quantities_gpu(gpu_dom, 0.5, 0.5) (%s:428); the class is skipped without the GPU extension '
     '(%s:19)' % (TST, TST)),
    ('T0090.2', COMPILED, [TST + ':352-427'],
     'test script: the OpenMP stream calls compiled sw_domain_openmp_ext functions directly '
     '(omp_update_conserved, omp_saxpy_conserved(domain1, 0.5, 0.5, 1.0) at %s:427; imports 205, 218-220); '
     'class skipped without the GPU extension (%s:19)' % (TST, TST)),
    ('T0093.1', COMPILED, [TST + ':674-748'],
     'test script: GPU stream of compiled sw_domain_gpu_ext calls (saxpy_conserved_quantities_gpu at %s:748; imports '
     '596-599)' % TST),
    ('T0093.2', COMPILED, [TST + ':673-747'],
     'test script: OpenMP stream of compiled sw_domain_openmp_ext calls (omp_saxpy_conserved at %s:747; imports '
     '590-594)' % TST),
]


def extract(src):
    try:
        import anuga.shallow_water.shallow_water_domain  # noqa: F401
        imported = 'import succeeded'
    except Exception as e:  # expected: compiled extensions not built
        imported = 'import failed: %s: %s' % (type(e).__name__, str(e).splitlines()[0][:200])
    out = []
    for aid, bucket, calls, reason in ARTIFACTS:
        out.append({'artifact_id': aid, 'executable': False, 'method': None, 'calls': calls, 'bucket': bucket,
                    'reason': reason, 'build': 'anuga build at the commit failed: no C++ compiler on the VM '
                                          '(meson.build:9)', 'import_attempt': imported})
    return out

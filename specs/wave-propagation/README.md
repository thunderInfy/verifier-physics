# Order-2 wave-propagation specs (hand-written)

Burgers specs of PyClaw's classic order-2 step (Godunov's flux with the transonic entropy fix plus the
limited second-order correction): `burgers-wave-propagation-minmod.json`, `burgers-wave-propagation-mc.json`
and the twin `broken-burgers-wave-propagation-unlimited-tvd.json` (no limiter, claimed TVD).

They are solver-link specs, written by hand (no generator, no MANIFEST), and are not part of the pinned
`schemes/` corpus. `tests/test_order2_spec_fidelity.py` shows each spec's update equals the vendored order-2
step exactly on rationals; `tests/test_wave_propagation_verdicts.py` pins the checker's verdicts on them.

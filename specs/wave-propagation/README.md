# Order-2 wave-propagation specs (hand-written)

Burgers specs of PyClaw's classic order-2 step, in two groups.

With the entropy fix (efix on: Godunov's flux with the transonic fix plus the limited second-order correction):
`burgers-wave-propagation-minmod.json`, `burgers-wave-propagation-mc.json` and the twin
`broken-burgers-wave-propagation-unlimited-tvd.json` (no limiter, claimed TVD for Courant number in [0, 1]; it
declares `claims.courant_speed` like the `-roe` specs below and is REFUTED: u = (1, 0, 0) at Courant 1/20,
TV 2 -> 817/400).

Without it (efix off: Roe's flux plus the same correction), the `-roe` specs. They declare
`claims.courant_speed = "(uL + uR)/2"`, so `tvd_cfl` bounds the Courant number lam * max_j |s_j|
(docs/limiters.md, `physverify/schemes/courant.py`):
- `burgers-wave-propagation-minmod-roe.json` (TVD for nu in [0, 7/8]) and `burgers-wave-propagation-mc-roe.json`
  ([0, 3/4]): they cite `tvd_burgers_minmod` and `tvd_burgers_mc` of `lean/PhysVerify/BurgersOrder2.lean`, and are
  VERIFIED only when the registry of the measured Lean store (`paper_numbers.MAIN_STORE`) holds those theorems and
  the lemmas they rest on accepted by the kernel (`physverify/schemes/lean_cite.py`); UNKNOWN until a measured run
  writes them;
- five broken specs, each naming its witness in `name`: `broken-burgers-wave-propagation-minmod-roe-cfl-1`,
  `-minmod-roe-cfl-9-10`, `-mc-roe-cfl-1`, `-mc-roe-cfl-4-5` and `-unlimited-roe-tvd` (no limiter, any Courant
  number).

They are solver-link specs, written by hand (no generator, no MANIFEST), and are not part of the pinned
`schemes/` corpus. `tests/test_order2_spec_fidelity.py` shows each spec's update equals the vendored order-2
step exactly on rationals, with `problem_data["efix"]` on or off as the spec says;
`tests/test_wave_propagation_verdicts.py` pins the checker's verdicts on them, and `tests/test_courant.py` the
witnesses and the Lean route.

# B1 run briefs

The briefs given to the B1 clean-room runs, one per mode: `plain.md` for the plain B1 runs (`b1/`) and
`reference.md` for the reference-access runs (`b1-ref/`). Every run in a mode got the same brief, byte for byte.
Each run's `.clean.json` (under `main/<bundle>/` and `pilot/<bundle>/`) records the brief's sha256 as
`brief_sha256`; `tests/test_seeded_b1_briefs.py` checks every one against these files.

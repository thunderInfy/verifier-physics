#!/bin/bash
# CORRECTIONS.md 2026-12-12T21:14:13Z replacement checks, verbatim, plus stage 1's sums run inside the directory.
cd /home/quetictech/dev/office/worktrees/w1315
echo "[c1]"; (cd benchmark/published && grep -v '  CANDIDATES.md$' SHA256SUMS | sha256sum -c --quiet); echo "[c1] exit $?"
echo "[c2]"; grep -v '  benchmark/published/CANDIDATES_1B_FV.md$' benchmark/published/SHA256SUMS_1B_FV | sha256sum -c --quiet; echo "[c2] exit $?"
echo "[c3]"; (cd benchmark/published && grep -v -e '  CANDIDATES_1B_SSP.md$' -e '  ADDENDUM_1B_SSP.md$' SHA256SUMS_1B_SSP | sha256sum -c --quiet); echo "[c3] exit $?"
echo "[c4]"; (cd benchmark/published && sha256sum -c --quiet SHA256SUMS_TRIM); echo "[c4] exit $?"
echo "[s1-in-dir] (cd benchmark/published && sha256sum -c SHA256SUMS)"; (cd benchmark/published && sha256sum -c SHA256SUMS); echo "[s1-in-dir] exit $?"

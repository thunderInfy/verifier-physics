#!/bin/bash
# Stage 1b SSP block, ADDENDUM_1B_SSP.md section 9, verbatim, one line at a time, timed. No set -e.
cd /home/quetictech/dev/office/worktrees/w1315
t() { date -u +%Y-%m-%dT%H:%M:%S.%NZ; }
echo "[block ssp] start $(t) HEAD=$(git rev-parse HEAD)"
echo "[line 1] (cd benchmark/published && sha256sum -c SHA256SUMS_1B_SSP)  start $(t)"
(cd benchmark/published && sha256sum -c SHA256SUMS_1B_SSP); echo "[line 1] exit $?  end $(t)"
echo "[line 2] uv run python benchmark/published/build_1b_ssp.py --check  start $(t)"
uv run python benchmark/published/build_1b_ssp.py --check; echo "[line 2] exit $?  end $(t)"
echo "[line 3] checker start $(t)"
uv run python -m physverify.schemes $(ls benchmark/published/specs/1b_ssp/*.json | LC_ALL=C sort) benchmark/published/specs/gs98-rk32-coefficient.json benchmark/published/specs/gs98-rk33-coefficient.json benchmark/published/specs/gs98-rk32-class.json benchmark/published/specs/gs98-rk33-class.json --json > /tmp/published-stage2-1b-ssp.jsonl; echo "exit $?"
echo "[line 3] end $(t)"

#!/bin/bash
# Stage 1 block, PREREG.md section 5, verbatim, one line at a time, timed. No set -e.
cd /home/quetictech/dev/office/worktrees/w1315
t() { date -u +%Y-%m-%dT%H:%M:%S.%NZ; }
echo "[block s1] start $(t) HEAD=$(git rev-parse HEAD)"
echo "[line 1] sha256sum -c benchmark/published/SHA256SUMS  start $(t)"
sha256sum -c benchmark/published/SHA256SUMS; echo "[line 1] exit $?  end $(t)"
echo "[line 2] uv run python benchmark/published/build.py --check  start $(t)"
uv run python benchmark/published/build.py --check; echo "[line 2] exit $?  end $(t)"
echo "[line 3] checker start $(t)"
uv run python -m physverify.schemes $(ls benchmark/published/specs/*.json | LC_ALL=C sort) --json > /tmp/published-stage2.jsonl; echo "exit $?"
echo "[line 3] end $(t)"

#!/bin/bash
# Stage 1b FV block, ADDENDUM_1B_FV.md section 6, verbatim, one line at a time, timed. No set -e.
cd /home/quetictech/dev/office/worktrees/w1315
t() { date -u +%Y-%m-%dT%H:%M:%S.%NZ; }
echo "[block fv] start $(t) HEAD=$(git rev-parse HEAD)"
echo "[line 1] sha256sum -c benchmark/published/SHA256SUMS_1B_FV  start $(t)"
sha256sum -c benchmark/published/SHA256SUMS_1B_FV; echo "[line 1] exit $?  end $(t)"
echo "[line 2] uv run python benchmark/published/build_1b_fv.py --check  start $(t)"
uv run python benchmark/published/build_1b_fv.py --check; echo "[line 2] exit $?  end $(t)"
echo "[line 3] checker start $(t)"
uv run python -m physverify.schemes $(python3 -c "import json; print(' '.join(sorted({'benchmark/published/' + r['spec'] for c in json.load(open('benchmark/published/claims_1b_FV.json'))['claims'] for r in c['readings']})))") --json > /tmp/published-stage2-1b-fv.jsonl; echo "exit $?"
echo "[line 3] end $(t)"

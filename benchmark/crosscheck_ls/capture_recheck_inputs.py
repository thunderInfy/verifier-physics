"""pytest plugin: record every certificate handed to phi_box_recheck.recheck or stencil_box_recheck.recheck.

    uv run pytest -q -p capture_recheck_inputs tests/test_phi_box.py ...    (with this directory on sys.path)

Used by ls_recheck_agreement.py to collect the test-suite cases: the doors' own certificates (each door calls its
re-check before printing) and the damaged certificates the tests build to see a re-check reject them. Each record
is {"door", "test", "certificate", "live_result"} (a JSON copy of the certificate taken before the call, and what
the live re-check returned on the object itself), one JSON object per line, written to the file named by the
environment variable LS_RECHECK_CAPTURE.
"""
from __future__ import annotations

import copy
import json
import os

import pytest

_OUT: list = []
_TEST = [""]


def pytest_configure(config):
    from physverify import phi_box_recheck, stencil_box_recheck
    for door, mod in (("phi_box", phi_box_recheck), ("stencil_box", stencil_box_recheck)):
        real = mod.recheck

        def wrapped(c, _real=real, _door=door):
            rec = {"door": _door, "test": _TEST[0],
                   "certificate": json.loads(json.dumps(copy.deepcopy(c), default=str))}
            out = _real(c)
            rec["live_result"] = list(out)          # on the object itself, to compare with the JSON copy's
            _OUT.append(rec)
            return out
        mod.recheck = wrapped


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    _TEST[0] = item.nodeid
    yield


def pytest_unconfigure(config):
    with open(os.environ["LS_RECHECK_CAPTURE"], "w", encoding="utf-8") as fh:
        for r in _OUT:
            fh.write(json.dumps(r, sort_keys=True) + "\n")

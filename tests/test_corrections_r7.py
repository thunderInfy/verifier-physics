"""Dated correction lines beside the round 5 stage B population (benchmark/claims_r7/corrections_r7.py)."""
import hashlib
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r7"))

import corrections_r7 as K  # noqa: E402

MANIFEST = os.path.join(ROOT, "benchmark", "claims_r5", "runs", "stage_b_20261208", "MANIFEST.txt")


def report():
    with open(os.path.join(ROOT, K.REPORT_R5), encoding="utf-8") as fh:
        return fh.read()


def test_stripping_gives_the_generated_report_back():
    assert f"report_written_without_trace/REPORT_R5_STAGE_B.md\t58660\t{K.REPORT_R5_GENERATED_SHA256}" \
        in open(MANIFEST, encoding="utf-8").read()
    raw = K.strip(report()).encode("utf-8")
    assert len(raw) == 58660 and hashlib.sha256(raw).hexdigest() == K.REPORT_R5_GENERATED_SHA256


def test_committed_report_carries_every_correction_after_its_anchor():
    text = report()
    assert K.apply(text) == text                          # committed = generated + corrections, nothing else
    lines = text.splitlines()
    for path, anchor, corr in K.CORRECTIONS:
        i = lines.index(anchor)
        assert lines[i + 1] == corr and "Correction (2026-12-08)" in corr and "AUDIT_FILL_R7.md" in corr
    assert sum("Correction (2026-12-08)" in l for l in lines) == len(K.CORRECTIONS) == 3


def test_apply_is_idempotent_and_refuses_a_missing_anchor():
    gen = K.strip(report())
    assert K.apply(K.apply(gen)) == K.apply(gen)
    with pytest.raises(ValueError):
        K.apply(gen.replace("after resolution 18\n", "after resolution 19\n", 1))

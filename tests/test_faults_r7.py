"""PREREG_R7.md first entry, item 2(c): a later round that reaches a key classified "no injectable right-hand side"
makes a FAULTS entry (benchmark/claims_r7/faults_r7.py). Synthetic outcome records only; nothing is wired in yet."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r7"))

import faults_r7 as F  # noqa: E402

KEYS = F.no_rhs_keys()
K = "mberto79/XCALibre.jl#3"


def rec(key=K, reached=True, kind="rhs-injection", outcome="REACHED", rnd=8):
    return {"key": key, "round": rnd, "probe_kind": kind, "outcome": outcome, "reached": reached}


def test_classified_keys_are_the_seven_xcalibre_claims():
    assert KEYS == {f"mberto79/XCALibre.jl#{i}" for i in range(3, 10)}


def test_a_reached_classified_key_is_one_entry():
    assert F.faults_2c(KEYS, [rec()]) == [
        {"key": K, "round": 8, "probe_kind": "rhs-injection", "outcome": "REACHED"}]


def test_any_probe_kind_counts():
    out = F.faults_2c(KEYS, [rec(kind="coefficient"), rec(kind="trace", reached=False), rec(kind="other")])
    assert [e["probe_kind"] for e in out] == ["coefficient", "other"]


def test_not_reached_is_no_entry():
    assert F.faults_2c(KEYS, [rec(reached=False, outcome="NOT REACHED (resolution)")]) == []


def test_unknown_or_unclassified_key_is_no_entry():
    assert F.faults_2c(KEYS, [rec(key="no/such.jl#0"), rec(key="trixi-framework/Trixi.jl#2"),
                              rec(key="no/such.jl#1", reached="yes")]) == []


def test_a_classified_key_without_a_bool_reached_is_refused():
    for bad in ("yes", None, 1):
        with pytest.raises(ValueError):
            F.faults_2c(KEYS, [rec(reached=bad)])
    r = rec()
    del r["probe_kind"]
    with pytest.raises(ValueError):
        F.faults_2c(KEYS, [r])

"""The seeded-referee referee-brief checks, run in the merge gate.

The checks live beside the study, in research/next-paper/seeded-referee/test_referee_prompt.py (the brief is written by
referee_prompt.py there; PREREG.md section 11). The gate runs only tests/, so this file loads that module by path and
calls every `test_*` function in it, once per parameter set where it is parametrized. It fails if the file is missing
or any check fails or skips; it never skips. Fast: stdlib and pytest only, no Lean, no network.
"""
from __future__ import annotations

import importlib.util
import inspect
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CHECKS = ROOT / "research" / "next-paper" / "seeded-referee" / "test_referee_prompt.py"
# checks that must be there (a module emptied or renamed would otherwise pass)
REQUIRED = {"test_diff_is_section_11s", "test_prompt_is_deterministic_and_committed",
            "test_prereg_pins_the_committed_prompt", "test_prereg_quotes_the_slot_list_verbatim",
            "test_the_change_is_only_the_two_hunks", "test_added_lines_name_no_rule_atom_or_family"}


def load_checks():
    assert CHECKS.is_file(), f"missing: {CHECKS.relative_to(ROOT)}"
    spec = importlib.util.spec_from_file_location("seeded_referee_test_referee_prompt", CHECKS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def calls(module) -> list[tuple[str, tuple]]:
    """(name, args) for every test function of the module, one entry per parameter set."""
    out: list[tuple[str, tuple]] = []
    for name, fn in sorted(vars(module).items()):
        if not (name.startswith("test_") and inspect.isfunction(fn)):
            continue
        params = list(inspect.signature(fn).parameters)
        marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
        if not params:
            out.append((name, ()))
            continue
        assert len(marks) == 1, f"{name}: takes {params} but is not parametrized once (fixtures are not supported)"
        names, values = marks[0].args[0], marks[0].args[1]
        names = [n.strip() for n in names.split(",")] if isinstance(names, str) else list(names)
        assert names == params, f"{name}: parametrizes {names}, takes {params}"
        assert values, f"{name}: empty parameter list"
        for v in values:
            out.append((name, (v,) if len(names) == 1 else tuple(v)))
    return out


def run(module) -> tuple[int, list[str]]:
    """(number of calls, the failed ones as text)."""
    todo = calls(module)
    failed = []
    for name, args in todo:
        try:
            getattr(module, name)(*args)
        except (Exception, pytest.fail.Exception, pytest.skip.Exception) as e:   # a skip counts as a failure
            failed.append(f"{name}{list(args) if args else ''}: {type(e).__name__}: {e}")
    return len(todo), failed


def test_every_referee_prompt_check_passes():
    module = load_checks()
    missing = REQUIRED - {name for name, _ in calls(module)}
    assert not missing, f"checks missing from {CHECKS.name}: {sorted(missing)}"
    n, failed = run(module)
    assert n > len(REQUIRED)
    assert not failed, f"{len(failed)} of {n} checks failed:\n" + "\n".join(failed)


def test_the_runner_reports_a_failing_check(monkeypatch):
    # break the module's DIFF: the runner must report the section-11 check as failed, not swallow it
    module = load_checks()
    monkeypatch.setattr(module.RP, "DIFF", module.RP.DIFF.replace("at most 3 issues", "at most 4 issues"))
    _, failed = run(module)
    assert any(f.startswith("test_diff_is_section_11s:") for f in failed), failed

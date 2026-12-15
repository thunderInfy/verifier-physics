"""P2 arm S revision 9 tools (research/next-paper/fresh-writer/tools/): unit_keys.py refuses an unknown uid cleanly;
select_pilot2.py draws a second pilot that never contains a pilot-1 unit and refuses when one could appear. The seeds
below are test seeds only; the team chooses the real one."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FW = ROOT / "research/next-paper/fresh-writer"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


UK = _load("fw_unit_keys", FW / "tools/unit_keys.py")
SP2 = _load("fw_select_pilot2", FW / "tools/select_pilot2.py")


def _rows(path: Path) -> list[str]:
    return [line for line in path.read_text().splitlines() if line.strip() and not line.startswith("#")]


def test_unit_keys_pilot_still_gives_its_ten_keys(tmp_path, capsys):
    out = tmp_path / "keys.json"
    assert UK.main([str(FW / "pilot-units.txt"), str(out)]) == 0
    assert len(json.loads(out.read_text())) == 10


def test_unit_keys_refuses_uid_absent_from_both(tmp_path, capsys):
    src = tmp_path / "rows.txt"
    src.write_text("no such unit | x\n")
    assert UK.main([str(src), str(tmp_path / "k.json")]) == 1
    out = capsys.readouterr().out
    assert out.startswith("REFUSED:") and "no such unit: not in the population map" in out
    assert not (tmp_path / "k.json").exists()


def test_unit_keys_refuses_uid_absent_from_population_txt(tmp_path, capsys, monkeypatch):
    # a uid the map knows but population.txt does not (the KeyError path before revision 9)
    first = _rows(FW / "pilot-units.txt")[0].split(" | ")[0]
    pop = tmp_path / "population.txt"
    pop.write_text("\n".join(r for r in (FW / "population.txt").read_text().splitlines()
                             if not r.startswith(first + " | ")) + "\n")
    monkeypatch.setattr(UK, "POP", pop)
    src = tmp_path / "rows.txt"
    src.write_text(first + " | x\n")
    assert UK.main([str(src), str(tmp_path / "k.json")]) == 1
    out = capsys.readouterr().out
    assert out.startswith("REFUSED:") and f"{first}: not in population.txt" in out
    assert "Traceback" not in out and not (tmp_path / "k.json").exists()


def _pilot1():
    units = json.loads((FW / "harness/controls-v3c/population_map.json").read_text())["units"]
    ids = [r.split(" | ")[0] for r in _rows(FW / "pilot-units.txt")]
    return set(ids), {k for uid in ids for k in [units[uid]["key"], *units[uid]["copies"].values()]}


@pytest.mark.parametrize("seed", ["test seed A (not the real draw)", "test seed B (not the real draw)"])
def test_select_pilot2_never_draws_a_pilot1_unit(seed):
    ids1, keys1 = _pilot1()
    picked, keys = SP2.draw(seed)
    assert len(picked) == 10 and len(keys) >= 10
    assert not {u["id"] for u in picked} & ids1 and not set(keys) & keys1
    from collections import Counter
    assert set(Counter(u["stratum"] for u in picked).values()) == {2}
    assert SP2.draw(seed) == (picked, keys)                    # deterministic in the seed


def test_select_pilot2_output_has_no_pilot1_key(tmp_path, capsys):
    ids1, keys1 = _pilot1()
    out = tmp_path / "pilot2.txt"
    assert SP2.main(["--seed", "test seed C (not the real draw)", "--out", str(out)]) == 0
    printed = capsys.readouterr().out
    assert not any(k in printed or k in out.read_text() for k in keys1)
    assert not {r.split(" | ")[0] for r in _rows(out)} & ids1


def test_select_pilot2_refuses_when_a_pilot1_key_could_appear(tmp_path, capsys, monkeypatch):
    # a remaining row whose folded copies include a pilot-1 unit key: it could be drawn, so the tool refuses
    ids1, keys1 = _pilot1()
    m = json.loads((FW / "harness/controls-v3c/population_map.json").read_text())
    other = next(uid for uid in m["units"] if uid not in ids1)
    m["units"][other]["copies"] = {"planted": sorted(keys1)[0]}
    mp = tmp_path / "population_map.json"
    mp.write_text(json.dumps(m))
    monkeypatch.setattr(SP2, "MAP", mp)
    with pytest.raises(SP2.Refused, match="pilot-1 unit key could be drawn"):
        SP2.draw("test seed D", popmap=mp)
    assert SP2.main(["--seed", "test seed D", "--out", str(tmp_path / "o.txt")]) == 1
    assert capsys.readouterr().out.startswith("REFUSED:") and not (tmp_path / "o.txt").exists()


def test_select_pilot2_refuses_without_seed(capsys):
    with pytest.raises(SystemExit) as ex:
        SP2.main([])
    assert ex.value.code != 0
    with pytest.raises(SP2.Refused):
        SP2.draw("")


def test_select_pilot_is_still_the_signed_file():
    import hashlib
    assert hashlib.sha256((FW / "select_pilot.py").read_bytes()).hexdigest() == \
        "822f314474a034ff663e6f52d14ee4fa76d5a0e1aa4cc08ce1711286283880bd"          # PREREG-S section 15


MINMOD = "max(0, min(a, b)) + min(0, max(a, b))"


def test_staged_minmod_agrees_with_the_checker():
    """(revision 9 follow-up) The writer is shown only docs/spec-format.md's minmod row (stage_writer.FUNCTIONS); the
    checker's definition is physverify/expr.py's `piecewise` docstring, which is not staged. Both state one formula."""
    rows = [x for x in (ROOT / "docs/spec-format.md").read_text().splitlines() if x.startswith("| `minmod` |")]
    assert len(rows) == 1 and rows[0].split(" | ")[2] == MINMOD
    import physverify.expr as X
    doc = " ".join(X.piecewise.__doc__.split())
    assert f"minmod(a, b) = {MINMOD} (" in doc

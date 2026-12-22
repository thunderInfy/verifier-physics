"""The bytes in research/bytes-to-order/LaxWendroff.lean are the spec on disk. Lean is not run here."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_the_lean_file_holds_the_bytes_of_the_spec():
    text = (ROOT / "research/bytes-to-order/LaxWendroff.lean").read_text()
    table = re.search(r"def bytes : Bytes := unpackAll \[\n(.*?)\]\n", text, re.S)[1]
    rows = [re.fullmatch(r"  \((\d+), 0x([0-9a-f]+)\)", row) for row in table.split(",\n")]
    assert all(len(row[2]) == 2 * int(row[1]) for row in rows)
    raw = (ROOT / "schemes/advection-lax-wendroff.json").read_bytes()
    assert bytes.fromhex("".join(row[2] for row in rows)) == raw
    assert f"bytes.length = {len(raw)} :=" in text

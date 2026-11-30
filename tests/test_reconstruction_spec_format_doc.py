"""docs/reconstruction-spec-format.md says what the code does, here and at the pinned commit.

The document tags what can be run: `json spec` blocks (with the verdict of each claim, in order), `json
invalid-spec` blocks (with what `check` raises), `expr formula` / `expr not-formula` (stencil formulas),
`expr update` / `expr not-update` (the update of a cell-average step), and tables between HTML comment markers
(the top-level fields, the fields of `reconstruction`, the keys of a claim entry, the claim kinds with a minimal
spec each, the stencil variables and the variable of an update).

`examine` runs all of it against whatever `physverify` is importable. The tests call it in this process (the
working tree) and, as a script under `python -S` with PYTHONPATH on `physverify/` of the pinned commit, in a
subprocess (`test_true_of_the_pin`); files are never compared. The helpers that read the document are those of
tests/test_spec_format_doc.py.

Run time: every tagged spec is chosen small. ENO is order 2 (order 3 enumerates 88 branches and takes seconds
per claim); the WENO5 block is the largest, about a second for its fifteen claims.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import sysconfig
from pathlib import Path

from test_spec_format_doc import PIN, _has_pin, blocks, region, rows, ticked

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/reconstruction-spec-format.md"
MODULES = ("reconstruction.py", "cellaverage.py", "eno.py", "limiter.py")     # the layer's readers of a spec
KEY = r"(?:claims\[\]|reconstruction)\.[A-Za-z_0-9.]+"
COMMON = {"claims[].claim", "claims[].expect", "claims[].confidence"}          # allowed in every claim entry


# ---------------------------------------------------------------- reading the document (no physverify here)

def keys_of(text: str, name: str) -> set[str]:
    """Every `reconstruction.x.y` or `claims[].x` the first column of a table of keys names."""
    return {k for r in rows(region(text, name)) for k in ticked(r[0]) if re.fullmatch(KEY, k)}


def documented_keys(text: str) -> set[str]:
    return keys_of(text, "reconstruction-keys") | keys_of(text, "claims-keys")


def kind_rows(text: str) -> dict[str, tuple[set[str], dict]]:
    """claim kind -> (the keys its row names, its minimal spec)."""
    return {ticked(r[0])[0]: ({k for k in ticked(r[1]) if re.fullmatch(KEY, k)}, json.loads(ticked(r[2])[-1]))
            for r in rows(region(text, "claim-kinds"))}


def spec_keys(spec: dict) -> set[str]:
    """The keys a spec uses, in the document's notation (two levels under `reconstruction.weights` and
    `claims[].eps`); `claims[].claim` left out."""
    rec = spec.get("reconstruction", {})
    out = {f"reconstruction.{k}" for k in rec if k != "weights"}
    out |= {f"reconstruction.weights.{k}" for k in rec.get("weights", {})}
    for c in spec.get("claims", []):
        out |= {f"claims[].{k}" for k in c if k != "claim"}
        if isinstance(c.get("eps"), dict):
            out |= {f"claims[].eps.{k}" for k in c["eps"]}
    return out


def not_read(text: str) -> set[str]:
    return set(ticked(region(text, "not-read")))


def documented_verdicts(text: str) -> list[tuple[str, str]]:
    return [tuple(pair.split("=")) for _, comment in blocks(text, "json spec")
            for pair in comment.removeprefix("verdicts:").split()]


# ---------------------------------------------------------------- running it against the importable physverify

def _verdicts(R, spec: dict) -> list[tuple[str, str]]:
    return [(c["claim"], c["verdict"]) for c in R.check(spec)["claims"]]


def _stripped(spec: dict, drop: set[str]) -> dict:
    """The spec without the fields the document says are not read, and without `expect` / `confidence`."""
    return {"reconstruction": spec["reconstruction"],
            "claims": [{k: v for k, v in c.items() if k not in drop | {"expect", "confidence"}} for c in spec["claims"]]}


def examine(text: str) -> dict:
    """Every tagged example of the document against the importable physverify: {"file": where it was imported
    from, "failures": [what the document says and the code does not do], "counts": how many of each were run,
    "claims": the layer's claim kinds}."""
    import physverify
    from physverify import cellaverage, reconstruction as R
    from physverify.expr import parse

    bad, counts = [], {}

    valid = blocks(text, "json spec")
    counts["json spec"] = len(valid)
    update_names = None
    for body, comment in valid:
        name = body.strip().splitlines()[0][:70]
        if not comment.startswith("verdicts:"):
            bad.append(f"{name}: no `verdicts:` comment under the block")
            continue
        want = [tuple(pair.split("=")) for pair in comment.removeprefix("verdicts:").split()]
        try:
            spec = json.loads(body)
            got = _verdicts(R, spec)
            bare = _verdicts(R, _stripped(spec, not_read(text)))
        except Exception as ex:                          # noqa: BLE001 (any exception is a failure of the document)
            bad.append(f"{name}: raises {type(ex).__name__}: {ex}")
            continue
        if got != want:
            bad.append(f"{name}: verdicts {got}, documented {want}")
        if bare != got:
            bad.append(f"{name}: verdicts {bare} without the fields documented as not read, {got} with them")
        if update_names is None and "values" in spec["reconstruction"]:
            update_names = set(spec["reconstruction"]["values"])

    invalid = blocks(text, "json invalid-spec")
    counts["json invalid-spec"] = len(invalid)
    for body, comment in invalid:
        name = body.strip().splitlines()[0][:70]
        kind, _, message = comment.removeprefix("raises:").strip().partition(": ")
        try:
            R.check(json.loads(body))
        except Exception as ex:                          # noqa: BLE001
            if type(ex).__name__ != kind or message not in str(ex):
                bad.append(f"{name}: raises {type(ex).__name__}: {ex}, documented {kind}: {message}")
        else:
            bad.append(f"{name}: does not raise, documented {kind}: {message}")

    jet = R.Jet("point_values", "value", 1, 0, 8)
    readers = {"formula": lambda s: R.to_series(parse(s), jet, 0, 8),
               "update": lambda s: cellaverage.linear_form(parse(s), update_names)}
    for tag, read in readers.items():
        lines = [line for body, _ in blocks(text, f"expr {tag}") for line in body.splitlines() if line.strip()]
        counts[f"expr {tag}"] = len(lines)
        for line in lines:
            try:
                if tag == "update" and None in read(line):
                    bad.append(f"{tag} {line!r}: has a term free of the values")
                elif tag == "formula":
                    read(line)
            except Exception as ex:                      # noqa: BLE001
                bad.append(f"{tag} {line!r}: raises {type(ex).__name__}: {ex}")
        lines = [line for body, _ in blocks(text, f"expr not-{tag}") for line in body.splitlines() if line.strip()]
        counts[f"expr not-{tag}"] = len(lines)
        for line in lines:
            source, _, message = (part.strip() for part in line.partition("=>"))
            try:
                read(source)
            except ValueError as ex:
                if str(ex) != message:
                    bad.append(f"{tag} {source!r}: message {str(ex)!r}, documented {message!r}")
            else:
                bad.append(f"{tag} {source!r}: accepted, documented as refused")

    variables = [(n, r[2]) for name in ("variables", "update-variables")             # 2.2 and 2.3 of the document
                 for r in rows(region(text, name)) for n in ticked(r[0])]
    counts["variables"] = len(variables)
    for name, where in variables:
        try:
            if "candidates" in where:
                index = R.stencil_index(name)
                if index != {"v0": 0}.get(name, (-1 if name[1] == "m" else 1) * int(name[2:] or 0)):
                    bad.append(f"variable {name}: read as the stencil index {index}")
            elif list(cellaverage.linear_form(parse(name), set())) != [None]:
                bad.append(f"variable {name}: not read as dt/dx in an update")
        except Exception as ex:                          # noqa: BLE001
            bad.append(f"variable {name}: raises {ex}")

    minimal = kind_rows(text)
    counts["minimal specs"] = len(minimal)
    for kind, (_, spec) in minimal.items():
        try:
            got = _verdicts(R, spec)
        except Exception as ex:                          # noqa: BLE001
            bad.append(f"minimal spec of {kind}: raises {type(ex).__name__}: {ex}")
            continue
        if got != [(kind, "VERIFIED")]:
            bad.append(f"minimal spec of {kind}: {got}, documented as one VERIFIED claim of the kind")

    return {"file": physverify.__file__, "failures": bad, "counts": counts, "claims": list(R.CLAIMS)}


def unread_keys(text: str, package: Path) -> list[str]:
    """The documented keys and top-level fields that the layer's code under `package` never reads: a component
    that occurs nowhere as a string literal (the test of tests/test_claimkinds.py for the registry's keys)."""
    code = "\n".join((package / m).read_text() for m in MODULES)
    fields = [name for r in rows(region(text, "top-level")) for name in ticked(r[0])]
    return [key for key in sorted(documented_keys(text)) + fields
            for part in re.sub(r"^(claims\[\]|reconstruction)\.", "", key).split(".") if f'"{part}"' not in code]


if __name__ == "__main__":                               # the subprocess of test_true_of_the_pin
    doc, source = Path(sys.argv[1]).read_text(), Path(sys.argv[2])
    print(json.dumps({**examine(doc), "unread": unread_keys(doc, source)}))
    sys.exit(0)


# ---------------------------------------------------------------- the tests

import pytest  # noqa: E402  (not needed by the subprocess)

TEXT = DOC.read_text()
MINIMUM = {"json spec": 6, "json invalid-spec": 3, "expr formula": 4, "expr not-formula": 8, "expr update": 3,
           "expr not-update": 4, "variables": 4, "minimal specs": 7}


def _layer() -> list[str]:
    from physverify import claimkinds
    return [n for n, k in claimkinds.KINDS.items() if "reconstruction" in k["layers"]]


def _kinds_table() -> dict[str, set[str]]:
    """claim kind of the reconstruction layer -> the keys its Params cell names, from docs/claim-kinds.md."""
    table = (ROOT / "docs/claim-kinds.md").read_text().split("<!-- claim-kinds:begin -->")[1]
    out = {}
    for r in rows(table[table.index("| Name |"):].split("<!-- claim-kinds:end -->")[0]):
        if "reconstruction" in [x.strip() for x in r[3].split(",")]:
            out[ticked(r[0])[0]] = {k.rstrip("?") for k in re.findall(r"`(claims\[\]\.[A-Za-z_0-9.]+\??)`", r[4])}
    return out


def test_every_tagged_example_does_what_the_document_says():
    got = examine(TEXT)
    assert Path(got["file"]).resolve().is_relative_to(ROOT)
    assert got["failures"] == []
    assert all(got["counts"][k] >= n for k, n in MINIMUM.items()), got["counts"]


def test_the_tagged_specs_verify_every_kind_and_refute_some():
    """Read from the comments under the blocks, which the test above holds to the code."""
    seen = documented_verdicts(TEXT)
    assert {k for k, v in seen if v == "VERIFIED"} == set(_layer())
    assert len({k for k, v in seen if v == "REFUTED"}) >= 4
    assert len({k for k, v in seen if v == "UNKNOWN"}) >= 4


def test_documented_keys_and_fields_are_read_by_the_code():
    assert len(documented_keys(TEXT)) >= 30
    assert unread_keys(TEXT, ROOT / "physverify") == []


def test_the_rows_of_kinds_are_the_layer_and_agree_with_the_claim_kinds_table():
    from physverify import reconstruction as R

    table, mine, keys = _kinds_table(), kind_rows(TEXT), documented_keys(TEXT)
    assert sorted(mine) == sorted(R.CLAIMS) == sorted(_layer()) == sorted(table)
    for kind, (row, spec) in mine.items():
        assert row <= keys, (kind, row - keys)                           # every key of a row has a line of its own
        assert {k for k in row if re.fullmatch(r"claims\[\]\.\w+", k)} == table[kind], kind
        assert set(spec) == {"reconstruction", "claims"} and spec_keys(spec) <= row, kind
    used = set().union(*(row for row, _ in mine.values())) | COMMON
    assert keys - used == set()                                          # and no documented key is left without a kind


def test_every_field_of_every_spec_of_the_layer_is_documented():
    """The layer's own specs (none of them is named in the document): a field there without a line in the
    document fails here, and so does a claim that uses a key its kind's row does not name."""
    fields = {name for r in rows(region(TEXT, "top-level")) for name in ticked(r[0])}
    ignored, mine = not_read(TEXT), kind_rows(TEXT)
    specs = sorted((ROOT / "benchmark/reconstruction").rglob("*.json"))
    assert len(specs) >= 30
    missing = []
    for path in specs:
        spec = json.loads(path.read_text())
        missing += [(path.name, k) for k in spec if k not in fields | ignored]
        kinds = {c["claim"] for c in spec["claims"]}
        allowed = set().union(*(mine[k][0] for k in kinds)) | COMMON | {f"claims[].{k}" for k in ignored}
        missing += [(path.name, k) for k in sorted(spec_keys(spec) - allowed)]
    assert missing == []


def test_the_document_names_no_benchmark_file():
    section = TEXT.split("## 6. Example specs")[1].split("\n## ")[0]
    assert [p for p in ticked(section) if p.endswith(".json")] == []      # the tagged blocks are the examples
    assert "benchmark/" not in TEXT


def test_the_last_section_names_the_pin_and_files_that_exist_there():
    section = TEXT.split("\n## ")[-1]
    assert section.startswith(f"7. True of commit {PIN}") and f"true of commit {PIN}" in section
    assert f"tests/{Path(__file__).name}" in section
    files = sorted({p for p in ticked(section) if p.startswith("physverify/") and p.endswith(".py")})
    assert {f"physverify/{m}" for m in MODULES} <= set(files)
    if not _has_pin():
        pytest.skip(f"commit {PIN} is not in this checkout (shallow clone): the file list is not checked")
    listed = subprocess.run(["git", "ls-tree", "-r", "--name-only", PIN, "physverify"], cwd=ROOT,
                            capture_output=True, text=True, check=True).stdout.split()
    assert [p for p in files if p not in listed] == []


def test_true_of_the_pin(tmp_path):
    """The document against `physverify/` of the pinned commit, extracted and imported in a subprocess: every
    tagged example behaves as documented there, every documented key and field is read by that code, and the
    rows of kinds are that code's claim set."""
    if not _has_pin():
        pytest.skip(f"commit {PIN} is not in this checkout (shallow clone): the pin's code cannot be extracted")
    archive = subprocess.run(["git", "archive", PIN, "physverify"], cwd=ROOT, capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(tmp_path)], input=archive, check=True)
    site = {sysconfig.get_paths()[k] for k in ("purelib", "platlib")}
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(tmp_path), *sorted(site)])}
    run = subprocess.run([sys.executable, "-S", str(Path(__file__).resolve()), str(DOC), str(tmp_path / "physverify")],
                         cwd=tmp_path, env=env, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr[-2000:]
    got = json.loads(run.stdout.strip().splitlines()[-1])
    assert Path(got["file"]).resolve().is_relative_to(tmp_path.resolve()), got["file"]
    assert got["failures"] == []
    assert got["unread"] == []
    assert sorted(got["claims"]) == sorted(kind_rows(TEXT))
    assert all(got["counts"][k] >= n for k, n in MINIMUM.items()), got["counts"]

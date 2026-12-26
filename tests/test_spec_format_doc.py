"""docs/spec-format.md says what the code does, here and at the pinned commit.

The document tags what can be run: `json spec` blocks (with the verdicts they give), `json invalid-spec` blocks
(with what `check` raises), `expr valid` / `expr invalid` blocks, and tables between HTML comment markers (the
top-level fields, the functions, the reserved variables, the keys under `claims`, the claim kinds).

`examine` runs all of it against whatever `physverify` is importable. The tests call it in this process (the
working tree) and, as a script under `python -S` with PYTHONPATH on `physverify/` of the pinned commit, in a
subprocess (`test_true_of_the_pin`); files are never compared. A block whose comment starts with "main only: "
(the amendment of 2026-12-16: code the pin does not have) is run in this process only.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import sysconfig
from fractions import Fraction
from pathlib import Path
from conftest import scheme_rows

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/spec-format.md"
PIN = "dbcf669"


# ---------------------------------------------------------------- reading the document (no physverify here)

def blocks(text: str, tag: str) -> list[tuple[str, str]]:
    """(body, the HTML comment right under the block or "") for every fenced block with exactly this tag."""
    pat = re.compile(r"^```" + re.escape(tag) + r"\n(.*?)^```\n(?:<!-- (.*?) -->)?", re.S | re.M)
    return [(m.group(1), m.group(2) or "") for m in pat.finditer(text)]


def region(text: str, name: str) -> str:
    return text.split(f"<!-- {name}:begin -->")[1].split(f"<!-- {name}:end -->")[0]


def rows(table: str) -> list[list[str]]:
    """The cells of each body row of a markdown table."""
    out = [[c.strip() for c in line.strip().strip("|").split(" | ")] for line in table.splitlines()
           if line.startswith("|")]
    return out[2:]


def ticked(cell: str) -> list[str]:
    return re.findall(r"`([^`]+)`", cell)


def claims_keys(text: str, absent: frozenset[str] = frozenset()) -> set[str]:
    """Every `claims.x.y` the table of keys names, except the keys of a claim kind in `absent` (`claims.<kind>.*`):
    at dbcf669, the class kinds of the amendment of 2026-12-01, which that code does not have."""
    keys = set(re.findall(r"`(claims\.[A-Za-z_0-9.]+)`", region(text, "claims-keys")))
    return {k for k in keys if k.split(".")[1] not in absent}


# the claim kinds added after the checker of the v4 pin: absent there too
AFTER_V4 = ("tvd_incremental_form", "max_principle_incremental_form", "positive_density_pressure_under_cfl",
            "em_energy_nonincreasing_under_cfl")


def absent_kinds(text: str) -> frozenset[str]:
    """The claim kinds the document's table names that the importable physverify does not have."""
    from physverify.schemes import claims as C
    return frozenset(name for r in rows(region(text, "claim-kinds")) for name in ticked(r[0])[:1]) - set(C.CLAIMS)


def function_table(text: str) -> list[tuple[str, int]]:
    return [(name, int(r[1])) for r in rows(region(text, "functions")) for name in ticked(r[0])]


def reserved_variables(text: str) -> list[str]:
    return [name for r in rows(region(text, "variables")) for name in ticked(r[0])]


# ---------------------------------------------------------------- running it against the importable physverify

def parse_spec(spec: dict) -> None:
    """The spec through the checker's own readers and the expression parser, without running a check: the claim
    names, the scheme (`systems.read`, which reads a scalar spec as the one-component case), and every
    expression, method, condition and piece under `claims`. A spec that `undefined` says is not judged (a param
    that is no number) is left to `check`."""
    from physverify import schemes as S
    from physverify.expr import parse
    from physverify.schemes import harten_class, ssp, ssp_class, systems

    S.claims.validate(spec.get("named_claims", []))
    if S.undefined(spec):
        return
    if "pde" in spec:
        systems.read(spec)
    c = spec.get("claims", {})
    for key in ("eta", "q"):
        if key in c.get("entropy_stability", {}):
            parse(c["entropy_stability"][key])
    ident = c.get("stated_identity", {})
    for key in ("eta", "q", "entropy_flux", "dissipation", "Q", "g"):
        if key in ident:
            parse(ident[key])
    for s in ident.get("let", {}).values():
        parse(s)
    # main only (the form flux_equality): the left side, the target unless it names the generated Godunov flux, and
    # each branch's target and conditions
    if "lhs" in ident:
        parse(ident["lhs"])
    if ident.get("target", "godunov") != "godunov":
        parse(ident["target"])
    conditions = list(ident.get("domain", []))
    for b in ident.get("branches", []):
        parse(b["target"])
        conditions += b["when"]
    for cond in conditions:
        for side in re.split(r">=|>", cond):
            parse(side)
    for d in c.get("smooth_truncation", {}).get("data", []):
        parse(d)
    for m in [c.get("ssp", {}).get("method")] + [c.get("ssp_coefficient", {}).get(k) for k in ("method", "other")]:
        if m is not None:
            ssp.method_K(m)
    if "ssp_class" in c:
        cfg = c["ssp_class"]
        for f in cfg.get("families", []):
            ssp_class.family(f, cfg["stages"], Fraction(cfg["c"]))
        for t in cfg.get("conditions", []):
            ssp_class.parse_condition(t, set(ssp_class.names(cfg["stages"])))
    for t in c.get("tvd_monotone_class", {}).get("conditions", []):
        harten_class.parse_condition(t)
    if "tvd_limiter_class" in c:
        Fraction(c["tvd_limiter_class"]["nu_max"])
        harten_class.parse_pieces(c["tvd_limiter_class"])


AT_PIN = f"; at {PIN} "


def answer(comment: str, at_pin: bool) -> str:
    """The answer a block's comment documents for the code asked: the whole comment, or, for a block whose
    answer changed with the amendment of 2026-12-01 ("<now>; at dbcf669 <then>"), the part for the working tree
    or the part for the pin. Each part is checked exactly against its own tree."""
    now, _, then = comment.partition(AT_PIN)
    return then if at_pin and then else now


MAIN_ONLY = "main only: "


def main_only_keys(text: str) -> set[str]:
    """The keys of the table `main-only-keys` (flux_equality, `courant_speed`, the state range of `ssp`): read on main,
    by neither the pin nor the checker of the v4 pin. They are kept out of `claims-keys`, from which
    benchmark/later_readings/spec_keys.json (the keys the pinned checker reads) is generated."""
    return set(re.findall(r"`(claims\.[A-Za-z_0-9.]+)`", region(text, "main-only-keys")))


def examine(text: str, at_pin: bool = False, main: bool = True) -> dict:
    """Every tagged example of the document against the importable physverify: {"file": where it was imported
    from, "failures": [what the document says and the code does not do], "counts": how many of each were run}.
    `at_pin`: the importable physverify is that of the pin (the answers after "at dbcf669" apply). `main`: the
    importable physverify is the working tree, so the blocks whose comment starts with "main only: " (the amendment
    of 2026-12-16) are run too; otherwise they are left out. counts["main only"]: how many such blocks were run."""
    import physverify
    from physverify import schemes as S
    from physverify.expr import parse

    bad, counts = [], {"main only": 0}

    def tagged(tag: str) -> list[tuple[str, str]]:
        out = []
        for body, comment in blocks(text, tag):
            if comment.startswith(MAIN_ONLY):
                if not main:
                    continue
                counts["main only"] += 1
                comment = comment.removeprefix(MAIN_ONLY)
            out.append((body, comment))
        return out

    valid = [(b, answer(c, at_pin)) for b, c in tagged("json spec")]
    # a block whose answer at the pin is an exception (the amendment of 2026-12-01) is asked there as an invalid one
    raised_at_pin = [(b, c) for b, c in valid if c.startswith("raises:")]
    valid = [(b, c) for b, c in valid if not c.startswith("raises:")]
    counts["json spec"] = len(valid) + len(raised_at_pin)
    for body, comment in valid:
        name = body.strip().splitlines()[0][:70]
        if not comment.startswith("verdicts:"):
            bad.append(f"{name}: no `verdicts:` comment under the block")
            continue
        want = dict(pair.split("=") for pair in comment.removeprefix("verdicts:").split())
        try:
            spec = json.loads(body)
            parse_spec(spec)
            got = {v["claim"]: v["verdict"] for v in S.check(spec)["claims"]}
        except Exception as ex:                          # noqa: BLE001 (any exception is a failure of the document)
            bad.append(f"{name}: raises {type(ex).__name__}: {ex}")
            continue
        if got != want:
            bad.append(f"{name}: verdicts {got}, documented {want}")

    invalid = [(b, answer(c, at_pin)) for b, c in tagged("json invalid-spec")]
    counts["json invalid-spec"] = len(invalid)
    for body, comment in invalid + raised_at_pin:
        name = body.strip().splitlines()[0][:70]
        kind, _, message = comment.removeprefix("raises:").strip().partition(": ")
        try:
            S.check(json.loads(body))
        except Exception as ex:                          # noqa: BLE001
            if type(ex).__name__ != kind or message not in str(ex):
                bad.append(f"{name}: raises {type(ex).__name__}: {ex}, documented {kind}: {message}")
        else:
            bad.append(f"{name}: does not raise, documented {kind}: {message}")

    lines = [line for body, _ in blocks(text, "expr valid") for line in body.splitlines() if line.strip()]
    counts["expr valid"] = len(lines)
    for line in lines:
        try:
            parse(line)
        except Exception as ex:                          # noqa: BLE001
            bad.append(f"expression {line!r}: raises {type(ex).__name__}: {ex}")

    lines = [line for body, _ in blocks(text, "expr invalid") for line in body.splitlines() if line.strip()]
    counts["expr invalid"] = len(lines)
    for line in lines:
        source, _, message = (part.strip() for part in line.partition("=>"))
        try:
            parse(source)
        except ValueError as ex:
            if str(ex) != message:
                bad.append(f"expression {source!r}: message {str(ex)!r}, documented {message!r}")
        else:
            bad.append(f"expression {source!r}: parses, documented as invalid")

    functions = function_table(text)
    counts["functions"] = len(functions)
    for name, arity in functions:
        try:
            e = parse(f"{name}({', '.join('xyz'[:arity])})")
            if e.kind == "var":
                bad.append(f"function {name}: read as a variable")
        except Exception as ex:                          # noqa: BLE001
            bad.append(f"function {name} with {arity} argument(s): raises {ex}")
        for wrong in {1, 2} - {arity}:                   # the documented argument count is the only one accepted
            try:
                parse(f"{name}({', '.join('xyz'[:wrong])})")
            except ValueError:
                continue
            bad.append(f"function {name}: also accepts {wrong} argument(s)")

    refused = ticked(region(text, "not-accepted"))
    counts["not accepted"] = len(refused)
    for name in refused:
        try:
            parse(f"{name}(x)")
        except ValueError:
            continue
        bad.append(f"{name}(x) parses, documented as not accepted")

    variables = reserved_variables(text)
    counts["variables"] = len(variables)
    for name in variables:
        try:
            e = parse(name)
            if e.kind != "var" or e.name != name:
                bad.append(f"variable {name}: not read as a variable")
        except Exception as ex:                          # noqa: BLE001
            bad.append(f"variable {name}: raises {ex}")

    return {"file": physverify.__file__, "failures": bad, "counts": counts}


def unread_keys(text: str, source_dir: Path, absent: frozenset[str] = frozenset(), main: bool = False) -> list[str]:
    """The documented keys under `claims`, and the documented top-level fields, that the scheme code under
    `source_dir` never reads: a component that occurs nowhere as a string literal (the test of
    tests/test_claimkinds.py for the registry's keys). The keys of a kind in `absent` are not asked; the keys of
    the main-only table only when `main` (the code is the working tree)."""
    code = "\n".join(p.read_text() for p in sorted(source_dir.glob("*.py")))
    fields = [name for r in rows(region(text, "top-level")) for name in ticked(r[0])]
    keys = claims_keys(text, absent) | (main_only_keys(text) if main else set())
    return [key for key in sorted(keys) + fields
            for part in key.removeprefix("claims.").split(".") if f'"{part}"' not in code]


if __name__ == "__main__":                               # the subprocess of test_true_of_the_pin
    doc, source, old = Path(sys.argv[1]).read_text(), Path(sys.argv[2]), sys.argv[3] == "old"
    absent = absent_kinds(doc)
    print(json.dumps({**examine(doc, at_pin=old, main=False), "unread": unread_keys(doc, source, absent),
                      "absent": sorted(absent)}))
    sys.exit(0)


# ---------------------------------------------------------------- the tests

import pytest  # noqa: E402  (not needed by the subprocess)

TEXT = DOC.read_text()
MINIMUM = {"json spec": 8, "json invalid-spec": 3, "expr valid": 5, "expr invalid": 8, "functions": 9,
           "not accepted": 5, "variables": 15}


def _kinds_table() -> dict[str, list[str]]:
    """claim kind of the schemes layer -> the keys its Params cell names, from docs/claim-kinds.md."""
    table = (ROOT / "docs/claim-kinds.md").read_text().split("<!-- claim-kinds:begin -->")[1]
    out = {}
    for r in rows(table[table.index("| Name |"):].split("<!-- claim-kinds:end -->")[0]):
        if "schemes" in [x.strip() for x in r[3].split(",")]:
            out[ticked(r[0])[0]] = [k.rstrip("?") for k in re.findall(r"`(claims\.[A-Za-z_0-9.]+\??)`", r[4])]
    return out


def test_every_tagged_example_does_what_the_document_says():
    got = examine(TEXT)
    assert Path(got["file"]).resolve().is_relative_to(ROOT)
    assert got["failures"] == []
    assert all(got["counts"][k] >= n for k, n in MINIMUM.items()), got["counts"]
    assert got["counts"]["main only"] >= 4, got["counts"]          # the blocks of the amendment of 2026-12-16 ran


def test_documented_keys_and_fields_are_read_by_the_code():
    assert unread_keys(TEXT, ROOT / "physverify/schemes", main=True) == []
    # the main-only keys are there, and none of them is in the table the key file of the pinned checker comes from
    assert main_only_keys(TEXT) == {"claims.stated_identity.lhs", "claims.stated_identity.target",
                                    "claims.stated_identity.branches", "claims.courant_speed",
                                    "claims.ssp.state_range", "claims.ssp.cells",
                                    "claims.positivity.cfl", "claims.positivity.method",
                                    "claims.em_energy.cfl", "claims.em_energy.method"}
    assert not main_only_keys(TEXT) & claims_keys(TEXT)


def test_every_param_key_of_the_claim_kinds_table_is_documented():
    from physverify import claimkinds
    from physverify.schemes import claims as C

    table, keys = _kinds_table(), claims_keys(TEXT) | main_only_keys(TEXT)
    assert set(table) == set(C.CLAIMS) == {n for n, k in claimkinds.KINDS.items() if "schemes" in k["layers"]}
    assert len([k for ks in table.values() for k in ks]) >= 30          # the table was parsed, not skipped
    assert [(n, k) for n, ks in table.items() for k in ks if k not in keys] == []


def test_every_claim_kind_has_a_row_with_a_minimal_claims_block():
    from physverify.schemes import claims as C

    body = rows(region(TEXT, "claim-kinds"))
    named = [name for r in body for name in ticked(r[0])]
    assert sorted(named) == sorted(C.CLAIMS)
    keys = claims_keys(TEXT) | main_only_keys(TEXT)
    first_level = {k.split(".")[1] for k in keys}
    for r in body:
        block = json.loads(ticked(r[-1])[-1])            # the last cell is a JSON object for `claims`
        assert isinstance(block, dict) and set(block) <= first_level, r[0]
        for key, value in block.items():
            if isinstance(value, dict):
                assert all(f"claims.{key}.{sub}" in keys for sub in value), (r[0], key)


def test_every_field_of_every_example_spec_is_documented():
    """A new field in a spec under schemes/ without a line in the document fails here."""
    fields = {name for r in rows(region(TEXT, "top-level")) for name in ticked(r[0])}
    prose = re.sub(r"^```.*?^```\n", "", TEXT, flags=re.S | re.M)       # fences would pair the backticks wrongly
    keys, words = claims_keys(TEXT), set(ticked(prose))
    last = {w.rsplit(".", 1)[-1] for w in words}
    specs = [p for _, p in scheme_rows()]
    assert len(specs) >= 50
    missing = []
    for path in specs:
        spec = json.loads(path.read_text())
        missing += [(path.name, k) for k in spec if k not in fields]
        for block in ("pde", "scheme", "test"):
            missing += [(path.name, f"{block}.{k}") for k in spec.get(block, {})
                        if not any(w == f"{block}.{k}" or w.startswith(f"{block}.{k}.") for w in words)]
        missing += [(path.name, f"test.problem.{k}") for k in spec.get("test", {}).get("problem", {}) if k not in last]
        for k, v in spec.get("claims", {}).items():
            if not any(key == f"claims.{k}" or key.startswith(f"claims.{k}.") for key in keys):
                missing.append((path.name, f"claims.{k}"))
            if isinstance(v, dict):
                missing += [(path.name, f"claims.{k}.{sub}") for sub in v if f"claims.{k}.{sub}" not in keys]
    assert missing == []


def test_the_example_files_exist_and_none_is_a_benchmark_file():
    section = TEXT.split("## 6. Example specs")[1].split("\n## ")[0]
    paths = [p for p in ticked(section) if p.endswith(".json")]
    assert len(paths) >= 20
    assert [p for p in paths if not (ROOT / "schemes" / p).is_file() and not (ROOT / p).is_file()] == []
    assert "benchmark/" not in TEXT


def _require_pin(commit: str = PIN) -> None:
    """`commit` is on main's history: skips only in a shallow clone, fails in a full one without it."""
    from conftest import assert_on_history
    assert_on_history(commit)


def _v4_checker() -> str:
    """The checker of the pin of outside set 4 (its `checker_commit`): the document is true of it as written."""
    text = (ROOT / "benchmark/later_readings/V4_PIN.md").read_text()
    return json.loads(text.split("```json\n")[1].split("```")[0])["checker_commit"]


def test_the_last_section_names_the_pin_and_files_that_exist_there():
    section = TEXT.split("\n## ")[-1]
    assert section.startswith(f"7. True of commit {PIN}") and f"true of commit {PIN}" in section
    assert f"tests/{Path(__file__).name}" in section
    files = sorted({p for p in ticked(section) if p.startswith("physverify/") and p.endswith(".py")})
    assert len(files) >= 15
    _require_pin()
    listed = subprocess.run(["git", "ls-tree", "-r", "--name-only", PIN, "physverify"], cwd=ROOT,
                            capture_output=True, text=True, check=True).stdout.split()
    assert [p for p in files if p not in listed] == []


@pytest.mark.parametrize("which", ["old", "v4"])
def test_true_of_the_pin(tmp_path, which):
    """The document against `physverify/` of a pinned commit, extracted and imported in a subprocess: every
    tagged example behaves as documented there, and every documented key and field is read by that code.
    `old`: dbcf669, with the answers after "at dbcf669" and without the keys of the seven class kinds it does not
    have. `v4`: the checker of the pin of outside set 4, with the first answers and every key. Neither has the
    code of the amendment of 2026-12-16: both leave out the "main only: " blocks and the keys of the main-only table."""
    commit = PIN if which == "old" else _v4_checker()
    _require_pin(commit)
    archive = subprocess.run(["git", "archive", commit, "physverify"], cwd=ROOT, capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(tmp_path)], input=archive, check=True)
    site = {sysconfig.get_paths()[k] for k in ("purelib", "platlib")}
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(tmp_path), *sorted(site)])}
    run = subprocess.run([sys.executable, "-S", str(Path(__file__).resolve()), str(DOC),
                          str(tmp_path / "physverify/schemes"), which], cwd=tmp_path, env=env, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr[-2000:]
    got = json.loads(run.stdout.strip().splitlines()[-1])
    assert Path(got["file"]).resolve().is_relative_to(tmp_path.resolve()), got["file"]
    assert got["failures"] == []
    assert got["unread"] == []
    assert all(got["counts"][k] >= n for k, n in MINIMUM.items()), got["counts"]
    assert got["counts"]["main only"] == 0, got["counts"]
    # at dbcf669 the seven class kinds and the four added after the v4 pin are skipped; at the checker of the v4 pin
    # those four (2026-12-02: Harten's lemma from the incremental form; 2026-12-26: the 1D Euler step and the energy of
    # the 1D Maxwell equations) and no other
    assert set(AFTER_V4) <= set(got["absent"]), got["absent"]
    assert len(got["absent"]) == (7 + len(AFTER_V4) if which == "old" else len(AFTER_V4)), got["absent"]

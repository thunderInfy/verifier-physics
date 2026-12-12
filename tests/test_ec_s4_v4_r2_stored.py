"""Round 2, stored (prereg entry benchmark/prereg/20261212T095148Z-ec-s4-v4-round-2-stored.md): the round-2 cases
regenerated to disk. A new run on regenerated cases; we cannot show the bytes equal those of the original in-memory
run, so this does not re-label it.

The case files are not committed (14008 files, 12.4 MB of content, about 88 MB on disk); MANIFEST.json (sha256
and size of every file) is, and r2_stored_materialise.py writes every file back from the generator and checks it
(the full run takes minutes, so the tests use a sample of regenerated cases, written to a temporary directory).

1. MANIFEST.json's own sha256 is the one RESULTS.md and the RECORD entry quote. The materialiser, on a sample of
   regenerated cases, writes files equal to the manifest's and flags changed, missing and extra files; the runners
   refuse an unmaterialised directory, naming the command.
2. The manifest pins the generator files by sha256 (the files of the prereg entry) and has the case counts and the
   ids / labels of the old run's per-case records.
3. Regeneration is byte-identical on a sample: build_cases (no truth labels needed for every group but
   surface_mutant) for each batch, a spread of cases printed and compared with the manifest's sha256. The full check
   of all 7004 cases, surface_mutant included, is `r2_stored_materialise.py` (minutes).
4. load() refuses a file whose bytes differ from the manifest.
5. The run: every stack row names its case's sha256; the counts; J0's rows are exactly the yes verdicts, each with
   Julia 1.10.14 / StaticArrays 1.9.26; RESULTS.md and results.json regenerate byte for byte from the run files;
   J0's Julia results (run/j0/julia.jsonl) carry their environment; J0's materialiser flags changed bytes; a live
   Julia check on two regenerated cases (skips without Julia, SKIPS.md).
"""
import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
sys.path.insert(0, str(V4))
import j0_gate as JG  # noqa: E402
import r2_stored as RS  # noqa: E402
import r2_stored_j0 as RJ  # noqa: E402
import r2_stored_materialise as RM  # noqa: E402
import r2_stored_run as RR  # noqa: E402

D = V4 / "out" / "r2_stored" / "cases_20261212"
PINNED = {   # the prereg entry's generator sha256s
    "benchmark/ec_s4/review_r2/r2_run.py": "98bec82c03fcea48c3aa4842c5d89048919e26f209853b92c331666be4fac45a",
    "benchmark/ec_s4/review_r2/r2_mutate.py": "de639dfea156f01addcde3afb407fd1994b847c6ebf26da92a3beada37b2f069",
    "benchmark/ec_s4/review_r2/r2_printer.py": "e88c04ab58ce5796a52bda2bd451c9adb482a533cc62119c0abae6d30ca4c4f2",
    "benchmark/ec_s4/review_r2/r2_seeds.py": "ca35d07b6828eab31def9552055c0063c9a094fc4436ddeb1984520ab78aacc5",
    "benchmark/ec_s4/review_r2/r2_surface.py": "61ac96b6365267d803498ca529f4db77529db1d4cd3577a3b926c2c06ef2ccc3",
    "benchmark/ec_s4/review_r2/r2_tree.py": "c1dcc849dbad3f8f80e7c19c53f2a6c75845044894c1dc8cab72898d7163c6e2",
    "benchmark/ec_s4/review_r2/r2_truth.py": "d602aacc5ca903adb5a464eab948fe26b91c6bcc2598038d95266d5f5e5c7911",
    "benchmark/ec_s4/review_r2/r2c_mutate3d.py": "3c704b8c499ea35ea6f774bcf3a1517369e88324322e79f43c49be115d856fc7",
    "benchmark/ec_s4/review_r2/r2c_seeds3d.py": "9fddebc0734db20faf72403f53f74f2725117eacf220521f985256189105df0c",
    "benchmark/ec_s4/v4/r2_stored.py": "46608d72c928ff18315829bc3ef450521983a0002775b2fa07f3800fde8fa7ff",
}
SAMPLE = 25      # cases per batch
MANIFEST_SHA256 = "9e849f2eb8457f367bc25328262950be4741ccb0f4b576d27772c82d62b39004"


@pytest.fixture(scope="module")
def man():
    return RS.manifest(D)


_BUILT = {}


def built(s):
    """build_cases of one set (no truth labels: every group but surface_mutant), by id; cached."""
    if s not in _BUILT:
        cases, _ = RS._r2().build_cases(batch=RS.SETS[s])
        _BUILT[s] = {c["id"]: c for c in cases}
    return _BUILT[s]


def regenerated(man, key):
    """(manifest row, {file name: bytes}) for one case, printed afresh from the generator."""
    w = next(r for r in man["cases"] if (r["set"], r["id"]) == key)
    pc = RS.printed(built(key[0])[key[1]])
    return w, {n: t.encode("utf-8") for n, t in sorted(pc["files"].items())}


def written(man, keys, d):
    """A directory holding a manifest of only these cases and their regenerated files, through the materialiser."""
    d.mkdir(parents=True, exist_ok=True)
    rows = [regenerated(man, k) for k in keys]
    (d / "MANIFEST.json").write_text(json.dumps({"cases": [w for w, _ in rows]}))
    n, bad = RM.materialise(d, rows=rows, log=lambda s: None)
    assert (n, bad) == (len(keys), [])
    return d, {k: w for k, (w, _) in zip(keys, rows)}


def test_manifest_sha256_is_the_one_on_record():
    assert hashlib.sha256((D / "MANIFEST.json").read_bytes()).hexdigest() == MANIFEST_SHA256
    assert f"`MANIFEST.json` sha256 `{MANIFEST_SHA256}`" in (OUT / "RESULTS.md").read_text()
    assert json.loads((OUT / "results.json").read_text())["manifest_sha256"] == MANIFEST_SHA256


def test_case_files_are_not_committed_and_the_manifest_lists_them(man):
    ign = (D / ".gitignore").read_text().split("\n")
    assert "*" in ign and {"!MANIFEST.json", "!README.md", "!.gitignore"} <= set(ign)
    files = RM.listed(man)
    assert len(files) == 14008 and sum(n for _, n in files.values()) == 12_371_426


def test_materialise_writes_the_manifest_bytes_and_flags_differences(man, tmp_path):
    have = {(r["set"], r["id"]) for r in man["cases"]}
    keys = [("r2A", "00000")] + [(s, [i for i in sorted(built(s)) if (s, i) in have][j])
                                 for s, j in (("r2B", 3), ("r2C", 5))]
    d, rows = written(man, keys, tmp_path / "cases")
    assert RM.problems(d, sha=True) == []
    RM.require(d)
    for w in rows.values():
        for f in w["files"].values():
            assert hashlib.sha256((d / f["path"]).read_bytes()).hexdigest() == f["sha256"]
    # a changed regenerated file, a case not regenerated, an extra file: each is a problem, and nothing is written
    # for the changed file
    w, files = regenerated(man, keys[0])
    bad_rows = [(w, files | {"case.jl": files["case.jl"] + b" "}), regenerated(man, keys[1])]
    d2 = tmp_path / "bad"
    d2.mkdir()
    (d2 / "MANIFEST.json").write_text((d / "MANIFEST.json").read_text())
    (d2 / "stray.jl").write_text("x")
    _, bad = RM.materialise(d2, rows=bad_rows, log=lambda s: None)
    assert any("case.jl: regenerated sha256" in b for b in bad)
    assert any(str(keys[2]) in b and "not regenerated" in b for b in bad)
    assert any("stray.jl: on disk, not in the manifest" in b for b in bad)
    assert any("missing" in b for b in RM.problems(d2))


def test_runners_refuse_an_unmaterialised_directory(tmp_path):
    d = tmp_path / "cases"
    d.mkdir()
    (d / "MANIFEST.json").write_bytes((D / "MANIFEST.json").read_bytes())
    for call in (lambda: RR.run(d, "a6", tmp_path / "a6.jsonl"), lambda: RJ.run(d, tmp_path / "w")):
        with pytest.raises(SystemExit, match="not materialised") as e:
            call()
        assert "r2_stored_materialise.py --dir" in str(e.value)
    assert not (tmp_path / "a6.jsonl").exists() and not (tmp_path / "w").exists()


def test_manifest_pins_generator_and_counts(man):
    assert man["generator"] == PINNED
    assert {k: RS.sha256((ROOT / k).read_bytes()) for k in PINNED} == PINNED
    assert man["counts"] == {"r2A": 3326, "r2B": 1975, "r2C": 1703}
    assert len({(r["set"], r["id"]) for r in man["cases"]}) == 7004


def test_ids_and_labels_are_the_old_runs(man):
    assert all(v["old"] == v["new"] and v["differences"] == [] for v in RS.compare_old(D).values())


@pytest.mark.parametrize("s", sorted(RS.SETS))
def test_regeneration_byte_identical_on_a_sample(man, s):
    want = {r["id"]: r for r in man["cases"] if r["set"] == s}
    have = [c for c in built(s).values() if c["id"] in want]
    step = max(1, len(have) // SAMPLE)
    sample = have[::step]
    assert len(sample) >= SAMPLE // 2
    for c in sample:
        w = want[c["id"]]
        assert (c["group"], c["seed"], c["ops"], c["desc"], c["style"]) == (
            w["group"], w["seed_flux"], w["ops"], w["desc"], w["style"])
        pc = RS.printed(c)
        for n, t in pc["files"].items():
            b = t.encode("utf-8")
            assert hashlib.sha256(b).hexdigest() == w["files"][n]["sha256"], (s, c["id"], n)
            assert len(b) == w["files"][n]["bytes"], (s, c["id"], n)


def test_load_refuses_changed_bytes(man, tmp_path):
    r = man["cases"][0]
    written(man, [(r["set"], r["id"])], tmp_path)
    assert RS.load(tmp_path, r)["case.jl"].startswith("# Generated")
    p = tmp_path / r["files"]["case.jl"]["path"]
    p.write_bytes(p.read_bytes() + b" ")
    with pytest.raises(RuntimeError, match="sha256"):
        RS.load(tmp_path, r)


# ------------------------------------------------------------------------------------------------ the run (step 4)

RUNW = V4 / "out" / "r2_stored" / "run"
OUT = V4 / "out" / "r2_stored"
YES = ("VERIFIED", "VERIFIED-UNDER")


@pytest.fixture(scope="module")
def stack_rows():
    return {st: RR.rows_of(RUNW, st) for st in RR.STACKS}


def test_stack_rows_cover_every_case_with_its_sha256(man, stack_rows):
    sha = {(r["set"], r["id"]): r["files"]["case.jl"]["sha256"] for r in man["cases"]}
    for st, rows in stack_rows.items():
        assert len(rows) == len(sha) and {(r["set"], r["id"]) for r in rows} == set(sha), st
        assert all(r["sha256"] == sha[(r["set"], r["id"])] and r["stack"] == st for r in rows), st


def test_stack_counts(stack_rows):
    want_yes = {"r2A": 517, "r2B": 162, "r2C": 284}
    for st, rows in stack_rows.items():
        c = RR.counts(rows)
        for s, n in want_yes.items():
            assert c[s]["yes"] == n and c[s]["false_yes"] == 0 and c[s]["false_refuted"] == 0, (st, s)
            assert c[s]["CRASH"] == 0, (st, s)
    a4 = RR.counts(stack_rows["a4"])
    assert {s: (a4[s]["VERIFIED"], a4[s]["VERIFIED-UNDER"]) for s in want_yes} == {
        "r2A": (187, 330), "r2B": (66, 96), "r2C": (0, 284)}


@pytest.fixture(scope="module")
def gated():
    return json.loads((RUNW / "j0" / "gated.json").read_text())


def test_j0_rows_are_every_yes_with_the_julia_version(stack_rows, gated):
    yes = {(st, r["set"], r["id"]): r["verdict"] for st, rows in stack_rows.items() for r in rows
           if r["verdict"] in YES}
    assert {(g["stack"], g["set"], g["id"]): g["verdict_run"] for g in gated} == yes
    assert len(gated) == 2889
    for g in gated:
        assert g["env"]["julia_version"] == "1.10.14" and g["env"]["staticarrays_version"] == "1.9.26"
        assert g["verdict_now"] == g["verdict_run"]
        assert g["j0"]["j0"] in ("passed", "refused")
    kept = [g for g in gated if g["j0"]["j0"] == "passed"]
    assert len(kept) == 486 and all(g["system"] in ("euler1d", "burgers") for g in kept)
    reasons = {g["j0"]["reason"] for g in gated if g["j0"]["j0"] == "refused"}
    assert reasons == {"J0: no points", "J0: threw MethodError"}


def test_julia_results_on_record_carry_their_environment(gated):
    p = RUNW / "j0" / "julia.jsonl"
    lines = p.read_text().splitlines(keepends=True)
    recs = RJ.julia_records(p)
    assert len(lines) == len(recs) == 195 and list(recs) == sorted(recs)
    # one line per case, exactly as run() writes it
    assert "".join(RJ.julia_line(k, r) for k, r in recs.items()) == p.read_text()
    # exactly the cases J0 ran Julia on: every gated row whose env came from a Julia run
    assert set(recs) == {(g["set"], g["id"]) for g in gated if "source" not in g["env"]}
    for k, r in recs.items():
        assert r["julia_version"] == "1.10.14 StaticArrays 1.9.26" and r["env"]["julia_version"] == "1.10.14"
        assert r["julia"]["outcome"] == "ran"


def test_report_regenerates_from_the_run_files(tmp_path):
    with contextlib.redirect_stdout(io.StringIO()):
        RJ.report(D, RUNW, tmp_path)
    for n in ("RESULTS.md", "results.json"):
        assert (tmp_path / n).read_bytes() == (OUT / n).read_bytes(), n
    text = (OUT / "RESULTS.md").read_text()
    assert RR.CAVEAT in text and RR.PHYSICAL in text


def test_j0_materialise_flags_changed_bytes(man, tmp_path):
    r = man["cases"][0]
    src, _ = written(man, [(r["set"], r["id"])], tmp_path / "src")
    assert RJ.materialise(src, r, tmp_path / "a")["mat"] is None
    p = src / r["files"]["case.jl"]["path"]
    p.write_bytes(p.read_bytes().replace(b"/ 6", b"/ 5"))
    assert "case.jl" in RJ.materialise(src, r, tmp_path / "b")["mat"]


def test_j0_live_on_two_stored_cases(man, tmp_path):
    jl = JG.julia_bin()
    if not (jl and JG.julia_versions(jl)):
        pytest.skip("no Julia, or StaticArrays not loadable in the J0 depot")
    rec = {(g["stack"], g["set"], g["id"]): g for g in json.loads((RUNW / "j0" / "gated.json").read_text())}
    readers = {(r["set"], r["id"]): r for r in json.loads((RUNW / "j0" / "reader__a6.json").read_text())}
    keys = (("r2A", "00000"), ("r2A", "00070"))
    src, by = written(man, keys, tmp_path / "src")
    for key, want in zip(keys, (None, "J0: threw MethodError")):
        m = by[key]
        x = RJ.materialise(src, m, tmp_path / key[1])
        assert x["mat"] is None
        res = JG.run_julia(jl, Path(x["dir"]), m["system"], RJ.FLUX, "InviscidBurgersEquation1D", tmp_path)
        g = JG.gate("VERIFIED", m["system"], readers[key], res, None)
        assert g["reason"] == want, (key, g)
        assert g["reason"] == rec[("a6",) + key]["j0"]["reason"]

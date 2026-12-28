"""Every commit id the repository's code, tests and pages name is on main's history, or is a record listed below.

A work branch is rebased onto main before it is merged, so a commit made on it is in no clone but the one it was made
in: CI clones main and does not have it. A generated page that says "generated at <commit of this branch>", or a test
that reads such a commit with `git show`, passes on the branch and fails in CI (2026-12-02: RESULTS_dev_amended.md
recorded its tree as a commit of a rebased branch). Pages name their inputs by sha256 of the files instead; tests
read only commits of main (`conftest.show_on_history`).

This test scans the tracked .py and .md files for words of 7 to 40 hex digits, keeps those that name a commit of this
clone, and requires each to be an ancestor of HEAD. A commit that cannot be on the history because it is the record of
something done on a rebased branch is listed in OFF_HISTORY with why; no test reads it with git.

In CI the rebased-away commits are absent, so the check above cannot see them there (2026-12-03: commit 87cf0a0,
named in benchmark/ARTIFACT_PREREG.md, failed in every work tree and passed in CI). So a word written as a commit
("commit 87cf0a0", "commit `87cf0a0`") whose object is missing also fails, unless it is in OFF_HISTORY. Other hex
words with no object are not judged: most are sha256 prefixes. CI checks out the full history (fetch-depth 0); in a
shallow clone a missing object proves nothing, so that check is skipped there.

Since 2026-12-06 the scan covers every text source type we commit, not only .py/.md, because upstream ids written as
commits in .jl adapter templates had gone unnoticed: .py .md .jl .tex .bib .toml .yml .yaml .sh .txt .json .jsonl
.log .lean .f90 .F90 .c .h .cpp .hpp .sha256 .lock, LICENSE and lean/lean-toolchain (SCANNED; files git treats as
binary are skipped). In the types other than .py/.md, which hold upstream ids as data, only a word written as a commit
in prose ("commit <hex>", not a JSON field "commit": "<hex>") is judged, and the upstream ids in files we may not edit
are listed in FROZEN_UPSTREAM with the files they are allowed in. For the measured Phocus .py/.md files we also
require the full upstream id and the exact file hashes recorded in primary.json."""

from __future__ import annotations

import fnmatch
import hashlib
import json
import re
import secrets
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

OFF_HISTORY = {
    "055abd1": "benchmark/outside/DEV_RESULTS.md: the checker fix of the outside dev set, as recorded then",
    "a929b43": "benchmark/outside/DEV_RESULTS.md: the expected verdicts of the limiter reconstruction, as recorded then",
    "0a6f383": "outside set 3: the translation commit the verdict files recorded (tests/test_paper_numbers.py)",
    "86179cc": "benchmark/outside_v3/V3_PIN.md: a readings file 'rebased from' this commit",
    "8cbaacb": "benchmark/outside_v3/V3_PIN.md: a readings file 'rebased from' this commit",
    "d1ad108": "benchmark/outside_v2/V2_PIN.md: a readings file 'rebased from' this commit",
    "556add1": "round 2 of the reading policy: `git rev-parse HEAD` when the scorer ran (tests/test_policy_dev_round2.py)",
    "991f974": "a Lean run on a work branch; its store is lean_measured_991f974.json (docs/lean-certificates.md)",
    "d8689dd": "the Lean run the store on main is carried from (papers/scheme-claims/paper_numbers.py, OFF_HISTORY there)",
    "dcb4d09": "the measured Lean run of outside set 3's NEW pin (lean_measured_dcb4d09.json)",
    "fdcdddd": "a Lean measurement recorded in docs/derivations.md",
    "87cf0a0": ("benchmark/ARTIFACT_PREREG.md section 1.1: the v1 source-list script; its text is kept byte-identical "
                "as benchmark/artifact_harvest/source_list_v1.py, pinned in section 12 of that document"),
    "41312c3": ("benchmark/artifact_harvest/exec_r2/RUN.md: the route (b) amendment commit as recorded then, on the "
                "work branch; carried onto main as c7f9e01 (same message, author date and ARTIFACT_PREREG.md line)"),
    "16025b9": ("papers/scheme-claims/lean_measured_fee9d14.json file_commit_note: the store was collected at this "
                "branch commit, rebased to fee9d14 on main"),
    "9ad4a54": ("benchmark/imex_s2/out/B_RECHECK_run1.md and .json head_sha: the work-branch HEAD recorded when the "
                "reading (b) re-check ran, rebased to ef4797e on main"),
    "bfe75bd": ("benchmark/ec_s4/run/REPORT.md and out/SUMMARY.*: the run13.py commit and worktree HEAD at the start "
                "of run 13, on the work branch; rebased to 0ad68102 on main"),
    "d50f8fb": ("benchmark/ec_s4/run/REPORT.md: the raw run outputs commit of run 13 on the work branch; rebased to "
                "3ae5619b on main"),
    "f4c17c2": ("benchmark/ec_s4/run/REPORT.md provenance note: the run 13 report commit on the work branch; rebased "
                "to 271dc2de on main"),
    "e2f48d9": ("benchmark/ec_s4/a3prime/out/posthoc13/SUMMARY.md: the worktree HEAD when the A3' post hoc run on reader "
                "tree 9f06731 ran (the work-branch commit 'EC s4 A3' fix ... five-value shape for the frozen A2 scan'), "
                "before the branch was rebased onto main"),
    "91f73b8": ("papers/scheme-claims/lean_measured_91f73b8.json file_commit: the Lean run of the orbit check's "
                "degenerate route, on the work branch; rebased to 4746c9f on main (paper_numbers.py, OFF_HISTORY "
                "in tests/test_paper_numbers.py)"),
    "5c1b97e": ("papers/scheme-claims/lean_measured_91f73b8.json commit: the HEAD when that run's specs were "
                "recorded, on the work branch; rebased to 16aa1e8 on main"),
    "ff34f79": ("papers/scheme-claims/lean_measured_ff34f79.json commit and file_commit: the Lean run of orbit_excluded's "
                "one-proposition meaning (2026-12-11), on a work branch that the merge gate rebases; its twin on main "
                "is computed (paper_numbers.measured_twin)"),
    "61e36eb": ("papers/scheme-claims/lean_measured_61e36eb.json file_commit and the measured commit of "
                "lean_measured_key_9df7d9435cbd.json: the Lean run of the exact square root in the normal form and the "
                "planner's exact-root step (2026-12-16), on a work branch that the merge gate rebases; its twin on main "
                "is computed (paper_numbers.measured_twin)"),
    "1fdf6d7": ("papers/scheme-claims/lean_measured_1fdf6d7.json commit and file_commit and the measured commit of "
                "lean_measured_key_e2316d916ce1.json: the Lean run with the order-2 Burgers TVD theorems "
                "(lean/PhysVerify/BurgersOrder2.lean, 2026-12-18), on a work branch that the merge gate rebases; its "
                "twin on main is computed (paper_numbers.measured_twin)"),
    "8bca904": ("papers/scheme-claims/lean_measured_8bca904.json and the run behind lean_measured_key_71bdd4a2c55a.json "
                "measure the HLL and Burgers citations on a work branch (2026-12-18). If rebased, its twin on main "
                "is computed by paper_numbers.measured_twin()"),
    "3ccbbd0": ("papers/scheme-claims/lean_measured_3ccbbd0.json commit and file_commit and the measured commit of "
                "lean_measured_key_0730efc64360.json: the Lean run with the binary64 midpoint files "
                "(lean/PhysVerify/MidpointRounding.lean, 2026-12-25), on a work branch that the merge gate may "
                "rebase; its twin on main is computed (paper_numbers.measured_twin)"),
    "738d619": ("papers/scheme-claims/lean_measured_738d619.json commit and file_commit and the measured commit of "
                "lean_measured_key_2eae40bfea5b.json: the Lean run with the Burgers range theorems "
                "(lean/PhysVerify/BurgersRange.lean, 2026-12-26), on a work branch that the merge gate may "
                "rebase; its twin on main is computed (paper_numbers.measured_twin)"),
    "e8192c5": ("papers/scheme-claims/lean_measured_e8192c5.json commit and file_commit and the measured commit of "
                "lean_measured_key_ace812d0dd0d.json: the Lean run with the Euler positivity theorems "
                "(lean/PhysVerify/EulerPositivity.lean, 2026-12-26), on a work branch that the merge gate may "
                "rebase; its twin on main is computed (paper_numbers.measured_twin)"),
    "37bbfc1": ("papers/scheme-claims/lean_measured_37bbfc1.json commit and file_commit and the measured commit of "
                "lean_measured_key_fd2d95c7d908.json: the Lean run with the Maxwell energy theorems "
                "(lean/PhysVerify/MaxwellEnergy.lean, 2026-12-26), on a work branch that the merge gate may "
                "rebase; its twin on main is computed (paper_numbers.measured_twin)"),
    "d4c8840": ("papers/scheme-claims/lean_measured_d4c8840.json commit and file_commit and the measured commit of "
                "lean_measured_key_aa0afd137c95.json: the Lean run with the SSP-RK2 range theorem and the step limits "
                "(lean/PhysVerify/BurgersRange.lean, 2026-12-26), on a work branch that the merge gate may "
                "rebase; its twin on main is computed (paper_numbers.measured_twin)"),
    "bbf1d74": ("papers/scheme-claims/lean_measured_bbf1d74.json commit and file_commit and the measured commit of "
                "lean_measured_key_1f53aa2ca44a.json: the Lean run with the SSP-RK3 range theorem on all of (2/3, 1) "
                "(lean/PhysVerify/BurgersRange.lean, 2026-12-28), on a work branch that the merge gate may "
                "rebase; its twin on main is computed (paper_numbers.measured_twin)"),
    "c23080f": ("benchmark/prereg/20261212T101500Z (J0 depot correction): J0 run 1's commit on its work branch, "
                "rebased when J0 was carried onto main (now the commit 'J0 run 1 (entry 20261212T083100Z) ...'); the "
                "J0 RECORD names run 1 by its j0_results.json sha256 instead and says why"),
    "7048634": ("benchmark/p2_baseline/O1_REPRODUCTION.md: the Paper 2 baseline's O1 scorer as committed on its work "
                "branch before its first run; rebased to 86dee0c on main (the report names both)"),
    "481a953": ("benchmark/prereg/20261211T212939Z (A2 index correction): the a2x toys' MANIFEST at the time of the "
                "correction entry, on the rebased work branch; the entry names it by sha256 too"),
    "aa02a8d": ("benchmark/prereg/20261211T213146Z (A2 more toys): the a2x toys' MANIFEST at the time of that entry, "
                "on the rebased work branch; the entry names it by sha256 too"),
    "8089121": ("benchmark/prereg/20261211T224058Z (RECORD, A6 single-method): the S toys' main run as committed on "
                "the rebased work branch; the entry names TOYS_A6S.md and JULIA_A6S.md by sha256 too"),
    "eb74240": ("benchmark/prereg/20261211T224058Z (RECORD, A6 single-method): the harness commit on the rebased work "
                "branch (run_toys_a6s.py, julia_a6s.py); the scripts are in main's tree unchanged"),
    "7cdfd90": ("benchmark/differential/rerun_20261212T170849Z (P1 rerun): meta.json's \"commit\", the work-branch "
                "commit the run started from (it changes no file under physverify/); RERUN.md and TABLES.md name the "
                "code by physverify/ tree 7d0ca010 of main at 87ee4735 and mention this id only as that branch "
                "commit (tests/test_p1_rerun.py ties the tree to 87ee4735)"),
    "19cbaf9": ("benchmark/published/build_1b_fv.py SCOPE_COMMIT and claims_1b_FV.json scope_commit (both pinned in "
                "SHA256SUMS_1B_FV): the commit that fixed the stage-1b FV scope and run cap, on its work branch; "
                "carried onto main by cherry-pick (same message and author date; it adds ADDENDUM_1B_FV.md)"),
    "e2c7d11": ("research/next-paper/g1enc-referee/PREREG.md section 9: the held commit of the G1-enc referee bundles, "
                "answer key and generator, on an unmerged branch until the referee runs are done; PREREG.md pins every "
                "held file by sha256 and tests/test_g1enc_prereg.py checks those, never this commit"),
    "55ef26e": ("research/next-paper/g1enc-referee/arm-10ii/PREREG-10ii.md: the rev3 text the team signed, on a work "
                "branch; the merge gate rebased it to fa564115 (same folder tree 7b8e5d7b)"),
    "bb460a8": ("research/numspec-semantics/rational-mixed-precision/README.md, table 'Source trees': the original tip of "
                "rational-proposal-ties, a direct child of d25ff898; the change was applied to the shared tip as "
                "3110349f, and the README gives the directory tree 7177a6fc that both have"),
    "d67004d": ("research/numspec-semantics/rational-shared-precision/README.md, table 'Reviewed inputs': the original "
                "commit of rational-proposal-rounding, before its local transfer as 37a162db (same tree 27237669)"),
    "1f64c97": ("research/numspec-semantics/rational-shared-precision/README.md, table 'Reviewed inputs': the original "
                "commit of rational-grid-cut, before its local transfer as d25ff898 (same tree f4c0d6ae)"),
}

# Upstream commit ids written as "commit <hex>" in files we may not edit: each is hashed by a PIN line, a manifest, a
# Lean store key, a receipt sidecar or (until 2026-12-06) the numbers.tex input hashes (every file under benchmark/
# was a known_faults input; numbers.tex now records values, checked by recomputing them). They name other projects'
# commits, verbatim as a tool printed them or as the adapter pinned its source.
# path glob -> (the ids allowed there, why). Only these ids, only in these files; a new one fails.
FROZEN_UPSTREAM = {
    "benchmark/artifact_harvest/exec_*/adapters/*.jl": (
        ("0242c75", "70702b2", "e22f1a3"),
        "the upstream commit each adapter was written against; adapters pinned in ARTIFACT_PREREG.md and hashed by "
        "exec_spike/results.json and exec_r2/control.json"),
    "benchmark/stepmap/adapters/harvest/*.jl": (
        ("70702b2", "bf8b8f7"),
        "the upstream commit of the harvested step function; hashed by adapters/harvest/manifest.json and "
        "PIN_CANDIDATE_R4.md"),
    "benchmark/stepmap/out/harvest_env/install.log": (
        ("70ed2f2", "70fbea8", "3ecc5d2", "6fc6b04", "5a5ac4b", "0242c75", "70702b2", "4723294","c763fd3",
         "d70822b", "e22f1a3", "4bb89d8", "bf8b8f7", "2eb1c9b", "73504b2", "fcfe6c4"),
        "the install log of the harvest environment: the upstream commit each repository was checked out at"),
    "benchmark/stepmap/out/harvest_env/logs/vavrines__Kinetic.jl.log": (
        ("c1ac32a",),
        "Julia's own build commit, as `versioninfo()` printed it in the install log"),
    "*lean_measured_*.json": (
        ("714601b",),
        "the Lean toolchain's build commit in `lean --version`; the measured Lean stores feed numbers.tex"),
    "theories/receipts/*.json": (
        ("714601b",),
        "the Lean toolchain's build commit in `lean --version`, in judge receipt sidecars recorded on the Lean machine"),
    "research/next-paper/g1enc-referee/mutants/elab.json": (
        ("714601b",),
        "the Lean toolchain's build commit in `lean --version`, recorded by mutate.py; the file is pinned by sha256 in "
        "the G1-enc PREREG.md section 9 (tests/test_g1enc_prereg.py)"),
    "research/next-paper/seeded-referee/draw/lean/*.json": (
        ("714601b",),
        "the Lean toolchain's build commit in `lean --version`, in the seeded draw's Lean records (lean/<kind>.json "
        "and lean/set-aside/); hashed by draw/SHA256SUMS"),
    "research/next-paper/seeded-referee/draw/a2-control/*.json": (
        ("714601b",),
        "the Lean toolchain's build commit in `lean --version`, in the run meta of Amendment 2's load-control records "
        "(not draw records; CONTROL.md prints it as \"toolchain build\")"),
}

# The measured files pin another project's source. Only README calls it a commit, but all three name it.
# Split before seven digits so this test never names even a prefix of the external commit in its own scan.
PHOCUS_PIN = "0f3d74" "85fb59e7f5866fa4b425f88213e8e1614d"
PHOCUS_SHA256 = {
    "research/phocus-comparison/README.md": "02c7f7493d678b2449a11dbe627e5ae8aa16b38d217db60381c41aed499bfc79",
    "research/phocus-comparison/PROTOCOL.md": "c067c96386387104214b02140f0b1d1f5ade1f273971b6c27f9646ed1d61b7b5",
    "research/phocus-comparison/runner.py": "04b5e9dbef34d704d3f5f99d824c790d73cf4d40592e7b00c4c98dced1625e75",
}

# every text source type we commit (from `git ls-files` extensions on 2026-12-06, plus the source types we may add)
SCANNED = tuple(f"*.{ext}" for ext in (
    "py", "md", "jl", "tex", "bib", "toml", "yml", "yaml", "sh", "txt", "json", "jsonl", "log", "lean",
    "f90", "F90", "c", "h", "cpp", "hpp", "sha256", "lock")) + ("LICENSE", "lean/lean-toolchain")

# a hex word written as a commit: "commit 87cf0a0", "commits `87cf0a0`", "commit (87cf0a0"
NAMED_AS_COMMIT = re.compile(r"\bcommits?[\s`(:\"']+([0-9a-f]{7,40})\b", re.I)
# the same in prose only, for the types other than .py/.md: a JSON field `"commit": "<hex>"` is data (an upstream pin
# or archive record), not a claim about our history, so quotes and colons do not join the word to the hex
NAMED_AS_COMMIT_PROSE = re.compile(r"\bcommits?[ \t`(]+([0-9a-f]{7,40})\b", re.I)


def _git(*args: str, data: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(ROOT), *args], input=data, capture_output=True)


def _shallow() -> bool:
    return _git("rev-parse", "--is-shallow-repository").stdout.decode().strip() == "true"


def off_history(texts: dict[str, str], check_missing: bool = True) -> list[str]:
    """The hex words of the texts (path -> text) that break the rule, each as "<word> in <paths>"."""
    where: dict[str, set[str]] = {}
    as_commit: set[str] = set()
    for rel, text in texts.items():
        if rel.endswith((".py", ".md")):
            named = set(NAMED_AS_COMMIT.findall(text))
            words = set(re.findall(r"\b[0-9a-f]{7,40}\b", text))
            # Filter before pooling paths so another file cannot inherit the exception.
            if rel in PHOCUS_SHA256 and hashlib.sha256(text.encode()).hexdigest() == PHOCUS_SHA256[rel]:
                words.discard(PHOCUS_PIN)
                named.discard(PHOCUS_PIN)
        else:  # other types hold upstream ids as data (pins, archives): only words named as commits in prose
            frozen = {c for glob, (ids, _) in FROZEN_UPSTREAM.items() if fnmatch.fnmatchcase(rel, glob) for c in ids}
            named = words = {t for t in NAMED_AS_COMMIT_PROSE.findall(text) if t[:7] not in frozen}
        for tok in words:
            where.setdefault(tok, set()).add(rel)
        as_commit.update(named)
    toks = sorted(where)
    # one git process for all words: "<word>^{commit}" is either "<sha> commit" or "missing"/"ambiguous"
    out = _git("cat-file", "--batch-check=%(objectname) %(objecttype)",
               data="".join(f"{t}^{{commit}}\n" for t in toks).encode()).stdout.decode().splitlines()
    assert len(out) == len(toks)
    bad = []
    for tok, line in zip(toks, out):
        if tok[:7] in OFF_HISTORY:
            continue
        parts = line.split()
        if len(parts) == 2 and parts[1] == "commit":
            if _git("merge-base", "--is-ancestor", parts[0], "HEAD").returncode == 0:
                continue
        elif not (check_missing and line.endswith(" missing") and tok in as_commit and len(set(tok)) > 1):
            continue  # not a commit and not written as one (a one-letter word like aaaaaaa is a test's fake)
        bad.append(f"{tok} in {', '.join(sorted(where[tok]))}")
    return bad


def _tracked_paths() -> list[str]:
    """Tracked files of the SCANNED types that git does not treat as binary (`git ls-files --eol`: i/-text)."""
    out = _git("ls-files", "-z", "--eol", *SCANNED).stdout.decode().split("\0")
    paths = []
    for entry in filter(None, out):
        info, rel = entry.split("\t", 1)
        if info.split()[0] != "i/-text":
            paths.append(rel)
    return paths


def _tracked_texts() -> dict[str, str]:
    # Preserve line endings for the frozen file hashes.
    return {rel: (ROOT / rel).read_bytes().decode(errors="replace")
            for rel in _tracked_paths() if (ROOT / rel).is_file()}


def test_every_named_commit_is_on_the_history_or_a_listed_record():
    bad = off_history(_tracked_texts(), check_missing=not _shallow())
    assert not bad, ("commits not on main's history (a rebase destroys them; name the input files by sha256): "
                     + "; ".join(bad))


def test_a_missing_commit_fails_unless_listed():
    if _shallow():
        pytest.skip("shallow clone: a missing object may be an old commit not fetched, so it proves nothing")
    fake = "5e1f0d9c3b7a2e48"  # no such object; joined below so this file does not itself name it as a commit
    assert off_history({"a.md": "commit `" + fake + "`"}) == [fake + " in a.md"]
    assert off_history({"a.md": "sha256 `" + fake + "...`"}) == []  # not written as a commit: not judged
    assert off_history({"a.md": "commit 87cf0a0"}) == []  # listed in OFF_HISTORY
    assert off_history({"a.md": "commit aaaaaaa"}) == []  # a test's fake


def test_the_listed_records_are_still_named():
    """OFF_HISTORY lists only what some file still names."""
    files = [ROOT / rel for rel in _tracked_paths()]
    text = "\n".join(p.read_text(errors="replace") for p in files
                     if p.is_file() and p.name != Path(__file__).name)
    assert [c for c in OFF_HISTORY if c not in text] == []


def test_the_frozen_upstream_ids_are_still_named_where_listed():
    """Each FROZEN_UPSTREAM id is still written as a commit in some file its glob matches."""
    texts = {rel: t for rel, t in _tracked_texts().items() if not rel.endswith((".py", ".md"))}
    stale = [(glob, c) for glob, (ids, _) in FROZEN_UPSTREAM.items() for c in ids
             if not any(fnmatch.fnmatchcase(rel, glob) and c in {t[:7] for t in NAMED_AS_COMMIT_PROSE.findall(text)}
                        for rel, text in texts.items())]
    assert stale == []


def test_frozen_phocus_pin_is_still_present():
    primary = json.loads((ROOT / "research/phocus-comparison/primary.json").read_bytes())
    assert primary["setup"]["phocus"] == PHOCUS_PIN
    assert PHOCUS_PIN not in Path(__file__).read_text()
    assert PHOCUS_SHA256.keys() <= set(_tracked_paths())
    for rel, digest in PHOCUS_SHA256.items():
        data = (ROOT / rel).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest == primary["provenance"]["files"][Path(rel).name]
        assert PHOCUS_PIN.encode() in re.findall(rb"\b[0-9a-f]{40}\b", data)


def test_phocus_exception_is_local_to_the_frozen_files():
    frozen = {rel: (ROOT / rel).read_text() for rel in PHOCUS_SHA256}
    assert off_history(frozen) == []
    readme = "research/phocus-comparison/README.md"
    for other in ("other/README.md", "other/runner.py", "research/phocus-comparison/notes.md", "notes.txt"):
        copy = {other: frozen[readme]}
        assert off_history(copy) == [f"{PHOCUS_PIN} in {other}"]
        assert off_history({**frozen, **copy}) == [f"{PHOCUS_PIN} in {other}"]
    for rel, text in frozen.items():
        assert off_history({rel: text + "\ncommit " + PHOCUS_PIN}) == [f"{PHOCUS_PIN} in {rel}"]
    changed = PHOCUS_PIN[:-1] + "0"
    assert off_history({readme: frozen[readme].replace(PHOCUS_PIN, changed)}) == [f"{changed} in {readme}"]


def test_newly_scanned_types_are_judged_on_prose_only():
    """Since 2026-12-06 every committed text type is scanned. In them a missing commit written in prose fails; a JSON
    field "commit": "<hex>" (an upstream pin recorded as data) and a frozen upstream id in its listed file do not."""
    assert {"*.jl", "*.json", "*.tex", "*.sh", "*.lean", "*.toml", "*.yml", "*.txt"} <= set(SCANNED)
    if _shallow():
        pytest.skip("shallow clone: a missing object may be an old commit not fetched, so it proves nothing")
    fake = secrets.token_hex(20)  # 40 random hex digits: no such object
    for name in ("adapter.jl", "notes.tex", "run.sh", "Proof.lean", "data.json"):
        assert off_history({name: "pinned at commit " + fake}) == [f"{fake} in {name}"], name
    assert off_history({"data.json": '{"commit": "' + fake + '"}'}) == []
    assert off_history({"data.json": "sha " + fake}) == []
    frozen = "0242c75c60cfa055015d81006060893b8a78bde9"
    assert off_history({"benchmark/artifact_harvest/exec_r2/adapters/X.jl": "commit " + frozen}) == []
    assert off_history({"benchmark/other.jl": "commit " + frozen}) == [f"{frozen} in benchmark/other.jl"]

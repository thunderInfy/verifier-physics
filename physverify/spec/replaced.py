"""The eight hand-written Burgers scheme rows that rows generated from specs/burgers.json replaced, and the sha256 of
each hand file's bytes.

The map exists because the measured Lean store (papers/scheme-claims/lean_measured_key_*.json) predates the deletion
of schemes/burgers-*.json and schemes/broken-burgers-*.json: it names each run by the old path, and that path is
measured provenance, never rewritten. Readers that need the row behind such a path read the generated file instead
(papers/scheme-claims/measure_lean.py lists the units under their old ids; physverify.spec.convergence.lean_evidence
names a store theorem for a row).

The sha256 values are of the hand files' bytes at main 7f063d97 (`git show 7f063d97:<old path> | sha256sum`), the
last main commit at which tests/test_spec_burgers.py asserted that each generated row equals its hand file (the
deletion branch then replaced that test with pinned verdicts per generated row, in its commit "Clawpack link: --spec
reads the spec's generated binding"). At that point every generated file was the hand file byte for byte. `same_bytes`
holds only while that is still so: a later change to a row makes its entry unmatched, so a reader never trusts the
path alone. tests/test_replaced_rows.py asserts all eight match, by name, so such a change fails a test."""

from __future__ import annotations

import hashlib
from pathlib import Path

# old path (the store's id) -> (the generated file that replaced it, sha256 of the hand file's bytes at 7f063d97)
HAND_FILES = {
    "schemes/burgers-engquist-osher.json": (
        "specs/generated/burgers/engquist-osher.json",
        "06026543bede816e5578cf5fba0eb019d7a798f5a46dc83aa5ef0b2714252edc"),
    "schemes/burgers-lax-friedrichs.json": (
        "specs/generated/burgers/lax-friedrichs.json",
        "aa11c7e3d9bf5a6b9463f7895c0f281c544c61f9ba1edd2b8c3689f5d5db7d72"),
    "schemes/burgers-roe-harten-fix.json": (
        "specs/generated/burgers/roe-harten-fix.json",
        "562eec9a2539c123c223259e1883b6c7747fda463003bfcc46a698dc3130b99d"),
    "schemes/burgers-rusanov.json": (
        "specs/generated/burgers/rusanov.json",
        "fb7c63fd77bfa24f66602b7bfeb197d55851e961ff231373d5cc144baf964e15"),
    "schemes/broken-burgers-nonconservative.json": (
        "specs/generated/burgers/broken-nonconservative.json",
        "e6a2b96a46417155fe90e3ac1acd679214cd33def303d25be144b96582b82aac"),
    "schemes/broken-burgers-roe-no-entropy-fix.json": (
        "specs/generated/burgers/broken-roe-no-entropy-fix.json",
        "67532b33318c49ee91562d677179eea4d6c033a124dc6716fef814d762297958"),
    "schemes/broken-burgers-rusanov-wide-cfl.json": (
        "specs/generated/burgers/broken-rusanov-wide-cfl.json",
        "6ee97d539441770089a09b95795122be754681ad91cc65adbead5a3467297284"),
    "schemes/broken-burgers-scaled-flux.json": (
        "specs/generated/burgers/broken-scaled-flux.json",
        "c53194f8dda275669ea47fd2faad39a42d633930392349c826b29870273cc9e9"),
}
# the paths alone (old -> new), as measure_lean and paper_numbers read them
REPLACED = {old: new for old, (new, _) in HAND_FILES.items()}


def same_bytes(old: str, root: Path) -> bool:
    """True when the generated file that replaced `old` exists under `root` and the sha256 of its bytes (the whole
    file) is the hand file's."""
    new, want = HAND_FILES[old]
    path = root / new
    return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == want

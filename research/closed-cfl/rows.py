"""Check the eleven stored occurrences and emit Lean type checks for their proofs."""

import json
import subprocess
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

PIN = "d95dd93238ca7dce9dbd975f4f0ad31a95df5534"
RUN = "1d73a80e0d344eefb250d34cc0ba3649686009d1"
RETRY = "b2cafbebed25a0aab659616eaafcd8db90c49426"
STORE = "papers/scheme-claims/lean_measured_b2cafbe.json"
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

LF = "schemes/advection-lax-friedrichs.json"
UP = "schemes/advection-upwind.json"
MM = "schemes/limiters/advection-minmod.json"
UPD = "specs/advection-upwind-update-form.json"
LFD = "specs/advection-lax-friedrichs-update-form.json"
RK = "ssp-rk2-upwind-advection.json"
Q = "harten-q-quadratic-advection.json"
OUT = "upwind-advection.json"

# SHA-256 of the unmodified input bytes, and manual Lean translations
# (source with domain, extension in signed nu, zero value).
FILES = {
    LF: ("9f4d786b63b20de249de2536d3fcc45a51c859829fede515fc18c010b524bdd5",
         "(singular lfFlux) lf average"),
    UP: ("4c989e34b8d44f80f97e958452c9108f74e3f2db461269e9a8f704930fce8519",
         "(regular upFlux) upwind center"),
    MM: ("ca5fe92a042546deada179200c22d1421f0ca873902be37932eb2606b694cd96",
         "(regular minmodFlux) limited center"),
    UPD: ("825cd24c5dceec074c7175062a1ef2d7327f280ddd8133e75f1b91dce22e5cd1",
          "(regular upUpdate) upwind center"),
    LFD: ("2fd3f356b4bc8dac144233dd0f1b5c81e3870b40b824ee0aa2e66f44cd2f43fd",
          "(regular lfUpdate) lf average"),
    RK: ("9f7271edafb4366687fc571ea4278d7ffa65c896d46cffb11adf37199eb804be",
         "(regular rkUpdate) rk center"),
    Q: ("ff47f96c410e96cd36438c1d59963c540f6e37515592dedbf12a47ad9ff34d89",
        "(singular qFlux) quadratic smooth"),
    OUT: ("c5ba999d8e90c2f4d30380929798f511f27532e025bbf4da21c02afc7fe2643e",
          "(regular upFlux) upwind center"),
}

P, T = "positive_under_cfl", "tvd_under_cfl"
# Suite, file, zero-based stored claim index, claim, stored theorem key, new theorem.
# All benchmark rows use override {}. Keep both occurrences of LF and MM.
ROWS = [
    ("schemes", LF, 2, P, "3339216c9d933d6ded6a", "lfFlux_closed"),
    ("schemes", UP, 2, P, "c85713b6e51129af8e8f", "upFlux_closed"),
    ("schemes", MM, 2, T, "f87a4547556378e474df", "minmod_closed"),
    ("bench", LF, 0, P, "3339216c9d933d6ded6a", "lfFlux_closed"),
    ("bench", UPD, 2, P, "e7bef2a5b5acffb6d460", "upUpdate_closed"),
    ("bench", LFD, 0, P, "69b33faca9e7a5c956bd", "lfUpdate_closed"),
    ("bench", MM, 1, T, "f87a4547556378e474df", "minmod_closed"),
    ("outside", RK, 0, P, "9d99c91cf45a3c6708f7", "rk_closed"),
    ("outside", Q, 0, P, "abb96a25a3bf124423b7", "q_positive"),
    ("outside", Q, 1, T, "a38a1ce938f40e950939", "q_tvd"),
    ("outside", OUT, 1, P, "c85713b6e51129af8e8f", "upFlux_closed"),
]


def blob(path, rev=PIN):
    return subprocess.check_output(["git", "show", f"{rev}:{path}"])


def archived(path):
    raw = blob(path)
    assert raw == blob(path, RUN) == blob(path, RETRY), path
    return raw


def unit(kind, file, spec):
    if kind == "schemes":
        return file, spec["named_claims"]
    outside = kind == "outside"
    base = "benchmark/outside" if outside else "benchmark/scheme-claims"
    rel = "../../" + file if file.startswith("schemes/") else file
    data = json.loads(archived(base + ("/dev_readings.json" if outside else "/claims.json")))
    # measure_lean._groups and bench_specs group before deduplicating claim names.
    key = [rel, {}]
    names = dict.fromkeys(
        c["claim"]
        for item in data["items" if outside else "claims"]
        for reading in item["readings"]
        for c in reading["formalization"]
        if "unformalized" not in c and [c["spec"], c.get("override", {})] == key
    )
    return base + " " + json.dumps(key, sort_keys=True), list(names)


def check_rows():
    if not __debug__:
        raise RuntimeError("Python assertions must be enabled")
    raw = blob(STORE)
    assert raw == Path(STORE).read_bytes()
    store = json.loads(raw)
    assert store["commit"] == RUN and store["file_commit"] == RETRY
    # sign_cover.level + DOMAIN_CENSUS for the two restricted kinds.
    actual = [(uid, i, v["claim"]) for uid, rec in store["specs"].items()
              for i, v in enumerate(rec.get("claims", []))
              if (v.get("kind") or v["claim"]) in (P, T) and v["verdict"] == "VERIFIED"
              and v["guarantee"].startswith("proven (Lean")
              and not v["guarantee"].startswith("proven (Lean, per cell;")]
    expected, types = [], []
    for kind, file, i, claim, digest, theorem in ROWS:
        path = file if file.startswith("schemes/") else (
            "benchmark/scheme-claims/" if kind == "bench" else "benchmark/outside/specs/") + file
        data = archived(path)
        sha, translation = FILES[file]
        assert sha256(data).hexdigest() == sha and data == Path(path).read_bytes(), path
        spec = json.loads(data)
        uid, names = unit(kind, file, spec)
        rec = store["specs"][uid]
        assert rec["kind"] == kind and rec["commit"] == RUN and rec["key"] == store["key"]
        assert names == [v["claim"] for v in rec["claims"]] and names[i] == claim
        expected.append((uid, i, claim))
        check, tag, prop, cfl = (
            ("positivity", "s0_positivity_0", "Positive", "positive_cfl") if claim == P else
            ("tvd_harten", "s0_tvd_harten", "TVD", "tvd_cfl"))
        assert rec["claims"][i] == dict(claim=claim, verdict="VERIFIED",
                                       guarantee="proven (Lean)", lean_check=check)
        [record] = [c for c in rec["checks"] if c["check"] == check]
        assert record["status"] == "VERIFIED" and record["guarantee"] == "proven (Lean)"
        evidence = [[tag, digest]]
        if file == MM:
            evidence.append(["s0_tvd_harten_sqrt", "7e003d4edcae72b89fd1"])
        for name, key in evidence:
            assert [name, key] in rec["theorems"]
            old = store["theorems"][key]
            assert old["name"] == name and old["status"] == "accepted" and old["exit"] == 0
            assert set(old["axioms"]) <= AXIOMS
        assert spec["pde"] == {"flux": "a*u"} and set(spec["params"]) == {"a"}
        lo, hi = spec["claims"][cfl]
        args = " ".join(f"({Fraction(x)})" for x in (spec["params"]["a"], lo, hi))
        types.append(f"example : Closed {prop} {args} {translation} := {theorem}")
        print(f"{uid} #{i} {claim} {tag}@{digest} -> {theorem} {args}")
    assert actual == expected
    assert [sum(c == k for _, _, c in actual) for k in (P, T)] == [8, 3]
    return store["key"], types


if __name__ == "__main__":
    check_rows()

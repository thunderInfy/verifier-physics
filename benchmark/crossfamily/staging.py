"""Paper 2 cross-family reader: what each clean-room Codex session is given (STEP 0 of the entry
benchmark/prereg/20261211T110633Z-p2-cross-family-reader-step0.md). No call is made here.

One clean-room session per set (`office spawn --clean --codex`), the same sandbox, file copies and prompt
construction as the primary readers of sets 3 and 4: the office's clean-room preamble (a copy is kept here as
`clean_room_prompt.md`) filled with the staged file list, the title, the brief (the --task-file) and the output name.
For sets 3 and 4 the title, brief and files are the primary manifest's, so the prompt is byte-identical to the
primary's (its sha256 is the manifest's prompt_sha256; tested). Sets 1, 2 and the dev pilot get a view file holding
exactly their ids (rows byte-identical to benchmark/policy_dev/stripped_all.jsonl) and a brief derived from
reader_brief_v4.md that differs only in the view path.

    uv run python -I benchmark/crossfamily/staging.py           # per set: files, sha256, prompt sha256, command
    uv run python -I benchmark/crossfamily/staging.py --write   # (re)write the derived views and briefs
    uv run python -I benchmark/crossfamily/staging.py --office ~/dev/office/prompts/worker_clean.md
                                                                # also check the live preamble equals the copy
Exit 1 if any pin, view, brief or manifest check fails.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shlex
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

MODEL = "gpt-6.2-sol"      # what the manifest's codex_model must say (office settings: CODEX_MODEL / its default)
EFFORT = "high"            # office settings CODEX_EFFORT; recorded in the manifest's "effort"
OUTPUT = "readings.json"
PREAMBLE = "benchmark/crossfamily/clean_room_prompt.md"
POLICY = "benchmark/READING_POLICY.md"
SCHEMA = "benchmark/reading_schema.py"
BRIEF_V3 = "benchmark/later_readings/reader_brief_v3.md"
BRIEF_V4 = "benchmark/later_readings/reader_brief_v4.md"
VIEW_V3 = "benchmark/later_readings/view_v3.jsonl"
VIEW_V4 = "benchmark/later_readings/view_v4.jsonl"
VIEW_SA = "benchmark/policy_dev/stripped_all.jsonl"
MANIFEST_V3 = "benchmark/later_readings/readings_v3_r1.json.clean.json"
MANIFEST_V4 = "benchmark/later_readings/readings_v4_r1.json.clean.json"
LAYER_B = ("benchmark/crossfamily/frozen/"
           "reading_layer_b_52ebb6cfff259f2d20139ff9bea90b59c428263413bd6f09a6864f9f2a53cdcf.py")
# Secondary typing (ruling O1): the layer B the non-model baseline's freeze pins (R1a), recovered from main's history
# by sha256 like the one above; its rows print apart, never in a headline.
LAYER_B_SECONDARY = ("benchmark/crossfamily/frozen/"
                     "reading_layer_b_221fc12182bac72eb74c977c6924528e17caffc2f6015e148c6c16be65cb1562.py")
SCORE = "benchmark/p2_baseline/score.py"
MAKE_DEV_VIEW = "benchmark/p2_baseline/make_dev_view.py"

# Derived inputs (sets 1, 2, dev). The views sit next to view_v3/view_v4 under the same naming, so the path the
# reader sees in /work says nothing about this comparison; the briefs are passed as the task text, not staged.
DERIVED = {s: {"view": f"benchmark/later_readings/view_{s}.jsonl",
               "brief": f"benchmark/crossfamily/reader_brief_{s}.md"} for s in ("s1", "s2", "dev")}

EVAL_SETS = ("1", "2", "3", "4")
# What each session is given. title: sets 3, 4 the primary session's own title (so the prompt is the primary's);
# sets 1, 2, dev the title of set 4's primary.
SETS = {
    "1": {"title": "Reading r1", "brief": DERIVED["s1"]["brief"], "view": DERIVED["s1"]["view"]},
    "2": {"title": "Reading r1", "brief": DERIVED["s2"]["brief"], "view": DERIVED["s2"]["view"]},
    "3": {"title": "reader v3", "brief": BRIEF_V3, "view": VIEW_V3, "manifest": MANIFEST_V3},
    "4": {"title": "Reading r1", "brief": BRIEF_V4, "view": VIEW_V4, "manifest": MANIFEST_V4},
    "dev": {"title": "Reading r1", "brief": DERIVED["dev"]["brief"], "view": DERIVED["dev"]["view"]},
}


def files(s: str) -> list[str]:
    """The --file list of set s, in order (the primary's order: policy, schema, items)."""
    return [POLICY, SCHEMA, SETS[s]["view"]]


def save_as(s: str, rerun: bool = False) -> str:
    return out_dir(s) + "/" + ("rerun/" if rerun else "") + OUTPUT


def out_dir(s: str) -> str:
    """Where set s's session output is committed (by the office's --save-as, with its .clean.json manifest)."""
    return "benchmark/crossfamily/out/" + ("dev" if s == "dev" else f"set{s}")


# Every input by sha256; each must equal the file on main (the test; `pin_errors`).
PINS = {
    POLICY: "6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0",
    SCHEMA: "6756b159c59e0a780f0fc76906ce4df6db7a08e98f3aacc7085ff40072aaabd5",
    BRIEF_V3: "b10d81455aec8b9ba6597c241e9bf5d2b301077ef13e52609a3b46412789b76a",
    BRIEF_V4: "849d22bf828071c55c9971071f93916c51234c0a2e602ccb9fd704cc70816bb6",
    VIEW_V3: "87b2dc3347a79f11a8d16e13c6477236d866ba143b2de64984d6f59ff6507aeb",
    VIEW_V4: "cf46be48b4776f97ce960b01cb6f7dda990634fb566e01de946fb73001b61dcd",
    VIEW_SA: "d2769fd7dd204ddc55a99ae4df2abcb00483bedfcedd19bf0f241d6314c5c128",
    MANIFEST_V3: "34bbc4fdacafbf1bc291048fb36b2310b7efb5ca40701d8199b1f746ad5eefce",
    MANIFEST_V4: "a675008d7d954a75587b0180be78866d4841dd747bd6494b7801fa5afd57c256",
    PREAMBLE: "07c8103c4b0d921ca4cd302bc302348d021e399a438a7dbe95534048e489141c",
    "benchmark/outside/heldout_stripped.jsonl": "8482c51dfd5bdc3ee1ed8758379fdc0d94894dfeea5c3c5c6e13f77f1a323aec",
    "benchmark/outside_v2/stripped.jsonl": "a830c0fd3133e506b12c368eb696822e9b4680b423a77f9f37aca916437d911f",
    # the id lists (R4/R2 of the non-model baseline plan) and their sources
    MAKE_DEV_VIEW: "19465eea6f7261338b8e67c5d59e7b5ccbd7c462da4121509a3ad466d0ab9e2c",
    "benchmark/outside/heldout_readings.json": "a71269709f29ca6a2ca522caa88b8bf7003eb8907019d8965e1ae1c2eed27474",
    "benchmark/outside/heldout_verdicts.json": "cfc13cf04d3107529887a6a9f29a993880d362c44bf1889eceb55bf6a40afb86",
    "benchmark/outside/dev_readings.json": "b54c2618d6d5763be2f3c167f27d79996351b43d061b273c8676ae8d13c945d7",
    "benchmark/outside_v2/items.jsonl": "df9b49aaff107752a728313039f165dfb1338c77da70e082b55d2314cd1b7f05",
    "benchmark/outside_v3/items.jsonl": "2a2731446ba19be9ccf98878a20041673eed881e3b2d37aeb23a3d82cd1c4933",
    "benchmark/outside_v4/items.jsonl": "e09abaa11040790acd7d8678ff837d5d57badfcc22045ce684db0e2cda34d897",
    # typing and outcome (STEP 4, STEP 5)
    LAYER_B: "52ebb6cfff259f2d20139ff9bea90b59c428263413bd6f09a6864f9f2a53cdcf",
    LAYER_B_SECONDARY: "221fc12182bac72eb74c977c6924528e17caffc2f6015e148c6c16be65cb1562",
    SCORE: "cf880864e4a70b537981a28025ca98210d2b8fc6fb5ad7055e2880a320dcbaf7",
    # the readings compared with (STEP 5)
    "benchmark/outside/heldout_readings_a2.json": "973b5e34a05c3660a64f8e059296bd897575fbba252f8521c5d147875d80e66e",
    "benchmark/outside_v2/readings.json": "314ad1f1236f11ae49a493e8dfa5967042298f6f3b8928692c693a320f31a27c",
    "benchmark/outside_v2/readings_a2.json": "6c3b879343e28d7cd2146f35e531145551364b2ea529fcc363929996762704cf",
    "benchmark/outside_v3/readings.json": "7e103cfe4ed37f215ffebeada99893917e7affb0a210c2ed2974399f9ae1e37d",
    "benchmark/outside_v3/readings_a2.json": "ef7456227bfa02592401ce12e1406de282bb7a0920a271e3fbb9b2fb4e762bfe",
    "benchmark/later_readings/readings_v3_r1.json": "7da35f8874030af6b70a188c8bd61588487e6c80b847e1ec65aab3446d416957",
    "benchmark/later_readings/readings_v3_r2.json": "e8c913cfe893ce3ba6ca2a67ec724a8afef6e86babe042cec81c474b39c6ef74",
    "benchmark/later_readings/readings_v4_r1.json": "446763a54ff4b910b497d6173d933a468b03276307e7a51b525d396f93bfe494",
    "benchmark/later_readings/readings_v4_r2.json": "b529a67287430816891dd5903a4c884b61a2bfdce334efb02eb7401c4d40af22",
}

# The derived files (written by `--write`, then pinned here; the test checks they are what `derive()` gives).
DERIVED_PINS = {
    DERIVED["s1"]["view"]: "4ff7361a5624b48a6d2e15651a7fa1be3887050ec53f8bcda3503154c5b12ee7",
    DERIVED["s1"]["brief"]: "29d985edf132e03dc6b8e6c4b185634472ef30b0c45472959b4809f5f717b7c6",
    DERIVED["s2"]["view"]: "6de46df526a7d5cd2775700731b8f28553ff3ac44406b0c52d10d2a3acf1819f",
    DERIVED["s2"]["brief"]: "3291f53eff8e93f2421fdd348402c4dceb46bd188a5abe3a8f8c9860f40f5edc",
    DERIVED["dev"]["view"]: "fa924d5e3d78b4350146ff8bf2e2ed7eff3deede58b86a06a608aa213cf05985",
    DERIVED["dev"]["brief"]: "2c7d70b3d975eb59ddb53f322c4276342d5d892aed56dc5bee6b971f7227c808",
}

# The sha256 of the 286 eval ids (one per line, sets 1, 2, 3, 4 in order, trailing newline), as the non-model
# baseline's freeze entry (20261211T045214Z) records it.
EVAL_ID_LIST_SHA256 = "2db73c0d104ac9e017e7e7c0ce88de7929bd024c9c505f8d2eab89cea46fd4a6"
LISTING_MAX = 200          # the office lists every staged file up to this many (we stage 3)


# ------------------------------------------------------------------ files and pins

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_text(s: str) -> str:
    return sha256_bytes(s.encode("utf-8"))


def read_text(rel: str) -> str:
    return (ROOT / rel).read_bytes().decode("utf-8")


def file_sha(rel: str) -> str | None:
    p = ROOT / rel
    return sha256_bytes(p.read_bytes()) if p.is_file() else None


def pin_errors() -> list[str]:
    """Every pinned file (inputs and derived files) whose sha256 differs from its pin, or that is missing."""
    out = []
    for rel, want in {**PINS, **DERIVED_PINS}.items():
        got = file_sha(rel)
        if got != want:
            out.append(f"{rel}: sha256 {got or 'missing'} != pin {want}")
    return out


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def schema():
    return _load(SCHEMA, "crossfamily_reading_schema")


def layer_b(secondary: bool = False):
    if secondary:
        return _load(LAYER_B_SECONDARY, "crossfamily_layer_b_secondary")
    return _load(LAYER_B, "crossfamily_layer_b")


def score():
    return _load(SCORE, "crossfamily_score")


def exposed() -> tuple:
    """The 10 eval ids the reading policy quotes (the non-model baseline's R2b)."""
    return tuple(_load(MAKE_DEV_VIEW, "crossfamily_make_dev_view_x").POLICY_QUOTED)


# ------------------------------------------------------------------ ids and views

def view_lines(view: str) -> dict[str, str]:
    """id -> the line of the view file without its newline, in file order."""
    out = {}
    for line in read_text(view).split("\n"):
        if line.strip():
            i = json.loads(line)["id"]
            assert i not in out, f"{view}: id {i} twice"
            out[i] = line
    return out


def wanted_ids() -> dict[str, list[str]]:
    """The ids of each set as the non-model baseline defines them (R4 eval, R2 dev), not yet in view order; the eval
    list is checked against EVAL_ID_LIST_SHA256."""
    g = _load(MAKE_DEV_VIEW, "crossfamily_make_dev_view")
    ev = g.eval_ids()
    got = sha256_text("".join(i + "\n" for s in EVAL_SETS for i in ev[s]))
    assert got == EVAL_ID_LIST_SHA256, f"eval id list sha256 {got} is not the pinned one"
    return {**{s: list(ev[s]) for s in EVAL_SETS}, "dev": list(g.dev_ids())}


def set_ids() -> dict[str, list[str]]:
    """The ids of each set in the order of the view file the session is given (the order the reader reads in)."""
    want = wanted_ids()
    out = {}
    for s, ids in want.items():
        order = list(view_lines(SETS[s]["view"]))
        assert sorted(order) == sorted(ids) and len(set(order)) == len(ids), f"set {s}: view != the set's ids"
        out[s] = order
    return out


def derive() -> dict[str, str]:
    """rel path -> text of every derived file. Views: the stripped_all.jsonl lines of the set's ids, in that file's
    order, each line byte for byte, newline-terminated. Briefs: reader_brief_v4.md with the path of view_v4.jsonl
    (it occurs twice) replaced by the set's view path; nothing else changed."""
    want = wanted_ids()
    sa = view_lines(VIEW_SA)
    v4 = read_text(BRIEF_V4)
    assert v4.count(VIEW_V4) == 2
    out = {}
    for s, key in (("1", "s1"), ("2", "s2"), ("dev", "dev")):
        ids = set(want[s])
        lines = [line for i, line in sa.items() if i in ids]
        assert len(lines) == len(ids), f"set {s}: an id is missing from {VIEW_SA}"
        out[DERIVED[key]["view"]] = "".join(line + "\n" for line in lines)
        out[DERIVED[key]["brief"]] = v4.replace(VIEW_V4, DERIVED[key]["view"])
    return out


# ------------------------------------------------------------------ the prompt and the command

def listing(paths: list[str]) -> str:
    """The office's file list for up to LISTING_MAX files: one `- /work/<path>` line per staged file."""
    assert len(paths) <= LISTING_MAX
    return "\n".join(f"- /work/{p}" for p in paths)


def prompt(s: str) -> str:
    """The clean-room prompt of set s as the office builds it: the preamble filled with the staged file list, the
    title, the brief text and the output name."""
    return read_text(PREAMBLE).format(files=listing(files(s)), title=SETS[s]["title"],
                                      task=read_text(SETS[s]["brief"]), output=OUTPUT)


def spawn_command(s: str, rerun: bool = False) -> str:
    """The command the team runs for set s, from a checkout of main (--task-file is read from the working tree; the
    --file paths are copied from main by `git archive`)."""
    c = SETS[s]
    args = ["office", "spawn", "--clean", "--codex", "--title", c["title"], "--task-file", c["brief"]]
    for f in files(s):
        args += ["--file", f]
    args += ["--output", OUTPUT, "--save-as", save_as(s, rerun)]
    return " ".join(shlex.quote(a) for a in args)


def manifest_errors(s: str) -> list[str]:
    """Sets 3, 4: the staged files (order, paths, sha256), the brief, the output name and the whole prompt (so also
    the title) are the primary manifest's."""
    c = SETS[s]
    if "manifest" not in c:
        return []
    m = json.loads(read_text(c["manifest"]))
    e = []
    got = [(f["path"], f["sha256"]) for f in m["files"]]
    want = [("/work/" + p, file_sha(p)) for p in files(s)]
    if got != want:
        e.append(f"set {s}: staged files {want} != manifest {got}")
    if m["brief_sha256"] != file_sha(c["brief"]):
        e.append(f"set {s}: brief sha256 != manifest brief_sha256")
    if m["output"] != OUTPUT:
        e.append(f"set {s}: output {OUTPUT} != manifest {m['output']}")
    if m["prompt_sha256"] != sha256_text(prompt(s)):
        e.append(f"set {s}: prompt sha256 {sha256_text(prompt(s))} != manifest {m['prompt_sha256']}")
    return e


def errors(office_preamble: str | None = None) -> list[str]:
    e = pin_errors()
    for rel, text in derive().items():
        if file_sha(rel) != sha256_text(text):
            e.append(f"{rel}: not what derive() gives (run --write)")
    for s in (*EVAL_SETS, "dev"):
        e += manifest_errors(s)
    if office_preamble is not None:
        live = Path(office_preamble).expanduser().read_bytes()
        if sha256_bytes(live) != PINS[PREAMBLE]:
            e.append(f"{office_preamble}: the office's clean-room preamble differs from {PREAMBLE}")
    return e


def table() -> list[dict]:
    ids = set_ids()
    return [{"set": s, "items": len(ids[s]), "title": SETS[s]["title"],
             "brief": (SETS[s]["brief"], file_sha(SETS[s]["brief"])),
             "files": [(f, file_sha(f)) for f in files(s)], "prompt_sha256": sha256_text(prompt(s)),
             "command": spawn_command(s), "save_as": save_as(s)} for s in (*EVAL_SETS, "dev")]


def main(argv: list[str]) -> int:
    if "--write" in argv:
        for rel, text in derive().items():
            (ROOT / rel).write_bytes(text.encode("utf-8"))
            print(f"wrote {rel} sha256 {sha256_text(text)}")
        return 0
    off = argv[argv.index("--office") + 1] if "--office" in argv else None
    for r in table():
        print(f"set {r['set']}: {r['items']} items; title {r['title']!r}; prompt sha256 {r['prompt_sha256']}")
        print(f"  --task-file {r['brief'][0]}  {r['brief'][1]}")
        for f, h in r["files"]:
            print(f"  --file {f}  {h}")
        print(f"  {r['command']}")
    e = errors(off)
    print("\n".join(e) if e else "all checks pass")
    return 1 if e else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

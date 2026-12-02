"""Usage:
    uv run python benchmark/run_later.py --set PIN --check                    # the order and manifest checks only
    uv run python benchmark/run_later.py --set PIN --validate-specs [--reader r1]   # at the pin; no check runs
    uv run python benchmark/run_later.py --validate-specs BUNDLE.json         # amendment (a) only: the exclusions
    uv run python benchmark/run_later.py --set PIN --run                      # checker at the pin, verdict files, page
    uv run python benchmark/run_later.py --set PIN --rerun                    # run again, compare bytes, write nothing
    uv run python benchmark/run_later.py --set PIN --render                   # the results page from the verdict files
    uv run python benchmark/run_later.py --spec-keys [--write]                # the key file against the two documents

The scorer of the later readings (benchmark/READING_POLICY_PREREG.md, section 11): one runner for the re-read of
outside set 3 (`--set benchmark/later_readings/REREAD_PIN.md`) and for outside set 4 (`--set
benchmark/later_readings/V4_PIN.md`); the development rerun of both takes `--set benchmark/later_readings/DEV_PIN.md
--part v3` (or `v4`). PIN is the set's pin file (or a directory that holds exactly one). Everything
that belongs to a set is read from it (the first ```json block of a .md file); benchmark/LATER_RUNNER.md describes
the inputs, the outputs and every refusal.

What it does not do: it writes no reading and no spec. A reading is a layer-A file of a sealed reader session; a
spec is written by a spec writer in a sealed session after both readings are committed, and delivered as ONE
bundle file (the index and the specs). The runner takes both as input, checks their order and their manifests,
and runs the checker at the pin on the specs.

As benchmark/outside_v3/run_v3.py (read it first; functions copied from it say so): the pin is checked out in a
throwaway `git worktree` outside the repository; the subprocess runs `python -S` with PYTHONPATH = <pin root>:
<site-packages> and PYTHONHASHSEED=0; it asserts that physverify lies under the pin root,
that HEAD there is the pin and the tree is clean; no Lean runs (the pin's `measure_lean.Replay` answers from the
pin's store). The parent process never imports physverify.

How a checker verdict on a spec passes to the claim as printed is NOT decided here: the runner looks rows up in the
rule file the pin names (`carry_rule`), one row per quantifier slot, and holds no rule of its own. Without that
file, or with another sha256 than the protocol section records for it, nothing is scored. Scores are computed from
the verdict files at render time, as section 11 (g) words them. Scorer code, not trusted code."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from fractions import Fraction
from pathlib import Path

BENCH = Path(__file__).resolve().parent
ROOT = BENCH.parent                                  # the repository the pin is checked out from


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RV3 = _load("run_v3_for_later", BENCH / "outside_v3" / "run_v3.py")     # scoring and the isolation; no v3 input is read
schema = _load("reading_schema_for_later", BENCH / "reading_schema.py")
layer_b = _load("reading_layer_b_for_later", BENCH / "reading_layer_b.py")

PIN_NAMES = ("REREAD_PIN.md", "V4_PIN.md", "DEV_PIN.md", "LATER_PIN.json")
PIN_KEYS = ("set", "label", "checker_commit", "lean_toolchain", "mathlib_rev", "lean_store", "lean_store_key",
            "lean_store_carried", "items", "view", "policy", "known_false", "readers", "primary", "reader_files",
            "reader_brief", "frozen_files", "accept", "carry_rule", "spec_keys", "hashes_in", "void", "specs", "specs_repaired",
            "validation", "verdicts", "results")
# every field of a session's manifest (`<file>.clean.json`) the runner reads. The first is required of every
# manifest, the next three of a reader's (each entry of `files` with `from`, `path`, `sha256`); the rest is only
# printed. A manifest with the key OLD_SHAPE is refused
MANIFEST_FIELDS = ("output_sha256", "files", "prompt_sha256", "brief_sha256", "model", "effort", "tool_calls",
                   "tool_calls_naming_outside_paths")
OLD_SHAPE = "owner"
FROM_MAIN = re.compile(r"main@([0-9a-f]{7,40}):(.+)")   # `from` of a file a reader's session was given
READERS = ("r1", "r2")
FIELDS = RV3.FIELDS                                  # alone, with_hypotheses
VERIFIED, REFUTED, SPEC_ERROR, UNKNOWN = RV3.VERIFIED, RV3.REFUTED, RV3.SPEC_ERROR, RV3.UNKNOWN
# the words the runner puts in the place of a checker verdict by itself (a spec that fails at the run; a check that
# gives no answer in time). The rule file must list both under `carries_nothing`. The runner's outcomes for a field
# (NOT_PASSED, UNDECIDED, ...) are no verdict words and are never looked up
RUNNER_WORDS = (SPEC_ERROR, UNKNOWN)
# why a claim with a candidate kind has no spec: a closed list. The first three are the spec writer's; the last is
# also what the runner gives a spec that does not parse (after the one repair round)
REASONS = ("no-formula-in-item", "parameter-not-given", "outside-documented-fragment", "spec-invalid")
MISSING = (layer_b.CLASS_MISSING, layer_b.INSTANCE_MISSING)
NO_KIND, NOT_STATED = "NO_KIND", "NOT_STATED"
SLOTS = tuple(schema.QUANTIFIER)                     # scheme, cfl, params, data
# the rule file's top-level keys. The classes of the slot values, the names of the relations, the values of
# `spec_cfl`, the verdict words and the exchange under negative polarity are all read from it; none is listed here
RULE_KEYS = ("classes", "relations", "spec_cfl", "rows", "order", "exchange", "direction", "sensitivity", "decisive",
             "carries_nothing")
ROW_KEYS = ("polarity", "slot", "class", "relation", "spec_cfl", "verdict", "passes", "why")
# the runner's own word, as printed: a decisive verdict that not every slot's row lets pass. It is no verdict word
# of the checker, the rule file must list it nowhere, and it is never looked up
NOT_PASSED = "NOT_PASSED"
UNDECIDED = "UNDECIDED"           # a field: neither refuted nor verified by all of the item's claims
LOOKUP_ERROR = "LOOKUP_ERROR"     # the sensitivity lookup only: no single admissible row (the main lookup refuses)
# The reader records the slot values of the SENTENCE (the policy, rules 1.3 and 3.2). The field `alone` is looked up
# with the reader's four values. The field WITH is looked up with the reader's scheme, params and data values and
# the cfl value the spec writer recorded for the sentence and the hypotheses field read together
WITH, CFL_WITH = "with_hypotheses", "cfl_with_hypotheses"
# what a spec writer may note on an entry with a spec. The runner counts them; the first also binds a relation
WRITER_NOTES = ("param_chosen_by_writer", "cfl_chosen_by_writer")
NOTHING_PASSES = "incomparable"   # the params relation an entry with `param_chosen_by_writer` must record, in both fields
# that note is admitted only where the reader's params value has the class the rule file gives to this value of
# the schema (the sentence has no parameter); the class itself is read from the file, like every class. Under
# any other class the writer has a relation that says what was fixed
NO_PARAMS = "none"
assert NO_PARAMS in schema.QUANTIFIER["params"]
# the key sets of the two spec formats: a file generated from the tables of the two documents (`--spec-keys --write`)
SPEC_KEYS_DOCS = {"schemes": "docs/spec-format.md", "reconstruction": "docs/reconstruction-spec-format.md"}
SPEC_KEYS_ENTRIES = ("about", "kinds", "types", "top_level", "not_read", "variables")
# the type of a key's value, as far as validation uses it. A document's table gives it where its Type cell says
# `range`, `number > 0` or `number >= 0` (and, for the one range of the reconstruction layer, `0 <= lo`);
# GIVEN_TYPES lists the bound keys whose cell says only `number`
RANGE, RANGE_FROM_0, POSITIVE, NONNEGATIVE, OTHER = "range", "nonnegative_range", "positive_number", "nonnegative_number", "other"
GIVEN_TYPES = {"claims.monotone_cfl": POSITIVE, "claims.entropy_stability.cfl": POSITIVE, "claims.riemann.cfl": POSITIVE,
               "claims.ssp.cfl": NONNEGATIVE}
# A key whose Type cell says `list` (and that is no range) is a list key, and every list key has one of two types:
# NONEMPTY_LIST (an empty list is refused) or LIST (it may be empty). A cell that says `non-empty list` gives the
# first; for a cell that says only `list` the type is in LIST_TYPES, with the reason, which the refusal prints.
# Each key was put in its group after running the empty list at the pin (dbcf669): the brackets hold what was seen
NONEMPTY_LIST, LIST = "nonempty_list", "list"
LIST_CELL, NONEMPTY_CELL = re.compile(r"\blists?\b"), re.compile(r"\bnon-empty lists?\b")
_SEARCH = "search data of the refutation: with no value the search tries nothing [UNKNOWN, also where the default data refute]"
_BAD_SPEC = "[the pin answers UNKNOWN, `bad spec`, for an empty list here]"
LIST_TYPES = {
    "claims.smooth_truncation.nu": (NONEMPTY_LIST, _SEARCH),
    "claims.smooth_truncation.data": (NONEMPTY_LIST, _SEARCH),
    "claims.smooth_truncation.placements": (NONEMPTY_LIST, _SEARCH),
    "claims.shock_speed.cases": (NONEMPTY_LIST, "the study runs these Riemann problems: with none it runs nothing "
                                 "[`correct_shock_speed` then reads NOT_REFUTED, decided by the study]"),
    "claims.entropy_rarefaction.cases": (NONEMPTY_LIST, "the study runs these Riemann problems: with none it runs "
                                         "nothing [the verdict is that of the spec without the study]"),
    "claims.entropy_rarefaction.lams": (NONEMPTY_LIST, "the dt/dx values of the study's runs: with none no case is "
                                        "run [the verdict is that of the spec without the study]"),
    "claims.riemann.cases": (NONEMPTY_LIST, "the study runs these Riemann problems: with none it runs nothing "
                             "[`converges_to_riemann_solution` then reads NOT_REFUTED, decided by the study]"),
    "claims.riemann.lams": (NONEMPTY_LIST, "the dt/dx values of the study's runs: with none no case is run "
                            "[`converges_to_riemann_solution` then reads NOT_REFUTED, decided by the study]"),
    "claims.stated_identity.domain": (LIST, "no condition: the identity is claimed on the whole domain, as without the key"),
    "claims.ssp_class.families": (LIST, "no named family: the class is the one `conditions` gives, as without the key"),
    "claims.ssp_class.conditions": (LIST, "no extra condition: the class the families give, or every method; a larger class"),
    "claims.tvd_monotone_class.conditions": (LIST, "no condition: every three-point conservative scheme; a larger class"),
    "claims.tvd_limiter_class.pieces": (LIST, "no piece: every limiter; a larger class"),
    # the keys of the seven class kinds (pin amendment of v4, 2026-12-01), each run empty at the checker of the v4
    # pin (49ecde2), the other keys of the minimal block of docs/spec-format.md 3.3 kept
    "claims.local_max_principle_monotone_class.conditions": (LIST, "no condition: every three-point conservative "
                                                             "scheme; a larger class [UNKNOWN]"),
    "claims.tvd_monotone_class_exists.conditions": (LIST, "no condition: some member of every three-point "
                                                    "conservative scheme; a larger class [UNKNOWN]"),
    "claims.local_max_principle_monotone_class_exists.conditions": (LIST, "no condition: some member of every "
                                                                    "three-point conservative scheme; a larger class "
                                                                    "[UNKNOWN]"),
    "claims.tvd_limiter_class_exists.pieces": (LIST, "no piece: some limiter of every limiter; a larger class [UNKNOWN]"),
    "claims.ssp_class_preserves_exists.families": (LIST, "no named family: the class is the one `conditions` gives, as "
                                                   "without the key [VERIFIED for stages 1, c 1]"),
    "claims.ssp_class_preserves_exists.conditions": (LIST, "no extra condition: the class the families give, or every "
                                                     "method; a larger class [VERIFIED for stages 1, c 1]"),
    # the list keys of the two incremental-form kinds (line of 2026-12-02); no pin has them, so run empty on main
    # (not at a pin): the spec is refused, ValueError, as the Type cell's "non-empty list" says
    "claims.tvd_incremental_form.conditions": (NONEMPTY_LIST, "the conditions that define K: leave the key out for "
                                               "none [main refuses an empty list, ValueError]"),
    "claims.tvd_incremental_form.global": (NONEMPTY_LIST, "the names shared by every interface: leave the key out for "
                                           "none [main refuses an empty list, ValueError]"),
    "claims.max_principle_incremental_form.conditions": (NONEMPTY_LIST, "the conditions that define K: leave the key "
                                                         "out for none [main refuses an empty list, ValueError]"),
    "claims.max_principle_incremental_form.global": (NONEMPTY_LIST, "the names shared by every interface: leave the "
                                                     "key out for none [main refuses an empty list, ValueError]"),
    "claims[].on": (NONEMPTY_LIST, "the points where the bounds are claimed: with none the claim is about no point " + _BAD_SPEC),
    "reconstruction.candidates": (NONEMPTY_LIST, "a reconstruction has a candidate [the pin's parse rejects an empty "
                                  "list only by its length against `weights.d`, and accepts both empty]"),
    "reconstruction.weights.d": (NONEMPTY_LIST, "one linear weight per candidate, and there is a candidate [the pin's "
                                 "parse accepts `candidates` and `d` both empty]"),
    "reconstruction.weights.beta": (NONEMPTY_LIST, "one indicator per candidate, and there is a candidate [with "
                                    "`candidates`, `d` and `beta` all empty the pin raises ValueError]"),
    "reconstruction.weights.tau": (NONEMPTY_LIST, "two indicator indices `[i, j]` " + _BAD_SPEC),
    "reconstruction.hypotheses": (NONEMPTY_LIST, "the claim is a convex combination of the quantities it lists [with "
                                  "none the pin answers VERIFIED for any range of lam]"),
    "reconstruction.theta": (NONEMPTY_LIST, "the terms of theta: with none there is no limiter " + _BAD_SPEC),
    "reconstruction.extrema_over": (NONEMPTY_LIST, "the points the extrema are taken over: with none there is no "
                                    "extremum " + _BAD_SPEC),
}
PLACES = ("pde.flux", "scheme.numerical_flux", "scheme.update")    # the expressions of a scheme spec that are parsed
ORDER_KIND, CELL_AVERAGE_KIND = "reconstruction_order_p", "cell_average_max_principle"
SPEC_NAME = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
HASH_LINE = re.compile(r"^- (reader|ours) `([^`]+)` `([0-9a-f]{64})`$")
FOLLOW_UP = re.compile(r"`([^`\s]+)` \(sha256 `([0-9a-f]{64})`\)")
OK = "ok"


class Refusal(Exception):
    """The inputs are not in the state the protocol allows; nothing is run and nothing is written."""


class Stop(Exception):
    """Inside the subprocess: something the protocol excludes happened in a run. Nothing is written."""


class RuleError(Exception):
    """A lookup in the rule file found no single admissible row."""


# ---------------------------------------------------------------- files, hashes, git

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_of(root: Path, rel: str) -> str:
    return sha256((root / rel).read_bytes())


def read_json(root: Path, rel: str):
    return json.loads((root / rel).read_text())


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def at_head(root: Path, rel: str) -> bytes | None:
    p = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=root, capture_output=True)
    return p.stdout if p.returncode == 0 else None


def touching(root: Path, rel: str) -> list[str]:
    """The commits of HEAD's history that touch the path, newest first."""
    return git(root, "log", "--format=%H", "HEAD", "--", rel).split()


def added(root: Path, rel: str) -> str | None:
    """The commit that (last) added the path, or None."""
    return (git(root, "log", "--diff-filter=A", "--format=%H", "HEAD", "--", rel).split() or [None])[0]


def before(root: Path, a: str, b: str) -> bool:
    """a is an ancestor of b and not b itself."""
    return a != b and subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=root).returncode == 0


def delivered(root: Path, rel: str, what: str, errs: list) -> str | None:
    """A delivered file: committed, the same bytes on disk, and not touched since the commit that added it.
    Returns that commit (None with an error appended)."""
    blob, add = at_head(root, rel), added(root, rel)
    if blob is None or add is None:
        errs.append(f"{what} {rel} is not committed")
        return None
    if not (root / rel).is_file() or (root / rel).read_bytes() != blob:
        errs.append(f"{what} {rel} on disk differs from the committed file")
    if touching(root, rel)[0] != add:
        errs.append(f"{what} {rel} was edited after the commit that added it")
    return add


# ---------------------------------------------------------------- the pin file

def pin_file(set_dir: Path) -> Path:
    """The pin file of a set: the path itself, or the one pin file of the directory."""
    if set_dir.is_file():
        return set_dir
    found = [set_dir / n for n in PIN_NAMES if (set_dir / n).is_file()]
    if len(found) != 1:
        raise Refusal(f"{set_dir}: exactly one pin file of {PIN_NAMES} is needed, found {len(found)}")
    return found[0]


def load_pin(set_dir: Path, part: str | None = None) -> dict:
    text = pin_file(set_dir).read_text()
    if pin_file(set_dir).suffix == ".md":
        m = re.search(r"^```json\n(.*?)^```", text, re.M | re.S)
        if not m:
            raise Refusal(f"{pin_file(set_dir)}: no ```json block")
        text = m[1]
    pin = pick_part(pin_file(set_dir), json.loads(text), part)       # one set of a pin for several (DEV_PIN.md)
    missing = [k for k in PIN_KEYS if k not in pin]
    if missing:
        raise Refusal(f"{pin_file(set_dir)}: missing {missing}")
    if pin["primary"] != "r1" or list(pin["readers"]) != list(READERS):
        raise Refusal("the pin file must name the readers r1 and r2, in that order, and r1 as the primary")
    if not re.fullmatch(r"[0-9a-f]{40}", pin["checker_commit"]):
        raise Refusal("checker_commit must be a full commit id")
    return pin


def recorded_hashes(root: Path, pin: dict) -> dict:
    """{path: sha256} from the protocol section (`hashes_in`): the lines of its marked block, and every
    "`path` (sha256 `...`)" of its follow-up lines (a later line wins)."""
    p = root / pin["hashes_in"]
    text = p.read_text() if p.is_file() else ""
    if "<!-- later-readings-hashes:begin -->" not in text:
        raise Refusal(f"{pin['hashes_in']} has no later-readings-hashes block (the protocol section is not here)")
    block = text.split("<!-- later-readings-hashes:begin -->", 1)[1].split("<!-- later-readings-hashes:end -->", 1)[0]
    rec = {m[2]: m[3] for m in map(HASH_LINE.match, block.splitlines()) if m}
    if "<!-- later-readings-followup:begin -->" in text:
        lines = text.split("<!-- later-readings-followup:begin -->", 1)[1].split("<!-- later-readings-followup:end -->", 1)[0]
        rec.update(FOLLOW_UP.findall(" ".join(lines.split())))
    return rec


def void_files(root: Path, pin: dict) -> dict:
    """{file name: sha256} of the voided files kept in the `void` directory (their manifests aside)."""
    d = root / pin["void"]
    return {p.name: sha256(p.read_bytes()) for p in sorted(d.iterdir())
            if p.is_file() and not p.name.endswith(".clean.json")} if d.is_dir() else {}


def voided(root: Path, pin: dict) -> dict:
    """Per reader's place, the number of voided readings: the files in `void` whose name begins with the name of
    the place's readings file without its suffix."""
    return {r: sum(n.startswith(Path(pin["readers"][r]).stem) for n in void_files(root, pin)) for r in READERS}


def view_ids(root: Path, pin: dict) -> list[str]:
    return [json.loads(r)["id"] for r in (root / pin["view"]).read_text().splitlines() if r.strip()]


def with_specs(root: Path, pin: dict) -> list[str]:
    """The readers whose specs bundle exists. The primary reader's is required for a run; the second reader's is
    optional (then that reader gets no verdicts and is used for agreement only)."""
    return [r for r in READERS if r in pin["specs"] and ((root / pin["specs"][r]).is_file()
                                                         or at_head(root, pin["specs"][r]) is not None)]


def verdict_files(root: Path, pin: dict) -> list[str]:
    """The verdict files of the set that exist, on disk or in the history."""
    return [v for v in pin["verdicts"].values() if (root / v).is_file() or touching(root, v)]


# ---------------------------------------------------------------- the readings (no physverify)

def quantifier_errors(readings: dict) -> list[str]:
    """Every claim must carry the sentence's quantifier in its four slots. A reading without it fails with the
    item id; it is never read as 'unknown'."""
    errs = []
    items = readings.get("items") if isinstance(readings.get("items"), list) else []
    for it in (x for x in items if isinstance(x, dict) and isinstance(x.get("claims"), list)):
        for i, c in enumerate(it["claims"]):
            q = c.get("quantifier") if isinstance(c, dict) else None
            if not isinstance(q, dict) or set(q) != set(SLOTS) or any(q[s] not in schema.QUANTIFIER[s] for s in SLOTS):
                errs.append(f"{it.get('id')} claim {i}: no quantifier on record (the slots {list(SLOTS)}, each from "
                            "its closed list)")
    return errs


def candidates(readings: dict, lookup=None) -> dict:
    """{(item id, claim index): layer-B entry} for every claim of the file; `lookup` is the table of the set's pin
    (`table_at_pin`), by default the table as it is now."""
    lookup = lookup or layer_b.lookup
    return {(it["id"], i): lookup(c) for it in readings["items"] for i, c in enumerate(it.get("claims", []))}


# The layer-B table of a frozen pin (line of 2026-12-02 in section 11): per (set, checker commit), per reader, the
# layer-B copy section 11 made at the pin (a copy of the readings file, then reading_layer_b.py <copy> --write) and
# recorded with its sha256. For these sets every step of the runner that needs a claim's layer-B entry (the bundle
# check, the run, the agreement, the no-kind record) reads it from these files, not from the rows as they are now:
# a row added after the pin must not change what the pin expects. Each copy equals reading_layer_b.apply of its
# readings file under reading_layer_b.py at the pin (sha256 dee73bdd... for set 3, 52ebb6cf... for set 4; checked
# on 2026-12-02). Any other pin (the development pin, whose table is the current one and whose layer-B files
# `dev_reader_errors` checks against it; a synthetic pin of the tests) uses the table as it is now.
LAYER_B_AT_PIN = {
    ("v3", "dbcf669ff824acfeb90a216455cb9177e3748dd7"): {
        "r1": "benchmark/later_readings/layer_b_v3_r1.json", "r2": "benchmark/later_readings/layer_b_v3_r2.json"},
    ("v4", "49ecde2ca192d7496d1b46e32b5c3015eda6ca0b"): {
        "r1": "benchmark/later_readings/layer_b_v4_r1.json", "r2": "benchmark/later_readings/layer_b_v4_r2.json"},
}


# The key file of a frozen pin whose `spec_keys` path was regenerated after it (same line): the byte copy kept for
# the pin (section 11, the line on the key file of the v4 pin), which is the file its validation and its run read
# (the `spec_keys` sha256 in its verdict files). Any other pin reads the path its pin file names.
SPEC_KEYS_AT_PIN = {
    ("v4", "49ecde2ca192d7496d1b46e32b5c3015eda6ca0b"): "benchmark/later_readings/spec_keys_49ecde2.json",
}


def spec_keys_file(pin: dict) -> str:
    """The key file a set's pin reads: SPEC_KEYS_AT_PIN for a frozen pin there, else the pin file's `spec_keys`."""
    return SPEC_KEYS_AT_PIN.get((pin.get("set"), pin.get("checker_commit")), pin["spec_keys"])

def _form_key(claim: dict) -> str:
    """A claim's layer-B lookup reads only its form (the secondary endpoint applies it to `schema.form`)."""
    return json.dumps(schema.form(claim), sort_keys=True)


def table_at_pin(root: Path, pin: dict):
    """The layer-B lookup of a set's pin: for a pin of LAYER_B_AT_PIN, a lookup into its frozen layer-B copies
    (each at the sha256 the protocol section records, its layer A equal to the reader's readings file); a claim
    whose form is in neither copy is refused. For any other pin, reading_layer_b.lookup as it is now."""
    files = LAYER_B_AT_PIN.get((pin.get("set"), pin.get("checker_commit")))
    if files is None:
        return layer_b.lookup
    rec, table, errs = recorded_hashes(root, pin), {}, []
    for r, rel in files.items():
        if not (root / rel).is_file() or sha_of(root, rel) != rec.get(rel):
            errs.append(f"reader {r}: the layer-B file of the pin {rel} does not have the sha256 recorded in "
                        f"{pin['hashes_in']}")
            continue
        copy = read_json(root, rel)
        bare = json.loads(json.dumps(copy))
        for it in bare["items"]:
            for c in it.get("claims", []):
                c.pop(schema.LAYER_B_FIELD, None)
        if bare != read_json(root, pin["readers"][r]):
            errs.append(f"reader {r}: layer A of the layer-B file of the pin {rel} is not the readings file "
                        f"{pin['readers'][r]}")
            continue
        for it in copy["items"]:
            for c in it.get("claims", []):
                k = _form_key(c)
                if table.setdefault(k, c[schema.LAYER_B_FIELD]) != c[schema.LAYER_B_FIELD]:
                    errs.append(f"reader {r}: {it['id']}: two claims of one form have different layer-B entries")
    if errs:
        raise Refusal("\n".join(errs))

    def lookup(claim: dict) -> dict:
        try:
            return table[_form_key(claim)]
        except KeyError:
            raise Refusal(f"a claim whose form is in no layer-B file of the pin of set {pin['set']}") from None
    return lookup


# ---------------------------------------------------------------- the rule file (data; no rule is written here)

def rule_errors(rule) -> list[str]:
    """What makes a rule file unusable. The rows themselves are checked by being looked up."""
    if not isinstance(rule, dict) or any(k not in rule for k in RULE_KEYS):
        return [f"the rule file must be an object with the keys {list(RULE_KEYS)}"]
    errs = []
    cl, order = rule["classes"], rule["order"]
    for s in SLOTS:
        miss = [v for v in schema.QUANTIFIER[s] if not isinstance(cl, dict) or not isinstance(cl.get(s), dict) or v not in cl[s]]
        if miss:
            errs.append(f"`classes` gives no class to {s}: {miss}")
    staged = [s for k in ("before_flip", "after_flip") for s in (order.get(k) or [])] if isinstance(order, dict) else []
    if sorted(staged) != sorted(SLOTS):
        errs.append(f"`order` must put each of {list(SLOTS)} once, in `before_flip` or in `after_flip`")
    dec, no = rule["decisive"], rule["carries_nothing"]
    if not isinstance(dec, list) or not isinstance(no, list) or len(dec) != 2 or set(dec) != {VERIFIED, REFUTED}:
        errs.append(f"`decisive` must list the two verdicts {VERIFIED} and {REFUTED}, and `carries_nothing` be a list")
    elif set(dec) & set(no):
        errs.append(f"`decisive` and `carries_nothing` overlap: {sorted(set(dec) & set(no))}")
    elif any(w not in no for w in RUNNER_WORDS):
        errs.append(f"`carries_nothing` must list the two words the runner itself gives a spec that fails at the run "
                    f"or gets no answer ({', '.join(RUNNER_WORDS)})")
    ex = rule["exchange"]
    listed = [*(dec if isinstance(dec, list) else []), *(no if isinstance(no, list) else []),
              *(ex if isinstance(ex, dict) else []), *(ex.values() if isinstance(ex, dict) else []),
              *(r.get("verdict") for r in rule["rows"] if isinstance(rule["rows"], list) and isinstance(r, dict))]
    if NOT_PASSED in listed:
        errs.append(f"{NOT_PASSED} is the runner's own word for a verdict that does not pass: the rule file must not list it")
    if not isinstance(ex, dict) or not isinstance(dec, list) or sorted(ex) != sorted(dec) or sorted(ex.values()) != sorted(dec):
        errs.append("`exchange` must give, for each word of `decisive`, the word of `decisive` it becomes")
    for k in ("relations", "spec_cfl"):
        if not isinstance(rule[k], (list, dict)) or not rule[k] or not all(isinstance(x, str) for x in rule[k]):
            errs.append(f"`{k}` must list its names (a list, or an object keyed by them)")
    if not isinstance(rule["rows"], list) or not all(isinstance(r, dict) and all(k in r for k in ROW_KEYS) for r in rule["rows"]):
        errs.append(f"`rows` must be a list of objects with the keys {list(ROW_KEYS)}")
    if not isinstance(rule["direction"], dict) or not isinstance(rule["direction"].get("scored"), list):
        errs.append("`direction` must give the list `scored`")
    sens = rule["sensitivity"]
    if not isinstance(sens, list) or not all(isinstance(x, dict) and x.get("slot") in SLOTS and "class" in x
                                             and x.get("value") in schema.QUANTIFIER[x["slot"]] for x in sens):
        errs.append("`sensitivity` must be a list of {slot, value, class}")
    return errs


def load_rule(root: Path, pin: dict, rec: dict) -> dict:
    """The rule file, or a Refusal that says why nothing can be scored."""
    rel = pin["carry_rule"]
    if not (root / rel).is_file():
        raise Refusal(f"the rule file {rel} is absent: nothing is scored without it")
    if rel not in rec:
        raise Refusal(f"{pin['hashes_in']} records no sha256 for the rule file {rel}: nothing is scored")
    if sha_of(root, rel) != rec[rel]:
        raise Refusal(f"the rule file {rel} does not have the sha256 recorded in {pin['hashes_in']}: nothing is scored")
    try:
        rule = read_json(root, rel)
    except ValueError as ex:
        raise Refusal(f"the rule file {rel} is not JSON ({ex})")
    errs = rule_errors(rule)
    if errs:
        raise Refusal(f"the rule file {rel} cannot be used: nothing is scored\n" + "\n".join(errs))
    return rule


def flip(rule: dict, verdict: str) -> str:
    """The file's `exchange`, applied once; a word it does not name stays as it is."""
    return rule["exchange"].get(verdict, verdict)


def carry(rule: dict, claim: dict, rel: dict, verdict: str, sensitivity: bool = False) -> tuple[str, dict]:
    """The verdict of one claim as printed, for one field, from the checker's verdict on its spec, and the rows
    used. `rel` is what the spec writer recorded for that field: a relation per slot, and `spec_cfl`. A word of
    `carries_nothing` passes as it is, with no lookup. For a decisive word: per slot EXACTLY ONE row matching
    (polarity, slot, class of the reader's value, relation, spec_cfl, the verdict at the slot's stage: the
    checker's for a slot of `before_flip`; for a slot of `after_flip` the exchanged one if the polarity is
    negative). It passes iff every slot's row says `passes: true`. Anything else raises RuleError. With
    `sensitivity`, the class overrides the rule file declares are applied first."""
    if verdict in rule["carries_nothing"]:
        return verdict, {}
    if verdict not in rule["decisive"]:
        raise RuleError(f"the verdict word {verdict!r} is in neither `decisive` nor `carries_nothing` of the rule file")
    cl = {s: dict(rule["classes"][s]) for s in SLOTS}
    for x in rule["sensitivity"] if sensitivity else ():
        cl[x["slot"]][x["value"]] = x["class"]
    last = flip(rule, verdict) if claim["polarity"] == "negative" else verdict
    used = {}
    for stage, v in (("before_flip", verdict), ("after_flip", last)):
        for slot in rule["order"][stage]:
            key = {"polarity": claim["polarity"], "slot": slot, "class": cl[slot][claim["quantifier"][slot]],
                   "relation": rel[slot], "verdict": v}
            cfl = rel["spec_cfl"] if slot == "cfl" else "any"
            rows = [r for r in rule["rows"] if all(r[k] == key[k] for k in key) and r["spec_cfl"] in (cfl, "any")]
            key["spec_cfl"] = cfl
            if len(rows) != 1:
                raise RuleError(f"{len(rows)} rows of the rule file match {json.dumps(key)} (exactly one is needed)")
            if rows[0].get("error") or not isinstance(rows[0]["passes"], bool):
                raise RuleError(f"input error at {json.dumps(key)}: {rows[0]['why']}")
            used[slot] = {**key, "passes": rows[0]["passes"]}
    return (last if all(u["passes"] for u in used.values()) else NOT_PASSED), used


def read_for(field: str, claim: dict, entry: dict) -> dict:
    """The claim with the slot values the lookup of one field uses: the reader's four for `alone`, whatever the
    claim's tags; for the field WITH the reader's scheme, params and data and the spec writer's cfl value."""
    if field != WITH:
        return claim
    return {**claim, "quantifier": {**claim["quantifier"], "cfl": entry[CFL_WITH]}}


def as_printed(rule: dict, claim: dict, entry: dict, verdict: str, where: str) -> dict:
    """What the verdict file keeps of one claim whose spec ran: per field the verdict as printed (`printed`) and
    in the sensitivity run (`sensitivity`), and the rows used. `entry` is the bundle's entry (its relations and
    its cfl value for the field WITH). A failed lookup stops the run for `printed`; in the sensitivity run it is
    recorded as LOOKUP_ERROR."""
    out: dict = {"printed": {}, "sensitivity": {}, "rows": {"printed": {}, "sensitivity": {}}}
    for f in FIELDS:
        for name in ("printed", "sensitivity"):
            try:
                out[name][f], out["rows"][name][f] = carry(rule, read_for(f, claim, entry), entry["relations"][f],
                                                           verdict, name == "sensitivity")
            except RuleError as ex:
                if name == "printed":
                    raise Stop(f"{where}, field {f}: {ex}")
                out[name][f], out["rows"][name][f] = LOOKUP_ERROR, {"error": str(ex)}
    return out


def rule_input_errors(rule: dict, bundle: dict, readings: dict) -> list[str]:
    """Every entry with a spec, looked up for both fields and both decisive verdicts BEFORE any checker runs: a
    missing row, a double row and a row marked as an input error are found here, with the item id. So is a spec
    for a claim whose direction the rule file does not score, and the note `param_chosen_by_writer` on a claim
    whose params value, as the READER recorded it, has another class in the rule file than the value NO_PARAMS."""
    claims = {(it["id"], i): c for it in readings["items"] for i, c in enumerate(it.get("claims", []))}
    errs = []
    for e in (x for x in bundle["entries"] if "spec" in x):
        c, where = claims[e["id"], e["claim"]], f"{e['id']} claim {e['claim']}"
        cls, only = rule["classes"]["params"][c["quantifier"]["params"]], rule["classes"]["params"][NO_PARAMS]
        if WRITER_NOTES[0] in e.get("notes", []) and cls != only:
            errs.append(f"{where}: the note `{WRITER_NOTES[0]}` beside a claim whose params class, as the reader "
                        f"recorded it, is `{cls}`: the note is admitted only for the class `{only}` (for "
                        f"`{cls}` the spec fixes a parameter of the sentence, and the params relation says how; "
                        f"`{NOTHING_PASSES}` would throw away a verdict that passes)")
        if c["direction"] not in rule["direction"]["scored"]:
            errs.append(f"{where}: a spec for a claim of direction `{c['direction']}`, which the rule file does not score")
            continue
        unlisted = [f"{where}, field {f}: {k} {e['relations'][f][s]!r} is not in `{k}` of the rule file"
                    for f in FIELDS for s, k in ((*((s, "relations") for s in SLOTS), ("spec_cfl", "spec_cfl")))
                    if e["relations"][f][s] not in rule[k]]
        errs += unlisted
        for f in () if unlisted else FIELDS:
            for v in rule["decisive"]:
                try:
                    carry(rule, read_for(f, c, e), e["relations"][f], v)
                except RuleError as ex:
                    errs.append(f"{where}, field {f}: {ex}")
    return list(dict.fromkeys(errs))


def field_verdict(verdicts: list[str], n_claims: int) -> str:
    """The verdict of one field of an item from those of its claims that were run (`n_claims`: all its claims).
    Conjunction: refuted if one claim is; verified only if EVERY claim of the item is (a claim with a reason code
    or without a kind was not run, and blocks it). A failed sensitivity lookup leaves the field unscored."""
    for v in (LOOKUP_ERROR, REFUTED):
        if v in verdicts:
            return v
    if len(verdicts) == n_claims and all(v == VERIFIED for v in verdicts):
        return VERIFIED
    return SPEC_ERROR if SPEC_ERROR in verdicts else UNDECIDED


# ---------------------------------------------------------------- the specs bundle (no physverify)

def bundle_errors(bundle, readings: dict, reader: str, readings_sha: str, lookup=None) -> list[str]:
    """Structural errors of a specs bundle against the readings it was written for: every claim with a candidate
    kind (by `lookup`, the table of the set's pin: `table_at_pin`) has exactly one entry (a spec or a reason
    code), and nothing else has one."""
    if not isinstance(bundle, dict) or not isinstance(bundle.get("entries"), list) or not isinstance(bundle.get("specs"), dict):
        return ["the bundle must be an object with `entries` (a list) and `specs` (an object)"]
    errs = []
    if bundle.get("reader") != reader:
        errs.append(f"the bundle is for reader {bundle.get('reader')!r}, not {reader!r}")
    if bundle.get("readings_sha256") != readings_sha:
        errs.append("readings_sha256 is not the sha256 of the readings file")
    for name, body in bundle["specs"].items():
        if not SPEC_NAME.match(name) or not isinstance(body, dict):
            errs.append(f"spec {name!r}: the name must match {SPEC_NAME.pattern} and the spec must be an object")
    cand = {k: b for k, b in candidates(readings, lookup).items() if b["kind"] not in MISSING}
    claims = {(it["id"], i): c for it in readings["items"] for i, c in enumerate(it.get("claims", []))}
    # layer B's `negated` and the reading's negative polarity are one fact; the verdict is exchanged once, for it
    errs += [f"{i} claim {c}: layer B's `negated` and the reading's polarity `{claims[i, c]['polarity']}` disagree"
             for (i, c), b in cand.items() if b["negated"] != (claims[i, c]["polarity"] == "negative")]
    seen = Counter()
    for e in bundle["entries"]:
        if not isinstance(e, dict) or not isinstance(e.get("id"), str) or type(e.get("claim")) is not int:
            errs.append(f"an entry without `id` and `claim` (the claim's index): {json.dumps(e)[:80]}")
            continue
        k, where = (e["id"], e["claim"]), f"{e['id']} claim {e['claim']}"
        seen[k] += 1
        if k not in cand:
            errs.append(f"{where}: an entry for a claim that has no candidate kind")
            continue
        if e.get("kind") != cand[k]["kind"]:
            errs.append(f"{where}: kind {e.get('kind')!r} is not the candidate kind {cand[k]['kind']!r}")
        if ("spec" in e) == ("reason" in e):
            errs.append(f"{where}: exactly one of `spec` and `reason` is required")
        elif "reason" in e:
            if e["reason"] not in REASONS:
                errs.append(f"{where}: reason {e['reason']!r} is not in the closed list {list(REASONS)}")
            if set(e) != {"id", "claim", "kind", "reason"}:
                errs.append(f"{where}: an entry with a reason code has the keys id, claim, kind, reason and no other")
        else:
            if e["spec"] not in bundle["specs"]:
                errs.append(f"{where}: no spec {e['spec']!r} in the bundle")
            if set(e) - {"notes"} != {"id", "claim", "kind", "spec", "relations", CFL_WITH}:
                errs.append(f"{where}: an entry with a spec has the keys id, claim, kind, spec, relations, {CFL_WITH}, "
                            "optionally notes, and no other")
            if e.get(CFL_WITH) not in schema.QUANTIFIER["cfl"]:
                errs.append(f"{where}: `{CFL_WITH}` must be one of the schema's values of the cfl slot "
                            f"{list(schema.QUANTIFIER['cfl'])}, not {e.get(CFL_WITH)!r}")
            notes, rels = e.get("notes", []), e.get("relations")
            if not isinstance(notes, list) or len(set(map(str, notes))) != len(notes) or any(n not in WRITER_NOTES for n in notes):
                errs.append(f"{where}: `notes` must be a list of notes out of {list(WRITER_NOTES)}, each once")
            elif WRITER_NOTES[0] in notes and isinstance(rels, dict) and any(
                    not isinstance(rels.get(f), dict) or rels[f].get("params") != NOTHING_PASSES for f in FIELDS):
                errs.append(f"{where}: beside the note `{WRITER_NOTES[0]}` the params relation must be "
                            f"`{NOTHING_PASSES}` in both fields")
            for f in FIELDS:
                r = rels.get(f) if isinstance(rels, dict) and set(rels) == set(FIELDS) else None
                if not isinstance(r, dict) or set(r) != {*SLOTS, "spec_cfl", "text"} \
                        or not all(isinstance(x, str) for x in r.values()):
                    errs.append(f"{where}: `relations.{f}` must give each of {list(SLOTS)} a relation, `spec_cfl`, and "
                                "`text` (names of the rule file; all strings)")
                elif not r["text"].strip():
                    errs.append(f"{where}: `relations.{f}.text` says in words how the spec relates to the claim")
    errs += [f"{i} claim {c}: {n} entries (one is required)" for (i, c), n in seen.items() if n > 1]
    errs += [f"{i} claim {c}: candidate kind {cand[i, c]['kind']} has no entry" for (i, c) in cand if (i, c) not in seen]
    return errs


REGISTRY = ROOT / "physverify" / "claimkinds.py"
EXCLUDED_SPEC_CFL, EXCLUDED_CFL = "none", "same"


def registry_kinds(path: Path = REGISTRY) -> dict:
    """KINDS of the registry as it is now, loaded from its file (the parent imports no physverify package)."""
    return _load("claimkinds_for_later", path).KINDS


def exclusion_errors(bundle, kinds: dict | None = None) -> list[str]:
    """Amendment (a) of 2026-12-02 (section 11): for a kind whose statement excludes part of its class (`excludes`
    in physverify/claimkinds.py), an entry with a spec may not record `spec_cfl` `none` or the cfl relation `same`
    in either field: the writer must state the range, so that the carry rule gives `incomparable` (NOT_PASSED)
    whenever the reading does not exclude the same cases. One error per entry and field, with what to do."""
    kinds = registry_kinds() if kinds is None else kinds
    errs = []
    entries = bundle.get("entries") if isinstance(bundle, dict) else None
    for e in entries if isinstance(entries, list) else []:
        if not isinstance(e, dict) or "spec" not in e:
            continue
        ex = (kinds.get(e.get("kind")) or {}).get("excludes")
        rels = e.get("relations") if isinstance(e.get("relations"), dict) else {}
        for f in FIELDS if ex else ():
            r = rels.get(f) if isinstance(rels.get(f), dict) else {}
            bad = [w for w, hit in ((f"spec_cfl `{EXCLUDED_SPEC_CFL}`", r.get("spec_cfl") == EXCLUDED_SPEC_CFL),
                                    (f"cfl relation `{EXCLUDED_CFL}`", r.get("cfl") == EXCLUDED_CFL)) if hit]
            if bad:
                errs.append(f"{e.get('id')} claim {e.get('claim')}, field {f}: {' and '.join(bad)} on kind "
                            f"`{e.get('kind')}`, whose statement excludes {ex}. State the range: `spec_cfl` `range`, "
                            "and the cfl relation the range has to the reading's (`incomparable` when the reading does "
                            "not exclude the same cases)")
    return errs


def repair_errors(repaired, bundle: dict, bundle_sha: str, validation: dict, validation_sha: str) -> list[str]:
    """The one repair round: a repaired spec may replace only a spec whose first draft has an error in the
    validation file."""
    if not isinstance(repaired, dict) or not isinstance(repaired.get("specs"), dict):
        return ["the repair bundle must be an object with `specs`"]
    errs = []
    if repaired.get("repairs_sha256") != bundle_sha:
        errs.append("repairs_sha256 is not the sha256 of the first-draft bundle")
    if repaired.get("validation_sha256") != validation_sha:
        errs.append("validation_sha256 is not the sha256 of the validation file")
    for name, body in repaired["specs"].items():
        if name not in bundle["specs"]:
            errs.append(f"repaired spec {name!r} is not a spec of the first draft")
        elif validation["specs"].get(name) == OK:
            errs.append(f"repaired spec {name!r}: its first draft is valid; only a spec with a validation error may be repaired")
        if not isinstance(body, dict):
            errs.append(f"repaired spec {name!r} must be an object")
    return errs


# ---------------------------------------------------------------- the order and manifest checks (refusals)

def manifest_errors(root: Path, rel: str, what: str, files: dict | None = None, brief: str | None = None) -> list[str]:
    """The `<file>.clean.json` manifest of a sealed session: it is there, committed in the commit that added the
    file, the sha256 it records for the session's output is the file's, and it has no key `owner` (the old
    shape). For a reader's (`files`, {path: sha256}, and `brief`, the sha256 of the brief): the files it lists as
    given to the session are exactly those, with those hashes, each from main (`from` is `main@<commit>:<path>`,
    the path being the entry's own under /work/) and all from one commit; it records `prompt_sha256`; its
    `brief_sha256` is there and is the brief's. Beside `owner`, only the fields of MANIFEST_FIELDS are read."""
    man = root / (rel + ".clean.json")
    if not man.is_file() or at_head(root, rel + ".clean.json") is None:
        return [f"{what} {rel} has no committed manifest {rel}.clean.json"]
    try:
        whole = json.loads(man.read_text())
        m = {k: v for k, v in whole.items() if k in MANIFEST_FIELDS}
        given = {f["path"].removeprefix("/work/"): f["sha256"] for f in m.get("files", [])}
        origin = [(f["path"].removeprefix("/work/"), FROM_MAIN.fullmatch(f["from"]) if isinstance(f.get("from"), str) else None,
                   f.get("from")) for f in m.get("files", [])] if files is not None else []
    except (ValueError, KeyError, TypeError, AttributeError) as ex:
        return [f"{rel}.clean.json cannot be read as a manifest ({type(ex).__name__})"]
    errs = []
    if OLD_SHAPE in whole:
        errs.append(f"{what} {rel}: its manifest has the key `{OLD_SHAPE}` (the old shape of a manifest; a session's "
                    "manifest names a team and no person)")
    if added(root, rel + ".clean.json") != added(root, rel):
        errs.append(f"{what} {rel}: its manifest was not committed in the same commit")
    if m.get("output_sha256") != sha_of(root, rel):
        errs.append(f"{what} {rel}: its sha256 is not the one its manifest records")
    if files is not None:
        if set(given) != set(files):
            errs.append(f"{what} {rel}: the session was given {sorted(given)}, the allowed list is {sorted(files)}")
        errs += [f"{what} {rel}: the session's copy of {p} does not have the recorded sha256"
                 for p in sorted(set(given) & set(files)) if given[p] != files[p]]
        errs += [f"{what} {rel}: the session's copy of {p} is from {src!r}: a reader is given files of main only, "
                 f"each recorded as `main@<commit>:{p}`" for p, hit, src in origin if not hit or hit[2] != p]
        if len({hit[1] for _, hit, _ in origin if hit}) > 1:
            errs.append(f"{what} {rel}: the session's files are from more than one commit of main "
                        f"({', '.join(sorted({hit[1] for _, hit, _ in origin if hit}))})")
        if not isinstance(m.get("prompt_sha256"), str):
            errs.append(f"{what} {rel}: its manifest records no prompt_sha256")
        if "brief_sha256" not in m:
            errs.append(f"{what} {rel}: its manifest records no brief_sha256")
        elif m["brief_sha256"] != brief:
            errs.append(f"{what} {rel}: brief_sha256 of its manifest is not the recorded sha256 of the brief")
    return errs


def files_commit(root: Path, pin: dict, reader: str) -> str | None:
    """The one commit of main a reader's manifest names for the files the session was given (`main@<commit>:` of
    every entry of `files`; manifest_errors has refused anything else), or None."""
    try:
        files = read_json(root, pin["readers"][reader] + ".clean.json")["files"]
        found = {FROM_MAIN.fullmatch(f["from"])[1] for f in files}
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return found.pop() if len(found) == 1 else None


def checks(root: Path, set_dir: Path, pin: dict, stage: str, reader: str | None = None) -> dict:
    """Every refusal that does not need the checker, for `stage` in check / validate / run / render (validate is
    for one `reader`'s bundle; the other reader's is then only checked). Returns what was loaded (readings,
    bundles, ...) or raises Refusal with every error found."""
    errs: list[str] = []
    rel_pin = str(pin_file(set_dir).relative_to(root))
    out: dict = {"pin_sha256": sha_of(root, rel_pin), "readings": {}, "bundles": {}, "repaired": {}, "validation": {},
                 "rule": None, "notes": []}

    # the pin: committed, unchanged on disk; its last commit is "the pin commit"
    if at_head(root, rel_pin) is None or (root / rel_pin).read_bytes() != at_head(root, rel_pin):
        raise Refusal(f"the pin file {rel_pin} is not committed, or differs on disk from the committed file")
    pin_commit = touching(root, rel_pin)[0]

    # the files nobody edits: each has the sha256 the protocol section records
    rec = recorded_hashes(root, pin)
    for p in [*pin["reader_files"], pin["reader_brief"], *pin["frozen_files"], pin["accept"], pin["items"]]:
        if p not in rec:
            errs.append(f"{pin['hashes_in']} records no sha256 for {p}")
        elif not (root / p).is_file() or sha_of(root, p) != rec[p]:
            errs.append(f"{p} does not have the sha256 recorded in {pin['hashes_in']}")
    if errs:
        raise Refusal("\n".join(errs))
    # the rule file: without it the order checks and the validation still work; nothing is scored
    try:
        out["rule"] = load_rule(root, pin, rec)
    except Refusal as no_rule:
        if stage in ("run", "render"):
            raise
        out["notes"].append(str(no_rule))
    # the key sets of the spec formats: without the file at its recorded hash no spec is validated and nothing runs
    try:
        out["spec_keys"] = load_spec_keys(root, pin, rec)
    except Refusal as no_keys:
        if stage in ("validate", "run"):
            raise
        out["notes"].append(str(no_keys))
    accept =_load("accept_for_later", root / pin["accept"])
    ids = view_ids(root, pin)
    if [json.loads(r)["id"] for r in (root / pin["items"]).read_text().splitlines() if r.strip()] != ids:
        errs.append("the items file and the view do not list the same ids in the same order")
    if pin["known_false"] and (root / pin["known_false"]).is_file():
        kf = {json.loads(r)["id"] for r in (root / pin["known_false"]).read_text().splitlines() if r.strip()}
        if kf & set(ids):
            errs.append(f"known-false items are kept apart, but the view has {sorted(kf & set(ids))}")

    void = set(void_files(root, pin).values())
    errs += [f"reader {r}: {n} readings of this place are void, so two replacements in a row were: we stop, and "
             "nothing is scored for the set until a dated amendment says how it continues (section 11, point f)"
             for r, n in voided(root, pin).items() if n >= 3]
    given = {p: rec[p] for p in pin["reader_files"]}
    record = added(root, pin["after_record"]) if pin.get("after_record") else None
    radd, prompts = {}, {}
    for r in READERS:
        rel = pin["readers"][r]
        if not (root / rel).is_file():
            errs.append(f"reader {r}: no readings file {rel}")
            continue
        if sha_of(root, rel) in void:
            errs.append(f"reader {r}: the readings file {rel} is VOID; it is never scored")
            continue
        radd[r] = delivered(root, rel, f"reader {r}: the readings file", errs)
        if pin.get("dev"):                           # a development pin re-uses frozen readings: they come BEFORE it
            errs += dev_reader_errors(root, pin, r, radd[r], pin_commit)
        elif radd[r] and not before(root, pin_commit, radd[r]):
            errs.append(f"reader {r}: the pin file was not committed before the readings file {rel} (the pin is "
                        "fixed before a reader exists)")
        if radd[r] and pin.get("after_record") and not (record and before(root, record, radd[r])):
            errs.append(f"reader {r}: the record {pin['after_record']} was not committed before the readings file "
                        f"{rel} (section 11, point a: this set is read only after it)")
        errs += manifest_errors(root, rel, f"reader {r}: the readings file", given, rec[pin["reader_brief"]])
        try:
            prompts[r] = read_json(root, rel + ".clean.json").get("prompt_sha256")
        except (OSError, ValueError, AttributeError):
            pass                                     # manifest_errors has said so
        got = accept.check(root / rel, root / pin["view"])
        try:
            obj = read_json(root, rel)
        except ValueError as ex:
            errs.append(f"reader {r}: {rel} is not JSON ({ex})")
            continue
        q = quantifier_errors(obj) if isinstance(obj, dict) else []
        errs += [f"reader {r}: {m}" for m in q]
        if not got["accepted"]:
            v = got["validator_errors"]
            errs.append(f"reader {r}: {pin['accept']} does not accept {rel}: {len(v)} validator error(s)"
                        + (": " + "; ".join(v[:5]) if v else "") + "; policy_sha256 is the frozen policy's: "
                        + ("yes" if got["policy_hash_ok"] else "no"))
        out["readings"][r] = obj
    if len(prompts) == 2 and prompts["r1"] != prompts["r2"]:
        errs.append("the manifests of the two readers do not record the same prompt_sha256")
    if errs:
        raise Refusal("\n".join(errs))
    if stage == "check" and not with_specs(root, pin):
        return out

    # the specs: after both readings, before any verdict file; one repair round, after the validation file
    existing = verdict_files(root, pin)
    vadd = [c for c in (added(root, v) for v in existing) if c]
    if "r1" not in with_specs(root, pin):
        raise Refusal(f"no specs bundle {pin['specs']['r1']} for the primary reader")
    if stage == "run" and "r2" not in with_specs(root, pin):
        raise Refusal(f"no specs bundle {pin['specs']['r2']} for reader r2: section 11 (g) reports the same numbers "
                      "for r2 beside the endpoint, and a set is run once")
    for r in with_specs(root, pin):
        rel, what = pin["specs"][r], f"reader {r}: the specs bundle"
        sadd = delivered(root, rel, what, errs)
        if sadd is None:
            continue
        if sha_of(root, rel) in void:
            errs.append(f"{what} {rel} is VOID")
            continue
        st = stage if stage != "validate" or r == reader else "check"
        errs += [f"{what} {rel} was not committed after the readings file of reader {x}"
                 for x in READERS if not before(root, radd[x], sadd)]
        if pin.get("dev") and not before(root, pin_commit, sadd):
            errs.append(f"{what} {rel} was not committed after the development pin (its writer starts after the pin)")
        errs += [f"{what} {rel} was not committed before the verdict files of the set" for c in vadd if not before(root, sadd, c)][:1]
        errs += manifest_errors(root, rel, what)
        try:
            bundle = read_json(root, rel)
        except ValueError as ex:
            errs.append(f"{what} {rel} is not JSON ({ex})")
            continue
        b = bundle_errors(bundle, out["readings"][r], r, sha_of(root, pin["readers"][r]), table_at_pin(root, pin))
        if not b and out["rule"]:
            b = rule_input_errors(out["rule"], bundle, out["readings"][r])
        errs += [f"{what}: {m}" for m in b]
        if b:
            continue
        out["bundles"][r] = bundle
        vrel, rrel = pin["validation"][r], pin["specs_repaired"][r]
        has_val, has_rep = at_head(root, vrel) is not None, (root / rrel).is_file() or at_head(root, rrel) is not None
        if st == "validate":
            errs += [f"{what}: {m}" for m in exclusion_errors(bundle)]
            if has_val:
                errs.append(f"the validation file {vrel} is committed; the specs are validated once")
            continue
        if not has_val:
            if st in ("run", "render") or has_rep:
                errs.append(f"reader {r}: no committed validation file {vrel} (run --validate-specs and commit it first)")
            continue
        val_add = delivered(root, vrel, f"reader {r}: the validation file", errs)
        val = read_json(root, vrel)
        if val.get("specs_sha256") != sha_of(root, rel) or set(val.get("specs", {})) != set(bundle["specs"]):
            errs.append(f"reader {r}: the validation file {vrel} is not of this specs bundle")
            continue
        errs += [f"reader {r}: the validation file {vrel} was not committed before the verdict files of the set"
                 for c in vadd if val_add and not before(root, val_add, c)][:1]
        out["validation"][r] = val
        if not has_rep:
            continue
        what = f"reader {r}: the repair bundle"
        padd = delivered(root, rrel, what, errs)
        if padd is None:
            continue
        if len(touching(root, rrel)) != 1:
            errs.append(f"{what} {rrel} has more than one commit: there is one repair round")
        if val_add and not before(root, val_add, padd):
            errs.append(f"{what} {rrel} was not committed after the validation file")
        errs += [f"{what} {rrel} was not committed before the verdict files of the set" for c in vadd if not before(root, padd, c)][:1]
        errs += manifest_errors(root, rrel, what)
        try:
            rep = read_json(root, rrel)
        except ValueError as ex:
            errs.append(f"{what} {rrel} is not JSON ({ex})")
            continue
        e = repair_errors(rep, bundle, sha_of(root, rel), val, sha_of(root, vrel))
        errs += [f"{what}: {m}" for m in e]
        if not e:
            out["repaired"][r] = rep
    if stage == "validate" and existing:
        errs.append(f"a verdict file of the set exists ({existing[0]}): the specs are not validated again")
    if errs:
        raise Refusal("\n".join(errs))
    return out


def input_hashes(root: Path, pin: dict, reader: str) -> dict:
    """sha256 of every input of one reader's run, written into its verdict file (no commit id: a rebase changes
    those)."""
    rels = {"readings": pin["readers"][reader], "specs": pin["specs"][reader], "validation": pin["validation"][reader],
            "specs_repaired": pin["specs_repaired"][reader], "view": pin["view"], "carry_rule": pin["carry_rule"],
            "spec_keys": spec_keys_file(pin), **({"layer_b": pin["layer_b"][reader]} if "layer_b" in pin else {})}
    return {k: (sha_of(root, v) if (root / v).is_file() else None) for k, v in rels.items()}


# ---------------------------------------------------------------- the key sets of the two spec formats

TICK = re.compile(r"`([^`]+)`")
NAME = re.compile(r"\.?[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*")
# two sentences of the documents the generator leans on; without them it stops, so that a reworded document is seen
WHOLE_BLOCK = "and the expressions its form requires"         # scheme document: the row lists one key for its block
EVERY_ENTRY = "are allowed in every entry; the rows do not repeat them"      # reconstruction document


# A row of a document's table that says this is about code the pinned checker does not have (the class kinds of the
# amendment of 2026-12-01, docs/spec-format.md). The key file is that of the pinned checker, so such a row is not
# read; when a dated pin amendment moves the checker to a commit that has them, the documents drop the marker and the
# key file is generated again.
NOT_AT_PIN = "added after dbcf669"


def _doc_table(text: str, region: str, doc: str) -> list[list[str]]:
    """The rows of the one table between the markers of a region, header and rule aside: lists of cells. Rows
    marked NOT_AT_PIN are left out."""
    a, b = f"<!-- {region}:begin -->", f"<!-- {region}:end -->"
    if a not in text or b not in text:
        raise Refusal(f"{doc} has no region `{region}`")
    lines = [x.strip() for x in text.split(a, 1)[1].split(b, 1)[0].splitlines()
             if x.strip().startswith("|") and NOT_AT_PIN not in x]
    rows = [[c.strip() for c in x.removeprefix("|").removesuffix("|").split(" | ")] for x in lines
            if not re.fullmatch(r"[|\- ]+", x)]
    if len(rows) < 2 or any(len(r) != len(rows[0]) for r in rows):
        raise Refusal(f"{doc}, region `{region}`: not one table with the same number of cells in every row")
    return rows[1:]


def _types(rows: list[list[str]], doc: str) -> dict:
    """{key: type} of the rows of a key table (key cell, type cell, meaning cell). A cell that lists several
    keys gives their types in the same order, separated by `;`, or one type for all."""
    out = {}
    for row in rows:
        keys, parts = TICK.findall(row[0]), [x.strip() for x in row[1].split(";")]
        for k, part in zip(keys, parts if len(parts) == len(keys) else [row[1]] * len(keys)):
            typ = (RANGE_FROM_0 if "0 <= lo" in row[-1] else RANGE) if part == "range" or "`[lo, hi]`" in row[-1] else \
                POSITIVE if re.search(r"\bnumber( [a-z])? > 0", part) else \
                NONNEGATIVE if re.search(r"\bnumber( [a-z])? >= 0", part) else OTHER
            if GIVEN_TYPES.get(k, typ) != typ and typ != OTHER:
                raise Refusal(f"{doc}: the table gives `{k}` the type {typ}, the generator's list {GIVEN_TYPES[k]}")
            out[k] = GIVEN_TYPES.get(k, typ)
            if out[k] == OTHER and LIST_CELL.search(part):
                said, given = NONEMPTY_LIST if NONEMPTY_CELL.search(part) else None, LIST_TYPES.get(k, (None,))[0]
                if not (said or given):
                    raise Refusal(f"{doc}: the Type cell of the list key `{k}` does not say `non-empty list`, and the "
                                  "generator's table LIST_TYPES has no type for it")
                if said and given and said != given:
                    raise Refusal(f"{doc}: the table gives `{k}` the type {said}, the generator's table {given}")
                out[k] = said or given
            elif k in LIST_TYPES:
                raise Refusal(f"{doc}: the generator's table LIST_TYPES has `{k}`, which is no list key of the table "
                              f"(its type there: {out[k]})")
    return out


def _scheme_keys(text: str, doc: str) -> dict:
    """{kinds, top_level, variables} of the scheme document. A row of its per-kind table names keys in short
    (`positive_cfl`, `.q`, `riemann`): a name that is a key of the key table stands for it, a name that is a
    block for every key of the block, `.x` and a bare name that is no key for the key x of the block named last.
    A name that is a top-level field or a claim kind is not a key under `claims`. Anything else stops the
    generator."""
    top = [t for row in _doc_table(text, "top-level", doc) for t in TICK.findall(row[0])]
    types = _types(_doc_table(text, "claims-keys", doc), doc)
    keys = [k for row in _doc_table(text, "claims-keys", doc) for k in TICK.findall(row[0])]
    ranges = [k for k in keys if types[k] in (RANGE, RANGE_FROM_0)]
    if any(not k.startswith("claims.") for k in keys) or len(set(keys)) != len(keys) or set(GIVEN_TYPES) - set(keys):
        raise Refusal(f"{doc}, region `claims-keys`: every key is written once, in full (`claims.x.y`)")
    kinds, rows = {}, _doc_table(text, "claim-kinds", doc)
    named = {k for row in rows for k in TICK.findall(row[0])}
    for row in rows:
        got, block = [], None
        for t in (t for t in TICK.findall(row[1]) if NAME.fullmatch(t) and t not in named):
            full = f"claims.{block}{t}" if t.startswith(".") else f"claims.{t}"
            hit = [k for k in keys if k == full or k.startswith(full + ".")]
            if hit and not t.startswith("."):
                block = t.split(".")[0]
            elif not hit and f"claims.{block}.{t}" in keys:
                hit = [f"claims.{block}.{t}"]
            elif not hit and t.split(".")[0] in top:
                continue
            if not hit:
                raise Refusal(f"{doc}, region `claim-kinds`: `{t}` in the row of {row[0]} is no key of the key table")
            got += hit
        if WHOLE_BLOCK in row[1]:
            got += [k for k in keys if k.startswith(f"claims.{block}.")]
        for kind in TICK.findall(row[0]):
            kinds[kind] = {"layer": "schemes", "keys": [k for k in keys if k in got],
                           "ranges": [k for k in ranges if k in got]}
    if WHOLE_BLOCK not in text:
        raise Refusal(f"{doc}: the sentence {WHOLE_BLOCK!r} is gone; the generator read a whole block from it")
    var = [(n, row[2]) for row in _doc_table(text, "variables", doc) for n in TICK.findall(row[0])]
    return {"kinds": kinds, "types": types, "top_level": top,
            "variables": {p: [n for n, where in var if f"`{p}`" in where] for p in PLACES}}


def _reconstruction_keys(text: str, doc: str) -> dict:
    """{kinds, top_level, not_read} of the reconstruction document, whose per-kind table writes every key in
    full (a name in a row that does not begin with `claims[].` or `reconstruction.` is a value, not a key). The
    keys of the entry table that no row lists belong to every entry (the document says so)."""
    top = [t for row in _doc_table(text, "top-level", doc) for t in TICK.findall(row[0])]
    table = [row for region in ("claims-keys", "reconstruction-keys") for row in _doc_table(text, region, doc)]
    types = _types([[row[0], row[1], row[-1]] for row in table], doc)
    keys = [k for row in table for k in TICK.findall(row[0])]
    ranges = [k for k in keys if types[k] in (RANGE, RANGE_FROM_0)]
    rows = [(TICK.findall(row[0]), [t for t in TICK.findall(row[1]) if t.startswith(("claims[].", "reconstruction."))])
            for row in _doc_table(text, "claim-kinds", doc)]
    stray = sorted({k for _, listed in rows for k in listed if k not in keys})
    if stray or len(set(keys)) != len(keys) or EVERY_ENTRY not in text:
        raise Refusal(f"{doc}: keys of `claim-kinds` that are in no key table: {stray}; or a key written twice; or the "
                      f"sentence {EVERY_ENTRY!r} is gone")
    every = [k for k in keys if k.startswith("claims[].") and not any(k in listed for _, listed in rows)]
    kinds = {kind: {"layer": "reconstruction", "keys": [k for k in keys if k in every or k in listed],
                    "ranges": [k for k in ranges if k in listed]} for names, listed in rows for kind in names}
    a, b = "<!-- not-read:begin -->", "<!-- not-read:end -->"
    if a not in text or b not in text:
        raise Refusal(f"{doc} has no region `not-read`")
    not_read = []
    for part in text.split(a, 1)[1].split(b, 1)[0].split(";"):
        if ("top level" in part) == ("claim entry" in part):
            raise Refusal(f"{doc}, region `not-read`: each part says `at the top level` or `in a claim entry`")
        not_read += [("claims[]." if "claim entry" in part else "") + t for t in TICK.findall(part)]
    return {"kinds": kinds, "types": types, "top_level": top, "not_read": not_read}


def spec_keys_from_docs(root: Path = ROOT) -> dict:
    """The content of the key file, from the tables of the two format documents as they are in `root`."""
    docs = {layer: (root / rel).read_text() for layer, rel in SPEC_KEYS_DOCS.items()}
    s, r = _scheme_keys(docs["schemes"], SPEC_KEYS_DOCS["schemes"]), _reconstruction_keys(
        docs["reconstruction"], SPEC_KEYS_DOCS["reconstruction"])
    if set(s["kinds"]) & set(r["kinds"]):
        raise Refusal(f"a claim kind is in both documents: {sorted(set(s['kinds']) & set(r['kinds']))}")
    stray = sorted(set(LIST_TYPES) - set(s["types"]) - set(r["types"]))
    if stray:
        raise Refusal(f"the generator's table LIST_TYPES has keys that are in no key table of the documents: {stray}")
    about = ("The keys the pinned checker reads in a spec, per claim kind, for the validation of the specs of the "
             "later readings (benchmark/run_later.py --validate-specs; benchmark/LATER_RUNNER.md says what is "
             "refused). Generated by `benchmark/run_later.py --spec-keys --write` from the tables between the "
             f"markers of {SPEC_KEYS_DOCS['schemes']} (top-level, claims-keys, claim-kinds, variables) and "
             f"{SPEC_KEYS_DOCS['reconstruction']} (top-level, not-read, claims-keys, reconstruction-keys, "
             "claim-kinds); never edited by hand, and a test compares it with what the generator gives. `kinds`: per "
             "claim kind its layer, `keys` (every key the documents list for the kind, in their dotted form; for a "
             "kind of the reconstruction layer the keys of a claim entry, `claims[].x`, and the fields of the "
             "`reconstruction` object) and `ranges` (the keys among them whose value is a range [lo, hi]). "
             f"`types`: per key the type of its value as far as validation uses it: {RANGE} ([lo, hi] with lo <= hi), "
             f"{RANGE_FROM_0} (also 0 <= lo), {POSITIVE}, {NONNEGATIVE}, {NONEMPTY_LIST} (an empty list is "
             f"refused), {LIST} (a list that may be empty), or {OTHER}; from the Type cell of the "
             "documents' tables where it says so, and from two tables in the generator for the bound keys whose "
             "cell says only `number` and the list keys whose cell says only `list`. "
             "`top_level`: the top-level fields per layer. `not_read`: names the reconstruction document lists as "
             "carried by specs and read by nothing; they are allowed. `variables`: per expression of a scalar "
             "scheme spec, the variables with a fixed meaning there.")
    return {"about": about, "kinds": {**s["kinds"], **r["kinds"]}, "types": {**s["types"], **r["types"]},
            "top_level": {"schemes": s["top_level"], "reconstruction": r["top_level"]},
            "not_read": {"reconstruction": r["not_read"]}, "variables": s["variables"]}


def spec_keys_text(root: Path = ROOT) -> str:
    return json.dumps(spec_keys_from_docs(root), indent=1, ensure_ascii=False) + "\n"


def load_spec_keys(root: Path, pin: dict, rec: dict) -> dict:
    """The key file, or a Refusal that says why no spec can be validated and nothing can be run."""
    rel = spec_keys_file(pin)
    if not (root / rel).is_file():
        raise Refusal(f"the key file {rel} is absent: no spec is validated and nothing is run without it")
    if rel not in rec:
        raise Refusal(f"{pin['hashes_in']} records no sha256 for the key file {rel}: no spec is validated and nothing is run")
    if sha_of(root, rel) != rec[rel]:
        raise Refusal(f"the key file {rel} does not have the sha256 recorded in {pin['hashes_in']}: no spec is "
                      "validated and nothing is run")
    try:
        keys = read_json(root, rel)
    except ValueError as ex:
        raise Refusal(f"the key file {rel} is not JSON ({ex})")
    if not isinstance(keys, dict) or any(k not in keys for k in SPEC_KEYS_ENTRIES):
        raise Refusal(f"the key file {rel} must be an object with the entries {list(SPEC_KEYS_ENTRIES)}")
    return keys


def _rational(x):
    """A bound as an exact rational, or None when it is no number (what the pin does with it is not decided here)."""
    from fractions import Fraction
    try:
        return None if isinstance(x, bool) or not isinstance(x, (int, float, str)) else Fraction(x)
    except (ValueError, ZeroDivisionError):
        return None


def _value_errors(K: dict, key: str, value, shown: str) -> list[str]:
    """Errors of the value of a key by its type in the key file. A value that is no number (or no list of two;
    or, at a list key, no list) is not judged here: it stays what it is at the pin."""
    typ = K["types"].get(key, OTHER)
    if typ == NONEMPTY_LIST and isinstance(value, list) and not value:
        why = LIST_TYPES[key][1] if key in LIST_TYPES else "the Type cell of its document says so"
        return [f"`{shown}`: an empty list, where the key takes a non-empty list ({why})"]
    if typ in (RANGE, RANGE_FROM_0) and isinstance(value, list) and len(value) == 2:
        lo, hi = map(_rational, value)
        if lo is not None and hi is not None and lo > hi:
            return [f"`{shown}`: the range [{value[0]}, {value[1]}] has lo > hi (an empty range; the pin does not reject "
                    "it, its range keys do not treat it alike, and one of them can read VERIFIED: every range key "
                    "is refused alike)"]
        if typ == RANGE_FROM_0 and lo is not None and lo < 0:
            return [f"`{shown}`: the range [{value[0]}, {value[1]}] has lo < 0"]
    x = _rational(value) if typ in (POSITIVE, NONNEGATIVE) else None
    if x is not None and (x < 0 or (x == 0 and typ == POSITIVE)):
        return [f"`{shown}`: {value} is not a {'positive' if typ == POSITIVE else 'non-negative'} number (the bound of "
                "a claim; the pin does not reject it)"]
    return []


def _key_check(K: dict, layer: str, kinds: list[str], allowed: set, key: str, value, shown: str) -> list[str]:
    """Errors of one key (in the documents' form) and its value: the key and, for an object whose sub-keys the
    documents list, each sub-key must be in `allowed`; a value must be what the key's type allows. `shown` is the
    key as the message prints it."""
    every = {k: kind for kind, v in K["kinds"].items() if v["layer"] == layer for k in v["keys"]}
    errs = []

    def unknown(full: str, show: str) -> str:
        if any(k == full or k.startswith(full + ".") for k in every):
            others = sorted(kind for kind, v in K["kinds"].items() if any(k == full or k.startswith(full + ".") for k in v["keys"]))
            return (f"`{show}`: a key of another kind ({', '.join(others)}); the pin reads it for none of the kinds "
                    f"this spec is used for ({', '.join(kinds)})")
        return f"`{show}`: unknown key (at the pin a key that nothing reads is silently an absent key)"

    if key not in allowed and not any(k.startswith(key + ".") for k in allowed):
        return [unknown(key, shown)]
    if isinstance(value, dict) and any(k.startswith(key + ".") for k in every):
        for s, v in value.items():
            errs += [unknown(f"{key}.{s}", f"{shown}.{s}")] if f"{key}.{s}" not in allowed else \
                _value_errors(K, f"{key}.{s}", v, f"{shown}.{s}")
    return errs + _value_errors(K, key, value, shown)


def key_errors(K: dict, body: dict, kinds: list[str]) -> list[str]:
    """What the key file decides about one spec used for `kinds`, without the pin and without running anything:
    every top-level field is known; every key (and listed sub-key) is one the pin reads for a kind the spec is
    used for; no range has lo > hi (nor lo < 0 where the range starts at 0), no bound has the wrong sign and no
    list that must have a member is empty; and for a reconstruction spec the rules its document states as key
    rules."""
    if not kinds:                                    # a spec no entry names is never run: nothing to hold it to
        return []
    absent = [k for k in kinds if k not in K["kinds"]]
    if absent:
        return [f"kind `{absent[0]}`: not a claim kind of the key file"]
    layers = sorted({K["kinds"][k]["layer"] for k in kinds})
    if len(layers) != 1:
        return ["a spec serves kinds of one layer (the bundle uses it for kinds of the scheme layer and of the "
                "reconstruction layer)"]
    layer, errs = layers[0], []
    top = [*K["top_level"][layer], *(k for k in K["not_read"].get(layer, []) if not k.startswith("claims[]."))]
    errs += [f"`{f}`: unknown top-level field (the pin reads {', '.join(K['top_level'][layer])})" for f in body if f not in top]
    allowed = {k for kind in kinds for k in K["kinds"][kind]["keys"]}
    if layer == "schemes":
        for k, v in body["claims"].items() if isinstance(body.get("claims"), dict) else ():
            errs += _key_check(K, layer, kinds, allowed, f"claims.{k}", v, f"claims.{k}")
        return errs
    of_layer = [k for k, v in K["kinds"].items() if v["layer"] == layer]
    entries = [e for e in body["claims"] if isinstance(e, dict) and "claim" in e] if isinstance(body.get("claims"), list) else []
    rec = body.get("reconstruction") if isinstance(body.get("reconstruction"), dict) else {}
    for i, e in enumerate(entries):
        kind, at = e["claim"], f"claims[{i}]"
        if kind not in of_layer:
            errs.append(f"`{at}.claim`: {kind!r} is no claim kind of the reconstruction layer (the pin answers UNKNOWN "
                        "for it)")
            continue
        mine = {*K["kinds"][kind]["keys"], *(k for k in K["not_read"][layer] if k.startswith("claims[]."))}
        for k, v in e.items():
            errs += _key_check(K, layer, [kind], mine, f"claims[].{k}", v, f"{at}.{k}")
        weights = rec.get("weights") if isinstance(rec.get("weights"), dict) else {}
        if kind == ORDER_KIND and weights.get("kind") in ("js", "z", "m") and "eps" not in e:
            errs.append(f"`{at}.eps`: required with weights of kind `{weights['kind']}`")
        if kind == ORDER_KIND and e.get("regime") == "critical" and "n_cp" not in e:
            errs.append(f"`{at}.n_cp`: required with the regime `critical`")
    present = [e["claim"] for e in entries if e["claim"] in of_layer]
    errs += [f"`claims`: {present.count(k)} entries of the kind `{k}`, for which the bundle uses this spec (exactly one "
             "is needed: with two it is open which one answers the reader's claim)" for k in kinds if present.count(k) != 1]
    allowed |= {k for kind in present for k in K["kinds"][kind]["keys"]}
    for k, v in rec.items():
        errs += _key_check(K, layer, sorted({*kinds, *present}), allowed, f"reconstruction.{k}", v, f"reconstruction.{k}")
    return errs


def symbol_errors(K: dict, body: dict, kinds: list[str], variables_of) -> list[str]:
    """A scheme spec only: a symbol in `pde.flux`, `scheme.numerical_flux` or `scheme.update` that is no variable
    with a fixed meaning for that place, not `lam` and not a declared param. For a system (`pde.state` is a
    list) the names are those of its components: `<c>` in the flux, `<c>L`, `<c>R` in a numerical flux, `<c>m1`,
    `<c>0`, `<c>p1` in an update, and its `pde.parameters`. `variables_of(text)` gives the variables of an
    expression (the pin's parser); an expression it cannot read is the parse check's error, not one of these."""
    if any(k not in K["kinds"] or K["kinds"][k]["layer"] != "schemes" for k in kinds):
        return []
    pde = body.get("pde") if isinstance(body.get("pde"), dict) else {}
    declared = {"lam", *(body["params"] if isinstance(body.get("params"), dict) else ())}
    names = K["variables"]
    if isinstance(pde.get("state"), list):
        comps = [c for c in pde["state"] if isinstance(c, str)]
        names = dict(zip(PLACES, (comps, [c + s for c in comps for s in ("L", "R")],
                                  [c + s for c in comps for s in ("m1", "0", "p1")])))
        declared |= set(pde["parameters"] if isinstance(pde.get("parameters"), dict) else ())
    errs = []
    for place in PLACES:
        block, key = place.split(".")
        value = body[block].get(key) if isinstance(body.get(block), dict) else None
        for text in value if isinstance(value, list) else [value]:
            try:
                bad = sorted(set(variables_of(text)) - set(names[place]) - declared) if isinstance(text, str) else []
            except Exception:  # noqa: BLE001: an expression the pin cannot parse is reported by the parse check
                bad = []
            if bad:
                errs.append(f"`{place}`: {', '.join(bad)}: no variable with a fixed meaning there "
                            f"({', '.join(names[place])}), not `lam` and not a declared param")
    return errs


# ---------------------------------------------------------------- at the pin (the subprocess)

def parse_error(P: dict, body, kinds: list[str]) -> str:
    """The parse at the pin of one spec, with the pin's own readers: `ok` or the first error. No check runs. The
    pin has no entry that reads a spec and its expressions and stops (schemes.check validates the claim names and
    then runs; schemes.expressions skips what does not parse), so this is the closest thing: the claim kinds must
    exist at the pin, all in one layer; a scheme spec has pde.flux, scheme.numerical_flux and scheme.update
    parsed by the pin's expr.parse (one string, or for a system a list of strings) and its params read as
    fractions; a reconstruction spec has a `reconstruction` object and a list `claims` of objects, and each of its
    order claims is read by the pin's reconstruction.parse_claim, with parse_reconstruction."""
    from fractions import Fraction
    try:
        if not isinstance(body, dict):
            return "error: the spec is not an object"
        unknown = [k for k in kinds if k not in P["C"].CLAIMS and k not in P["reconstruction"].CLAIMS]
        if unknown:
            return f"error: claim kind {unknown[0]} does not exist at this pin"
        if any(k in P["reconstruction"].CLAIMS for k in kinds):
            cl = body.get("claims")
            if not all(k in P["reconstruction"].CLAIMS for k in kinds):
                return "error: a spec serves kinds of one layer"
            if not isinstance(body.get("reconstruction"), dict) or not isinstance(cl, list) \
                    or not all(isinstance(c, dict) for c in cl):
                return "error: a reconstruction spec has a `reconstruction` object and a list `claims` of objects"
            for c in (c for c in cl if c.get("claim") == ORDER_KIND):
                P["reconstruction"].parse_reconstruction(body["reconstruction"])
                P["reconstruction"].parse_claim(c)
            return OK
        for k, v in body.get("params", {}).items():
            Fraction(v)
        for block, key in map(lambda p: p.split("."), PLACES):
            text = body.get(block, {}).get(key) if isinstance(body.get(block, {}), dict) else None
            if block in body and not isinstance(body[block], dict):
                return f"error: {block} is not an object"
            for t in [] if text is None else text if isinstance(text, list) else [text]:
                if not isinstance(t, str):
                    return f"error: {block}.{key} is not a string (or, for a system, a list of strings)"
                P["expr"].parse(t)
        if not isinstance(body.get("claims", {}), dict):
            return "error: claims is not an object"
        return OK
    except Exception as ex:  # noqa: BLE001: the spec is at fault; the error string is what a repair session is given
        return f"error: {type(ex).__name__}: {ex}"


def validate(P: dict, K: dict, name: str, body, kinds: list[str]):
    """The validation of one spec used for `kinds`: `ok`, or the list of ALL its errors, each naming the spec, the
    key and the rule. It is the parse at the pin, and what the key file decides (key_errors, symbol_errors). No
    check runs. A first draft and a repaired spec are validated by this one function."""
    parsed = parse_error(P, body, kinds)
    errs = [] if parsed == OK else ["parse at the pin: " + parsed.removeprefix("error: ")]
    if isinstance(body, dict) and all(k in P["C"].CLAIMS or k in P["reconstruction"].CLAIMS for k in kinds):
        errs += key_errors(K, body, kinds)
        errs += symbol_errors(K, body, kinds, lambda text: P["expr"].variables(P["expr"].parse(text)))
    return [f"spec `{name}`: {e}" for e in errs] or OK


def at_pin(checker_root: Path, pin: dict) -> dict:
    """Inside the isolated subprocess: import the pin's physverify and check where everything came from, as
    run_v3.pin_run does (copied from it, the two pin constants replaced by the pin file's commit), plus the store:
    `measure_lean.lean_key(pin)` equals the store's key."""
    random.seed(RV3.SEED["random.seed"])
    import physverify
    mod, root = Path(physverify.__file__).resolve(), checker_root.resolve()
    assert root in mod.parents, f"physverify imported from {mod}, not under --pin-run {root}"
    from physverify import expr, reconstruction, reconstruction_lean, schemes
    from physverify.schemes import bench, claims as C, lean_cert
    head = git(root, "rev-parse", "HEAD")
    assert head == pin["checker_commit"], f"{root} is at {head}, not at the pin {pin['checker_commit']}"
    assert not git(root, "status", "--porcelain", "--untracked-files=no"), f"{root} has local changes"
    ML = _load("measure_lean_pin", root / "papers/scheme-claims/measure_lean.py")
    store = json.loads((root / pin["lean_store"]).read_text())
    key = ML.lean_key(head)
    assert key == store["key"], f"lean_key({head[:7]}) is not the key of {pin['lean_store']}"
    assert ML.key_digest(key) == pin["lean_store_key"], "the store's key digest is not the pin file's"
    assert (key["lean_toolchain"], key["mathlib_rev"]) == (pin["lean_toolchain"], pin["mathlib_rev"]), \
        "the Lean toolchain or the Mathlib rev at the pin is not the pin file's"
    assert bool(pin["lean_store_carried"]) == ("carried" in store), "lean_store_carried does not say what the store is"
    ck = sha256((root / "physverify/claimkinds.py").read_bytes())
    assert ck == layer_b.registry_at_pin(head), "physverify/claimkinds.py at the pin is not the file layer B records for it"
    return {"root": root, "head": head, "mod": mod, "ML": ML, "store": store, "expr": expr,
            "reconstruction": reconstruction, "reconstruction_lean": reconstruction_lean, "schemes": schemes,
            "bench": bench, "C": C, "lean_cert": lean_cert}


def header(P: dict, pin: dict, job: dict) -> dict:
    return {"set": pin["set"], "reader": job["reader"], "checker_commit": P["head"], "checker_root": str(P["root"]),
            "physverify_file": str(P["mod"]), "lean_store": pin["lean_store"],
            "lean_store_key": pin["lean_store_key"], "lean_store_carried": pin["lean_store_carried"],
            "lean_toolchain": pin["lean_toolchain"], "mathlib_rev": pin["mathlib_rev"],
            "pin_sha256": job["pin_sha256"], "inputs": job["inputs"],
            # the commit of main the reader's session was given its files from (its manifest's `files[].from`)
            "reader_files_commit": job.get("files_commit")}


def kinds_of(bundle: dict) -> dict:
    """{spec name: the kinds its entries name, in order, each once}."""
    out: dict = {n: [] for n in bundle["specs"]}
    for e in bundle["entries"]:
        if "spec" in e and e["kind"] not in out[e["spec"]]:
            out[e["spec"]].append(e["kind"])
    return out


def pin_validate(P: dict, pin: dict, job: dict) -> dict:
    bundle = read_json(Path(job["root"]), pin["specs"][job["reader"]])
    K = pin_spec_keys(pin, job)
    return {"about": "Validation of the first-draft specs at the pin (run_later.py --validate-specs): per spec `ok` "
                     "or the list of its errors (the parse at the pin; a key the pin does not read for the kinds "
                     "the spec is used for; an unknown top-level field; a range with lo > hi; an undeclared symbol; "
                     "the key rules of a reconstruction spec). No check was run. This file is what a repair session "
                     "is given.",
            "set": pin["set"], "reader": job["reader"], "checker_commit": P["head"],
            "specs_sha256": job["inputs"]["specs"], "spec_keys_sha256": job["inputs"]["spec_keys"],
            "specs": {n: validate(P, K, n, bundle["specs"][n], ks) for n, ks in sorted(kinds_of(bundle).items())}}


def pin_spec_keys(pin: dict, job: dict) -> dict:
    """The key file, in the subprocess: the bytes the checks passed."""
    root = Path(job["root"])
    rel = spec_keys_file(pin)
    if not (root / rel).is_file() or sha_of(root, rel) != job["inputs"]["spec_keys"]:
        raise Stop("the key file is not the one the checks passed")
    return read_json(root, rel)


def plain(x):
    """A check's witness as JSON: a Fraction as its exact text ("a/b"), a sympy object or anything else that JSON
    has no type for as its str, containers element by element (dict keys as text). The parent never imports
    physverify or sympy, so this goes by type, not by import."""
    if x is None or isinstance(x, (bool, int, float, str)):
        return x
    if isinstance(x, dict):
        return {k if isinstance(k, str) else str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    return str(x)


def deciding_checks(v: dict, checks_: dict) -> list[dict]:
    """One item per check of the claim's `decided_by`, from that check's row: its status, detail and witness. The
    claim verdict's own `detail` is "" when evidence exists and it carries no witness (claims.judge_one), so this
    is where the verdict file says why (docs/FAULTS.md, the row on a refutation recorded without its witness). A
    claim with no `decided_by` (a reconstruction claim; a check row absent) gives no item for it."""
    return [{"check": d, "status": checks_[d].get("status"), "detail": checks_[d].get("detail", ""),
             "witness": plain(checks_[d].get("witness") or {})} for d in v.get("decided_by", []) if d in checks_]


def lean_status(P: dict, v: dict, checks_: dict, rp, prefix: str) -> tuple[str, str]:
    """run_v3.pin_run's lean_status; for a reconstruction claim (prefix r0_) the theorems are the run's."""
    store = P["store"]
    if v.get("guarantee", "").startswith("proven (Lean") or v.get("guarantee") == P["reconstruction_lean"].LABEL:
        return "kernel-checked", v["guarantee"]
    msgs, shas = [], []
    for d in v.get("decided_by", []):
        m = checks_.get(d, {}).get("lean")
        if m:
            msgs.append(f"{d}: {m}")
        shas += [h for n, h in rp.used if n.startswith(f"s0_{d}_")]
    if prefix == "r0_":
        msgs, shas = [v["lean"]] if v.get("lean") else [], [h for n, h in rp.used]
    det = "; ".join(msgs) or "no Lean statement for the deciding checks"
    if not shas:
        return "Python-only", det
    if any(h not in store["theorems"] for h in shas):
        return "not measured", det
    if all(store["theorems"][h]["status"] == "accepted" for h in shas):
        return "Python-only (its checks' theorems accepted, the verdict's label needs more)", det
    return "measured, not accepted", det


def run_group(P: dict, body: dict, scratch: Path, name: str, names: list[str]) -> dict:
    """The verdicts of one spec (`body[name]`) for the kinds `names`, at the checker `P` (pin_run's group)."""
    bench, ML, store = P["bench"], P["ML"], P["store"]
    res: dict = {}

    def go():
        if names[0] in P["reconstruction"].CLAIMS:
            spec = copy.deepcopy(body[name])
            py = P["reconstruction"].check(spec)["claims"]
            rows = copy.deepcopy(py)
            with ML.Replay(store) as rp:
                P["reconstruction_lean"].certify([(spec, rows)])
            return py, rows, {}, rp, "r0_"
        (scratch / f"{name}.json").write_text(json.dumps(body[name]))
        spec = bench._spec(scratch, f"{name}.json", {}, list(names))
        report = P["schemes"].check(copy.deepcopy(spec))
        py = copy.deepcopy(report)
        with ML.Replay(store) as rp:
            P["lean_cert"].certify([(spec, report)])
        if [r["status"] for r in py["checks"]] != [r["status"] for r in report["checks"]]:
            raise Stop(f"{name}: an answer from the Lean store changed the status of a check")
        return py["claims"], report["claims"], {r["check"]: r for r in report["checks"]}, rp, "s0_"

    try:
        py, lean, checks_, rp, prefix = RV3._with_timeout(go)
        if [v["verdict"] for v in py] != [v["verdict"] for v in lean]:
            raise Stop(f"{name}: an answer from the Lean store changed a verdict")
        used = {h for _, h in rp.used}
        for v, vl in zip(py, lean):
            st, det = lean_status(P, vl, checks_, rp, prefix)
            res[v["claim"]] = {"verdict": v["verdict"], "guarantee": v.get("guarantee", ""),
                               "detail": v.get("detail", v.get("reason", "")), "lean": st, "lean_detail": det,
                               "lean_guarantee": vl.get("guarantee", ""), "checks": deciding_checks(vl, checks_)}
        res["_theorems"] = {"from_store": len(used) - len(rp.pending), "not_measured": len(rp.pending)}
    except RV3._Timeout:
        for n in names:
            res[n] = {"verdict": UNKNOWN, "reason": RV3.TIMEOUT_REASON, "guarantee": "",
                      "detail": f"no verdict within {RV3.TIMEOUT} s", "lean": "n/a", "lean_detail": "",
                      "checks": []}
    except Stop:
        raise
    except Exception as ex:  # noqa: BLE001: the spec, not the scorer, is at fault; recorded, not repaired
        for n in names:
            res[n] = {"verdict": SPEC_ERROR, "guarantee": "", "detail": f"{type(ex).__name__}: {ex}",
                      "lean": "n/a", "lean_detail": "", "checks": []}
    return res


def pin_run(P: dict, pin: dict, job: dict) -> dict:
    """One reader's verdict file. As run_v3.pin_run (run_group, lean_status and the rows are copied from it and
    changed where the inputs differ): a group is one spec with the kinds its entries name."""
    root, reader = Path(job["root"]), job["reader"]
    readings, bundle = read_json(root, pin["readers"][reader]), read_json(root, pin["specs"][reader])
    rule = read_json(root, pin["carry_rule"])
    if sha_of(root, pin["carry_rule"]) != job["inputs"]["carry_rule"] or rule_errors(rule):
        raise Stop("the rule file is not the one the checks passed")
    K = pin_spec_keys(pin, job)
    validation = read_json(root, pin["validation"][reader])
    rep_path = root / pin["specs_repaired"][reader]
    repaired = json.loads(rep_path.read_text())["specs"] if rep_path.is_file() else {}
    kinds, lookup = kinds_of(bundle), table_at_pin(root, pin)
    first = {n: validate(P, K, n, bundle["specs"][n], ks) for n, ks in kinds.items()}
    if first != validation["specs"]:
        raise Stop("the validation file is not what the pin gives for the first-draft specs")
    # the spec that runs: the first draft if it is valid; else the repaired one if that is valid (the same
    # function); else none (spec-invalid). A spec with a validation error never reaches a check
    body = {n: bundle["specs"][n] for n in kinds if first[n] == OK}
    body.update({n: repaired[n] for n in repaired if validate(P, K, n, repaired[n], kinds[n]) == OK})
    scratch = Path(tempfile.mkdtemp(prefix="later-specs-"))

    V = {n: run_group(P, body, scratch, n, kinds[n]) for n in sorted(body) if kinds[n]}
    index = {(e["id"], e["claim"]): e for e in bundle["entries"]}
    claims, rows = [], []
    for it in readings["items"]:
        mine = []
        for i, c in enumerate(it.get("claims", [])):
            b = lookup(c)
            row = {"id": it["id"], "claim": i, "kind": b["kind"], "rule": b.get("rule"), "quantifier": c["quantifier"],
                   "polarity": c["polarity"]}
            e = index.get((it["id"], i))
            if e and "spec" in e:                    # what the spec writer recorded beside the relations
                row.update({CFL_WITH: e[CFL_WITH], "notes": e.get("notes", [])})
            if b["kind"] in MISSING:
                row.update(named=NO_KIND, why=b["why"])
            elif "reason" in e or e["spec"] not in body:
                row.update(named=NOT_STATED, reason=e.get("reason", "spec-invalid"), spec=e.get("spec"))
            else:
                g = V[e["spec"]].get(b["kind"]) or {"verdict": SPEC_ERROR, "detail": "the check gave no verdict for the kind"}
                # row B36 on `global` bounds: the kind decides the local principle; its REFUTED counts only if the
                # witness leaves [min u0, max u0] (reading_layer_b.global_bound_verdict), else UNKNOWN
                v, why = layer_b.global_bound_verdict(b, c, g["verdict"], g.get("checks", []))
                if why:
                    row["global_bound"] = why
                # `named`: the checker's verdict on the kind. `special`: the claim's verdict on the special case
                # (the two decisive words exchanged for a claim that denies the property). `printed` and
                # `sensitivity`: per field, the claim's verdict as printed, by the lookup; `rows` is what was used
                row.update(named=v, special=flip(rule, v) if c["polarity"] == "negative" else v, spec=e["spec"],
                           repaired=e["spec"] in repaired and first[e["spec"]] != OK, relations=e["relations"],
                           timeout=g.get("reason") == RV3.TIMEOUT_REASON, lean=g.get("lean", "n/a"),
                           **as_printed(rule, c, e, v, f"{it['id']} claim {i}"))
            mine.append(row)
        claims += mine
        ran = [x for x in mine if "special" in x]
        for f in FIELDS if ran else ():
            rows.append({"id": it["id"], "field": f, "claims": [x["claim"] for x in ran], "of_claims": len(mine),
                         "special": field_verdict([x["special"] for x in ran], len(ran)),
                         "printed": field_verdict([x["printed"][f] for x in ran], len(mine)),
                         "sensitivity": field_verdict([x["sensitivity"][f] for x in ran], len(mine)),
                         "timeout": any(x["timeout"] for x in ran)})
    th = [g["_theorems"] for g in V.values() if "_theorems" in g]
    return {"about": "Checker output for one reader's readings at the pin (run_later.py --run); scores are computed "
                     "from this file by run_later.py --render.",
            **header(P, pin, job), "timeout": RV3.TIMEOUT, "seed": RV3.SEED,
            "theorems": {"from_store": sum(t["from_store"] for t in th), "not_measured": sum(t["not_measured"] for t in th)},
            "specs": {"first_draft": len(first), "validation_errors": sum(v != OK for v in first.values()),
                      "repaired": sorted(n for n in repaired if n in body and first[n] != OK),
                      "invalid": sorted(n for n in kinds if n not in body),
                      "failed_at_run": sorted(n for n, g in V.items() if any(
                          isinstance(x, dict) and x.get("verdict") == SPEC_ERROR for x in g.values()))},
            "groups": V, "claims": claims, "fields": rows}


def subprocess_main(checker_root: Path, job_path: Path) -> None:
    job = json.loads(job_path.read_text())
    P = at_pin(checker_root, job["pin"])
    out = (pin_validate if job["mode"] == "validate" else pin_run)(P, job["pin"], job)
    Path(job["out"]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- orchestration (parent; no physverify import)

def at_the_pin(root: Path, pin: dict, pin_sha: str, jobs: list[tuple[str, str, Path]]) -> float:
    """Run the jobs (mode, reader, output path) in the isolated subprocess, the pin checked out in a throwaway
    worktree outside the repository (as run_v3.run_all and run_pin). Returns the seconds the subprocesses took."""
    import time
    scratch = Path(tempfile.mkdtemp(prefix="later-pin-"))
    wt, t = scratch / "checker", 0.0
    subprocess.run(["git", "worktree", "add", "--detach", str(wt), pin["checker_commit"]], cwd=ROOT, check=True,
                   capture_output=True)
    try:
        for mode, reader, out in jobs:
            job = scratch / f"job-{mode}-{reader}.json"
            job.write_text(json.dumps({"mode": mode, "reader": reader, "pin": pin, "root": str(root), "out": str(out),
                                       "pin_sha256": pin_sha, "inputs": input_hashes(root, pin, reader),
                                       "files_commit": files_commit(root, pin, reader)}))
            t0 = time.time()
            p = subprocess.run([sys.executable, "-S", str(Path(__file__).resolve()), "--pin-run", str(wt), "--job", str(job)],
                               env=RV3.clean_env(wt), cwd="/tmp", capture_output=True, text=True)
            t += time.time() - t0
            if p.returncode:
                raise Refusal(f"the run at the pin failed ({mode}, {reader}):\n{p.stderr.strip()[-2000:]}")
            if mode == "run":
                assert wt.resolve() in Path(json.loads(out.read_text())["physverify_file"]).parents
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=ROOT, capture_output=True)
        shutil.rmtree(scratch, ignore_errors=True)
    return t


def validate_specs(root: Path, set_dir: Path, reader: str, part: str | None = None) -> str:
    pin = load_pin(set_dir, part)
    got = checks(root, set_dir, pin, "validate", reader)
    if reader not in got["bundles"]:
        raise Refusal(f"no specs bundle for reader {reader}")
    at_the_pin(root, pin, got["pin_sha256"], [("validate", reader, root / pin["validation"][reader])])
    return pin["validation"][reader]


def run(root: Path, set_dir: Path, rerun: bool = False, part: str | None = None) -> float:
    pin = load_pin(set_dir, part)
    got = checks(root, set_dir, pin, "run")
    readers = [r for r in READERS if r in got["bundles"]]
    exists = [pin["verdicts"][r] for r in readers if (root / pin["verdicts"][r]).exists()]
    if rerun:
        if len(exists) != len(readers):
            raise Refusal("--rerun compares with the verdict files of the first run; there is none")
        tmp = Path(tempfile.mkdtemp(prefix="later-rerun-"))
        t = at_the_pin(root, pin, got["pin_sha256"], [("run", r, tmp / f"{r}.json") for r in readers])
        diff = [r for r in readers if _stable(tmp / f"{r}.json") != _stable(root / pin["verdicts"][r])]
        if diff:
            raise Refusal(f"the second run differs from the verdict file(s) of {diff}")
        return t
    if exists:
        raise Refusal(f"{exists[0]} exists: the set is run once (--rerun runs it again and compares)")
    t = at_the_pin(root, pin, got["pin_sha256"], [("run", r, root / pin["verdicts"][r]) for r in readers])
    (root / pin["results"]).write_text(render(root, set_dir, part=part))
    return t


def _stable(path: Path) -> dict:
    """A verdict file without the two paths of the throwaway checkout (they differ between runs)."""
    v = json.loads(path.read_text())
    return {k: x for k, x in v.items() if k not in ("checker_root", "physverify_file")}


# ---------------------------------------------------------------- scoring and the page (from the verdict files)

def score(expected: str, verdict: str | None) -> str:
    """Section 11 (g), Words. A field whose expected value is not TRUE or FALSE is not scored. A field decided as
    printed is a MATCH or a WRONG. A field whose spec failed at the run and one whose sensitivity lookup failed
    are counted on their own. Every other field is a GAP."""
    if expected not in ("TRUE", "FALSE"):
        return "UNSCORED"
    if verdict in (VERIFIED, REFUTED):
        return "MATCH" if (verdict == VERIFIED) == (expected == "TRUE") else "WRONG"
    return verdict if verdict in (SPEC_ERROR, LOOKUP_ERROR) else "GAP"


SCORES = ("MATCH", "WRONG", "GAP", SPEC_ERROR, LOOKUP_ERROR, "UNSCORED")


def tally(v: dict, exp: dict, which: str) -> dict:
    """The scores of one reader's verdict file, for `which` in printed / sensitivity / special: per item and
    field, and their counts. A field with no row (no spec of the item was run) has no verdict."""
    by = {(r["id"], r["field"]): r[which] for r in v["fields"]}
    sc = {(i, f): score(exp[i][f], by.get((i, f))) for i in exp for f in FIELDS}
    n = Counter(sc.values())
    return {"scores": sc, **{s: n[s] for s in SCORES}, "decided": n["MATCH"] + n["WRONG"],
            "stated": len({r["id"] for r in v["fields"]})}


def agreement(root: Path, pin: dict) -> dict:
    """The two readers' agreement as round 2 reported it: `compare` of benchmark/policy_dev/compare.py with no item
    excluded, and the secondary endpoint of score_round2.py (same layer-B entry). No bar (section 11 g)."""
    s2 = _load("score_round2_for_later", BENCH / "policy_dev" / "score_round2.py")
    r1, r2 = (root / pin["readers"][r] for r in READERS)
    policy = recorded_hashes(root, pin)[pin["policy"]]
    out = s2.cmp.compare(r1, r2, items_path=root / pin["view"], excluded=(), pinned=policy)
    a, b = (json.loads(p.read_text()) for p in (r1, r2))
    pairs = [(schema.item_form(x), schema.item_form(y)) for x, y in zip(a["items"], b["items"])]
    return {"compare": out, "secondary": s2.secondary(pairs, table_at_pin(root, pin)), "frac": s2.cmp._frac, "kappa": s2.cmp._kappa,
            "sec": s2._sec}


def writers(root: Path, pin: dict, rows: dict) -> dict:
    """How often the two spec writers record the same cfl value for the field WITH. Over the claims on which
    the two readers agree at layer A (the same form, the entry `compare` uses; within an item each claim of r1 is
    paired with the first unpaired claim of r2 of the same form): `agree` such pairs, `both` of them with a spec
    from both writers, `same` of those with the same value. `rows`: per reader, the claim rows of its verdict
    file. No bar."""
    a, b = (read_json(root, pin["readers"][r]) for r in READERS)
    by = {r: {(k["id"], k["claim"]): k[CFL_WITH] for k in rows[r] if CFL_WITH in k} for r in READERS}
    out = {"agree": 0, "both": 0, "same": 0}
    for x, y in zip(a["items"], b["items"]):
        left = list(enumerate(y.get("claims", [])))
        for i, c in enumerate(x.get("claims", [])):
            j = next((j for j, d in left if schema.form(d) == schema.form(c)), None)
            if j is None:
                continue
            left = [(n, d) for n, d in left if n != j]
            one, two = by["r1"].get((x["id"], i)), by["r2"].get((y["id"], j))
            out["agree"] += 1
            out["both"] += one is not None and two is not None
            out["same"] += one is not None and one == two
    return out


def compute(root: Path, set_dir: Path, part: str | None = None) -> dict:
    pin = load_pin(set_dir, part)
    its = {json.loads(r)["id"]: json.loads(r) for r in (root / pin["items"]).read_text().splitlines() if r.strip()}
    exp = RV3.expected_P(its)
    out = {"pin": pin, "readers": {}, "n": len(its),
           "scorable": sum(exp[i][f] in ("TRUE", "FALSE") for i in exp for f in FIELDS),
           "recorded": recorded_before_e(root, set_dir)}
    pin_sha = sha_of(root, str(pin_file(set_dir).relative_to(root)))
    for r in READERS:
        p = root / pin["verdicts"].get(r, "")
        if r not in pin["verdicts"] or not p.is_file():
            continue
        v = json.loads(p.read_text())
        if v["pin_sha256"] != pin_sha or v["inputs"] != input_hashes(root, pin, r):
            raise Refusal(f"{pin['verdicts'][r]} was not written from the pin file and the inputs that are here now")
        # the special-case column: scored only on the pages recorded before amendment (e); since (e), counted per
        # verdict and never scored against the key (`special_counts`)
        out["readers"][r] = {"v": v, **{w: tally(v, exp, w) for w in ("printed", "sensitivity")},
                             "special": tally(v, exp, "special") if out["recorded"] else special_counts(v)}
    if "r1" not in out["readers"]:
        raise Refusal("no verdict file of the primary reader")
    out["expected"] = exp
    out["agreement"] = agreement(root, pin)
    out["writers"] = writers(root, pin, {r: x["v"]["claims"] for r, x in out["readers"].items()}) \
        if len(out["readers"]) == 2 else None
    out["manifests"] = {r: {k: x for k, x in read_json(root, pin["readers"][r] + ".clean.json").items()
                            if k in MANIFEST_FIELDS} for r in READERS}
    kf = root / pin["known_false"] if pin["known_false"] else None
    out["known_false"] = sum(1 for r in kf.read_text().splitlines() if r.strip()) if kf and kf.is_file() else 0
    out["void"] = voided(root, pin)
    out["sensitivity"] = read_json(root, pin["carry_rule"])["sensitivity"]
    return out


def _endpoint(x: dict, scorable: int) -> str:
    return (f"{x['decided']} of {scorable} fields with an expected value TRUE or FALSE are decided as printed: "
            f"{x['MATCH']} match, {x['WRONG']} wrong")


def _rels(k: dict, f: str) -> str:
    r = k["relations"][f]
    return " ".join(f"{s}={r[s]}" + (f"/{r['spec_cfl']}" if s == "cfl" else "") for s in SLOTS)


def _by_writer(field: str) -> str:
    return " (cfl class: the spec writer's)" if field == WITH else ""


def _per_field(labels: dict, key: tuple, verdict) -> str:
    """A claim's special-case label: one, or one per field when the fields' narrowings differ."""
    got = [labels.get((*key, f), verdict) for f in FIELDS]
    return got[0] if len(set(got)) == 1 else "; ".join(f"{f}: {x}" for f, x in zip(FIELDS, got))


def render(root: Path, set_dir: Path, c: dict | None = None, part: str | None = None) -> str:
    """The results page: every number is read from the verdict files, the items file (expected values), the two
    readings files (agreement), their manifests, the known-false file and the `void` directory."""
    c = c or compute(root, set_dir, part)
    pin, R1 = c["pin"], c["readers"]["r1"]
    v1 = R1["v"]
    old = c.get("recorded", True)          # a page recorded before amendment (e): rendered as it was
    lab = {} if old else {r: special_labels(root, pin, r, x["v"]) for r, x in c["readers"].items()}

    def on_special(x: dict) -> str:
        return (f"fields decided on a special case: {x['special']['decided']}" if old else
                f"fields with a verdict on a special case (unscored, amendment (e)): {_special_words(x['special'])}")
    L = [f"# Later readings, set `{pin['set']}`: results", "", f"**{pin['label']}**", "",
         f"Generated by `benchmark/run_later.py --set {set_dir.relative_to(root)}{_part(part)} --run` (or `--render`) from the "
         "verdict files; do not edit by hand. The protocol is section 11 of `benchmark/READING_POLICY_PREREG.md`; "
         "the inputs, outputs and refusals of the runner are in `benchmark/LATER_RUNNER.md`. A checker verdict "
         f"passes to a claim as printed by a lookup in `{pin['carry_rule']}` (sha256 `{v1['inputs']['carry_rule']}`) "
         "and by nothing else.", "",
         "## Primary endpoint (reader r1)", "",
         f"**{_endpoint(R1['printed'], c['scorable'])}.** Items: {c['n']}; items stated (a spec of at least one "
         f"claim was run): {R1['printed']['stated']}; {on_special(R1)}.", ""]
    L += [f"The field `{WITH}`: its cfl class is not the blind reader's. The reader records the slot values of the "
          f"sentence alone; for this field the lookup takes the reader's scheme, params and data values and the cfl "
          f"value the spec writer recorded for the sentence and the hypotheses field read together (`{CFL_WITH}`). "
          "That is a second act of reading, by a session that is not the blind reader, and its agreement with a "
          "second such reading was not measured against a bar (the one count is under Agreement).", ""]
    L += ["One pre-declared sensitivity, beside the endpoint and never the endpoint ("
          + "; ".join(f"{s['slot']} `{s['value']}` given the class `{s['class']}`" for s in c["sensitivity"])
          + f"): {_endpoint(R1['sensitivity'], c['scorable'])}.", ""]
    if "r2" in c["readers"]:
        R2 = c["readers"]["r2"]
        L += [f"Reader r2, beside it and not the endpoint: {_endpoint(R2['printed'], c['scorable'])}; items stated: "
              f"{R2['printed']['stated']}; {on_special(R2)}.", ""]
    else:
        L += ["Reader r2 has no verdict file: section 11 (g) reports the same numbers for r2, and they are MISSING.", ""]
    L += ["Readings voided and replaced, per place: " + ", ".join(f"{r} {n}" for r, n in c["void"].items())
          + f". Known-false items, kept apart (not read, not scored): {c['known_false']}.", "", "## Rows", ""]
    rows = [[r + (" (PRIMARY)" if r == "r1" else " (not the endpoint)"), name, c["scorable"], x[w]["decided"],
             *(x[w][s] for s in SCORES)]
            for r, x in c["readers"].items()
            for w, name in (("printed", "as printed"), ("sensitivity", "as printed, the sensitivity"),
                            *((("special", "on a special case"),) if old else ()))]
    L += RV3._table(["reader", "scoring", "fields TRUE or FALSE", "decided", *SCORES], rows)
    if not old:
        L += ["", "On a special case (amendment (e), section 11): a verdict on a statement narrower than the sentence "
              "is not scored against the sentence's expected value; per reader, the number of fields per verdict: "
              + "; ".join(f"{r} {_special_words(x['special'])}" for r, x in c["readers"].items())
              + ". Each such verdict is printed with its narrowing ('<VERDICT> for <domain> only'), generated from the "
              "spec and the kind's `excludes` record."]
    wrong = [f"`{i}` {f}" for (i, f), s in R1["printed"]["scores"].items() if s == "WRONG"]
    L += ["", f"All {c['n']} items, two fields each. GAP: not decided. SPEC_ERROR: a spec that passed validation and "
          "failed when it was run; it is not repaired. LOOKUP_ERROR: the sensitivity lookup "
          "found no single admissible row. UNSCORED: the expected value is not TRUE or FALSE.", "",
          "WRONG fields of r1, not classed by the runner (checker or reading): " + (", ".join(wrong) or "none") + ".", ""]
    for r, x in c["readers"].items():
        v = x["v"]
        cl = v["claims"]
        ran = [k for k in cl if k["named"] not in (NO_KIND, NOT_STATED)]
        why = Counter(k["why"] for k in cl if k["named"] == NO_KIND)
        reasons = Counter(k["reason"] for k in cl if k["named"] == NOT_STATED)
        L += [f"## Claims of reader {r}", "",
              f"- claims: {len(cl)}; with a candidate kind (layer B): {sum(k['named'] != NO_KIND for k in cl)}; "
              f"run: {len(ran)}.",
              "- no kind, by layer-B miss: " + (", ".join(f"{k} {n}" for k, n in sorted(why.items())) or "none") + ".",
              "- no spec, by reason code: " + (", ".join(f"{k} {n}" for k, n in sorted(reasons.items())) or "none") + ".",
              f"- specs: {v['specs']['first_draft']} first drafts, {v['specs']['validation_errors']} with a validation error; "
              f"repaired in the one repair round: {len(v['specs']['repaired'])}; still invalid (never run): "
              f"{len(v['specs']['invalid'])}.",
              f"- specs that passed validation and failed at the run (SPEC_ERROR, no repair): {len(v['specs']['failed_at_run'])}; "
              f"claims they leave without a verdict: {sum(k['named'] == SPEC_ERROR for k in ran)}.",
              "- entries with a note of the spec writer: "
              + ", ".join(f"`{n}` {sum(n in k.get('notes', []) for k in cl)}" for n in WRITER_NOTES) + ".",
              f"- Lean (not run): theorems answered from the store {v['theorems']['from_store']}; not measured "
              f"(in no store, so no verdict is upgraded on them): {v['theorems']['not_measured']}.", ""]
        L += RV3._table(["id", "claim", "kind", "polarity", "spec", "checker",
                         "on the special case" + ("" if old else " (unscored)"),
                         f"cfl for {WITH} (the spec writer's)",
                         *(h for f in FIELDS for h in (f"relations, {f}", f"as printed, {f}" + _by_writer(f),
                                                       f"sensitivity, {f}" + _by_writer(f))), "Lean"],
                        [[f"`{k['id']}`", k["claim"], k["kind"], k["polarity"], f"`{k['spec']}`", k["named"],
                          k["special"] if old else _per_field(lab[r]["claims"], (k["id"], k["claim"]), k["special"]),
                          k[CFL_WITH],
                          *(y for f in FIELDS for y in (_rels(k, f), k["printed"][f], k["sensitivity"][f])), k["lean"]]
                         for k in ran])
        L += ["", f"### Stated fields of reader {r}", "",
              f"A row of the field `{WITH}` rests on the cfl value the spec writer recorded, not on the reader's.", ""]
        L += RV3._table(["id", "field", "expected", "claims run", "of claims",
                         "on a special case" + ("" if old else " (unscored)"), "as printed", "sensitivity", "score"],
                        [[f"`{a['id']}`", a["field"], c["expected"][a["id"]][a["field"]], ",".join(map(str, a["claims"])),
                          a["of_claims"], a["special"] if old else lab[r]["fields"][a["id"], a["field"]],
                          a["printed"], a["sensitivity"],
                          x["printed"]["scores"][a["id"], a["field"]]] for a in v["fields"]])
        L += [""]
    a = c["agreement"]
    cmp_, frac, kap = a["compare"], a["frac"], a["kappa"]
    L += ["## Agreement of the two readers (all items, no bar)", "",
          f"- form or reason code, same decision: {frac(cmp_['decision']['agreement'])}; kappa "
          f"{kap(cmp_['decision']['kappa'])}.",
          f"- same layer-B entry (the secondary endpoint of round 2): {a['sec'](a['secondary'])}.",
          f"- the two spec writers, the cfl value for the field `{WITH}`: " + (
              f"the same in {w['same']} of {w['both']} claims (the claims on which r1 and r2 agree at layer A, "
              f"{w['agree']}, and for which both writers gave a spec)." if (w := c["writers"]) else
              "MISSING (reader r2 has no verdict file)."), ""]
    for name, title in (("all", f"all {cmp_['n_items']} items"), ("S", "S, the items where at least one reader gave a form")):
        s = cmp_["sets"][name]
        L += [f"### {title}: {s['n']} items", "", "| | full form | closed part |", "|---|---|---|",
              f"| **whole form** | {frac(s['full']['full_form'])} | {frac(s['closed']['full_form'])} |"]
        L += [f"| `{f}` | {frac(s['full']['fields'][f])} | {frac(s['closed']['fields'][f])} |" for f in schema.FORM_FIELDS]
        L += [f"| kappa `{f}` | {kap(s['full']['kappa'][f])} | {kap(s['closed']['kappa'][f])} |" for f in ("property", "class_family")]
        L += [""]
    m = c["manifests"]
    L += ["## Sessions and pin", ""]
    L += RV3._table(["reader", "readings sha256", "prompt sha256", "files given, from main at", "model", "effort",
                     "tool calls", "naming a path outside the folder"],
                    [[r, f"`{m[r].get('output_sha256')}`", f"`{m[r].get('prompt_sha256')}`",
                      f"`{c['readers'][r]['v'].get('reader_files_commit')}`" if r in c["readers"] else "",
                      m[r].get("model"), m[r].get("effort"), m[r].get("tool_calls"),
                      m[r].get("tool_calls_naming_outside_paths")] for r in READERS])
    same = len({(m[r].get("model"), m[r].get("effort")) for r in READERS}) == 1
    L += ["", f"Same model and settings in both sessions: {'yes' if same else 'NO'}.", ""]
    L += RV3._table(["checker commit", "Lean toolchain", "Mathlib rev", "Lean store", "store key", "timeout", "seed"],
                    [[f"`{v1['checker_commit']}`", v1["lean_toolchain"], f"`{v1['mathlib_rev'][:12]}`", f"`{v1['lean_store']}`",
                      f"`{v1['lean_store_key']}`", v1["timeout"], json.dumps(v1["seed"])]])
    L += ["", f"The store is a carried store: {v1['lean_store_carried']}", "",
          "The checker ran from a throwaway `git worktree add --detach` checkout of the pin outside the repository, in "
          "a subprocess `python -S` with PYTHONPATH = <pin root>:<site-packages> and PYTHONHASHSEED=0, which asserted "
          "that `physverify` lies under the pin root, that HEAD there is the pin with no local changes, and that "
          "`measure_lean.lean_key(pin)` is the store's key. The order of the commits (pin, readings, specs, "
          "validation, repair, verdicts), the manifests and the acceptance of each reading were checked before the "
          "run (`run_later.py --check` repeats it)."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- amendments (a)-(d) of 2026-12-02 (scoring only)
# Section 11, the line of 2026-12-02 on the soundness amendments. Applied when a set is SCORED, from its verdict
# files, its bundles, its readings and its items file; nothing here runs a check, and nothing changes what a pin's
# run writes, so a recorded verdict file, page or --rerun stays as it is. `compute` and `render` (the pages of the
# runs before the amendment) do not apply them; `amended` does, and benchmark/later_readings/dev_p.py --amended
# reports it.
PRINTED_ROUNDING = "printed_rounding"
ROUNDING_NOT_DECIDABLE = "printed_rounding not decidable"
NOT_DECIDED = "NOT_DECIDED"
EXCLUDED_RANGE = "excluded-range-not-stated"      # the reason of an entry amendment (a) refuses (no repair here)
DECIMAL = re.compile(r"^[+-]?\d+\.(\d+)$")
ENCLOSURE = re.compile(r"^in \[([^,\s]+), ([^)\s]+)\)$")


def printed_places(value) -> int | None:
    """d, the digits after the point of a value written as a finite decimal (its text as the spec file has it);
    None for anything else (an integer, a fraction "a/b", a word): the rule of (b) does not apply to it."""
    m = DECIMAL.match(value.strip()) if isinstance(value, str) else None
    return len(m[1]) if m else None


def computed_value(checks: list) -> tuple[Fraction, Fraction] | None:
    """(lo, hi) of the value C a deciding check returns in its witness: an exact rational "a/b" (lo = hi) or an
    enclosure "in [lo, hi)". None when no deciding check returns one."""
    for ch in checks or []:
        c = (ch.get("witness") or {}).get("C") if isinstance(ch, dict) and isinstance(ch.get("witness"), dict) else None
        if not isinstance(c, (str, int)) or isinstance(c, bool):
            continue
        m = ENCLOSURE.match(c) if isinstance(c, str) else None
        try:
            return (Fraction(m[1]), Fraction(m[2])) if m else (Fraction(c), Fraction(c))
        except (ValueError, ZeroDivisionError):
            continue
    return None


def printed_rounding(kind: str, body, verdict: str, checks: list) -> str | None:
    """Amendment (b): the label of one claim row whose spec states `=` between the kind's computed value and a value
    written as a finite decimal with d digits (`body`: the spec as its file has it, numbers kept as their text).
    None: the rule does not apply (VERIFIED; no such `=`). PRINTED_ROUNDING: the computed value lies in the closed
    interval of half a unit in the last printed digit, at both ends of an enclosure. ROUNDING_NOT_DECIDABLE: no
    deciding check returns a computed value (the row stays as it is and is listed). "outside": as before."""
    cfg = (body.get("claims") or {}).get(kind) if isinstance(body, dict) else None
    if verdict == VERIFIED or not isinstance(cfg, dict) or "value" not in cfg or "other" in cfg \
            or cfg.get("relation", "=") != "=":
        return None
    d = printed_places(cfg["value"])
    if d is None:
        return None
    got = computed_value(checks)
    if got is None:
        return ROUNDING_NOT_DECIDABLE
    v, half = Fraction(cfg["value"].strip()), Fraction(1, 2 * 10 ** d)
    return PRINTED_ROUNDING if all(abs(x - v) <= half for x in got) else "outside"


def amended_field_verdict(verdicts: list[str], n_claims: int) -> str:
    """`field_verdict` with the label of (b): a REFUTED of another claim still refutes the field; otherwise a claim
    labelled printed_rounding labels the field (sentence-level), and it is not decided."""
    if LOOKUP_ERROR not in verdicts and REFUTED not in verdicts and PRINTED_ROUNDING in verdicts:
        return PRINTED_ROUNDING
    return field_verdict(verdicts, n_claims)


def _raw_specs(root: Path, rel: str) -> dict:
    """A bundle's (or a repair's) specs with every JSON number kept as its text, so a printed decimal keeps its d."""
    p = root / rel
    return json.loads(p.read_text(), parse_float=str, parse_int=str).get("specs", {}) if p.is_file() else {}


def sentences_of(root: Path, pin: dict) -> dict:
    """{item id: the item's source sentence} from the set's items file."""
    rows = [json.loads(r) for r in (root / pin["items"]).read_text().splitlines() if r.strip()]
    return {it["id"]: it.get("sentence") for it in rows}


def amended_reader(root: Path, pin: dict, r: str, v: dict, kinds: dict | None = None) -> dict:
    """One pipeline (reader r with its writer) under (a)-(c), from its verdict file `v`: the claim rows changed, the
    field rows recomputed. Returns {"claims", "fields": {(id, field): verdict}, "routing", "excluded", "rounding",
    "not_decidable"}. A field of an item with no claim run has no verdict (not decided)."""
    kinds = registry_kinds() if kinds is None else kinds
    sent, readings = sentences_of(root, pin), read_json(root, pin["readers"][r])
    claim_of = {(it["id"], i): c for it in readings["items"] for i, c in enumerate(it.get("claims", []))}
    bodies = _raw_specs(root, pin["specs"][r])
    repaired = _raw_specs(root, pin["specs_repaired"][r])
    out: dict = {"claims": [], "fields": {}, "special": {}, "routing": [], "excluded": [], "rounding": [],
                 "not_decidable": []}
    for c in v["claims"]:
        k, row = (c["id"], c["claim"]), dict(c)
        before, now = c["kind"], layer_b.lookup(claim_of[k], sent.get(c["id"]))
        if now["kind"] != before:                                      # (c): the only change of the table
            if not (now.get("why") == layer_b.SECOND_OPERATOR and c.get("rule") == layer_b.SECOND_OPERATOR_ROW):
                raise Refusal(f"{c['id']} claim {c['claim']}: layer B now gives {now['kind']}, not {before}, for a "
                              "reason other than amendment (c)")
            out["routing"].append({"id": c["id"], "claim": c["claim"], "from": f"{before} ({c.get('rule')})",
                                   "why": layer_b.SECOND_OPERATOR})
            row = {x: c[x] for x in ("id", "claim", "quantifier", "polarity")}
            row.update(kind=now["kind"], rule=None, named=NO_KIND, why=layer_b.SECOND_OPERATOR)
        elif "printed" in c and (kinds.get(c["kind"]) or {}).get("excludes") and any(
                c["relations"][f].get("spec_cfl") == EXCLUDED_SPEC_CFL or c["relations"][f].get("cfl") == EXCLUDED_CFL
                for f in FIELDS):                                      # (a): the validator refuses the entry
            out["excluded"].append({"id": c["id"], "claim": c["claim"], "kind": c["kind"], "spec": c["spec"],
                                    "was": dict(c["printed"])})
            row = {x: c[x] for x in ("id", "claim", "kind", "rule", "quantifier", "polarity", "spec")}
            row.update(named=NOT_STATED, reason=EXCLUDED_RANGE)
        elif "printed" in c:                                           # (b)
            body = (repaired if c.get("repaired") else bodies).get(c["spec"])
            checks_ = ((v["groups"].get(c["spec"]) or {}).get(c["kind"]) or {}).get("checks", [])
            label = printed_rounding(c["kind"], body, c["named"], checks_)
            if label == PRINTED_ROUNDING:
                lo, hi = computed_value(checks_)
                out["rounding"].append({"id": c["id"], "claim": c["claim"], "spec": c["spec"],
                                        "value": body["claims"][c["kind"]]["value"], "lo": lo, "hi": hi,
                                        "was": dict(c["printed"])})
                row["printed"] = {f: PRINTED_ROUNDING for f in FIELDS}
                row["special"] = PRINTED_ROUNDING        # (b) labels the claim row, so its special case too
            elif label == ROUNDING_NOT_DECIDABLE:
                out["not_decidable"].append({"id": c["id"], "claim": c["claim"], "spec": c["spec"],
                                             "verdict": c["named"]})
        out["claims"].append(row)
    by_item: dict = {}
    for row in out["claims"]:
        by_item.setdefault(row["id"], []).append(row)
    for i, rows in by_item.items():
        ran = [x for x in rows if "printed" in x]
        for f in FIELDS if ran else ():
            out["fields"][i, f] = amended_field_verdict([x["printed"][f] for x in ran], len(rows))
            # the special-case column of the pipeline under (a)-(c) (a refused or rerouted claim has none); it is
            # never scored (amendment (e)), only reported
            out["special"][i, f] = amended_field_verdict([x["special"] for x in ran], len(ran))
    return out


def amended(root: Path, set_dir: Path, part: str | None = None) -> dict:
    """A set scored under (a)-(d): each pipeline under (a)-(c) (`amended_reader`), then (d): a field is decided only
    if both pipelines decide it (VERIFIED or REFUTED) with the same verdict; else NOT_DECIDED, listed with both
    verdicts when either pipeline printed one. p = decided / all fields of the set; the endpoint = decided / fields
    whose expected value is TRUE or FALSE, as match and wrong."""
    c = compute(root, set_dir, part)
    if set(c["readers"]) != set(READERS):
        raise Refusal("amendment (d) needs the verdict files of both pipelines")
    pin, exp, kinds = c["pin"], c["expected"], registry_kinds()
    per = {r: amended_reader(root, pin, r, c["readers"][r]["v"], kinds) for r in READERS}
    fields, listed = {}, []
    for i in exp:
        for f in FIELDS:
            a, b = (per[r]["fields"].get((i, f)) for r in READERS)
            fields[i, f] = a if a == b and a in (VERIFIED, REFUTED) else NOT_DECIDED
            if fields[i, f] == NOT_DECIDED and (a in (VERIFIED, REFUTED) or b in (VERIFIED, REFUTED)):
                listed.append({"id": i, "field": f, "r1": a, "r2": b})
    decided = [k for k, x in fields.items() if x != NOT_DECIDED]
    sc = Counter(score(exp[i][f], fields[i, f]) for i, f in decided)
    special = {}
    for i in exp:
        for f in FIELDS:
            a, b = (per[r]["special"].get((i, f)) for r in READERS)
            special[i, f] = a if a == b and a in (VERIFIED, REFUTED) else NOT_DECIDED
    return {"pin": pin, "per": per, "fields": fields, "not_decided_listed": listed, "decided": len(decided),
            "all": len(exp) * len(FIELDS), "scorable": c["scorable"], "match": sc["MATCH"], "wrong": sc["WRONG"],
            "endpoint_decided": sc["MATCH"] + sc["WRONG"], "expected": exp, "special": special}


# ---------------------------------------------------------------- amendment (e) of 2026-12-02 (scoring only)
# Section 11, the line of 2026-12-02 on amendment (e): a verdict on a narrowed statement (the 'on a special case'
# column) is never scored against the answer key of the full sentence. (1) The column is UNSCORED in every endpoint,
# count and agreement table: it is reported only as the number of fields per verdict (`special_counts`). (2) Every
# special-case verdict is printed with its narrowing, '<VERDICT> for <domain> only', generated here from the spec
# and the kind's `excludes` record (`narrowing_domain`, `special_label`), never written by hand. The pages recorded
# before (e) (RECORDED_BEFORE_E) keep their rendering byte for byte; their re-rendering under (e) is
# benchmark/later_readings/RESULTS_special_unscored.md (benchmark/later_readings/special_unscored.py).
RECORDED_BEFORE_E = ("benchmark/later_readings/V4_PIN.md", "benchmark/later_readings/DEV_PIN.md")
NARROWING = ("narrowed", "incomparable")          # a slot relation by which the checked statement is narrower
NOT_DOMAIN = ("relation", "value", "other")       # keys of a spec's claim that state the claim, not its domain
EVERY = re.compile(r"^every\s+(.+?)\s*(\(.*\))?$", re.S)


def recorded_before_e(root: Path, set_dir: Path) -> bool:
    """True for a pin whose page scored the special-case column before amendment (e) (kept as recorded)."""
    try:
        return pin_file(set_dir).resolve().relative_to(root.resolve()).as_posix() in RECORDED_BEFORE_E
    except ValueError:
        return False


def excluded_complement(excludes: str) -> str:
    """The part of a kind's class its statement covers, from its `excludes` record 'every <X> (<why>)': 'non-<X>'.
    A record in another form is refused: the domain is generated, never written by hand."""
    m = EVERY.match(excludes.strip())
    if not m:
        raise ValueError(f"an `excludes` record not of the form 'every <X> (...)': {excludes!r}")
    return f"non-{m[1]}"


def spec_domain(kind: str, body) -> list[str]:
    """What the spec states about the domain of its checked statement, from the kind's entry of its `claims`: every
    condition as written, every other key as `key = value` (a list of words as `key: a, b`), and a key whose value
    is a structure (a coefficient table) as 'key as the spec gives it'. The claim itself (`relation`, `value`,
    `other`) is not part of the domain, nor a key that only names its own variable (`"Q": "Q"`). The entry is the
    kind's own, or the one entry of a spec whose check has another name than the kind (`ssp_class`)."""
    claims = (body.get("claims") or {}) if isinstance(body, dict) else {}
    cfg = claims.get(kind) if kind in claims else next(iter(claims.values())) if len(claims) == 1 else None
    out = []
    for k, x in (cfg.items() if isinstance(cfg, dict) else ()):
        if k in NOT_DOMAIN or x == k:
            continue
        if k == "conditions" and isinstance(x, list):
            out += [str(c) for c in x]
        elif isinstance(x, (str, int, float)) and not isinstance(x, bool):
            out.append(f"{k} = {x}")
        elif isinstance(x, list) and all(isinstance(y, str) for y in x):
            out.append(f"{k} [{', '.join(x)}]")
        else:
            out.append(f"{k} as the spec gives it")
    return out


def narrowing_domain(kind: str, rel: dict | None, body, kinds: dict) -> str | None:
    """The domain of the statement a spec checks, when it is narrower than the sentence; None when it is not.
    Narrower: the kind records an exclusion (`excludes`), or a slot of the field's relations is `narrowed` or
    `incomparable` (on the cfl slot this is the case of spec_cfl `range` that (a) asks for). The domain: the
    complement of the exclusion, then, where a relation narrows, the spec's stated range (`spec_domain`)."""
    ex = (kinds.get(kind) or {}).get("excludes")
    slots = [s for s in SLOTS if (rel or {}).get(s) in NARROWING]
    if not ex and not slots:
        return None
    parts = [excluded_complement(ex)] if ex else []
    if slots:
        stated = spec_domain(kind, body)
        parts += stated if stated or parts else [f"the statement the spec checks ({', '.join(slots)} narrowed)"]
    return ", ".join(parts)


def special_label(verdict: str, domain: str | None) -> str:
    """(2): '<VERDICT> for <domain> only'; the verdict alone when the statement is not narrowed or not decided."""
    return f"{verdict} for {domain} only" if domain and verdict in (VERIFIED, REFUTED) else verdict


def special_labels(root: Path, pin: dict, r: str, v: dict, kinds: dict | None = None) -> dict:
    """Per claim row with a special-case verdict and per field, and per field row of the verdict file: the label of
    (2). {"claims": {(id, claim, field): label}, "fields": {(id, field): label}}. A field's label joins the domains
    of the claims its verdict rests on (all its claims for VERIFIED, the refuting ones for REFUTED)."""
    kinds = registry_kinds() if kinds is None else kinds
    bodies, repaired = _raw_specs(root, pin["specs"][r]), _raw_specs(root, pin["specs_repaired"][r])
    dom, out = {}, {"claims": {}, "fields": {}}
    for c in v["claims"]:
        if "special" not in c:
            continue
        body = (repaired if c.get("repaired") else bodies).get(c["spec"])
        for f in FIELDS:
            dom[c["id"], c["claim"], f] = narrowing_domain(c["kind"], c["relations"][f], body, kinds)
            out["claims"][c["id"], c["claim"], f] = special_label(c["special"], dom[c["id"], c["claim"], f])
    by = {(c["id"], c["claim"]): c for c in v["claims"]}
    for row in v["fields"]:
        s = row["special"]
        rest = [k for k in row["claims"] if s == VERIFIED or by[row["id"], k]["special"] == s]
        ds = list(dict.fromkeys(d for k in rest if (d := dom.get((row["id"], k, row["field"])))))
        out["fields"][row["id"], row["field"]] = special_label(s, " and ".join(ds))
    return out


def special_counts(v: dict) -> dict:
    """(1): the special-case column of one verdict file, descriptively: the number of field rows per verdict, and
    `decided` (VERIFIED or REFUTED). No expected value is read."""
    n = Counter(row["special"] for row in v["fields"])
    return {"verdicts": dict(sorted(n.items())), "decided": n[VERIFIED] + n[REFUTED]}


def _special_words(x: dict) -> str:
    return ", ".join(f"{k} {n}" for k, n in x["verdicts"].items()) or "none"


def main(argv: list[str]) -> int:
    if "--pin-run" in argv:
        subprocess_main(Path(argv[argv.index("--pin-run") + 1]), Path(argv[argv.index("--job") + 1]))
        return 0
    if "--spec-keys" in argv:
        path = BENCH / "later_readings" / "spec_keys.json"
        try:
            text = spec_keys_text()
        except Refusal as err:
            print(f"REFUSED:\n{err}")
            return 2
        if "--write" in argv:
            path.write_text(text)
        same = path.is_file() and path.read_text() == text
        print(f"{path.relative_to(ROOT)}: " + (f"sha256 {sha256(text.encode())}" if same else
                                              "NOT what the two documents give (run with --write)"))
        return 0 if same else 1
    if "--validate-specs" in argv and "--set" not in argv:
        i = argv.index("--validate-specs") + 1
        if i >= len(argv) or not Path(argv[i]).is_file():
            print(__doc__)
            return 2
        try:
            errs = exclusion_errors(json.loads(Path(argv[i]).read_text()))
        except ValueError as ex:
            print(f"REFUSED:\n{argv[i]} is not JSON ({ex})")
            return 2
        print("REFUSED:\n" + "\n".join(errs) if errs else f"{argv[i]}: no entry states a kind's excluded cases")
        return 2 if errs else 0
    if "--set" not in argv:
        print(__doc__)
        return 2
    set_dir = Path(argv[argv.index("--set") + 1]).resolve()
    root = Path(git(set_dir if set_dir.is_dir() else set_dir.parent, "rev-parse", "--show-toplevel"))
    part = argv[argv.index("--part") + 1] if "--part" in argv else None     # one set of DEV_PIN.md: v3 or v4
    try:
        if "--check" in argv:
            got = checks(root, set_dir, load_pin(set_dir, part), "check")
            print("the order and manifest checks pass")
            for note in got["notes"]:
                print(f"NOT SCORABLE YET: {note}")
            if nothing := no_kind(root, load_pin(set_dir, part)):
                print(nothing)
        elif any(a in argv for a in ("--validate-specs", "--run", "--rerun", "--render")) and \
                (nothing := no_kind(root, load_pin(set_dir, part))):
            if any(a in argv for a in ("--validate-specs", "--run", "--rerun")):
                raise Refusal(nothing)
            pin = load_pin(set_dir, part)
            checks(root, set_dir, pin, "check")
            (root / pin["results"]).write_text(no_kind_page(root, set_dir, pin, nothing))
            print(f"{nothing}\nwrote {pin['results']}")
        elif "--validate-specs" in argv:
            reader = argv[argv.index("--reader") + 1] if "--reader" in argv else "r1"
            print(f"wrote {validate_specs(root, set_dir, reader, part)}; commit it before a repair or a run")
        elif "--run" in argv or "--rerun" in argv:
            t = run(root, set_dir, rerun="--rerun" in argv, part=part)
            print(f"ran at the pin in {t:.1f} s" + ("; the second run gives the same verdict files" if "--rerun" in argv else ""))
        elif "--render" in argv:
            pin = load_pin(set_dir, part)
            checks(root, set_dir, pin, "render")
            (root / pin["results"]).write_text(render(root, set_dir, part=part))
        else:
            print(__doc__)
            return 2
    except Refusal as err:
        print(f"REFUSED:\n{err}")
        return 2
    return 0


# Below `main` (placed so on 2026-12-01, when tools/spec_answer.py cited lines of this file; since 2026-12-02 it
# cites functions by name).
def no_kind(root: Path, pin: dict) -> str | None:
    """The record of a set in which layer B gives no claim of either reading a candidate kind (set 3, the re-read:
    section 11, the line of 2026-12-01 on it), or None. Such a set has no spec to write and no specs bundle, and
    nothing of it is scored: `--check` prints this after its checks, validation and the run are refused with it,
    and `--render` writes it as the set's results page (`no_kind_page`), so that the set is never reported as zero
    fields decided, nor refused only for want of a bundle. The page is the record that a later set may have to
    come after (`after_record`). None also when a readings file is missing or unreadable (the checks say so)."""
    n = {}
    for r in READERS:
        try:
            got = candidates(read_json(root, pin["readers"][r]), table_at_pin(root, pin))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return None
        if any(entry["kind"] not in MISSING for entry in got.values()):
            return None
        n[r] = len(got)
    return (f"NO KIND FOR ANY CLAIM; NOTHING SCORED: layer B gives none of the {n['r1']} claims of reader r1 and "
            f"none of the {n['r2']} claims of reader r2 a candidate kind, so no spec writer is run, no specs bundle "
            "exists and no field of the set is scored (not zero fields decided: no field is stated)")


def no_kind_page(root: Path, set_dir: Path, pin: dict, nothing: str) -> str:
    """The results page of a set for which `no_kind` gives its sentence: that sentence, the layer-B misses of each
    reading, and the agreement of the two readers (as `render` gives it). No endpoint, no verdict, no score."""
    rows = []
    for r in READERS:
        got = candidates(read_json(root, pin["readers"][r]), table_at_pin(root, pin))
        why = Counter(e["why"] for e in got.values())
        rows.append([r, f"`{sha_of(root, pin['readers'][r])}`", len(got), sum(e["kind"] == layer_b.CLASS_MISSING
                                                                             for e in got.values()),
                     *(why[w] for w in ("existential_scheme", "direction", "no_row"))])
    a = agreement(root, pin)
    cmp_ = a["compare"]
    L = [f"# Later readings, set `{pin['set']}`: results", "", f"**{pin['label']}**", "",
         f"Generated by `benchmark/run_later.py --set {set_dir.relative_to(root)} --render` from the two readings "
         "files and layer B (`benchmark/reading_layer_b.py`); do not edit by hand. The protocol is section 11 of "
         "`benchmark/READING_POLICY_PREREG.md`; the pin file has sha256 "
         f"`{sha_of(root, str(pin_file(set_dir).relative_to(root)))}`.", "",
         f"**{nothing}.**", "",
         "No spec writer was run, so no specs bundle, validation file or verdict file exists, no checker ran on this "
         "set and no field has a verdict. There is no primary endpoint for this set: it is not a result of zero "
         "fields decided.", "", "## Layer B, per reader", ""]
    L += RV3._table(["reader", "readings sha256", "claims", "of them scope class",
                     "no kind: existential scheme", "no kind: direction", "no kind: no row"], rows)
    L += ["", "## Agreement of the two readers (all items, no bar)", "",
          f"- form or reason code, same decision: {a['frac'](cmp_['decision']['agreement'])}; kappa "
          f"{a['kappa'](cmp_['decision']['kappa'])}.",
          f"- same layer-B entry (the secondary endpoint of round 2): {a['sec'](a['secondary'])}."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- the development pin (DEV_PIN.md)
# A pin for the development rerun of sets 3 and 4 (section 11, the line of 2026-12-02 on it): one file for both sets.
# Its block holds the fields both sets share and `sets`, {"v3": {...}, "v4": {...}}, the fields of each; `--part`
# names the set. `dev: true` marks it. The readings (layer A) are the frozen ones of each set, so they come BEFORE
# the pin, and the fresh writers' bundles after it. The writers are given `layer_b`, per reader the layer-B file
# recomputed at the pin; every file the rerun writes, and that file, has DEV_MARK in its name, so nothing of the
# records of sets 3 and 4 is read as an output, overwritten or re-used.
DEV_MARK = "_dev_"
DEV_OUTPUTS = ("layer_b", "specs", "specs_repaired", "validation", "verdicts")


def _part(part: str | None) -> str:
    return f" --part {part}" if part else ""


def pick_part(path: Path, pin: dict, part: str | None) -> dict:
    """The pin of one set: the file's block itself, or, for a pin of several sets (a key `sets`), the shared fields
    with those of the set `part`. A development pin must name only `_dev_` outputs and a layer-B file per reader."""
    if "sets" not in pin:
        if part is not None:
            raise Refusal(f"{path}: --part is for a pin file of several sets (a key `sets`); this one has one set")
        return pin
    if part not in pin["sets"]:
        raise Refusal(f"{path}: name the set with --part, one of {sorted(pin['sets'])}")
    pin = {**{k: v for k, v in pin.items() if k != "sets"}, **pin["sets"][part]}
    if pin.get("dev"):
        bad = [f"{k} {r}: {p}" for k in DEV_OUTPUTS for r, p in sorted(pin.get(k, {}).items())
               if DEV_MARK not in Path(p).name]
        bad += [f"results: {pin.get('results')}"] if DEV_MARK not in Path(pin.get("results", "")).name else []
        bad += [f"layer_b: no file for {r}" for r in READERS if r not in pin.get("layer_b", {})]
        if bad:
            raise Refusal(f"{path} ({part}): a development pin reads and writes only files of its own, named with "
                          f"`{DEV_MARK}`: " + "; ".join(bad))
    return pin


LAYER_B_FILE = "benchmark/reading_layer_b.py"
_LAYER_B_AT: dict = {}


def layer_b_at(root: Path, commit: str):
    """benchmark/reading_layer_b.py as it is at `commit` (loaded from the history; its sha256 as `SHA256`), or None
    when the commit or the file is not there. A pin reads its own table, not the tree's (section 11, the line of
    2026-12-02 on the files of the amendments)."""
    if commit not in _LAYER_B_AT:
        got = subprocess.run(["git", "show", f"{commit}:{LAYER_B_FILE}"], cwd=root, capture_output=True)
        mod = None
        if got.returncode == 0:
            d = Path(tempfile.mkdtemp(prefix="layer-b-at-"))
            (d / "reading_layer_b.py").write_bytes(got.stdout)
            mod = _load(f"reading_layer_b_at_{commit[:12]}", d / "reading_layer_b.py")
            mod.SHA256 = sha256(got.stdout)
            shutil.rmtree(d, ignore_errors=True)
        _LAYER_B_AT[commit] = mod
    return _LAYER_B_AT[commit]


def dev_reader_errors(root: Path, pin: dict, r: str, radd: str | None, pin_commit: str) -> list[str]:
    """A reader of a development pin: its frozen readings file was committed before the pin, and its layer-B file
    (`layer_b`) was committed no later than the pin, unchanged since, and is exactly the readings file with the
    layer-B entry of the pin's table on every claim (`reading_layer_b.apply` of the file at the pin's checker
    commit, at the sha256 the pin file records for it; until 2026-12-02 the tree's file, which was that file). An
    older layer-B file, made with other rows or another registry, is refused by name and by content."""
    errs = []
    if radd and not before(root, radd, pin_commit):
        errs.append(f"reader {r}: a development pin re-uses the frozen readings file {pin['readers'][r]}, which must "
                    "be committed before the pin")
    rel = pin["layer_b"][r]
    ladd = delivered(root, rel, f"reader {r}: the layer-B file", errs)
    if ladd and ladd != pin_commit and not before(root, ladd, pin_commit):
        errs.append(f"reader {r}: the layer-B file {rel} was not committed before the development pin or with it")
    table = layer_b_at(root, pin["checker_commit"])
    want = (pin.get("sha256") or {}).get(LAYER_B_FILE)
    if table is None or (want and table.SHA256 != want):
        errs.append(f"reader {r}: {LAYER_B_FILE} at the pin's checker commit {pin['checker_commit'][:12]} is not in "
                    "the history, or is not the file the pin file records")
        return errs
    try:
        same = read_json(root, rel) == table.apply(read_json(root, pin["readers"][r]))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        same = False
    if not same:
        errs.append(f"reader {r}: the layer-B file {rel} is not the readings file with the layer-B entries of "
                    f"{LAYER_B_FILE} at the pin's checker commit")
    return errs


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

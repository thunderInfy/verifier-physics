"""Usage:
    uv run python benchmark/run_later.py --set PIN --check                    # the order and manifest checks only
    uv run python benchmark/run_later.py --set PIN --validate-specs [--reader r1]   # parse-only, at the pin
    uv run python benchmark/run_later.py --set PIN --run                      # checker at the pin, verdict files, page
    uv run python benchmark/run_later.py --set PIN --rerun                    # run again, compare bytes, write nothing
    uv run python benchmark/run_later.py --set PIN --render                   # the results page from the verdict files

The scorer of the later readings (benchmark/READING_POLICY_PREREG.md, section 11): one runner for the re-read of
outside set 3 (`--set benchmark/later_readings/REREAD_PIN.md`) and for outside set 4 (`--set
benchmark/later_readings/V4_PIN.md`). PIN is the set's pin file (or a directory that holds exactly one). Everything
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

PIN_NAMES = ("REREAD_PIN.md", "V4_PIN.md", "LATER_PIN.json")
PIN_KEYS = ("set", "label", "checker_commit", "lean_toolchain", "mathlib_rev", "lean_store", "lean_store_key",
            "lean_store_carried", "items", "view", "policy", "known_false", "readers", "primary", "reader_files",
            "reader_brief", "frozen_files", "accept", "carry_rule", "hashes_in", "void", "specs", "specs_repaired",
            "validation", "verdicts", "results")
# every field of a session's manifest (`<file>.clean.json`) the runner reads. The first is required of every
# manifest, the next two of a reader's; `brief_sha256` is checked when it is there; the rest is only printed
MANIFEST_FIELDS = ("output_sha256", "files", "prompt_sha256", "brief_sha256", "model", "effort", "tool_calls",
                   "tool_calls_naming_outside_paths")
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
NOT_PASSED = "NOT_REFUTED"        # as printed: a decisive verdict that not every slot's row lets pass
UNDECIDED = "UNDECIDED"           # a field: neither refuted nor verified by all of the item's claims
NOT_RULED = "NOT_RULED"           # a field the runner does not score: see UNRULED
LOOKUP_ERROR = "LOOKUP_ERROR"     # the sensitivity lookup only: no single admissible row (the main lookup refuses)
# OPEN, not ours to settle. A claim's four slot values are what the reader recorded from the SENTENCE (the policy,
# section 1 and rules 1.3 and 3.2: a condition that only the item's hypotheses field lists is not recorded, and no
# tag says where a condition came from). So the record does not give the slot values of
#   - `with_hypotheses`, when the item's hypotheses field is not empty (its conditions may change a slot);
#   - `alone`, when the claim carries `context_hypotheses` (the sentence imports conditions nobody recorded).
# In these cases the field gets NOT_RULED, never a verdict. When the protocol's owners rule, this tuple changes.
UNRULED = (("with_hypotheses", "hypotheses_field"), ("alone", "context_hypotheses"))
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


def load_pin(set_dir: Path) -> dict:
    text = pin_file(set_dir).read_text()
    if pin_file(set_dir).suffix == ".md":
        m = re.search(r"^```json\n(.*?)^```", text, re.M | re.S)
        if not m:
            raise Refusal(f"{pin_file(set_dir)}: no ```json block")
        text = m[1]
    pin = json.loads(text)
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


def candidates(readings: dict) -> dict:
    """{(item id, claim index): layer-B entry} for every claim of the file."""
    return {(it["id"], i): layer_b.lookup(c) for it in readings["items"] for i, c in enumerate(it.get("claims", []))}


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


def unruled(field: str, claim: dict, has_hypotheses: bool) -> str | None:
    """The case of UNRULED that keeps this field of this claim from being scored, or None."""
    case = {"hypotheses_field": has_hypotheses, "context_hypotheses": "context_hypotheses" in claim["hypotheses"]}
    return next((c for f, c in UNRULED if f == field and case[c]), None)


def as_printed(rule: dict, claim: dict, relations: dict, verdict: str, has_hypotheses: bool, where: str) -> dict:
    """What the verdict file keeps of one claim whose spec ran: per field the verdict as printed (`printed`) and
    in the sensitivity run (`sensitivity`), the rows used, and the fields that are not scored (`not_ruled`). A
    failed lookup stops the run for `printed`; in the sensitivity run it is recorded as LOOKUP_ERROR."""
    out: dict = {"printed": {}, "sensitivity": {}, "rows": {"printed": {}, "sensitivity": {}}, "not_ruled": {}}
    for f in FIELDS:
        case = unruled(f, claim, has_hypotheses)
        if case:
            out["not_ruled"][f] = case
        for name in ("printed", "sensitivity"):
            if case:
                out[name][f] = NOT_RULED
                continue
            try:
                out[name][f], out["rows"][name][f] = carry(rule, claim, relations[f], verdict, name == "sensitivity")
            except RuleError as ex:
                if name == "printed":
                    raise Stop(f"{where}, field {f}: {ex}")
                out[name][f], out["rows"][name][f] = LOOKUP_ERROR, {"error": str(ex)}
    return out


def rule_input_errors(rule: dict, bundle: dict, readings: dict) -> list[str]:
    """Every entry with a spec, looked up for both fields and both decisive verdicts BEFORE any checker runs: a
    missing row, a double row and a row marked as an input error are found here, with the item id. So is a spec
    for a claim whose direction the rule file does not score."""
    claims = {(it["id"], i): c for it in readings["items"] for i, c in enumerate(it.get("claims", []))}
    errs = []
    for e in (x for x in bundle["entries"] if "spec" in x):
        c, where = claims[e["id"], e["claim"]], f"{e['id']} claim {e['claim']}"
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
                    carry(rule, c, e["relations"][f], v)
                except RuleError as ex:
                    errs.append(f"{where}, field {f}: {ex}")
    return list(dict.fromkeys(errs))


def field_verdict(verdicts: list[str], n_claims: int) -> str:
    """The verdict of one field of an item from those of its claims that were run (`n_claims`: all its claims).
    Conjunction: refuted if one claim is; verified only if EVERY claim of the item is (a claim with a reason code
    or without a kind was not run, and blocks it). A claim the runner does not score leaves the field unscored."""
    for v in (NOT_RULED, LOOKUP_ERROR, REFUTED):
        if v in verdicts:
            return v
    if len(verdicts) == n_claims and all(v == VERIFIED for v in verdicts):
        return VERIFIED
    return SPEC_ERROR if SPEC_ERROR in verdicts else UNDECIDED


# ---------------------------------------------------------------- the specs bundle (no physverify)

def bundle_errors(bundle, readings: dict, reader: str, readings_sha: str) -> list[str]:
    """Structural errors of a specs bundle against the readings it was written for: every claim with a candidate
    kind has exactly one entry (a spec or a reason code), and nothing else has one."""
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
    cand = {k: b for k, b in candidates(readings).items() if b["kind"] not in MISSING}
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
            if set(e) != {"id", "claim", "kind", "spec", "relations"}:
                errs.append(f"{where}: an entry with a spec has the keys id, claim, kind, spec, relations and no other")
            rels = e.get("relations")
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


def repair_errors(repaired, bundle: dict, bundle_sha: str, validation: dict, validation_sha: str) -> list[str]:
    """The one repair round: a repaired spec may replace only a spec whose first draft has a parse error in the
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
            errs.append(f"repaired spec {name!r}: its first draft parsed; only a spec with a parse error may be repaired")
        if not isinstance(body, dict):
            errs.append(f"repaired spec {name!r} must be an object")
    return errs


# ---------------------------------------------------------------- the order and manifest checks (refusals)

def manifest_errors(root: Path, rel: str, what: str, files: dict | None = None, brief: str | None = None) -> list[str]:
    """The `<file>.clean.json` manifest of a sealed session: it is there, committed in the commit that added the
    file, and the sha256 it records for the session's output is the file's. For a reader's (`files`, {path:
    sha256}, and `brief`, the sha256 of the brief): the files it lists as given to the session are exactly those,
    with those hashes; it records `prompt_sha256`; its `brief_sha256` is the brief's, or, when the manifest has
    no such field, its `prompt_sha256` is. Only the fields of MANIFEST_FIELDS are read."""
    man = root / (rel + ".clean.json")
    if not man.is_file() or at_head(root, rel + ".clean.json") is None:
        return [f"{what} {rel} has no committed manifest {rel}.clean.json"]
    try:
        m = {k: v for k, v in json.loads(man.read_text()).items() if k in MANIFEST_FIELDS}
        given = {f["path"].removeprefix("/work/"): f["sha256"] for f in m.get("files", [])}
    except (ValueError, KeyError, TypeError, AttributeError) as ex:
        return [f"{rel}.clean.json cannot be read as a manifest ({type(ex).__name__})"]
    errs = []
    if added(root, rel + ".clean.json") != added(root, rel):
        errs.append(f"{what} {rel}: its manifest was not committed in the same commit")
    if m.get("output_sha256") != sha_of(root, rel):
        errs.append(f"{what} {rel}: its sha256 is not the one its manifest records")
    if files is not None:
        if set(given) != set(files):
            errs.append(f"{what} {rel}: the session was given {sorted(given)}, the allowed list is {sorted(files)}")
        errs += [f"{what} {rel}: the session's copy of {p} does not have the recorded sha256"
                 for p in sorted(set(given) & set(files)) if given[p] != files[p]]
        if not isinstance(m.get("prompt_sha256"), str):
            errs.append(f"{what} {rel}: its manifest records no prompt_sha256")
        elif "brief_sha256" in m and m["brief_sha256"] != brief:
            errs.append(f"{what} {rel}: brief_sha256 of its manifest is not the recorded sha256 of the brief")
        elif "brief_sha256" not in m and m["prompt_sha256"] != brief:
            errs.append(f"{what} {rel}: the session's prompt does not have the recorded sha256 of the brief "
                        "(and the manifest has no brief_sha256)")
    return errs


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
    # the rule file: without it the order checks and the parse-only validation still work; nothing is scored
    try:
        out["rule"] = load_rule(root, pin, rec)
    except Refusal as no_rule:
        if stage in ("run", "render"):
            raise
        out["notes"].append(str(no_rule))
    accept = _load("accept_for_later", root / pin["accept"])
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
        if radd[r] and not before(root, pin_commit, radd[r]):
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
        errs += [f"{what} {rel} was not committed before the verdict files of the set" for c in vadd if not before(root, sadd, c)][:1]
        errs += manifest_errors(root, rel, what)
        try:
            bundle = read_json(root, rel)
        except ValueError as ex:
            errs.append(f"{what} {rel} is not JSON ({ex})")
            continue
        b = bundle_errors(bundle, out["readings"][r], r, sha_of(root, pin["readers"][r]))
        if not b and out["rule"]:
            b = rule_input_errors(out["rule"], bundle, out["readings"][r])
        errs += [f"{what}: {m}" for m in b]
        if b:
            continue
        out["bundles"][r] = bundle
        vrel, rrel = pin["validation"][r], pin["specs_repaired"][r]
        has_val, has_rep = at_head(root, vrel) is not None, (root / rrel).is_file() or at_head(root, rrel) is not None
        if st == "validate":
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
            "specs_repaired": pin["specs_repaired"][reader], "view": pin["view"], "carry_rule": pin["carry_rule"]}
    return {k: (sha_of(root, v) if (root / v).is_file() else None) for k, v in rels.items()}


# ---------------------------------------------------------------- at the pin (the subprocess)

def parse_error(P: dict, body, kinds: list[str]) -> str:
    """Parse-only validation of one spec with the pin's own readers: `ok` or the first error. No check runs.
    The pin has no entry that reads a spec and its expressions and stops (schemes.check validates the claim names
    and then runs; schemes.expressions skips what does not parse), so this is the closest thing: the claim kinds
    must exist at the pin; a scheme spec has pde.flux, scheme.numerical_flux and scheme.update parsed by the pin's
    expr.parse and its params read as fractions; a reconstruction spec has exactly one claim, of the entry's kind,
    read by the pin's reconstruction.parse_claim and parse_reconstruction when it is an order claim."""
    from fractions import Fraction
    try:
        if not isinstance(body, dict):
            return "error: the spec is not an object"
        unknown = [k for k in kinds if k not in P["C"].CLAIMS and k not in P["reconstruction"].CLAIMS]
        if unknown:
            return f"error: claim kind {unknown[0]} does not exist at this pin"
        if any(k in P["reconstruction"].CLAIMS for k in kinds):
            cl = body.get("claims")
            if len(kinds) != 1 or not isinstance(body.get("reconstruction"), dict) or not isinstance(cl, list) \
                    or len(cl) != 1 or not isinstance(cl[0], dict) or cl[0].get("claim") != kinds[0]:
                return ("error: a reconstruction spec has a `reconstruction` object and `claims` with exactly one "
                        "claim, of the entry's kind, and serves one kind")
            if kinds[0] == "reconstruction_order_p":
                P["reconstruction"].parse_reconstruction(body["reconstruction"])
                P["reconstruction"].parse_claim(cl[0])
            return OK
        for k, v in body.get("params", {}).items():
            Fraction(v)
        for block, key in (("pde", "flux"), ("scheme", "numerical_flux"), ("scheme", "update")):
            text = body.get(block, {}).get(key) if isinstance(body.get(block, {}), dict) else None
            if block in body and not isinstance(body[block], dict):
                return f"error: {block} is not an object"
            if text is not None:
                if not isinstance(text, str):
                    return f"error: {block}.{key} is not a string"
                P["expr"].parse(text)
        if not isinstance(body.get("claims", {}), dict):
            return "error: claims is not an object"
        return OK
    except Exception as ex:  # noqa: BLE001: the spec is at fault; the error string is what a repair session is given
        return f"error: {type(ex).__name__}: {ex}"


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
    assert ck == layer_b.CLAIMKINDS_SHA256, "physverify/claimkinds.py at the pin is not the file layer B was checked against"
    return {"root": root, "head": head, "mod": mod, "ML": ML, "store": store, "expr": expr,
            "reconstruction": reconstruction, "reconstruction_lean": reconstruction_lean, "schemes": schemes,
            "bench": bench, "C": C, "lean_cert": lean_cert}


def header(P: dict, pin: dict, job: dict) -> dict:
    return {"set": pin["set"], "reader": job["reader"], "checker_commit": P["head"], "checker_root": str(P["root"]),
            "physverify_file": str(P["mod"]), "lean_store": pin["lean_store"],
            "lean_store_key": pin["lean_store_key"], "lean_store_carried": pin["lean_store_carried"],
            "lean_toolchain": pin["lean_toolchain"], "mathlib_rev": pin["mathlib_rev"],
            "pin_sha256": job["pin_sha256"], "inputs": job["inputs"]}


def kinds_of(bundle: dict) -> dict:
    """{spec name: the kinds its entries name, in order, each once}."""
    out: dict = {n: [] for n in bundle["specs"]}
    for e in bundle["entries"]:
        if "spec" in e and e["kind"] not in out[e["spec"]]:
            out[e["spec"]].append(e["kind"])
    return out


def pin_validate(P: dict, pin: dict, job: dict) -> dict:
    bundle = read_json(Path(job["root"]), pin["specs"][job["reader"]])
    return {"about": "Parse-only validation of the first-draft specs at the pin (run_later.py --validate-specs): per "
                     "spec `ok` or the error. No check was run. This file is what a repair session is given.",
            "set": pin["set"], "reader": job["reader"], "checker_commit": P["head"],
            "specs_sha256": job["inputs"]["specs"],
            "specs": {n: parse_error(P, bundle["specs"][n], ks) for n, ks in sorted(kinds_of(bundle).items())}}


def pin_run(P: dict, pin: dict, job: dict) -> dict:
    """One reader's verdict file. As run_v3.pin_run (run_group, lean_status and the rows are copied from it and
    changed where the inputs differ): a group is one spec with the kinds its entries name."""
    root, reader = Path(job["root"]), job["reader"]
    bench, ML, store = P["bench"], P["ML"], P["store"]
    readings, bundle = read_json(root, pin["readers"][reader]), read_json(root, pin["specs"][reader])
    rule = read_json(root, pin["carry_rule"])
    if sha_of(root, pin["carry_rule"]) != job["inputs"]["carry_rule"] or rule_errors(rule):
        raise Stop("the rule file is not the one the checks passed")
    has_hyp = {json.loads(r)["id"]: bool(json.loads(r)["hypotheses"])
               for r in (root / pin["view"]).read_text().splitlines() if r.strip()}
    validation = read_json(root, pin["validation"][reader])
    rep_path = root / pin["specs_repaired"][reader]
    repaired = json.loads(rep_path.read_text())["specs"] if rep_path.is_file() else {}
    kinds = kinds_of(bundle)
    first = {n: parse_error(P, bundle["specs"][n], ks) for n, ks in kinds.items()}
    if first != validation["specs"]:
        raise Stop("the validation file is not what the pin gives for the first-draft specs")
    # the spec that runs: the first draft if it parsed; else the repaired one if it parses; else none (spec-invalid)
    body = {n: bundle["specs"][n] for n in kinds if first[n] == OK}
    body.update({n: repaired[n] for n in repaired if parse_error(P, repaired[n], kinds[n]) == OK})
    scratch = Path(tempfile.mkdtemp(prefix="later-specs-"))

    def lean_status(v: dict, checks_: dict, rp, prefix: str) -> tuple[str, str]:
        """run_v3.pin_run's lean_status; for a reconstruction claim (prefix r0_) the theorems are the run's."""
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

    def run_group(name: str, names: list[str]) -> dict:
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
                st, det = lean_status(vl, checks_, rp, prefix)
                res[v["claim"]] = {"verdict": v["verdict"], "guarantee": v.get("guarantee", ""),
                                   "detail": v.get("detail", v.get("reason", "")), "lean": st, "lean_detail": det,
                                   "lean_guarantee": vl.get("guarantee", "")}
            res["_theorems"] = {"from_store": len(used) - len(rp.pending), "not_measured": len(rp.pending)}
        except RV3._Timeout:
            for n in names:
                res[n] = {"verdict": UNKNOWN, "reason": RV3.TIMEOUT_REASON, "guarantee": "",
                          "detail": f"no verdict within {RV3.TIMEOUT} s", "lean": "n/a", "lean_detail": ""}
        except Stop:
            raise
        except Exception as ex:  # noqa: BLE001: the spec, not the scorer, is at fault; recorded, not repaired
            for n in names:
                res[n] = {"verdict": SPEC_ERROR, "guarantee": "", "detail": f"{type(ex).__name__}: {ex}",
                          "lean": "n/a", "lean_detail": ""}
        return res

    V = {n: run_group(n, kinds[n]) for n in sorted(body) if kinds[n]}
    index = {(e["id"], e["claim"]): e for e in bundle["entries"]}
    claims, rows = [], []
    for it in readings["items"]:
        mine = []
        for i, c in enumerate(it.get("claims", [])):
            b = layer_b.lookup(c)
            row = {"id": it["id"], "claim": i, "kind": b["kind"], "rule": b.get("rule"), "quantifier": c["quantifier"],
                   "polarity": c["polarity"]}
            e = index.get((it["id"], i))
            if b["kind"] in MISSING:
                row.update(named=NO_KIND, why=b["why"])
            elif "reason" in e or e["spec"] not in body:
                row.update(named=NOT_STATED, reason=e.get("reason", "spec-invalid"), spec=e.get("spec"))
            else:
                g = V[e["spec"]].get(b["kind"]) or {"verdict": SPEC_ERROR, "detail": "the check gave no verdict for the kind"}
                v = g["verdict"]
                # `named`: the checker's verdict on the kind. `special`: the claim's verdict on the special case
                # (the two decisive words exchanged for a claim that denies the property). `printed` and
                # `sensitivity`: per field, the claim's verdict as printed, by the lookup; `rows` is what was used
                row.update(named=v, special=flip(rule, v) if c["polarity"] == "negative" else v, spec=e["spec"],
                           repaired=e["spec"] in repaired and first[e["spec"]] != OK, relations=e["relations"],
                           timeout=g.get("reason") == RV3.TIMEOUT_REASON, lean=g.get("lean", "n/a"),
                           **as_printed(rule, c, e["relations"], v, has_hyp[it["id"]], f"{it['id']} claim {i}"))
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
            "specs": {"first_draft": len(first), "parse_errors": sum(v != OK for v in first.values()),
                      "repaired": sorted(n for n in repaired if n in body and first[n] != OK),
                      "invalid": sorted(n for n in kinds if n not in body),
                      "failed_at_run": sorted(n for n, g in V.items() if any(
                          isinstance(x, dict) and x.get("verdict") == SPEC_ERROR for x in g.values()))},
            "unruled": [list(u) for u in UNRULED],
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
                                       "pin_sha256": pin_sha, "inputs": input_hashes(root, pin, reader)}))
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


def validate_specs(root: Path, set_dir: Path, reader: str) -> str:
    pin = load_pin(set_dir)
    got = checks(root, set_dir, pin, "validate", reader)
    if reader not in got["bundles"]:
        raise Refusal(f"no specs bundle for reader {reader}")
    at_the_pin(root, pin, got["pin_sha256"], [("validate", reader, root / pin["validation"][reader])])
    return pin["validation"][reader]


def run(root: Path, set_dir: Path, rerun: bool = False) -> float:
    pin = load_pin(set_dir)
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
    (root / pin["results"]).write_text(render(root, set_dir))
    return t


def _stable(path: Path) -> dict:
    """A verdict file without the two paths of the throwaway checkout (they differ between runs)."""
    v = json.loads(path.read_text())
    return {k: x for k, x in v.items() if k not in ("checker_root", "physverify_file")}


# ---------------------------------------------------------------- scoring and the page (from the verdict files)

def score(expected: str, verdict: str | None) -> str:
    """Section 11 (g), Words. A field whose expected value is not TRUE or FALSE is not scored. A field decided as
    printed is a MATCH or a WRONG. A field the runner does not score (NOT_RULED), one whose spec failed at the run
    and one whose sensitivity lookup failed are counted on their own. Every other field is a GAP."""
    if expected not in ("TRUE", "FALSE"):
        return "UNSCORED"
    if verdict in (VERIFIED, REFUTED):
        return "MATCH" if (verdict == VERIFIED) == (expected == "TRUE") else "WRONG"
    return verdict if verdict in (NOT_RULED, SPEC_ERROR, LOOKUP_ERROR) else "GAP"


SCORES = ("MATCH", "WRONG", "GAP", NOT_RULED, SPEC_ERROR, LOOKUP_ERROR, "UNSCORED")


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
    return {"compare": out, "secondary": s2.secondary(pairs), "frac": s2.cmp._frac, "kappa": s2.cmp._kappa,
            "sec": s2._sec}


def compute(root: Path, set_dir: Path) -> dict:
    pin = load_pin(set_dir)
    its = {json.loads(r)["id"]: json.loads(r) for r in (root / pin["items"]).read_text().splitlines() if r.strip()}
    exp = RV3.expected_P(its)
    out = {"pin": pin, "readers": {}, "n": len(its),
           "scorable": sum(exp[i][f] in ("TRUE", "FALSE") for i in exp for f in FIELDS)}
    pin_sha = sha_of(root, str(pin_file(set_dir).relative_to(root)))
    for r in READERS:
        p = root / pin["verdicts"].get(r, "")
        if r not in pin["verdicts"] or not p.is_file():
            continue
        v = json.loads(p.read_text())
        if v["pin_sha256"] != pin_sha or v["inputs"] != input_hashes(root, pin, r):
            raise Refusal(f"{pin['verdicts'][r]} was not written from the pin file and the inputs that are here now")
        out["readers"][r] = {"v": v, **{w: tally(v, exp, w) for w in ("printed", "sensitivity", "special")}}
    if "r1" not in out["readers"]:
        raise Refusal("no verdict file of the primary reader")
    out["expected"] = exp
    out["agreement"] = agreement(root, pin)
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


def render(root: Path, set_dir: Path, c: dict | None = None) -> str:
    """The results page: every number is read from the verdict files, the items file (expected values), the two
    readings files (agreement), their manifests, the known-false file and the `void` directory."""
    c = c or compute(root, set_dir)
    pin, R1 = c["pin"], c["readers"]["r1"]
    v1 = R1["v"]
    L = [f"# Later readings, set `{pin['set']}`: results", "", f"**{pin['label']}**", "",
         f"Generated by `benchmark/run_later.py --set {set_dir.relative_to(root)} --run` (or `--render`) from the "
         "verdict files; do not edit by hand. The protocol is section 11 of `benchmark/READING_POLICY_PREREG.md`; "
         "the inputs, outputs and refusals of the runner are in `benchmark/LATER_RUNNER.md`. A checker verdict "
         f"passes to a claim as printed by a lookup in `{pin['carry_rule']}` (sha256 `{v1['inputs']['carry_rule']}`) "
         "and by nothing else.", "",
         "## Primary endpoint (reader r1)", "",
         f"**{_endpoint(R1['printed'], c['scorable'])}.** Items: {c['n']}; items stated (a spec of at least one "
         f"claim was run): {R1['printed']['stated']}; fields decided on a special case: {R1['special']['decided']}.", ""]
    if R1["printed"][NOT_RULED]:
        L += [f"**NOT FINAL: {R1['printed'][NOT_RULED]} of these fields are not scored (NOT_RULED).** The record does "
              "not give the quantifier slots of the field (`benchmark/LATER_RUNNER.md`, the two fields of an item); "
              f"the cases in force at the run: {json.dumps(v1['unruled'])}. They are in no other count.", ""]
    L += ["One pre-declared sensitivity, beside the endpoint and never the endpoint ("
          + "; ".join(f"{s['slot']} `{s['value']}` given the class `{s['class']}`" for s in c["sensitivity"])
          + f"): {_endpoint(R1['sensitivity'], c['scorable'])}.", ""]
    if "r2" in c["readers"]:
        R2 = c["readers"]["r2"]
        L += [f"Reader r2, beside it and not the endpoint: {_endpoint(R2['printed'], c['scorable'])}; items stated: "
              f"{R2['printed']['stated']}; fields decided on a special case: {R2['special']['decided']}.", ""]
    else:
        L += ["Reader r2 has no verdict file: section 11 (g) reports the same numbers for r2, and they are MISSING.", ""]
    L += ["Readings voided and replaced, per place: " + ", ".join(f"{r} {n}" for r, n in c["void"].items())
          + f". Known-false items, kept apart (not read, not scored): {c['known_false']}.", "", "## Rows", ""]
    rows = [[r + (" (PRIMARY)" if r == "r1" else " (not the endpoint)"), name, c["scorable"], x[w]["decided"],
             *(x[w][s] for s in SCORES)]
            for r, x in c["readers"].items()
            for w, name in (("printed", "as printed"), ("sensitivity", "as printed, the sensitivity"),
                            ("special", "on a special case"))]
    L += RV3._table(["reader", "scoring", "fields TRUE or FALSE", "decided", *SCORES], rows)
    wrong = [f"`{i}` {f}" for (i, f), s in R1["printed"]["scores"].items() if s == "WRONG"]
    L += ["", f"All {c['n']} items, two fields each. GAP: not decided. NOT_RULED: not scored, see above. SPEC_ERROR: "
          "a spec that parsed and failed when it was run; it is not repaired. LOOKUP_ERROR: the sensitivity lookup "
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
              f"- specs: {v['specs']['first_draft']} first drafts, {v['specs']['parse_errors']} with a parse error; "
              f"repaired in the one repair round: {len(v['specs']['repaired'])}; still invalid (never run): "
              f"{len(v['specs']['invalid'])}.",
              f"- specs that parsed and failed at the run (SPEC_ERROR, no repair): {len(v['specs']['failed_at_run'])}; "
              f"claims they leave without a verdict: {sum(k['named'] == SPEC_ERROR for k in ran)}.",
              f"- Lean (not run): theorems answered from the store {v['theorems']['from_store']}; not measured "
              f"(in no store, so no verdict is upgraded on them): {v['theorems']['not_measured']}.", ""]
        L += RV3._table(["id", "claim", "kind", "polarity", "spec", "checker", "on the special case",
                         *(h for f in FIELDS for h in (f"relations, {f}", f"as printed, {f}", f"sensitivity, {f}")), "Lean"],
                        [[f"`{k['id']}`", k["claim"], k["kind"], k["polarity"], f"`{k['spec']}`", k["named"], k["special"],
                          *(y for f in FIELDS for y in (_rels(k, f), k["printed"][f], k["sensitivity"][f])), k["lean"]]
                         for k in ran])
        L += ["", f"### Stated fields of reader {r}", ""]
        L += RV3._table(["id", "field", "expected", "claims run", "of claims", "on a special case", "as printed",
                         "sensitivity", "score"],
                        [[f"`{a['id']}`", a["field"], c["expected"][a["id"]][a["field"]], ",".join(map(str, a["claims"])),
                          a["of_claims"], a["special"], a["printed"], a["sensitivity"],
                          x["printed"]["scores"][a["id"], a["field"]]] for a in v["fields"]])
        L += [""]
    a = c["agreement"]
    cmp_, frac, kap = a["compare"], a["frac"], a["kappa"]
    L += ["## Agreement of the two readers (all items, no bar)", "",
          f"- form or reason code, same decision: {frac(cmp_['decision']['agreement'])}; kappa "
          f"{kap(cmp_['decision']['kappa'])}.",
          f"- same layer-B entry (the secondary endpoint of round 2): {a['sec'](a['secondary'])}.", ""]
    for name, title in (("all", f"all {cmp_['n_items']} items"), ("S", "S, the items where at least one reader gave a form")):
        s = cmp_["sets"][name]
        L += [f"### {title}: {s['n']} items", "", "| | full form | closed part |", "|---|---|---|",
              f"| **whole form** | {frac(s['full']['full_form'])} | {frac(s['closed']['full_form'])} |"]
        L += [f"| `{f}` | {frac(s['full']['fields'][f])} | {frac(s['closed']['fields'][f])} |" for f in schema.FORM_FIELDS]
        L += [f"| kappa `{f}` | {kap(s['full']['kappa'][f])} | {kap(s['closed']['kappa'][f])} |" for f in ("property", "class_family")]
        L += [""]
    m = c["manifests"]
    L += ["## Sessions and pin", ""]
    L += RV3._table(["reader", "readings sha256", "prompt sha256", "model", "effort", "tool calls",
                     "naming a path outside the folder"],
                    [[r, f"`{m[r].get('output_sha256')}`", f"`{m[r].get('prompt_sha256')}`", m[r].get("model"),
                      m[r].get("effort"), m[r].get("tool_calls"), m[r].get("tool_calls_naming_outside_paths")]
                     for r in READERS])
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


def main(argv: list[str]) -> int:
    if "--pin-run" in argv:
        subprocess_main(Path(argv[argv.index("--pin-run") + 1]), Path(argv[argv.index("--job") + 1]))
        return 0
    if "--set" not in argv:
        print(__doc__)
        return 2
    set_dir = Path(argv[argv.index("--set") + 1]).resolve()
    root = Path(git(set_dir if set_dir.is_dir() else set_dir.parent, "rev-parse", "--show-toplevel"))
    try:
        if "--check" in argv:
            got = checks(root, set_dir, load_pin(set_dir), "check")
            print("the order and manifest checks pass")
            for note in got["notes"]:
                print(f"NOT SCORABLE YET: {note}")
        elif "--validate-specs" in argv:
            reader = argv[argv.index("--reader") + 1] if "--reader" in argv else "r1"
            print(f"wrote {validate_specs(root, set_dir, reader)}; commit it before a repair or a run")
        elif "--run" in argv or "--rerun" in argv:
            t = run(root, set_dir, rerun="--rerun" in argv)
            print(f"ran at the pin in {t:.1f} s" + ("; the second run gives the same verdict files" if "--rerun" in argv else ""))
        elif "--render" in argv:
            pin = load_pin(set_dir)
            checks(root, set_dir, pin, "render")
            (root / pin["results"]).write_text(render(root, set_dir))
        else:
            print(__doc__)
            return 2
    except Refusal as err:
        print(f"REFUSED:\n{err}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

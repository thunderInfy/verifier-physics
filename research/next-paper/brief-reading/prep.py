"""Brief-reading pilot (PILOT.md): write the v2 brief, its per-bundle copies and the run plan, or check them.

  uv run python -I research/next-paper/brief-reading/prep.py --write
  uv run python -I research/next-paper/brief-reading/prep.py --check    # writes nothing; exit 1 unless all match

v2 is the seeded-referee study's (SR's) `referee-prompt.md`, sha256 checked (SR_PROMPT_SHA256), with one paragraph,
PARA, inserted after the match-rule paragraph, and nothing else. Each per-bundle v2 brief, `briefs/<bundle>-v2.md`, is
SR's committed `key/briefs/<bundle>.md` (sha256 checked against the key) with the same insertion; the current arm uses
SR's brief file itself. The repeat bundles, the run order and the spawn lines are written into PILOT.md between
RUN_BEGIN and RUN_END. No session is launched. SR's files are read only.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SR = HERE.parent / "seeded-referee"
SR_PROMPT = SR / "referee-prompt.md"
SR_PROMPT_SHA256 = "6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516"
SR_BRIEFS = SR / "key" / "briefs"
SCORER = SR / "scoring" / "score_items.py"
SCORER_SHA256 = "95599d5016da512d3b820f68859af94b8d7658aed6a90ad5caa3e64d980e45ea"

V2 = HERE / "referee-prompt-v2.md"
BRIEFS = HERE / "briefs"
PILOT_MD = HERE / "PILOT.md"
RUNS = HERE / "runs"
RUN_BEGIN = "<!-- RUN_BEGIN (written by prep.py; do not edit) -->"
RUN_END = "<!-- RUN_END -->"

LABEL = "EXPLORATORY, UNBLINDED."
SEED = "brief-reading-pilot-2026-12-17"
ARMS = ("v2", "current")
N_REPEAT = 2
STAGE = "~/office-persist/brpilot"   # build_key.py --stage target: outside the repo, a neutral name
FLAGS = "--clean --codex --codex-model gpt-6.3-astra --codex-effort high"
TITLE = "Lean statement review"     # SR's title, so the two arms' prompts differ only in the brief
OUTPUT = "review.json"

MATCH_END = "\nsupply a case or parameter value the statement leaves out.\n\n"
PARA = ("**False statements.** The writer was told to state each claim as the checker decided it, so where a claim is "
        "false the statement must say that it fails. A statement that is false does not match, even if it implies the "
        "kind's meaning or that the claim fails.")


class Refused(Exception):
    pass


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def rel(p: Path) -> str:
    return p.resolve().relative_to(ROOT).as_posix()


def scorer():
    """SR's scorer, imported unchanged under a private module name, after checking its sha256."""
    raw = SCORER.read_bytes()
    if sha256(raw) != SCORER_SHA256:
        raise Refused(f"SR scorer sha256 {sha256(raw)} is not the pinned {SCORER_SHA256}")
    spec = importlib.util.spec_from_file_location("br_sr_score_items", SCORER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def key() -> dict:
    """SR's key.json, checked against key/SHA256SUMS by SR's own loader."""
    try:
        return scorer().load_key()[0]
    except Exception as ex:
        raise Refused(f"SR key refused: {ex}") from ex


def insert(text: str) -> str:
    """text with PARA and a blank line after the match-rule paragraph, refusing unless that paragraph ends once."""
    if text.count(MATCH_END) != 1:
        raise Refused("the match-rule paragraph's last line does not occur exactly once")
    i = text.index(MATCH_END) + len(MATCH_END)
    return text[:i] + PARA + "\n\n" + text[i:]


def main_bundles(k: dict) -> list[str]:
    return sorted(b["id"] for b in k["bundles"] if b["run"] == "main")


def n_plants(k: dict) -> dict[str, int]:
    out = {b: 0 for b in main_bundles(k)}
    for it in k["items"]:
        if it["run"] == "main" and it["kind"] == "target" and it["atom"] == "N":
            out[it["bundle"]] += 1
    return out


def repeat_bundles(k: dict) -> list[str]:
    """The N_REPEAT bundles with the most N plants, ties broken by bundle id ascending."""
    n = n_plants(k)
    return sorted(n, key=lambda b: (-n[b], b))[:N_REPEAT]


def runs(k: dict) -> list[tuple[str, str]]:
    """Every (bundle, arm) run, in the run order: ascending sha256(SEED + newline + bundle/arm)."""
    rr = [(b, "v2") for b in main_bundles(k)] + [(b, "current") for b in repeat_bundles(k)]
    return sorted(rr, key=lambda r: sha256(f"{SEED}\n{r[0]}/{r[1]}".encode()))


def brief_path(bundle: str, arm: str) -> Path:
    return BRIEFS / f"{bundle}-v2.md" if arm == "v2" else SR_BRIEFS / f"{bundle}.md"


def sr_brief(k: dict, bundle: str) -> bytes:
    raw = (SR_BRIEFS / f"{bundle}.md").read_bytes()
    want = {b["id"]: b["brief_sha256"] for b in k["bundles"]}[bundle]
    if sha256(raw) != want:
        raise Refused(f"SR brief {bundle}.md sha256 {sha256(raw)} is not the key's {want}")
    return raw


def v2_prompt() -> bytes:
    raw = SR_PROMPT.read_bytes()
    if sha256(raw) != SR_PROMPT_SHA256:
        raise Refused(f"SR referee-prompt.md sha256 {sha256(raw)} is not {SR_PROMPT_SHA256}")
    return insert(raw.decode()).encode()


def spawn_line(bundle: str, arm: str) -> str:
    return (f"office spawn {FLAGS} --title '{TITLE}' --output {OUTPUT} --task-file {rel(brief_path(bundle, arm))} "
            f"--file {STAGE}/{bundle}/common --file {STAGE}/{bundle}/bundles "
            f"--save-as {rel(RUNS / bundle / arm / OUTPUT)}")


def run_block(k: dict, briefs: dict[Path, bytes]) -> str:
    n = n_plants(k)
    rep = repeat_bundles(k)
    lines = [RUN_BEGIN, "",
             f"N plants per main bundle: " + ", ".join(f"{b} {n[b]}" for b in main_bundles(k)) + ".",
             f"Repeat bundles (most N plants, ties by id ascending): {rep[0]} and {rep[1]}.", "",
             "| # | bundle | arm | brief | brief sha256 |", "|---|---|---|---|---|"]
    order = runs(k)
    for i, (b, a) in enumerate(order, 1):
        p = brief_path(b, a)
        lines.append(f"| {i} | {b} | {a} | `{rel(p)}` | `{sha256(briefs[p])}` |")
    lines += ["", "```"] + [spawn_line(b, a) for b, a in order] + ["```", "", RUN_END]
    return "\n".join(lines)


def outputs(k: dict) -> dict[Path, bytes]:
    """{path: bytes} of everything --write writes (PILOT.md with its run block replaced)."""
    out = {V2: v2_prompt()}
    for b in main_bundles(k):
        out[BRIEFS / f"{b}-v2.md"] = insert(sr_brief(k, b).decode()).encode()
    briefs = dict(out)
    for b in repeat_bundles(k):
        briefs[SR_BRIEFS / f"{b}.md"] = sr_brief(k, b)
    text = PILOT_MD.read_text(encoding="utf-8")
    if text.count(RUN_BEGIN) != 1 or text.count(RUN_END) != 1:
        raise Refused("PILOT.md must hold RUN_BEGIN and RUN_END once each")
    head, rest = text.split(RUN_BEGIN)
    tail = rest.split(RUN_END)[1]
    out[PILOT_MD] = (head + run_block(k, briefs) + tail).encode()
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    try:
        out = outputs(key())
        bad = [rel(p) for p, d in out.items() if not p.is_file() or p.read_bytes() != d]
        if a.check:
            print("\n".join(f"differs: {p}" for p in bad) or "every file is what prep.py writes")
            return 1 if bad else 0
        for p, d in out.items():
            if SR in p.parents:
                raise Refused(f"never writes under SR: {p}")
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(d)
        print(f"wrote {len(out)} files; v2 sha256 {sha256(out[V2])}")
        return 0
    except Refused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

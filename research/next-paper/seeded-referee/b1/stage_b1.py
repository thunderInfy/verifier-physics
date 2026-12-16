"""Stage the clean-room input of the B1 writer (STAGE.md), or refuse.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/b1/stage_b1.py --dry-run
      print the planned files and their sha256 (no referee prompt needed)
  uv run python research/next-paper/seeded-referee/b1/stage_b1.py --referee-prompt PROMPT --out DIR
      write DIR/work/common/..., DIR/work/examples/eNN.json and DIR/brief.md, run the leak check on all of them,
      and print the `office spawn` command

DIR must not exist (or be empty) and must be outside the repository: the clean room shows every staged host path to
the session, and the repository path of this folder names words the brief may not show (check_brief_leaks.py). The
files are staged by absolute path, so they land in the session as /work/common/ and /work/examples/.

What is staged, and from where (STAGE.md says why each is needed):
  common/lib/PhysVerify/Scheme.lean, common/spec-format-excerpt.md, common/claimkinds-excerpt.md,
  common/functions.md: made by this study's harness (`../harness/stage_writer.py`: `B.lib_files`, the CLAIMKINDS and
  SPECFORMAT excerpts through `build_v2.md_excerpt`, `functions_md`), the same bytes the writers and the referees get
  under common/ (the per-unit specs aside);
  examples/eNN.json: the kept example pairs, `examples/` of this folder (INDEX.md is NOT staged: it names sources
  and the removed pairs' families).
The brief is `brief-b1-cleanroom.md` with its placeholder line replaced by the referee prompt's text (PROMPT, the
committed prompt file); it is passed as --task-file, never staged in /work. Nothing here spawns anything.
"""

from __future__ import annotations

import argparse
import hashlib
import shlex
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "harness"))
sys.path.insert(0, str(HERE))

BRIEF = HERE / "brief-b1-cleanroom.md"
EXAMPLES = HERE / "examples"
PLACEHOLDER = "<<REFEREE_PROMPT: path of the committed seeded-referee prompt>>"
TITLE = "Statement checker"
# --save-as is a repository path, but the clean room does not show it to the session (only the title, the task, the
# staged /work paths and --output; office/service/sessions.py builds that prompt).
SAVE_AS = "research/next-paper/seeded-referee/b1/author/b1.py"
SPAWN = ("office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title {title} "
         "--output b1.py --save-as {save_as} --task-file {brief} --file {common} --file {examples}")


def common_files() -> dict[str, bytes]:
    import stage_writer as SW
    files = {f"common/{k}": v for k, v in SW.B.lib_files().items()}
    files["common/claimkinds-excerpt.md"] = SW.B.build_v2.md_excerpt(*SW.CLAIMKINDS)
    files["common/spec-format-excerpt.md"] = SW.B.build_v2.md_excerpt(*SW.B.SPECFORMAT)
    files["common/functions.md"] = SW.functions_md()
    bad = SW.functions_problems(files["common/functions.md"])
    if bad:
        raise SystemExit("; ".join(bad))
    return files


def plan() -> dict[str, bytes]:
    """Every file staged in /work, by its path under /work."""
    files = common_files()
    for p in sorted(EXAMPLES.glob("e*.json")):
        files[f"examples/{p.name}"] = p.read_bytes()
    return dict(sorted(files.items()))


def brief(prompt: Path | None) -> bytes:
    text = BRIEF.read_text()
    if text.count(PLACEHOLDER) != 1:
        raise SystemExit("the brief must hold the referee-prompt placeholder exactly once")
    if prompt is None:
        return text.encode()
    body = prompt.read_text().rstrip("\n")
    return text.replace(PLACEHOLDER, body).encode()


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    import check_brief_leaks as L
    ap = argparse.ArgumentParser()
    ap.add_argument("--referee-prompt", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    files = plan()
    if a.dry_run:
        for rel, data in files.items():
            print(f"{sha(data)}  /work/{rel}")
        print(f"{sha(brief(None))}  brief (placeholder unfilled)")
        return 0
    if a.referee_prompt is None or a.out is None:
        ap.error("--referee-prompt and --out are needed (or --dry-run)")
    out = a.out.resolve()
    if out.is_relative_to(ROOT):
        raise SystemExit(f"{out} is inside the repository")
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty")
    filled = brief(a.referee_prompt)
    hits = L.scan_all(files, filled)
    if hits:
        print("\n".join(hits))
        raise SystemExit("leak check failed: nothing staged")
    for rel, data in files.items():
        p = out / "work" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    (out / "brief.md").write_bytes(filled)
    for rel, data in files.items():
        print(f"{sha(data)}  /work/{rel}")
    print(f"{sha(filled)}  brief.md (the --task-file; the clean-room manifest's brief sha256 must equal it)")
    print(SPAWN.format(title=shlex.quote(TITLE), save_as=SAVE_AS, brief=shlex.quote(str(out / "brief.md")),
                       common=shlex.quote(str(out / "work" / "common")),
                       examples=shlex.quote(str(out / "work" / "examples"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Usage (from the root of a checkout, on a machine with lean/ built):
    python3 tools/judge_receipt.py OUT COMMIT TREES_JSON [--note TEXT] -- COMMAND...

Runs COMMAND once and saves a receipt of the run: OUT.txt is the command's stdout and stderr, byte for byte,
in the order they were written (one pipe); OUT.json is the sidecar: the command, its exit code, the commit and
git object ids it ran at (COMMIT and TREES_JSON are given by the caller, who has the repository: `git rev-parse
COMMIT:path`; a `git archive` checkout has no .git), the Lean toolchain and Mathlib rev of lean/, Lean's own
version line, the host and the date. Nothing here edits the transcript; a receipt is made by running this, never
by hand. The script may be run from a copy outside the checkout (the checkout of an older commit has no copy).
"""
import datetime
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


def _versions(names: tuple) -> dict:
    """Installed versions of the checker's Python dependencies, as this interpreter (the command's) sees them."""
    from importlib import metadata
    out = {}
    for n in names:
        try:
            out[n] = metadata.version(n)
        except metadata.PackageNotFoundError:
            out[n] = None
    return out


def main(argv: list[str]) -> int:
    cut = argv.index("--")
    head, command = argv[:cut], argv[cut + 1:]
    note = None
    if "--note" in head:
        i = head.index("--note")
        note, head = head[i + 1], head[:i] + head[i + 2:]
    out, commit, trees = Path(head[0]), head[1], json.loads(head[2])
    env = dict(os.environ, PATH=f"{Path.home()}/.elan/bin:" + os.environ.get("PATH", ""))
    r = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".txt").write_bytes(r.stdout)
    manifest = json.loads(Path("lean/lake-manifest.json").read_text())
    lean = subprocess.run(["lake", "env", "lean", "--version"], cwd="lean", env=env, capture_output=True, text=True)
    side = {"command": " ".join(command), "exit_code": r.returncode,
            "transcript": out.with_suffix(".txt").name, "transcript_sha256": hashlib.sha256(r.stdout).hexdigest(),
            "streams": "stdout and stderr, one pipe, verbatim",
            **({"note": note} if note else {}),
            "commit": commit, "trees": trees,
            "lean_toolchain": Path("lean/lean-toolchain").read_text().strip(),
            "mathlib_rev": next(p["rev"] for p in manifest["packages"] if p["name"] == "mathlib"),
            "lean_version": lean.stdout.strip() or None,
            "python": sys.version.split()[0], "packages": _versions(("mpmath", "numpy")),
            "host": os.uname().nodename.split(".")[0], "date": datetime.date.today().isoformat()}
    out.with_suffix(".json").write_text(json.dumps(side, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

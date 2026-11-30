"""The two generated claim-kinds tables. README.md has the short one: one row per kind of physverify/claimkinds.py,
with its layers, where a decisive verdict for it comes from, and its Lean meaning theorem. docs/claim-kinds.md has the
full one (gloss, quantifier, params): the rows of claimkinds.table(), under the sentence LEAD below.

    uv run python tools/readme_kinds.py            print the short table
    uv run python tools/readme_kinds.py --full     print the full table
    uv run python tools/readme_kinds.py --write    rewrite both, each between its two markers

physverify/claimkinds.py is not edited for this: benchmark/reading_layer_b.py pins its sha256, and that file is
frozen by section 9 of benchmark/READING_POLICY_PREREG.md until round 2 is scored. So `python -m
physverify.claimkinds --write`, which looks for its markers in README.md, no longer has a target; use this tool. The
lead sentence claimkinds.table() generates ("a reading a person chose, checked by review") is wrong and is replaced
here by LEAD.

"Decided by" is read from the code for the schemes layer (the guarantee of every check that bears on the claim in
physverify/schemes/claims.py: exact, empirical or both). For the other layers it is the table SOURCE below, one
entry per kind, which restates docs/; tests/test_docs.py fails if a kind has no entry or the README drifts.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from physverify import claimkinds                      # noqa: E402
from physverify.schemes import claims                  # noqa: E402

README = ROOT / "README.md"
FULL = ROOT / "docs" / "claim-kinds.md"
BEGIN, END = "<!-- claim-kinds-short:begin -->", "<!-- claim-kinds-short:end -->"
LEAD = ("Kinds with a Lean meaning theorem have a proven semantics; the rest have a gloss only: a sentence we wrote in "
        "the registry (by an automated session); nothing checks it against the code and no specialist reviewed it. The "
        "meaning theorem is proved once, for the kind: whether a given run replays its certificate in Lean is shown by "
        "the label of that run's verdict.")

LEAN, EXACT, STUDY, INTERVAL = "Lean", "exact Python", "float study", "interval arithmetic"
# kinds outside the schemes layer: where a VERIFIED or REFUTED for the kind comes from
SOURCE = {
    "exact_order_p": EXACT,
    "del_equations": LEAN, "discrete_momentum_conserved": LEAN, "update_conserves": LEAN,
    "update_conserves_order_p": f"{EXACT}, then replayed in {LEAN}",
    "reconstruction_order_p": f"{EXACT}; coefficient identities replayed in {LEAN}",
    "cell_average_max_principle": EXACT, "eno_sign_property": EXACT, "eno_jump_ratio_at_most": EXACT,
    "limiter_keeps_average": EXACT, "limiter_bounds": EXACT, "limiter_accuracy": EXACT,
    "conserved": LEAN, "el_equations": LEAN,
    "dim_mismatch": LEAN, "law_vs_evidence": LEAN, "orbit_excluded": LEAN,
    "trajectory_vs_evidence": f"{INTERVAL} (not Lean)",
}


def decided_by(name: str) -> str:
    """Where a decisive verdict for the kind comes from."""
    if name in claims.CLAIMS:
        kinds = {claims.GUARANTEE[check] for check, *_ in claims.CLAIMS[name][1]}
        words = [w for g, w in ((claims.EXACT, EXACT), (claims.EMPIRICAL, STUDY)) if g in kinds]
        return " or ".join(words) + (" only" if words == [STUDY] else "")
    return SOURCE[name]


def table() -> str:
    rows = ["| Claim kind | Layer | Decided by | Lean meaning theorem |", "|---|---|---|---|"]
    for name, k in claimkinds.KINDS.items():
        meaning = f"`{k['meaning']}`" if k["meaning"] else "none (gloss only)"
        rows.append(f"| `{name}` | {', '.join(k['layers'])} | {decided_by(name)} | {meaning} |")
    return "\n".join(rows)


def full_table() -> str:
    """claimkinds.table() with its first line (the lead sentence) replaced by LEAD; every other line as generated."""
    first, rest = claimkinds.table().split("\n", 1)
    assert first.startswith("Kinds with a Lean meaning theorem")
    return LEAD + "\n" + rest


def readme_block(text: str) -> str:
    return text.split(BEGIN, 1)[1].split(END, 1)[0].strip("\n")


def _rewrite(path: Path, begin: str, end: str, body: str) -> None:
    head, rest = path.read_text().split(begin, 1)
    path.write_text(f"{head}{begin}\n{body}\n{end}{rest.split(end, 1)[1]}")


def main(argv: list[str]) -> int:
    if "--write" in argv:
        _rewrite(README, BEGIN, END, table())
        _rewrite(FULL, claimkinds.BEGIN, claimkinds.END, full_table())
        return 0
    print(full_table() if "--full" in argv else table())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

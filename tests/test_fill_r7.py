"""Round 7 closed-list order fill (benchmark/claims_r7/fill_r7.py): fill only when the evidence does not contradict
the name's order (the fix of the R5-2 name collision, docs/FAULTS.md "Faults of our claims pipeline")."""
import hashlib
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r5"))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r7"))

import claims_v0 as C  # noqa: E402
import fill_r7 as F  # noqa: E402
import inputs_hash as IH  # noqa: E402
import resolve as R  # noqa: E402
from synthetic import claim_obj  # noqa: E402

REPO = "example-org/Example.jl"
AUDIT = os.path.join(ROOT, "benchmark", "claims_r7", "AUDIT_FILL_R7.json")
XCAL = "mberto79/XCALibre.jl"
XCAL_DOC = "_docstrings/src/Solvers/Solvers_4_Godunov.jl.md"


def bundle(tmp_path, text, name="docs/src/index.md"):
    p = tmp_path / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return tmp_path


def cl(scheme="RK4", order=None, lines=(3, 3), file="docs/src/index.md", quote="RK4", **over):
    obj = claim_obj(scheme=scheme, order=order, **over)         # evidence tracing every stated field
    obj["doc_evidence"] = [dict(e, file=file, lines=list(lines), quote=quote) for e in obj["doc_evidence"]]
    return C.parse_claim(0, obj)


def one(claim, bdir):
    rr = F.resolve_repo_r7(REPO, [claim], None, bdir)
    assert len(rr.claims) == 1
    return rr.claims[0]


DOC = "# Steppers\n\nThe stepper uses RK4\nwith a fixed step.\n\n{extra}\n"


# ---------------------------------------------------------------- the four cases of the brief

def test_silent_evidence_fills_with_marker(tmp_path):
    c = one(cl(), bundle(tmp_path, DOC.format(extra="Unrelated text.")))
    assert c.order == 4 and c.order_source == R.ORDER_VIA_LIST and c.order_fill == F.FILLED_FROM_NAME
    assert c.fill_evidence == () and "states no order" in c.fill_note


def test_same_stated_order_keeps_the_fill(tmp_path):
    b = bundle(tmp_path, "# Steppers\n\nThe stepper uses RK4,\na fourth-order method.\n")
    c = one(cl(), b)
    assert c.order == 4 and c.order_fill == F.FILLED_FROM_NAME
    assert c.fill_evidence == (("docs/src/index.md", 4, "a fourth-order method.", F.SAME_ORDER),)


@pytest.mark.parametrize("line", ["a second-order method.", "of order 2 in time.", "2nd order accurate.",
                                  "error O(dt^2) per unit time.", "order of accuracy is 3."])
def test_different_stated_order_gives_null(tmp_path, line):
    c = one(cl(), bundle(tmp_path, f"# Steppers\n\nThe stepper uses RK4,\n{line}\n"))
    assert c.order is None and c.order_source is None and c.order_fill == F.NOT_FILLED_CONTRADICTED
    assert ("docs/src/index.md", 4, line, F.STATED_ORDER) in c.fill_evidence
    assert f"docs/src/index.md:4 \"{line}\"" in c.fill_note


def test_xcalibre_5_is_null_with_the_docstring_line(tmp_path):
    import run_r5
    r = next(x for x in run_r5.load_repos() if x["repo"] == XCAL)
    rr = F.resolve_repo_r7(XCAL, r["writer_a"], r["writer_b"], IH.bundle_dir(XCAL))
    c = rr.claims[5]
    assert (c.function, c.scheme) == ("RK4", "RK4")
    assert c.order is None and c.order_source is None and c.order_fill == F.NOT_FILLED_CONTRADICTED
    line56 = "steady problems together with `LocalTimeStepping`; they are not time accurate. Viscous fluxes and"
    assert (XCAL_DOC, 56, line56, F.NOT_TIME_ACCURATE_C) in c.fill_evidence
    assert f"{XCAL_DOC}:56 \"{line56}\"" in c.fill_note
    assert any(ln == 52 and crit == F.NAME_FAMILY_C for _, ln, _, crit in c.fill_evidence)
    # the round 5 rule, unchanged, still gives 4 on the same inputs
    assert R.resolve_repo(XCAL, r["writer_a"], r["writer_b"]).claims[5].order == 4


# ---------------------------------------------------------------- re-resolving round 5 changes only XCALibre #5

def test_round5_reresolution_changes_only_xcalibre_5():
    import run_r5
    audit = json.loads(open(AUDIT).read())
    r5_rows = {row["key"]: row for row in audit["rows"] if row["path"] == "R5-2"}
    assert len(audit["rows"]) == 7 and len(r5_rows) == 4      # 3 round 4 names (R4-name, not this rule) + 4 fills
    old_fills, new_orders, changed = {}, {}, []
    for r in run_r5.load_repos():
        old = R.resolve_repo(r["repo"], r["writer_a"], r["writer_b"])
        new = F.resolve_repo_r7(r["repo"], r["writer_a"], r["writer_b"], IH.bundle_dir(r["repo"]))
        assert len(old.claims) == len(new.claims)
        assert (old.matched, old.union, old.agreeing) == (new.matched, new.union, new.agreeing)
        for i, (o, n) in enumerate(zip(old.claims, new.claims)):
            key = f"{r['repo']}#{i}"
            if o.order_source == R.ORDER_VIA_LIST:
                old_fills[key] = o.order
                new_orders[key] = n.order
            if (o.order, o.order_source) != (n.order, n.order_source):
                changed.append(key)
            same = [f for f in ("repo", "function", "scheme", "contract", "eltype", "time_dependence",
                                "method_class", "provenance", "writers", "evidence")]
            assert all(getattr(o, f) == getattr(n, f) for f in same), key
    assert old_fills == {k: row["value"] for k, row in r5_rows.items()}
    assert changed == [f"{XCAL}#5"]
    assert new_orders == {**old_fills, f"{XCAL}#5": None}
    contradicted = {k for k, row in r5_rows.items() if row["evidence_contradicts"] == "yes"}
    assert contradicted == {f"{XCAL}#5"}


def test_round5_resolver_untouched():
    """Rounds 5 and 6 keep resolve.py byte for byte (the audit read it at this sha256)."""
    audit = json.loads(open(AUDIT).read())
    path = "benchmark/claims_r5/resolve.py"
    assert hashlib.sha256(open(os.path.join(ROOT, path), "rb").read()).hexdigest() == audit["inputs_sha256"][path]


# ---------------------------------------------------------------- the criteria, one by one

@pytest.mark.parametrize("phrase", F.NOT_TIME_ACCURATE)
def test_each_not_time_accurate_phrase_blocks(tmp_path, phrase):
    c = one(cl(), bundle(tmp_path, f"# S\n\nThe stepper uses RK4\nbut is {phrase} here.\n"))
    assert c.order is None and any(crit == F.NOT_TIME_ACCURATE_C for *_, crit in c.fill_evidence)


def test_phrase_broken_across_lines_blocks(tmp_path):
    c = one(cl(), bundle(tmp_path, "# S\n\nThe stepper uses RK4; it is not time\naccurate.\n"))
    assert c.order is None and c.fill_evidence[0][1] == "3-4" and c.fill_evidence[0][3] == F.NOT_TIME_ACCURATE_C


def test_another_list_name_of_another_order_blocks(tmp_path):
    c = one(cl(), bundle(tmp_path, "# S\n\nThe stepper uses RK4\nstages built from explicit Euler steps.\n"))
    assert c.order is None and any(crit == F.OTHER_NAME for *_, crit in c.fill_evidence)


def test_name_family_blocks(tmp_path):
    c = one(cl(), bundle(tmp_path, "# S\n\nThe stepper uses RK4\n(Jameson coefficients).\n"))
    assert c.order is None and [crit for *_, crit in c.fill_evidence] == [F.NAME_FAMILY_C]


@pytest.mark.parametrize("line", ["a high-order method.", "of order p.", "an nth order scheme.", "low order."])
def test_undecidable_order_blocks(tmp_path, line):
    c = one(cl(), bundle(tmp_path, f"# S\n\nThe stepper uses RK4,\n{line}\n"))
    assert c.order is None and any(crit == F.UNDECIDABLE for *_, crit in c.fill_evidence)


def test_context_is_the_paragraph_outside_docstrings(tmp_path):
    # a contradiction in another paragraph of a plain doc file is not this claim's evidence
    c = one(cl(), bundle(tmp_path, DOC.format(extra="Another stepper is second-order.")))
    assert c.order == 4


def test_context_is_the_whole_docstring_entry(tmp_path):
    text = ("[docstring: A (src/a.jl, line 1)]\nsignature: struct A end\n\nThe stepper uses RK4.\n\n"
            "They are not time accurate.\n\n[docstring: B (src/a.jl, line 9)]\nB is second-order.\n")
    b = bundle(tmp_path, text, "_docstrings/src/a.jl.md")
    c = one(cl(file="_docstrings/src/a.jl.md", lines=(4, 4), quote="RK4"), b)
    assert c.order is None and [(ln, crit) for _, ln, _, crit in c.fill_evidence] == [(6, F.NOT_TIME_ACCURATE_C)]


# ---------------------------------------------------------------- fail-closed and the unchanged round 5 cases

def test_unreadable_evidence_does_not_fill(tmp_path):
    assert one(cl(file="docs/missing.md"), tmp_path).order_fill == F.NOT_FILLED_UNREADABLE
    b = bundle(tmp_path, "one line\n")
    c = one(cl(lines=(3, 4)), b)
    assert c.order is None and c.order_fill == F.NOT_FILLED_UNREADABLE
    assert one(cl(file="../x.md"), b).order_fill == F.NOT_FILLED_UNREADABLE
    assert one(cl(), None).order_fill == F.NOT_FILLED_UNREADABLE


def test_no_evidence_does_not_fill():
    rc = R.single(cl(), "A", R.SINGLE_WRITER_REPO)
    c = F.fill_r7(F.replace(rc, evidence=()), None)
    assert c.order is None and c.order_fill == F.NOT_FILLED_NO_EVIDENCE


def test_stated_order_null_scheme_and_two_names_as_round_5(tmp_path):
    b = bundle(tmp_path, "# S\n\nThe stepper uses RK4,\nnot time accurate.\n")
    c = one(cl(order=3, quote="RK4"), b)
    assert c.order == 3 and c.order_source == R.ORDER_STATED and c.order_fill is None
    assert one(cl(scheme=None), b).fill_note == R.NULL_SCHEME_NO_FILL
    assert "two different closed-list names" in one(cl(scheme="explicit midpoint method"), b).fill_note
    assert one(cl(scheme="Foo"), b).order is None

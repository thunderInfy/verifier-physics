"""One data file per physical system (specs/<system>.json) and the pure generators that turn it into what the rest
of the repository reads. Generated, untrusted: what is trusted stays the Lean kernel, the exact checks and the
relation table (physverify/schemes/claims.py). A wrong generator gives a wrong row; tests/test_spec_burgers.py
pins every row's verdicts (the rows replaced the hand-written schemes/*.json), and `--check` (the CLI) regenerates the
committed artifacts byte for byte.

The spec: `system` (slug, name, variables, `pde`), `shared` (blocks of row data that several schemes carry, in the
shape of a row: `test`, `claims.<key>`), `schemes` (one entry per scheme: slug, name, `scheme`, `named_claims`,
the shared blocks it takes, its own `claims`, `test`, `params`, and `licensed_by`: the stated identities that license
the way its flux is written), `identities` (stated identities about the system, one row each: slug, name, `scheme`,
the slug of a scheme of the spec whose `scheme` block and params the row carries, or a `scheme` block of its own,
and the `stated_identity` block) and `solver_binding` (the run configuration a real code must use: code, solver,
riemann_solver, the bound scheme's slug, and `required`, every key of REQUIRED, as the solver link's check_config
reads them; dt_variable and cfl_bound are its H7 fields: a fixed step, dt/dx * max|u0| <= cfl_bound). No function here
reads a file, the clock or the environment; each returns the same output for the same input. One exception, in
convergence.py: the convergence report reads the measured Lean store and the files it ran (`lean_evidence`; a
replaced hand file through replaced.py, only when the generated file has its sha256) to name a Lean theorem only when
the kernel accepted one for an equal row, and the record of the Lean theorem on this spec (`spec_theorem`)."""

from __future__ import annotations

import copy
import functools
import hashlib
import json
import math
import re
from fractions import Fraction

from ..schemes import check, claims, exact_numbers, lean_cert
from ..schemes import checks as C
from ..schemes import poly as P
from .plain import render

GENERATOR = "physverify.spec"
FORMAT = "physverify.spec/1"
LABEL = "generated, untrusted"
SPEC_KEYS = {"format", "system", "shared", "schemes", "identities", "solver_binding"}
SYSTEM_KEYS = {"slug", "name", "variables", "pde"}
SCHEME_KEYS = {"slug", "name", "scheme", "named_claims", "shared", "claims", "test", "params", "licensed_by"}
IDENTITY_KEYS = {"slug", "name", "scheme", "stated_identity"}
LICENSE_KEYS = {"identities", "note"}
BINDING_KEYS = {"code", "solver", "riemann_solver", "scheme", "required"}
# the required run configuration: key -> its JSON type (bool is not an int here)
REQUIRED = {"order": int, "limiters": str, "efix": bool, "cfl_max_le": str, "dt_variable": bool, "cfl_bound": str,
            "kernel_language": str, "source_split": int, "bc": list, "time_integrator": str}
RATIONALS = ("cfl_max_le", "cfl_bound")
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
SHARED_PATH = re.compile(r"test|claims\.[a-z0-9_]+")       # what a scheme may take from `shared`, nothing else


def _no_duplicates(pairs: list) -> dict:
    keys = [k for k, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError(f"spec: a key given twice in one object: {sorted({k for k in keys if keys.count(k) > 1})}")
    return dict(pairs)


def _float(text: str) -> float:
    """A JSON number with a fraction or exponent, refused if the float it becomes does not print as the same
    decimal: schemes.exact_numbers reads such a number as str(float), so 1.00000000000000001 would reach the checker
    as 1.0. Such a number is written as a string ("1.00000000000000001")."""
    x = float(text)
    if not math.isfinite(x) or Fraction(str(x)) != Fraction(text):
        raise ValueError(f"spec: the number {text} is not the float it would be read as ({x!r}); write it as a string")
    return x


def loads(spec_bytes: bytes) -> dict:
    """The spec from its bytes, refusing a key given twice in one object (JSON keeps the last one silently) and a
    decimal that a float would round (`_float`)."""
    return json.loads(spec_bytes, object_pairs_hook=_no_duplicates, parse_float=_float)


def _keys(d: dict, allowed: set, where: str, required: set = frozenset()) -> None:
    """A key the format does not know is an error, not data to pass over: a typo must not drop a claim."""
    if not isinstance(d, dict):
        raise ValueError(f"{where}: not an object")
    if set(d) - allowed or required - set(d):
        raise ValueError(f"{where}: unknown keys {sorted(set(d) - allowed)}, missing {sorted(required - set(d))}")


def slugs(spec: dict) -> list[str]:
    """The scheme slugs in spec order: the file names of the rows (`<slug>.json`)."""
    _keys(spec, SPEC_KEYS, "spec", {"format", "system", "schemes"})
    if spec["format"] != FORMAT:
        raise ValueError(f"spec: format {spec['format']!r}, expected {FORMAT!r}")
    if not isinstance(spec["system"].get("slug"), str) or not SLUG.fullmatch(spec["system"]["slug"]):
        raise ValueError("system.slug: lower-case words joined by '-' (it names the output directory)")
    out = [s.get("slug") for s in spec["schemes"]]
    if any(not isinstance(s, str) or not SLUG.fullmatch(s) for s in out) or len(set(out)) != len(out):
        raise ValueError(f"spec: slugs must be distinct lower-case words joined by '-': {out}")
    return out


def scheme_rows(spec: dict) -> list[dict]:
    """One dict per scheme, in the format of today's schemes/*.json: name, the system's pde, scheme, named_claims,
    claims (its own and the shared blocks it names), test and params where it has them."""
    slugs(spec)
    system, shared = spec["system"], spec.get("shared", {})
    _keys(system, SYSTEM_KEYS, "system", {"pde"})
    rows = []
    for s in spec["schemes"]:
        _keys(s, SCHEME_KEYS, f"schemes.{s['slug']}", {"name", "scheme", "named_claims"})
        row = copy.deepcopy({"name": s["name"], "pde": system["pde"], "scheme": s["scheme"],
                             "named_claims": s["named_claims"]})
        row.update(copy.deepcopy({k: s[k] for k in ("claims", "test", "params") if k in s}))
        for path in s.get("shared", []):
            if not isinstance(path, str) or not SHARED_PATH.fullmatch(path):
                raise ValueError(f"schemes.{s['slug']}: shared path {path!r} is not 'test' or 'claims.<key>'")
            *outer, key = path.split(".")
            src, dst = shared, row
            for k in outer:
                src, dst = src[k], dst.setdefault(k, {})
            if key in dst:
                raise ValueError(f"schemes.{s['slug']}: {path} is both shared and its own")
            dst[key] = copy.deepcopy(src[key])
        rows.append(row)
    return rows


def identity_slugs(spec: dict) -> list[str]:
    """The slugs of the spec's identities in spec order (file names `<slug>.json`), distinct from the schemes'."""
    out = [s.get("slug") if isinstance(s, dict) else None for s in spec.get("identities", [])]
    taken = set(slugs(spec))
    if any(not isinstance(s, str) or not SLUG.fullmatch(s) or s in taken for s in out) or len(set(out)) != len(out):
        raise ValueError(f"identities: slugs must be distinct lower-case words joined by '-', no scheme's: {out}")
    return out


def identity_rows(spec: dict) -> list[dict]:
    """One stated-identity row per entry of `identities`, in the format of schemes/identity/*.json: name, the
    system's pde, the scheme block (of the named scheme, with its params, or the entry's own), named_claims
    ["stated_identity"] and the block."""
    names = identity_slugs(spec)
    schemes = {s["slug"]: s for s in spec["schemes"]}
    rows = []
    for slug, s in zip(names, spec.get("identities", [])):
        _keys(s, IDENTITY_KEYS, f"identities.{slug}", IDENTITY_KEYS)
        ref = s["scheme"]
        if isinstance(ref, str) and ref not in schemes:
            raise ValueError(f"identities.{slug}: scheme {ref!r} is no scheme of the spec")
        own = schemes[ref] if isinstance(ref, str) else {"scheme": ref}
        if not isinstance(own["scheme"], dict) or not isinstance(s["stated_identity"], dict):
            raise ValueError(f"identities.{slug}: scheme and stated_identity must be objects")
        lets = list(s["stated_identity"].get("let", {}))
        if lets != sorted(lets):        # `dump` sorts keys, and a later let may use an earlier one
            raise ValueError(f"identities.{slug}: let names must be in sorted order (the rows are written with "
                             f"sorted keys, which would change the order of substitution): {lets}")
        row = copy.deepcopy({"name": s["name"], "pde": spec["system"]["pde"], "scheme": own["scheme"]})
        row.update(copy.deepcopy({"params": own["params"]} if "params" in own else {}))
        row.update(named_claims=["stated_identity"], claims={"stated_identity": copy.deepcopy(s["stated_identity"])})
        rows.append(row)
    return rows


def licenses(spec: dict) -> dict:
    """scheme slug -> {"note", "identities": {identity slug: status}} for every scheme with `licensed_by`: each
    licensing identity is a flux_equality row about that scheme's flux (it carries the scheme's block as its
    left side, or states the flux as written as its target), and its status as `check` gives it must be VERIFIED,
    else ValueError: a written form is only swapped in on a proven equality."""
    rows = dict(zip(identity_slugs(spec), identity_rows(spec)))
    out = {}
    for s in spec["schemes"]:
        lic = s.get("licensed_by")
        if lic is None:
            continue
        _keys(lic, LICENSE_KEYS, f"schemes.{s['slug']}.licensed_by", LICENSE_KEYS)
        got = {}
        for name in lic["identities"]:
            row = rows.get(name)
            block = row["claims"]["stated_identity"] if row else {}
            lhs = row is not None and row["scheme"] == s["scheme"] and "lhs" not in block
            same = row is not None and row.get("params") == s.get("params")      # the flux as the row reads it
            if block.get("form") != "flux_equality" or not same or not (lhs or block.get("target") == s["scheme"].get(
                    "numerical_flux")):
                raise ValueError(f"schemes.{s['slug']}.licensed_by: {name!r} is no flux_equality identity of its flux")
            got[name] = next(r["status"] for r in check(row)["checks"] if r["check"] == "stated_identity")
            if got[name] != C.VERIFIED:
                raise ValueError(f"schemes.{s['slug']}.licensed_by: {name} is {got[name]}, not VERIFIED")
        out[s["slug"]] = {"note": lic["note"], "identities": got}
    return out


def _jobs(r: dict) -> list:
    """The statement makers lean_cert.certify uses for the check result r, with the guarantee label each would
    give: the same choice, in the same order (tests/test_spec_burgers.py compares the statements with what
    certify hands to Lean)."""
    cell = r["check"] in lean_cert.CELL_SCOPE and r["status"] == C.VERIFIED
    if cell and lean_cert._harten_form(r):
        return [(lean_cert.harten_obligations, lean_cert.LEAN)] + (
            [(lean_cert.cell_obligations, lean_cert.LEAN_CELLS)] if "cells" in r["witness"] else [])
    if cell:
        return [(lean_cert.cell_obligations, lean_cert.LEAN_CELLS)]
    if r["check"] in lean_cert.SCOPE and r["status"] in (C.VERIFIED, C.REFUTED):
        return [(lean_cert.obligations, lean_cert.LEAN)]
    if r["check"] in lean_cert.REF_SCOPE and r["status"] == C.REFUTED:
        return [(lean_cert.refutation_obligations, lean_cert.LEAN)]
    if r["check"] in lean_cert.CLASS_SCOPE and r["status"] == C.VERIFIED:
        return [(lean_cert.class_obligations, lean_cert.LEAN)]
    return []


def _bears_on(names: list, check_name: str) -> list[str]:
    """The named claims whose rows in the relation table read the check: 'claim (RELATION)' for a row of the check,
    'claim (required by its <check> row)' for a row that needs it VERIFIED."""
    out = []
    for n in names:
        rows = claims.CLAIMS[n][1]
        own = [row[1] for row in rows if row[0] == check_name]
        need = [row[0] for row in rows if len(row) > 3 and check_name in row[3]]
        out += [f"{n} ({', '.join(own)})"] * bool(own)
        out += [f"{n} (required by its {', '.join(need)} row{'s' * (len(need) > 1)})"] * bool(need)
    return out


def _label(make, label: str, r: dict) -> str:
    """The guarantee certify gives the row when every theorem of this maker's group is accepted: the label with the
    check's own caveat kept (the entropy check's "semi-discrete inequality only"); for the cells of a row whose TVD
    theorem goes through Harten's lemma, the cells label alone (certify's `cells_guarantee`)."""
    if make is lean_cert.cell_obligations and lean_cert._harten_form(r):
        return label
    g = r.get("guarantee") or ""
    return label + g[len(C.EXACT):] if g.startswith(C.EXACT) else label


def statements_of(names: list[str], rows: list[dict], reports: list[dict]) -> list[dict]:
    """The Lean statements lean_cert writes for the rows with these reports (as `check` gives them), one dict per
    theorem; a row lean_cert cannot state gives one dict with `not_stated` (certify's reason). The theorem names
    are those of one certify run over the rows in this order. The proofs (planner text) are left out: the
    statement is the trusted part."""
    out = []
    for i, (slug, row, report) in enumerate(zip(names, rows, reports, strict=True)):
        spec, report = exact_numbers(row), copy.deepcopy(report)
        for r in report["checks"]:
            for make, label in _jobs(r):
                head = {"scheme": slug, "scheme_name": row["name"], "check": r["check"], "status": r["status"],
                        "label": _label(make, label, r), "claims": _bears_on(row.get("named_claims", []), r["check"])}
                try:
                    obs = make(spec, r, f"s{i}")
                except (lean_cert.Unsupported, C.NotLinear, P.Undecided, KeyError, ValueError) as ex:
                    out.append({**head, "not_stated": str(ex)})
                    continue
                out += [{**head, "theorem": n, "statement": s} for n, s, _ in obs]
    return out


def lean_statements(spec: dict) -> list[dict]:
    """The Lean statements lean_cert would write for the spec's rows: each row is checked (`schemes.check`, which
    decides VERIFIED or REFUTED and so which statement stands for it), then stated as certify states it."""
    rows = scheme_rows(spec)
    return statements_of(slugs(spec), rows, [check(r) for r in rows])


def numerics_config(spec: dict) -> dict:
    """The solver binding, validated and normalised: every key the format names and no other, cfl_max_le and
    cfl_bound as the exact rationals they name (> 0, and not above the bound scheme's claims.monotone_cfl when it has
    one), bc sorted
    without repeats, and `spec_scheme` added: the generated row's name, pde, scheme and params of the scheme the
    binding names (the flux the solver's implied flux must equal; that the named riemann_solver implies that flux
    is the solver-link checker's question, not checked here)."""
    b = spec["solver_binding"]
    _keys(b, BINDING_KEYS, "solver_binding", BINDING_KEYS)
    req = b["required"]
    _keys(req, set(REQUIRED), "solver_binding.required", set(REQUIRED))
    for k, t in REQUIRED.items():
        if not isinstance(req[k], t) or (t is int and isinstance(req[k], bool)):
            raise ValueError(f"solver_binding.required.{k}: {req[k]!r} is not a {t.__name__}")
    cfls = {k: Fraction(req[k]) for k in RATIONALS}
    texts = [req[k] for k, t in REQUIRED.items() if t is str and k not in RATIONALS] + req["bc"]
    if min(cfls.values()) <= 0 or req["order"] < 1 or req["source_split"] < 0 or not req["bc"] or not all(
            isinstance(x, str) and x.strip() for x in texts):
        raise ValueError("solver_binding.required: cfl_max_le, cfl_bound > 0, order >= 1, source_split >= 0, and every name "
                         "(bc a non-empty list of them) a non-empty string")
    names = slugs(spec)
    if b["scheme"] not in names:
        raise ValueError(f"solver_binding.scheme: {b['scheme']!r} is no scheme of the spec ({names})")
    row = scheme_rows(spec)[names.index(b["scheme"])]
    for k in ("code", "solver", "riemann_solver"):
        if not isinstance(b[k], str) or not b[k].strip():
            raise ValueError(f"solver_binding.{k}: not a name")
    bound = row.get("claims", {}).get("monotone_cfl")
    for k, cfl in cfls.items():
        if bound is not None and cfl > Fraction(str(bound)):
            raise ValueError(f"solver_binding.required.{k} = {cfl} is above the scheme's claimed monotone CFL "
                             f"bound {bound}: the run would leave the range its claims are about")
    return {"code": b["code"], "solver": b["solver"], "riemann_solver": b["riemann_solver"], "scheme": b["scheme"],
            "required": {**req, **{k: str(c) for k, c in cfls.items()}, "bc": sorted(set(req["bc"]))},
            "spec_scheme": {k: row[k] for k in ("name", "pde", "scheme", "params") if k in row}}


ROW_ORDER = ("name", "pde", "scheme", "named_claims", "claims", "test", "params", "order", "shock_speed",
             "entropy_stability", "entropy_rarefaction", "monotone_cfl", "combined", "space", "time", "x0", "lams",
             "cases", "uL", "uR", "problem", "T", "lam", "kind", "mean", "amplitude")


def _row_order(x):
    """x with every object's keys in ROW_ORDER, any other key after them, sorted."""
    if isinstance(x, dict):
        rank = {k: i for i, k in enumerate(ROW_ORDER)}
        return {k: _row_order(x[k]) for k in sorted(x, key=lambda k: (rank.get(k, len(rank)), k))}
    return [_row_order(v) for v in x] if isinstance(x, list) else x


def dump(obj, row: bool = False) -> bytes:
    """The one JSON form of every generated file: sorted keys, indent 1, UTF-8, a final newline. A scheme row
    (`row`) keeps the key order of the hand-written schemes/*.json files instead (ROW_ORDER), so the eight Burgers
    rows are those files byte for byte and what was built from their bytes builds the same."""
    obj = _row_order(obj) if row else obj
    return (json.dumps(obj, indent=1, sort_keys=not row, ensure_ascii=False) + "\n").encode()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def artifacts(spec_bytes: bytes) -> list[tuple[str, object]]:
    """(file name, thunk giving its bytes) for every generated file, cheapest first, MANIFEST.json last. The
    MANIFEST records the generator, the sha256 of the spec bytes and of every other file. The thunks let `--check`
    stop at the first differing file before the costly ones (lean_statements.md runs the checker on every row)."""
    spec, sha = loads(spec_bytes), sha256(spec_bytes)
    head = (f"<!-- {LABEL}: written by {GENERATOR} from the spec with sha256 {sha}; do not edit -->\n\n")
    out = [("numerics_config.json", lambda: dump(numerics_config(spec)))]
    out += [(f"{s}.json", lambda row=row: dump(row, row=True)) for s, row in zip(slugs(spec), scheme_rows(spec))]
    out += [(f"{s}.json", lambda row=row: dump(row)) for s, row in zip(identity_slugs(spec), identity_rows(spec))]
    names, rows = slugs(spec), scheme_rows(spec)
    reports = functools.cache(lambda: [check(r) for r in rows])
    stmts = functools.cache(lambda: statements_of(names, rows, reports()))
    out.append(("lean_statements.md", lambda: (head + render(stmts())).encode()))
    from . import convergence
    out += convergence.artifacts(spec, sha, head, names, rows, reports, stmts)
    made: dict = {}

    def get(name, make):
        if name not in made:
            made[name] = make()
        return made[name]
    files = [(n, functools.partial(get, n, f)) for n, f in out]

    def manifest():
        return dump({"generator": GENERATOR, "label": f"{LABEL}: regenerate with python -m {GENERATOR}, never edit",
                     "spec_sha256": sha, "system": spec["system"].get("slug"),
                     "files": {n: sha256(g()) for n, g in files}, "licensed_by": licenses(spec)})
    return files + [("MANIFEST.json", manifest)]

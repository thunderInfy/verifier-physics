"""Usage:
    uv run python benchmark/later_readings/empty_set_sweep.py            # the sweep now against the committed table
    uv run python benchmark/later_readings/empty_set_sweep.py --write    # write the table
    ... empty_set_sweep.py [--write] --table PATH                        # the same, against / into PATH
    ... empty_set_sweep.py [--write] --pin COMMIT --table PATH           # at another pin (key file: spec_keys.json)

The empty-set sweep. A claim of the checker is a universal statement over a set the spec gives: every nu of a
range, every state inside a bound, every member of a list (hypotheses, conditions, cases). Where the spec makes
that set empty and nothing asks for a member, the statement is true of nothing and a check can still answer
`VERIFIED`. docs/FAULTS.md has the inputs that were found by reading. This script builds the others: for every
claim kind of the two layers and every key the key file of the pin (benchmark/later_readings/spec_keys_dbcf669.json,
the key file as it was at dbcf669; see KEY_FILE) lists for it
whose value is a range, a bound or a list, it writes the inputs that empty the set

- a range: `["1", "0"]` (reversed, both ends inside the usual range) and `["2", "1"]` (reversed, outside it);
- a bound: `"0"` and `"-1"` (only `"-1"` where the documents allow 0);
- a list: `[]`;

into the smallest specs of the kind (the minimal block of the kind's row in the per-kind table of
docs/spec-format.md or docs/reconstruction-spec-format.md, on each carrier of CARRIERS), and runs `check` of the
layer on each, twice: on `physverify/` of the pin (`git archive`, extracted into a scratch directory and imported
in a subprocess under `python -S`) and on the working tree. Per input it records the verdict of the kind's claim,
or the exception, or `not run` with the reason, and whether the validation of the later-readings runner
(benchmark/run_later.py, `validate`, at the pin) refuses the spec.

The key file types a range, a bound and a list (`nonempty_list`, refused by the runner's validation when empty,
or `list`). `list_keys` derives "list" from the Type cell of the documents' key tables (`list`, `lists`, `list
of ...`), by the splitting rule of the runner's generator, and the test compares the two.

The table is benchmark/later_readings/empty_set_sweep.json, the record written before the key-path batch (cited
by benchmark/READING_POLICY_PREREG.md and read by the paper's numbers; not rewritten). The table of the working
tree after the batch is benchmark/differential/fix1/empty_set_sweep_after.json (`--table`), same pin column;
tests/test_empty_set_sweep.py compares that one with what the sweep gives and states which inputs read `VERIFIED`. Test code, not trusted code: nothing under physverify/
imports it."""

from __future__ import annotations

import copy
import importlib.util
import json
import os
import re
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PIN = "dbcf669"
# The key file of dbcf669, the pin of this sweep: a byte copy of spec_keys.json as it was before the pin amendment of
# v4 (2026-12-01, sha256 80abacb3...). spec_keys.json now also holds the keys of the seven class kinds, which
# dbcf669 does not have; they are not swept here (a sweep of them would run at the checker of the v4 pin)
KEY_FILE = HERE / "spec_keys_dbcf669.json"
DEFAULT_PIN, DEFAULT_KEY_FILE = PIN, KEY_FILE
# the v4 pin and its key file: a byte copy of spec_keys.json as the pin amendment of v4 left it (sha256 65fe01eab5be...)
V4_PIN, V4_KEY_FILE = "49ecde2ca192d7496d1b46e32b5c3015eda6ca0b", HERE / "spec_keys_49ecde2.json"
TABLE = HERE / "empty_set_sweep.json"
AFTER = ROOT / "benchmark" / "differential" / "fix1" / "empty_set_sweep_after.json"
RUNNER = ROOT / "benchmark" / "run_later.py"
DOCS = {"schemes": "docs/spec-format.md", "reconstruction": "docs/reconstruction-spec-format.md"}
CAP = 120                       # seconds for one input; an input over it is recorded as `not run`
VERIFIED = "VERIFIED"
RANGE, BOUND, LIST = "range", "bound", "list"
# the key file's names for its types (read from the file, compared with the runner's in the test)
RANGE_TYPES, ALLOWS_0 = ("range", "nonnegative_range"), "nonnegative_number"
BOUND_TYPES = ("positive_number", ALLOWS_0)
LIST_TYPES = ("nonempty_list", "list")
INPUTS = {RANGE: (("reversed, inside", ["1", "0"]), ("reversed, outside", ["2", "1"])),
          BOUND: (("zero", "0"), ("negative", "-1")),
          LIST: (("empty list", []),)}

# The schemes a `claims` block is put on. The per-kind table of the scheme document gives a minimal `claims`
# block and no scheme, and what a key does depends on the form of the scheme (`tvd_cfl` with lo > hi raises on a
# numerical flux and is read on an update), so every kind is swept on each carrier of its family
UPWIND = {"pde": {"flux": "a*u"}, "params": {"a": "1"}}
BURGERS = {"pde": {"flux": "u^2/2"}}
CARRIERS = {
    "upwind, flux": {**UPWIND, "scheme": {"numerical_flux": "a*uL"}},
    "upwind, update": {**UPWIND, "scheme": {"update": "u0 - a*lam*(u0 - um1)"}},
    "Lax-Friedrichs, flux": {**UPWIND, "scheme": {"numerical_flux": "a*(uL + uR)/2 - (uR - uL)/(2*lam)"}},
    "minmod limiter, flux": {**UPWIND, "scheme": {"numerical_flux": "a*uL + a/2*(1 - a*lam)*minmod(uR - uL, uL - uLL)"}},
    "Burgers, Engquist-Osher flux": {**BURGERS, "scheme": {"numerical_flux": "max(uL, 0)^2/2 + min(uR, 0)^2/2"}},
    "Burgers, Lax-Friedrichs flux": {**BURGERS, "scheme": {"numerical_flux": "(uL^2 + uR^2)/4 - (uR - uL)/(2*lam)"}},
    "Burgers, upwind update": {**BURGERS,"scheme": {"update": "u0 - lam*(u0^2/2 - um1^2/2)"}},
    "shallow water, Lax-Friedrichs": {
        "pde": {"state": ["h", "m"], "flux": ["m", "m^2/h + g*h^2/2"], "parameters": {"g": "positive"},
                "domain": {"h": "positive"}},
        "scheme": {"numerical_flux": ["(mL + mR)/2 - (hR - hL)/(2*lam)",
                                      "(mL^2/hL + g*hL^2/2 + mR^2/hR + g*hR^2/2)/2 - (mR - mL)/(2*lam)"]}},
    "no scheme (a class claim)": {},
}
SCALAR = tuple(n for n in CARRIERS if n.startswith(("upwind", "Lax", "minmod", "Burgers")))
SYSTEM_KINDS = ("hyperbolic", "positive_depth_under_cfl", "converges_to_riemann_solution")
CLASS_KINDS = ("ssp_class_preserves", "ssp_coefficient", "tvd_monotone_class", "tvd_limiter_class",
               # the seven class kinds of the v4 pin amendment (not in the key file of dbcf669, so not swept there)
               "local_max_principle_monotone_class", "tvd_monotone_class_exists",
               "local_max_principle_monotone_class_exists", "tvd_limiter_class_exists", "ssp_class_preserves_exists",
               "godunov_order_barrier", "conservation_class")
# the one block of the scheme format that no minimal block of the per-kind table holds
EXTRA_BLOCKS = {"entropy_rarefaction": {"cases": [{"uL": "-1", "uR": "1", "T": "1/10"}]}}
# the shock study is a float run on fixed grids up to the final time of each case, and it runs whenever its block
# is present: the cases of the documents' minimal blocks are run to this time instead of theirs (T = 1)
SHOCK_T = "1/10"
# the float order studies need a `test` block; the smallest grids the studies accept
TEST = {"problem": {"kind": "advection-sine", "speed": 1}, "T": 0.125, "lam": 0.5, "grids": [8, 16, 32]}
ORDER_KINDS = ("converges_order_p", "converges_order_p_l1", "converges_order_p_linf")
# reconstruction: the minimal spec of the order kind has linear weights, which read neither beta, q, tau nor
# eps; the keys of the other weights are swept on these two (the second and third tagged blocks of the document)
WEIGHTS = {"candidates": ["(-vm1 + 3*v0)/2", "(v0 + vp1)/2"], "data": "cell_averages", "target": "value"}
ORDER_CARRIERS = {
    "Jiang-Shu weights, eps = c*dx^m": (
        {**WEIGHTS, "weights": {"kind": "js", "d": ["1/3", "2/3"], "beta": ["(v0 - vm1)^2", "(vp1 - v0)^2"], "q": 2}},
        {"claim": "reconstruction_order_p", "p": 3, "regime": "generic", "eps": {"c": "1e-6", "m": 0}}),
    "WENO-Z weights, eps = 0": (
        {**WEIGHTS, "weights": {"kind": "z", "d": ["1/3", "2/3"], "beta": ["(v0 - vm1)^2", "(vp1 - v0)^2"], "q": 1,
                                "tau": [0, 1]}},
        {"claim": "reconstruction_order_p", "p": 3, "regime": "generic", "eps": "0"}),
}
MINIMAL = "the minimal spec of the document"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def runner():
    """The later-readings runner, imported and not changed (its table reader and its tick pattern are used)."""
    return _load("run_later_for_the_sweep", RUNNER)


# ---------------------------------------------------------------- what is swept (no physverify here)

def list_keys(L, root: Path = ROOT) -> list[str]:
    """The keys whose Type cell in a key table of the two documents says `list`. A cell that names several keys
    gives their types in order, separated by `;`, or one type for all (the rule of the runner's `_types`)."""
    out = []
    for layer, regions in (("schemes", ("claims-keys",)), ("reconstruction", ("claims-keys", "reconstruction-keys"))):
        text = (root / DOCS[layer]).read_text()
        for region in regions:
            for row in L._doc_table(text, region, DOCS[layer]):
                keys, parts = L.TICK.findall(row[0]), [x.strip() for x in row[1].split(";")]
                out += [k for k, part in zip(keys, parts if len(parts) == len(keys) else [row[1]] * len(keys))
                        if re.search(r"\blists?\b", part)]
    # only keys of the key file of the pin (KEY_FILE): the keys of the class kinds added after dbcf669 are left out
    known = {k for v in json.loads(KEY_FILE.read_text())["kinds"].values() for k in v["keys"]}
    return [k for k in out if k in known]


def swept_type(K: dict, lists: list[str], key: str) -> str | None:
    """range, bound or list for a key that is swept; None for any other. The key file's type wins: `claims[].lam`
    is a list of two numbers in its document and a range in the key file."""
    typ = K["types"].get(key)
    return RANGE if typ in RANGE_TYPES else BOUND if typ in BOUND_TYPES else LIST if key in lists else None


def pairs(K: dict, lists: list[str]) -> list[tuple[str, str]]:
    """Every (kind, key) of the key file whose key is a range, a bound or a list."""
    return [(kind, key) for kind, v in K["kinds"].items() for key in v["keys"] if swept_type(K, lists, key)]


def minimal(L, root: Path = ROOT) -> dict:
    """{kind: the JSON of the last cell of its row in the per-kind table of its document}: a `claims` block for a
    scheme kind, a whole spec for a reconstruction kind."""
    out = {}
    for layer in DOCS:
        for row in L._doc_table((root / DOCS[layer]).read_text(), "claim-kinds", DOCS[layer]):
            out.update({kind: json.loads(row[2].strip("`")) for kind in L.TICK.findall(row[0])})
    # only the kinds of the key file of the pin (KEY_FILE), as in list_keys
    known = json.loads(KEY_FILE.read_text())["kinds"]
    return {kind: block for kind, block in out.items() if kind in known}


def carriers(kind: str) -> tuple:
    return ("no scheme (a class claim)",) if kind in CLASS_KINDS else \
        ("shallow water, Lax-Friedrichs",) if kind in SYSTEM_KINDS else SCALAR


def _blocks(mini: dict, K: dict) -> dict:
    """{block name: a block that holds its required keys}, from the minimal blocks of all scheme kinds (the
    first that has it) and EXTRA_BLOCKS: what a key of a block the kind's own minimal block lacks is put into."""
    out = dict(EXTRA_BLOCKS)
    for kind, block in mini.items():
        if K["kinds"][kind]["layer"] == "schemes":
            for name, value in block.items():
                if isinstance(value, dict) and value:
                    out.setdefault(name, value)
    return out


def scheme_spec(K: dict, mini: dict, kind: str, carrier: str, key: str | None = None, value=None) -> dict:
    """The carrier with the kind's minimal `claims` block and the kind as its one named claim; with `key`, the
    value put at that key (inside its block, which is added with its required keys if the minimal block has
    none)."""
    spec = {"name": f"{kind} on {carrier}", **copy.deepcopy(CARRIERS[carrier]), "named_claims": [kind],
            "claims": copy.deepcopy(mini[kind])}
    if kind in ORDER_KINDS:
        spec["test"] = copy.deepcopy(TEST)
    for case in spec["claims"].get("shock_speed", {}).get("cases", []):
        case["T"] = SHOCK_T
    if key is not None:
        path = key.removeprefix("claims.").split(".")
        if len(path) == 2:
            spec["claims"].setdefault(path[0], copy.deepcopy(_blocks(mini, K).get(path[0], {})))
            spec["claims"][path[0]][path[1]] = value
        else:
            spec["claims"][path[0]] = value
    return spec


def reconstruction_spec(mini: dict, kind: str, carrier: str, key: str | None = None, value=None) -> dict:
    """The minimal spec of the kind (or, for the order kind, one of ORDER_CARRIERS) with the value at the key: a
    key `claims[].x` in the one claim entry, a key `reconstruction.x` in the reconstruction object."""
    spec = copy.deepcopy(mini[kind])
    if carrier != MINIMAL:
        rec, entry = copy.deepcopy(ORDER_CARRIERS[carrier])
        spec = {"reconstruction": rec, "claims": [entry]}
    if key is not None:
        where = spec["claims"][0] if key.startswith("claims[].") else spec["reconstruction"]
        path = key.removeprefix("claims[].").removeprefix("reconstruction.").split(".")
        for part in path[:-1]:
            where = where.setdefault(part, {}) if isinstance(where.get(part, {}), dict) else where
        where[path[-1]] = value
    return spec


def reads(spec: dict, key: str) -> bool:
    """Whether a reconstruction carrier has the key (a key its weights do not have is not swept on it)."""
    where = spec["claims"][0] if key.startswith("claims[].") else spec["reconstruction"]
    for part in key.removeprefix("claims[].").removeprefix("reconstruction.").split("."):
        if not isinstance(where, dict) or part not in where:
            return False
        where = where[part]
    return True


def jobs(K: dict, L) -> tuple[list[dict], list[dict]]:
    """(the carriers as they are, the inputs): each a list of {kind, carrier, spec} and, for an input, {key,
    type, input, value}. Only a kind with a swept key has carriers. For a reconstruction kind the minimal spec
    is the carrier; a key the minimal spec does not hold is swept on the ORDER_CARRIERS that hold it, and on the
    minimal spec if none does."""
    lists, mini = list_keys(L), minimal(L)
    base, out = [], []
    for kind, v in K["kinds"].items():
        scheme = v["layer"] == "schemes"
        names = carriers(kind) if scheme else (MINIMAL, *(ORDER_CARRIERS if kind == "reconstruction_order_p" else ()))
        make = (lambda c, *a, kind=kind: scheme_spec(K, mini, kind, c, *a)) if scheme else \
            (lambda c, *a, kind=kind: reconstruction_spec(mini, kind, c, *a))
        swept = [k for k in v["keys"] if swept_type(K, lists, k)]
        base += [{"kind": kind, "carrier": c, "spec": make(c)} for c in names if swept]
        for key in swept:
            typ = swept_type(K, lists, key)
            on = names if scheme else [c for c in names if reads(make(c), key)] or [MINIMAL]
            for c in on:
                for label, value in INPUTS[typ]:
                    if typ == BOUND and label == "zero" and K["types"][key] == ALLOWS_0:
                        continue                         # the documents allow 0 here
                    out.append({"kind": kind, "key": key, "type": typ, "input": label, "value": value, "carrier": c,
                                "spec": make(c, key, value)})
    return base, out


# ---------------------------------------------------------------- running one tree (the subprocess)

def child(jobs_path: Path, runner_path: str | None, keys_path: str | None) -> None:
    """Under `python -S`, PYTHONPATH on one tree: per job the verdict of the kind's claim from `check` of its
    layer, or the exception, or `not run`; with a runner, also what its `validate` says of the spec used for the
    kind (a one-entry bundle: the spec, and the kind of its one entry)."""
    import signal

    import physverify
    from physverify import expr, reconstruction, schemes
    from physverify.schemes import claims as C

    class TooLong(Exception):
        pass

    def stop(*_):
        raise TooLong

    L = _load("run_later_in_the_sweep", Path(runner_path)) if runner_path else None
    K = json.loads(Path(keys_path).read_text()) if keys_path else None
    P = {"expr": expr, "reconstruction": reconstruction, "C": C}
    out = []
    for job in json.loads(jobs_path.read_text()):
        kind, spec = job["kind"], job["spec"]
        signal.signal(signal.SIGALRM, stop)
        signal.alarm(CAP)
        try:
            got = (reconstruction if kind in reconstruction.CLAIMS else schemes).check(copy.deepcopy(spec))["claims"]
            mine = next(v for v in got if v["claim"] == kind)
            res = {"verdict": mine["verdict"], "decided_by": list(mine.get("decided_by", []))}
        except TooLong:
            res = {"not_run": f"no answer within {CAP} s"}
        except Exception as ex:  # noqa: BLE001: the exception is the record
            res = {"raises": f"{type(ex).__name__}: {ex}"}
        finally:
            signal.alarm(0)
        if L:
            v = L.validate(P, K, "s", copy.deepcopy(spec), [kind])
            res["validation"] = v if v == L.OK else list(v)
        out.append(res)
    print(json.dumps({"file": physverify.__file__, "results": out}))


def run_tree(tree: Path, js: list[dict], validate: bool = False) -> list[dict]:
    """The jobs on `physverify/` under `tree`, in a subprocess that can import nothing else of ours."""
    with tempfile.TemporaryDirectory(prefix="empty-set-sweep-") as tmp:
        path = Path(tmp) / "jobs.json"
        path.write_text(json.dumps([{"kind": j["kind"], "spec": j["spec"]} for j in js]))
        site = {sysconfig.get_paths()[k] for k in ("purelib", "platlib")}
        env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(tree), *sorted(site)]), "PYTHONHASHSEED": "0"}
        args = [sys.executable, "-S", str(Path(__file__).resolve()), "--child", str(path)]
        args += [str(RUNNER), str(KEY_FILE)] if validate else []
        run = subprocess.run(args, cwd=tmp, env=env, capture_output=True, text=True)
    if run.returncode:
        raise RuntimeError(run.stderr[-3000:])
    got = json.loads(run.stdout.strip().splitlines()[-1])
    if not Path(got["file"]).resolve().is_relative_to(tree.resolve()):
        raise RuntimeError(f"physverify was imported from {got['file']}, not from {tree}")
    return got["results"]


def use_pin(commit: str) -> None:
    """Sweep at `commit` instead of dbcf669. dbcf669 keeps its byte copy, so the committed record is what the
    default gives; the v4 pin (49ecde2) keeps its own (spec_keys_49ecde2.json: spec_keys.json before the line of
    2026-12-02 added the incremental-form kinds, which 49ecde2 does not have); any other pin reads the key file of
    the working tree (benchmark/later_readings/spec_keys.json)."""
    global PIN, KEY_FILE
    PIN = commit
    KEY_FILE = (DEFAULT_KEY_FILE if commit == DEFAULT_PIN else V4_KEY_FILE if V4_PIN.startswith(commit[:7])
                else HERE / "spec_keys.json")


def has_pin(root: Path = ROOT) -> bool:
    return subprocess.run(["git", "cat-file", "-e", PIN + "^{commit}"], cwd=root, capture_output=True).returncode == 0


def pin_tree(into: Path, root: Path = ROOT) -> Path:
    archive = subprocess.run(["git", "archive", PIN, "physverify"], cwd=root, capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(into)], input=archive, check=True)
    return into


def _word(res: dict) -> str:
    """One string per result: the verdict word, `raises <Type>: <message>`, or `not run: <reason>`."""
    return res["verdict"] if "verdict" in res else f"raises {res['raises']}" if "raises" in res else f"not run: {res['not_run']}"


def sweep(pin: Path, root: Path = ROOT) -> dict:
    """The table. `pin` is a directory that holds `physverify/` of the pin."""
    K, L = json.loads(KEY_FILE.read_text()), runner()
    base, inputs = jobs(K, L)
    at_pin, on_main = run_tree(pin, base + inputs, validate=True), run_tree(root, base + inputs)
    n = len(base)
    rows = lambda js, a, b: [{**{k: j[k] for k in j if k != "spec"}, "at_pin": _word(x), "on_main": _word(y),  # noqa: E731
                              "decided_by": {"at_pin": x.get("decided_by", []), "on_main": y.get("decided_by", [])},
                              "refused_by_validation": x["validation"] != L.OK} for j, x, y in zip(js, a, b)]
    return {"about": "The empty-set sweep (benchmark/later_readings/empty_set_sweep.py --write; never edited by hand): "
                     "every key of the key file whose value is a range, a bound or a list, given the value that "
                     f"empties the set the claim quantifies over, on the smallest specs of its kind. `at_pin`: the "
                     f"verdict of the kind's claim from `check` at {PIN}, or the exception, or `not run`. `on_main`: "
                     "the same on the tree the table was written from. `decided_by`: the checks a verdict of the "
                     "scheme layer names as deciding it (the reconstruction layer names none). "
                     "`refused_by_validation`: whether `validate` "
                     "of benchmark/run_later.py, at the pin, refuses the spec used for the kind. `carriers`: the "
                     "specs the inputs were put into, as they are, with the same columns. The specs themselves "
                     "are not kept here (a file under benchmark/ that held them would be counted among the "
                     "committed specs): `jobs` of the script builds them, in the order of this table.",
            "pin": PIN, "spec_keys_sha256": L.sha256(KEY_FILE.read_bytes()),
            "list_keys": list_keys(L), "pairs": [list(p) for p in pairs(K, list_keys(L))],
            "carriers": rows(base, at_pin[:n], on_main[:n]), "inputs": rows(inputs, at_pin[n:], on_main[n:])}


# ---------------------------------------------------------------- the committed specs (no physverify here)

NOT_OPENED = ("benchmark/outside_v3/", "benchmark/outside_v4/")      # the two sets whose specs nobody here reads


def empties(typ: str, key_type: str, value) -> bool:
    """Whether a committed value is one of the sweep's: a range with lo > hi, a bound <= 0 (< 0 where 0 is
    allowed), an empty list. A value that is no number is not."""
    from fractions import Fraction

    def num(x):
        try:
            return None if isinstance(x, bool) or not isinstance(x, (int, float, str)) else Fraction(x)
        except (ValueError, ZeroDivisionError):
            return None
    if typ == LIST:
        return value == []
    if typ == RANGE:
        ends = [num(x) for x in value] if isinstance(value, list) and len(value) == 2 else [None]
        return None not in ends and ends[0] > ends[1]
    x = num(value)
    return x is not None and (x < 0 or (x == 0 and key_type != ALLOWS_0))


def scan(root: Path = ROOT, names: list[str] | None = None) -> dict:
    """Every committed JSON and JSON-lines file outside NOT_OPENED (the sweep's table holds no spec), or the
    files of `names` where it is given, searched
    at any depth and wherever it stands (a spec, a `claims` block kept in a readings or verdict file) for the
    swept keys: a key `claims.a.b` is `b` in the value of any `a`, a key `claims[].x` is `x` in any object that
    has `claim`, a key `reconstruction.x` is `x` in the value of any `reconstruction`. Per swept key: how many
    values the files hold, and how many of them empty the set. {"files": n, "keys": {key: [values, emptying]},
    "where": [(file, key, value) of each emptying one], "not_json": how many documents (a file, or a line of a
    JSON-lines file) are no JSON}."""
    if names is None:
        names = subprocess.run(["git", "ls-files", "*.json", "*.jsonl"], cwd=root, capture_output=True, text=True,
                               check=True).stdout.split("\n")
        names = [n for n in names if n and not n.startswith(NOT_OPENED)]
    count, where, walk = _walker()
    not_json = 0
    for n in names:
        text = (root / n).read_text()
        for doc in (text.splitlines() if n.endswith(".jsonl") else [text]):
            try:
                walk(json.loads(doc), n)
            except ValueError:
                not_json += 1                            # not JSON: no spec
    return {"files": len(names), "keys": count, "where": where, "not_json": not_json}


def _walker():
    """(count, where, walk): `walk(object, name)` adds what the object holds of the swept keys to `count` ({key:
    [values, emptying]}) and to `where` ([(name, key, value) of each emptying one]), by the rule of `scan`."""
    K, L = json.loads(KEY_FILE.read_text()), runner()
    lists = list_keys(L)
    keys = sorted({key for _, key in pairs(K, lists)})
    count, where = {k: [0, 0] for k in keys}, []

    def at(obj, path):
        for part in path:
            if not isinstance(obj, dict) or part not in obj:
                return []
            obj = obj[part]
        return [obj]

    def walk(x, name):
        if isinstance(x, list):
            for y in x:
                walk(y, name)
        if not isinstance(x, dict):
            return
        for y in x.values():
            walk(y, name)
        for key in keys:
            if key.startswith("claims."):
                got = at(x, key.removeprefix("claims.").split("."))
            elif key.startswith("claims[]."):
                got = at(x, key.removeprefix("claims[].").split(".")) if "claim" in x else []
            else:
                got = at(x.get("reconstruction"), key.removeprefix("reconstruction.").split("."))
            for v in got:
                count[key][0] += 1
                if empties(swept_type(K, lists, key), K["types"][key], v):
                    count[key][1] += 1
                    where.append((name, key, v))

    return count, where, walk


def _by_type(keys: dict) -> dict:
    """{key: [values, emptying]} summed per type of key: {"range": [v, e], "bound": [v, e], "list": [v, e]}."""
    K, lists = json.loads(KEY_FILE.read_text()), list_keys(runner())
    out = {RANGE: [0, 0], BOUND: [0, 0], LIST: [0, 0]}
    for key, (values, emptying) in keys.items():
        typ = swept_type(K, lists, key)
        out[typ] = [out[typ][0] + values, out[typ][1] + emptying]
    return out


# ---------------------------------------------------------------- the specs of the first reading of set 3

SET_3_SPECS = "benchmark/outside_v3/specs/"


def scan_set_3(root: Path = ROOT) -> dict:
    """`scan`, with the same keys, on the committed spec files of the first reading of outside set 3 (the files
    `benchmark/outside_v3/specs/*.json`, and no other file of NOT_OPENED), as a group counted apart from the
    scan above. That set is not displayed to anybody before its later reading, so this gives INTEGERS ONLY and
    keeps no file name, key or value: {"files": n, "not_json": n, "keys": how many of the swept keys have a
    value there, "range" / "bound" / "list": [values, emptying]}. Print nothing else of it."""
    names = subprocess.run(["git", "ls-files", SET_3_SPECS + "*.json"], cwd=root, capture_output=True, text=True,
                           check=True).stdout.split("\n")
    names = [n for n in names if n and "/" not in n.removeprefix(SET_3_SPECS)]
    got = scan(root, names)
    return {"files": got["files"], "not_json": got["not_json"],
            "keys": sum(1 for v, _ in got["keys"].values() if v), **_by_type(got["keys"])}


# ---------------------------------------------------------------- the specs the scorers of the outside sets ran

# The scorer of each set, and the files it reads the blind readings and stores their verdicts in. No scorer runs
# a spec file as it stands: each formal component of a reading names a spec file, an `override` (deep-merged
# into the file) and, for a reconstruction claim, `params` (the claim entry is {"claim": kind, **params}); one
# checker call per distinct (file, override, params). That triple is a scored spec here.
SCORERS = {1: ("benchmark/outside/run_heldout.py", ("heldout_readings.json", "heldout_readings_a2.json"),
               "heldout_verdicts.json"),
           2: ("benchmark/outside_v2/run_v2.py", ("readings.json", "readings_a2.json"), "verdicts_new.json"),
           3: ("benchmark/outside_v3/run_v3.py", ("readings.json", "readings_a2.json"), "verdicts_new.json")}


def _scored(n: int, root: Path) -> tuple[dict, int]:
    """({key: {"path", "override", "params", "claims", "behind"}}, components whose verdict the verdict file
    does not hold) for the two blind readers of set `n`, by the functions of the set's scorer (`load`, `formal`,
    `key`, `spec_path`; `a2_formal` for the second reader of set 1). `behind`: the spec is a component of a
    reading whose stored verdict is VERIFIED (in set 3: the instance verdict or the sentence verdict)."""
    script, (file_1, file_2), verdict_file = SCORERS[n]
    S = _load(f"scorer_of_set_{n}_for_the_scan", root / script)
    stored = json.loads((root / script).with_name(verdict_file).read_text())
    specs, missing = {}, 0

    def add(key, path, c, behind):
        s = specs.setdefault(key, {"path": path, "override": c.get("override", {}), "params": c.get("params", {}),
                                   "claims": [], "behind": False})
        s["claims"] += [c["claim"]] if c["claim"] not in s["claims"] else []
        s["behind"] = s["behind"] or behind

    if n == 1:
        where = str(S.SPECS.relative_to(S.ROOT)) + "/"
        first = S.load(file_1)
        rows = {r["id"]: r for r in stored["rows"]}
        for e in first["items"]:
            for r, out in zip(e["readings"], rows[e["id"]]["readings"], strict=True):
                for c in S.formal(r):
                    add(S.key(c), where + c["spec"], c, out["verdict"] == VERIFIED)
        # the second reader: only the verdict of the first reading of a field is stored (`a2_sensitivity`)
        said = {(x["id"], x["field"]) for x in stored["a2_sensitivity"] if x["A2_verdict"] == VERIFIED}
        known = {(x["id"], x["field"]) for x in stored["a2_sensitivity"]}
        for e in map(S.a2_formal, S.load(file_2)["items"]):
            for i, r in enumerate(e["readings"]):
                mine = [f for f in S.D.fields_of(r)
                        if r is next(x for x in e["readings"] if f in S.D.fields_of(x))]
                missing += len(S.formal(r)) if not any((e["id"], f) in known for f in mine) else 0
                for c in S.formal(r):
                    add(S.key(c), where + c["spec"], c, any((e["id"], f) in said for f in mine))
        return specs, missing
    for reader, name in (("a1", file_1), ("a2", file_2)):
        rows = {(r["id"], r["index"]): r for r in stored[reader]["readings"]}
        for e in S.load(name)["items"]:
            for i, r in enumerate(e["readings"]):
                row = rows.get((e["id"], i), {})
                for c in S.formal(r):
                    key = S.key(c, e["id"])
                    missing += c["claim"] not in stored[reader]["groups"].get(key, {})
                    add(key, S.spec_path(c, e["id"]), c, VERIFIED in (row.get("verdict"), row.get("sentence_verdict")))
    return specs, missing


def scan_scored(n: int, root: Path = ROOT) -> dict:
    """`scan`'s walk, with the same keys, on every spec the scorer of outside set `n` (1, 2 or 3) ran for the
    blind readings of its two readers: the spec file with the override deep-merged into it, and the claim
    entries built from `params`. INTEGERS ONLY, for every set (set 3 is displayed to nobody before its later
    reading; of it this opens the two readings files, `verdicts_new.json` and the spec files the components
    name under SET_3_SPECS, and nothing else; of set 4 nothing):
    {"specs": distinct (file, override, params), "spec_files": distinct files among them, "with_override",
    "with_params": how many have one, "behind_verified": specs that are a component of a reading whose stored
    verdict is VERIFIED, "behind_verified_scanned": how many of those were scanned, "not_scanned": specs whose
    file is under NOT_OPENED and not under SET_3_SPECS, or is no JSON, "not_in_verdicts": components whose
    verdict the verdict file does not hold, "range" / "bound" / "list": [values, emptying], a value of a file
    counted once per spec that uses the file}. Print nothing else of set 3."""
    try:
        specs, missing = _scored(n, root)
    except Exception as ex:  # noqa: BLE001: a message of the scorer's can hold an item id; the type only
        raise RuntimeError(f"the scorer's functions failed on set {n}: {type(ex).__name__}") from None
    count, _, walk = _walker()

    def merge(base, override):                           # the one merge of the three scorers (`deep_merge`)
        if isinstance(base, dict) and isinstance(override, dict):
            return {**base, **{k: merge(base[k], v) if k in base else v for k, v in override.items()}}
        return override

    scanned = []
    for key, s in specs.items():
        if s["path"].startswith(NOT_OPENED) and not (n == 3 and s["path"].startswith(SET_3_SPECS)):
            continue
        try:
            spec = merge(json.loads((root / s["path"]).read_text()), s["override"])
        except ValueError:
            continue
        walk([spec, [{"claim": kind, **s["params"]} for kind in s["claims"]] if s["params"] else []], "")
        scanned.append(key)
    return {"specs": len(specs), "spec_files": len({s["path"] for s in specs.values()}),
            "with_override": sum(1 for s in specs.values() if s["override"]),
            "with_params": sum(1 for s in specs.values() if s["params"]),
            "behind_verified": sum(1 for s in specs.values() if s["behind"]),
            "behind_verified_scanned": sum(1 for k in scanned if specs[k]["behind"]),
            "not_scanned": len(specs) - len(scanned), "not_in_verdicts": missing, **_by_type(count)}


def text_of(table: dict) -> str:
    return json.dumps(table, indent=1, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    if "--child" in argv:
        rest = argv[argv.index("--child") + 1:]
        child(Path(rest[0]), *(rest[1:3] if len(rest) >= 3 else (None, None)))
        return 0
    if "--pin" in argv:
        use_pin(argv[argv.index("--pin") + 1])
    if not has_pin():
        print(f"commit {PIN} is not in this checkout: the sweep needs the pin's code")
        return 2
    with tempfile.TemporaryDirectory(prefix="empty-set-pin-") as tmp:
        text = text_of(sweep(pin_tree(Path(tmp))))
    table = Path(argv[argv.index("--table") + 1]).resolve() if "--table" in argv else TABLE
    if "--write" in argv:
        table.write_text(text)
    same = table.is_file() and table.read_text() == text
    print(f"{table}: " + ("is what the sweep gives" if same else "NOT what the sweep gives (run with --write)"))
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

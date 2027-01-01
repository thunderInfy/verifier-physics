"""The spec keys that no check reads: the warning (physverify/spec_keys.py), the rule that one under `pde` or `scheme`
makes the named claims about them UNKNOWN (physverify/schemes/step_keys.py), and the two tests that keep the table true.

Against the document: the table has exactly the keys that docs/spec-format.md documents.
Against the code: the checks run on specs wrapped in a dict that records its reads. Every key read must be in the table,
and every key of the table must be read by one of the runs. The recorder does not see
  - reads of a plain copy: after `{**spec}` the top level is plain (the objects in it still record);
  - reads by iteration (`.items()`, `.values()`, `for k in d`), which name no key: `claims.order_l1` and `order_linf`
    are read so, and every key in them gets a row, `combined` or not;
  - the branches that no spec of the sample takes, and the Lean routes (`--lean`, the sharp-bound program)."""

import copy
import importlib.util
import json
import re
from pathlib import Path

import pytest

from conftest import scheme_file
from physverify import all_n, parametric, spec_keys as K
from physverify.schemes import check, claims, exact_numbers, render, step_keys as S
from test_spec_format_doc import TEXT, blocks, claims_keys, main_only_keys, region, rows, ticked

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tool = load("sharp_bound_for_spec_keys", ROOT / "tools/sharp_bound.py")


def paths(table, at=""):
    """Every key of a nested table, dotted; the items of a list are `[]`."""
    for k, v in table.items():
        here = f"{at}.{k}" if at else k
        yield here
        if isinstance(v, (dict, list)):
            yield from paths(v[0] if isinstance(v, list) else v, here + "[]" * isinstance(v, list))


def merged(a, b):
    """Two tables as one."""
    if isinstance(a, list):
        return [merged(a[0], b[0])]
    return {**a, **{k: merged(a[k], v) if a.get(k) else v for k, v in b.items()}}


CLAIMS = {**K.CLASSES, **merged(K.SCALAR, K.SYSTEM)}
ALL = set(paths({**K.TOP, "pde": S.PDE["system"], "scheme": S.SCHEME, "test": K.TEST, "claims": CLAIMS}))
FREE = ("params.", "pde.parameters.", "pde.domain.", "claims.stated_identity.let.")     # the names are the author's


# ---------------------------------------------------------------- the table against the document

def documented():
    """The keys of docs/spec-format.md, as `paths` writes them, and the `pde` keys it says a scalar spec does not use."""
    out = {name for r in rows(region(TEXT, "top-level")) for name in ticked(r[0])}
    shapes = TEXT.split("### 1.1 Scalar schemes")[1].split("### 1.3 ")[0]
    out |= set(re.findall(r"`((?:pde|scheme)\.\w+)`", shapes))
    scalar_unread = set(re.findall(r"`(pde\.\w+)`", re.search(r"^- (.*) are not read for a scalar spec", shapes, re.M)[1]))
    for r in rows(TEXT.split("### 1.5 ")[1].split("\n## ")[0]):
        names = ticked(r[0])
        out |= {n if "." in n else f"{names[0].rsplit('.', 1)[0]}.{n}" for n in names}
    methods = dict(re.findall(r'`\{"(\w+)": (\{.*?\})\}`', TEXT.split("### 1.3 ")[1].split("### 1.4 ")[0]))
    methods = {f"{m}.{k}" for m, body in methods.items() for k in re.findall(r'"(\w+)":', body)}
    keys = claims_keys(TEXT) | main_only_keys(TEXT)
    out |= keys
    fields = {}                                            # a key whose value is a list of objects -> the names in them
    for r in rows(region(TEXT, "claims-keys")) + rows(region(TEXT, "main-only-keys")):
        names, types = [n for n in ticked(r[0]) if n in keys], r[1].split("; ")
        out |= {f"{n}.{m}" for n, t in zip(names, types) if t.startswith("method (1.3)") or t == "method" for m in methods}
        if names[-1].rsplit(".", 1)[-1] in ("cases", "pieces", "branches"):
            same = re.match(r"as `([\w.]+)`", r[2])
            fields[names[-1]] = fields[same[1]] if same else set(re.findall(r'"(\w+)"', r[2]))
    out |= {f"{k}[].{f}" for k, fs in fields.items() for f in fs}
    whole = {"claims.order_l1", "claims.order_linf"}                          # in the table without the keys in them
    out = {k for k in out if k.rpartition(".")[0] not in whole} | whole
    return out | {k[:i].removesuffix("[]") for k in out for i in range(len(k)) if k[i] == "."}, scalar_unread


def test_the_table_is_what_the_document_says():
    keys, scalar_unread = documented()
    assert sorted(keys - ALL) == [] and sorted(ALL - keys) == []
    assert {f"pde.{k}" for k in set(S.PDE["system"]) - set(S.PDE["scalar"])} == scalar_unread
    assert set(S.PDE["scalar"]) <= set(S.PDE["system"])


# ---------------------------------------------------------------- the table against the running checks

class Recorder(dict):
    """A dict that logs (dotted key, was it there) at every lookup by key. The objects in it do the same."""

    def __init__(self, d, path, log):
        super().__init__({k: record(v, f"{path}.{k}" if path else k, log) for k, v in d.items()})
        self.path, self.log = path, log

    def note(self, k):
        self.log.add((f"{self.path}.{k}" if self.path else str(k), dict.__contains__(self, k)))

    def __getitem__(self, k):
        self.note(k)
        return super().__getitem__(k)

    def get(self, k, default=None):
        self.note(k)
        return super().get(k, default)

    def __contains__(self, k):
        self.note(k)
        return super().__contains__(k)


def record(v, path, log):
    if isinstance(v, dict):
        return Recorder(v, path, log)
    return [record(x, path + "[]", log) for x in v] if isinstance(v, list) else v


BUTCHER, SHU_OSHER = {"butcher": {"A": [["0"]], "b": ["1"]}}, {"shu_osher": {"alpha": [["1"]], "beta": [["1"]]}}
MONOTONE = {"conditions": ["lam = 1/2", "a_lo >= 0", "b_hi <= 0", "a_hi <= 1", "b_lo >= -1"]}
LIMITER = {"nu_max": "1", "zero_for_nonpositive_r": True, "pieces": [{"on": "(0, inf)", "lo": "0", "hi": "2*r/(1 + r)"}]}
METHODS = {"stages": 1, "c": "1", "families": ["alpha_nonneg"], "conditions": ["alpha_10 = 1", "beta_10 >= 0"]}
VISCOSITY = {"Q": "Q", "nu": "nu", "conditions": ["k <= 1", "nu <= Q", "-nu <= Q", "Q <= 1/2"], "global": ["k"]}
COEFFICIENTS = {"C": "0", "D": "nu", "conditions": ["0 <= nu", "nu <= 1"], "global": ["nu"]}
UPWIND = {"name": "upwind", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"}}
BURGERS = {"name": "Rusanov, Burgers", "pde": {"flux": "u^2/2"},
           "scheme": {"numerical_flux": "(uL^2 + uR^2)/4 - max(abs(uL), abs(uR))*(uR - uL)/2"}}


def classes(coefficient, incremental):
    names = [n for n in claims.CLAIMS if n in K.CLASS_ONLY]
    return {"name": "every class claim", "named_claims": names, "claims": {
        "ssp_class": METHODS, "ssp_class_preserves_exists": METHODS, "ssp_coefficient": coefficient,
        **{k: MONOTONE for k in K.CLASSES if "monotone_class" in k}, "tvd_limiter_class": LIMITER,
        "tvd_limiter_class_exists": LIMITER, "tvd_incremental_form": incremental,
        "max_principle_incremental_form": incremental, "conservation_class": {"stencil": [-1, 1]},
        "godunov_order_barrier": {"stencil": [-1, 1], "nu_range": ["0", "1"]}}}


def scalar(base, names="", test=None, **claims_block):
    return {**base, "named_claims": names.split(), "claims": claims_block, **({"test": test} if test else {})}


BY_HAND = {
    "classes, butcher": classes({"method": BUTCHER, "relation": "=", "other": SHU_OSHER}, VISCOSITY),
    "classes, shu-osher": classes({"method": SHU_OSHER, "relation": "=", "other": BUTCHER}, COEFFICIENTS),
    "classes, a value": classes({"method": "ssprk33", "relation": "=", "value": "1"}, VISCOSITY),
    "ssp, butcher": scalar(UPWIND, "ssp_preserves", ssp={"method": BUTCHER, "property": "tvd", "cfl": "1"}),
    "ssp, shu-osher": scalar(UPWIND, "ssp_preserves", ssp={"method": SHU_OSHER, "property": "tvd", "cfl": "1"}),
    "order studies": scalar(
        UPWIND, "converges_order_p converges_order_p_l1 converges_order_p_linf truncation_order_smooth_data",
        {"problem": {"kind": "advection-sine", "speed": 1, "amplitude": 1, "mean": 0}, "T": 0.25, "lam": 0.5,
         "boundary": "periodic", "grids": [25, 50, 100]},
        order={"combined": 1, "space": 1, "time": 1}, order_l1={"combined": 1}, order_linf={"combined": 1},
        consistent_order=1, von_neumann_cfl=["0", "1"], positive_cfl=["0", "1"], monotone_cfl="1", tvd_cfl=["0", "1"],
        smooth_truncation={"order": 2, "nu": ["1/2"], "data": ["x^2"], "placements": ["0"]}),
    "smooth step": scalar(
        UPWIND, "converges_order_p", {"problem": {"kind": "advection-smooth-step", "speed": 1, "amplitude": 1, "x1": 0.2,
                                                  "x2": 0.6}, "T": 0.1, "lam": 0.5, "grids": [25, 50, 100]},
        order={"combined": 1}),
    "smooth Burgers": scalar(
        BURGERS, "converges_order_p", {"problem": {"kind": "burgers-sine", "amplitude": 0.5, "mean": 1}, "T": 0.1,
                                       "lam": 0.2, "grids": [25, 50, 100]}, order={"combined": 1}),
    "entropy pair": scalar(BURGERS, "entropy_stable_tadmor", entropy_stability={"eta": "u^2/2", "q": "u^3/3", "cfl": "1"}),
    "wave speed": scalar(BURGERS, "tvd_under_cfl local_max_principle_under_cfl", tvd_cfl=["0", "1/2"], courant_speed="(uL + uR)/2"),
    "Burgers runs": scalar(
        BURGERS, "correct_shock_speed converges_to_riemann_solution limit_is_weak_solution",
        shock_speed={"x0": "1/4", "cases": [{"uL": "1", "uR": "0", "T": "1/5", "lam": "2/5"}]},
        entropy_rarefaction={"x0": "1/2", "lams": ["2/5"], "cases": [{"uL": "-1", "uR": "1", "T": "1/5"}]},
        riemann={"cfl": "1", "x0": "1/2", "lams": ["2/5"],
                 "cases": [{"uL": "1", "uR": "0", "T": "1/5", "name": "a shock", "lams": ["2/5"]}]}),
    "branches": scalar({**BURGERS, "params": {"k": "1"}}, "stated_identity", stated_identity={
        "form": "flux_equality", "lhs": "h", "let": {"h": "k*uL^2/2"}, "domain": ["uL > 0"],
        "branches": [{"when": ["uL > 0"], "target": "uL^2/2"}]}),
    "target": scalar(BURGERS, "stated_identity", stated_identity={
        "form": "flux_equality", "lhs": "uL^2/2", "target": "uL^2/2"}),
}
EXAMPLES = ("identity/broken-entropy-balance-zero-flux-printed", "identity/amplification-upwind",
            "identity/broken-entropy-pair-burgers", "identity/broken-viscosity-lax-friedrichs",
            "systems/broken-shallow-water-nonconservative", "advection-upwind")
SAMPLE = {**{n: json.loads(scheme_file(n).read_text()) for n in EXAMPLES}, **BY_HAND,
          **{f"document, block {i}": json.loads(b) for i, (b, _) in enumerate(blocks(TEXT, "json spec"))}}

RANGE = {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / "specs/burgers-range").glob("*.json"))}
EULER = RANGE["burgers-range-euler"]


def with_ssp(spec, **more):
    return {**spec, "claims": {**spec["claims"], "ssp": {**spec["claims"]["ssp"], **more}}}


SAMPLE |= {**RANGE, "a range, 8 cells": with_ssp(EULER, cells=8),
           "a range, another property": with_ssp(EULER, property="tvd", cells=8)}
GAS = json.loads((ROOT / "specs/euler-positivity/euler-rusanov-cfl-1.json").read_text())       # 1D Euler, a system
SAMPLE |= {"gas": GAS, **{f"gas, {k}": {**GAS, "claims": {"positivity": {"cfl": "1", "method": m}, "ssp": {"method": m}}}
                          for k, m in (("butcher", BUTCHER), ("shu-osher", SHU_OSHER))}}
MAXWELL = json.loads((ROOT / "specs/maxwell-energy/maxwell-rusanov-cfl-1.json").read_text())   # 1D Maxwell, a system
SAMPLE |= {"maxwell": MAXWELL,
           **{f"maxwell, {k}": {**MAXWELL, "claims": {"em_energy": {"cfl": "1", "method": m}, "ssp": {"method": m}}}
              for k, m in (("butcher", BUTCHER), ("shu-osher", SHU_OSHER))}}

UNSEEN = {"name"}                      # only the commands read it, for the title of the report


@pytest.fixture(scope="module")
def reads():
    """{spec: the log of the checks run on it}"""
    logs = {}
    for name, spec in SAMPLE.items():
        logs[name] = set()
        check(record(exact_numbers(copy.deepcopy(spec)), "", logs[name]))
    return logs


def test_every_key_the_checks_read_is_in_the_table(reads):
    outside = [(name, k) for name, log in reads.items() for k, there in log if not k.startswith(FREE)
               and k not in (set(paths(K.table(SAMPLE[name]))) if there else ALL)]     # a key that is absent: any shape
    assert outside == []


def test_every_key_of_the_table_is_read_by_some_run(reads):
    seen = {k for log in reads.values() for k, there in log if there}
    assert sorted(ALL - seen) == sorted(UNSEEN)


def test_the_sample_names_every_claim_kind_and_has_no_unread_key():
    assert {n.removeprefix("not ") for s in SAMPLE.values() for n in s.get("named_claims", []) if isinstance(n, str)} \
        >= set(claims.CLAIMS)
    assert {name: K.unread(s) for name, s in SAMPLE.items() if K.unread(s)} == {}


# ---------------------------------------------------------------- the warning

SSP = BY_HAND["ssp, shu-osher"]
SYSTEM = SAMPLE["systems/broken-shallow-water-nonconservative"]


def put(spec, path, value):
    """A copy of the spec with one more key."""
    spec = copy.deepcopy(spec)
    *at, last = path.split(".")
    inner = spec
    for k in at:
        inner = inner.setdefault(k, {})
    inner[last] = value
    return spec


CASES = [(UPWIND, "source", "-u"), (SSP, "claims.ssp.note", "x"), (SSP, "claims.ssp.state_rnage", ["0", "1"]),
         (EULER, "claims.ssp.state_rnage", ["0", "1"]), (SSP, "claims.ssp.cells", 8), (UPWIND, "claims.order", {"combined": 1}),
         (UPWIND, "claims.tvd_monotone_class", MONOTONE), (SYSTEM, "claims.positive_cfl", ["0", "1"]),
         (SYSTEM, "claims.ssp", {"method": "forward_euler"}), (GAS, "claims.ssp.cfl", "1"),
         (MAXWELL, "claims.ssp.cfl", "1"),
         (BY_HAND["classes, a value"], "pde", {"flux": "u"}), (UPWIND, "params.b", "2")]


def run_tool(tmp_path, capsys, spec, *args):
    path = tmp_path / "spec.json"
    path.write_text(json.dumps(spec))
    code = tool.main([str(path), *args])
    return code, capsys.readouterr().out


@pytest.mark.parametrize("spec, path, value", CASES, ids=[c[1] for c in CASES])
def test_an_added_key_is_named_and_the_report_is_the_one_without_it(spec, path, value):
    spec = {"named_claims": ["consistent", "conservative", "monotone_under_cfl"], **spec}
    more, name = put(spec, path, value), path.removeprefix("params.")
    kind = "unused_params" if path.startswith("params.") else "unread_keys"
    assert K.unread(spec) == {} and K.unread(more) == {kind: [name]}
    assert re.search(rf"WARNING: .*\b{re.escape(name)}\b", K.show(K.unread(more)))
    assert check(exact_numbers(more)) == check(exact_numbers(spec))


def test_a_misspelt_key_is_named_and_the_verdict_is_that_of_the_absent_key():
    spec = scalar(UPWIND, "positive_under_cfl", positive_cfl=["0", "1"])
    wrong = scalar(UPWIND, "positive_under_cfl", positve_cfl=["0", "1"])
    assert K.unread(wrong) == {"unread_keys": ["claims.positve_cfl"]}
    assert [check(s)["claims"][0]["verdict"] for s in (spec, wrong)] == ["VERIFIED", "UNKNOWN"]


def test_a_state_range_is_read_with_every_property_and_cells_only_beside_it():
    assert len(RANGE) >= 4 and all(K.unread(s) == {} for s in RANGE.values())
    ssp = lambda spec: [r for r in check(exact_numbers(spec))["checks"] if r["check"].startswith("ssp")]
    tvd = with_ssp(EULER, property="tvd")
    assert K.unread(with_ssp(tvd, cells=8)) == {}
    assert {r["status"] for r in ssp(tvd)} == {"UNKNOWN"} and all("claims.ssp.state_range" in r["detail"] for r in ssp(tvd))
    assert ssp(with_ssp(EULER, cells=8)) != ssp(EULER)                 # beside the range the number of cells is in the claim
    bare = with_ssp(EULER, cells=8)
    del bare["claims"]["ssp"]["state_range"]
    assert K.unread(bare) == {"unread_keys": ["claims.ssp.cells"]}


def test_keys_inside_lists_and_objects_that_are_no_table():
    spec = BY_HAND["Burgers runs"]
    more = copy.deepcopy(spec)
    more["claims"]["riemann"]["cases"][0]["hL"] = "1"
    assert K.unread(more) == {"unread_keys": ["claims.riemann.cases[0].hL"]}
    assert K.unread({**UPWIND, "claims": None, "scheme": ["a*uL"], "test": 1}) == {}         # odd shapes do not raise


def test_the_command_prints_the_warning_and_leaves_the_rest(tmp_path, capsys):
    spec = {**UPWIND, "named_claims": ["consistent"]}
    more = put(put(spec, "source", "-u"), "params.b", "2")
    report = check(exact_numbers(spec))
    clean, warned = run_tool(tmp_path, capsys, spec), run_tool(tmp_path, capsys, more)
    head = render(spec, report) + "\n"
    assert clean[1].startswith(head) and "WARNING" not in clean[1]
    assert warned == (clean[0], head + K.show(K.unread(more)) + "\n" + clean[1][len(head):])
    code, out = run_tool(tmp_path, capsys, spec, "--json")
    assert (code, out) == (clean[0], json.dumps({"scheme": spec["name"], **report}, indent=1) + "\n")
    code, out = run_tool(tmp_path, capsys, more, "--json")
    assert code == clean[0]
    assert json.loads(out) == {**json.loads(json.dumps({"scheme": spec["name"], **report})),
                               "unread_keys": ["source"], "unused_params": ["b"]}


# ---------------------------------------------------------------- the rule for `pde` and `scheme`

STEP_KEYS = [("pde.source", "-u"), ("pde.bogus", 1), ("pde.state", ["u"]), ("scheme.limiter", "minmod"),
             ("scheme.update", "u0")]
HOLDS = scalar(UPWIND, "consistent monotone_under_cfl", monotone_cfl="1")
FAILS = scalar(UPWIND, "monotone_under_cfl", monotone_cfl="2")
GAS_FAILS = json.loads((ROOT / "specs/euler-positivity/broken-euler-rusanov-cfl-11-10.json").read_text())


def verdicts(spec):
    return {v["claim"]: v["verdict"] for v in check(exact_numbers(spec))["claims"]}


@pytest.mark.parametrize("path, value", STEP_KEYS, ids=[p for p, _ in STEP_KEYS])
@pytest.mark.parametrize("spec, before", [(HOLDS, "VERIFIED"), (FAILS, "REFUTED")], ids=["verified", "refuted"])
def test_an_unread_key_of_the_pde_or_the_scheme_makes_the_claims_unknown(spec, before, path, value):
    more = put(spec, path, value)
    old, new = check(exact_numbers(spec)), check(exact_numbers(more))
    assert {v["verdict"] for v in old["claims"]} == {before}
    assert new["checks"] == old["checks"]                                      # they are about the step as read
    for v, was in zip(new["claims"], old["claims"], strict=True):
        assert (v["verdict"], v["guarantee"], v["decided_by"], v["assumes"]) == ("UNKNOWN", "", [], [])
        assert v["detail"].startswith(f"no check reads {path}: ") and f"For the step as read: {before}" in v["detail"]
        assert (v["claim"], v["statement"], v["evidence"]) == (was["claim"], was["statement"], was["evidence"])
    assert K.unread(more) == {"unread_keys": [path]} and "UNKNOWN" in K.show(K.unread(more))


@pytest.mark.parametrize("path", ["pde.source", "scheme.limiter", "scheme.update"])
def test_the_rule_holds_for_a_system(path):
    assert verdicts(GAS_FAILS) == {"positive_density_pressure_under_cfl": "REFUTED"}
    assert verdicts(put(GAS_FAILS, path, ["0", "0", "0"])) == {"positive_density_pressure_under_cfl": "UNKNOWN"}
    assert S.unread_step(put(GAS_FAILS, "pde.state", ["rho", "m", "E"])) == []


def test_a_class_claim_keeps_its_verdict_and_a_scheme_claim_beside_it_does_not():
    only = scalar(UPWIND, "tvd_monotone_class", tvd_monotone_class=MONOTONE)
    mixed = scalar(UPWIND, "tvd_monotone_class consistent", tvd_monotone_class=MONOTONE)
    assert verdicts(mixed) == {"tvd_monotone_class": "VERIFIED", "consistent": "VERIFIED"}
    assert verdicts(put(mixed, "pde.source", "-u")) == {"tvd_monotone_class": "VERIFIED", "consistent": "UNKNOWN"}
    assert check(exact_numbers(put(only, "pde.source", "-u"))) == check(exact_numbers(only))


def test_an_ill_posed_spec_stays_malformed():
    undefined = scalar({**UPWIND, "scheme": {"numerical_flux": "a*uL/(uR - uR)"}}, "consistent")
    nothing = put(GAS, "claims.positivity.cfl", "0")
    for spec in (undefined, nothing):
        assert set(verdicts(spec).values()) == {"MALFORMED"}
        assert check(exact_numbers(put(spec, "pde.source", "1"))) == check(exact_numbers(spec))


def test_the_alarm_about_contradicting_checks_is_not_silenced():
    alarm = [{"claim": "consistent", "verdict": "INCONSISTENT", "detail": ""}]
    assert S.withhold(put(UPWIND, "pde.source", "-u"), alarm, K.CLASS_ONLY) == alarm


def test_the_all_n_answer_obeys_the_rule():
    """all_n refuses a key it does not know itself; `update` beside a flux it knows, and passes on the one-step UNKNOWN."""
    spec = {**scalar(UPWIND, positive_cfl=["0", "1"]), "all_n": {"claims": ["positive_under_cfl_all_n"], "step": "fixed"}}
    answer = lambda s: all_n.check(s)["all_n"][0]
    assert answer(spec)["verdict"] == "VERIFIED"
    assert [answer(put(spec, k, "-u"))["verdict"] for k in ("pde.source", "scheme.limiter")] == [all_n.REFUSED] * 2
    both = answer(put(spec, "scheme.update", "u0"))
    assert (both["verdict"], both["one_step"]) == ("UNKNOWN", "UNKNOWN")


def test_the_parametric_claim_obeys_the_rule(tmp_path):
    record_ = json.loads((ROOT / "parametric/burgers-rusanov-monotone-sharp.json").read_text())
    spec = json.loads((ROOT / record_["spec"]).read_text())
    (tmp_path / "spec.json").write_text(json.dumps(put(spec, "pde.source", "-u")))
    row = parametric.check({**record_, "spec": str(tmp_path / "spec.json")})[1]["checks"][0]      # an absolute path
    assert row["status"] == "UNKNOWN" and "pde.source" in row["detail"]


@pytest.mark.parametrize("names", ["monotone_under_cfl", "", "tvd_monotone_class"], ids=["scheme", "no names", "class"])
def test_the_sharp_bound_program_asks_nobody(tmp_path, capsys, monkeypatch, names):
    """It decides from the file itself, also when the spec names no claim or only a claim about a class."""
    godunov = {"name": "Godunov", "pde": {"flux": "u^2/2"},
               "scheme": {"numerical_flux": "max(max(uL, 0)^2/2, min(uR, 0)^2/2)"}}
    spec = scalar(godunov, names, monotone_cfl="1", tvd_monotone_class=MONOTONE)
    asked = []
    monkeypatch.setattr(tool, "not_ready", lambda pkgs: None)
    monkeypatch.setattr(tool, "ask", lambda pkgs, files: (asked.append(files), (["certified 1"], {"output": ""}))[1])
    _, out = run_tool(tmp_path, capsys, spec, "--json")
    assert len(asked) == 1 and json.loads(out)["sharp_cfl_bound"]["sharp_bound"] == "1"
    _, out = run_tool(tmp_path, capsys, put(spec, "pde.source", "-u"), "--json")
    sharp = json.loads(out)["sharp_cfl_bound"]
    assert len(asked) == 1 and sharp["decided_by"] == "nobody" and "pde.source" in sharp["result"] and "sharp_bound" not in sharp


def test_a_lean_run_gives_no_verdict_back(monkeypatch):
    from physverify.schemes import lean_cert
    spec = put(HOLDS, "pde.source", "-u")
    report = check(exact_numbers(spec))
    for r in report["checks"]:
        r["guarantee"] = lean_cert.LEAN                                     # as if Lean had accepted every row
    lean_cert.relabel_claims(report)
    assert {(v["verdict"], v["guarantee"]) for v in report["claims"]} == {("UNKNOWN", "")}


def test_no_tracked_spec_has_such_a_key():
    """So the rule moves no verdict of one. The tracked specs only: the later sets were not opened."""
    count = load("unread_keys_specs", ROOT / "benchmark/differential/unread_keys.py")
    specs = [(file, where, spec) for file in count.partial_domain.tracked() for start, value in count.values(file)
             for find in (count.partial_domain.specs_in, count.class_only_in) for where, spec in find(value, start)]
    assert len(specs) >= 369 and [at for *at, spec in specs if S.unread_step(spec)] == []


def test_the_committed_count_is_current():
    count = load("unread_keys_count", ROOT / "benchmark/differential/unread_keys.py")
    assert count.main(["--check"]) == 0

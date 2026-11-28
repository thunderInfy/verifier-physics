"""The format validator of the reading policy (benchmark/reading_schema.py): a valid file passes,
each malformed case fails, the policy's own worked examples are valid, and every tag of the
validator's closed vocabularies is defined in the policy text. No checker is imported or run."""
import copy
import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
POLICY = ROOT / "benchmark" / "READING_POLICY.md"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "benchmark" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _load("reading_schema")

CLAIM = {
    "scope": "class", "class_family": "conservative_scheme", "instance_name": None,
    "class_params": {"time": "explicit", "problem": "scalar_conservation_law", "dimension": 1, "points": 3},
    "property": "tvd", "property_params": {},
    "quantifier": {"scheme": "universal", "cfl": "universal_range", "params": "none", "data": "universal"},
    "polarity": "positive", "direction": "sufficient",
    "hypotheses": ["cfl_bound", "premise:monotone"], "alternative": [], "sub_checks": [],
}
ORDER = {
    "scope": "instance", "class_family": "linear_scheme", "instance_name": "lax_wendroff",
    "class_params": {"time": "explicit", "problem": "linear_advection", "dimension": 1},
    "property": "order_of_accuracy",
    "property_params": {"order": 2, "bound": "at_least", "in": "unspecified", "norm": "unspecified",
                        "region": "unspecified"},
    "quantifier": {"scheme": "single", "cfl": "not_applicable", "params": "none", "data": "universal"},
    "polarity": "positive", "direction": "none",
    "hypotheses": ["unstated:smoothness"], "alternative": [{"tie": "T1"}], "sub_checks": [],
}
FILE = {
    "policy_sha256": "0" * 64, "reader": "example",
    "items": [{"id": "a:01", "claims": [CLAIM, ORDER], "note": "two claims"},
              {"id": "a:02", "reason": "not-checkable", "note": "only 'less dissipative'"}],
}


def _edit(base, path, value):
    """A deep copy of `base` with the value at `path` replaced (or removed when value is `...`)."""
    out = copy.deepcopy(base)
    cur = out
    for key in path[:-1]:
        cur = cur[key]
    if value is ...:
        del cur[path[-1]]
    else:
        cur[path[-1]] = value
    return out


def test_valid_file_passes():
    assert S.validate_file(FILE) == []
    assert S.validate_file(FILE, ["a:01", "a:02"]) == []


def test_the_validator_is_standalone():
    src = (ROOT / "benchmark" / "reading_schema.py").read_text()
    assert "physverify" not in re.sub(r'""".*?"""', "", src, flags=re.S)
    assert not re.search(r"^\s*(from|import)\s+physverify", src, flags=re.M)


BAD_CLAIMS = {
    "family outside the list": (CLAIM, ["class_family"], "tvd_schemes"),
    "empty other": (CLAIM, ["class_family"], "other:"),
    "property outside the list": (CLAIM, ["property"], "TVD"),
    "missing field": (CLAIM, ["polarity"], ...),
    "unknown field": (CLAIM, ["kind"], "tvd_under_cfl"),
    "class with an instance name": (CLAIM, ["instance_name"], "upwind"),
    "class with quantifier single": (CLAIM, ["quantifier", "scheme"], "single"),
    "instance without a name": (ORDER, ["instance_name"], None),
    "missing required class param": (CLAIM, ["class_params", "time"], ...),
    "unknown class param": (CLAIM, ["class_params", "stencil"], 3),
    "dimension as a string digit": (CLAIM, ["class_params", "dimension"], "1"),
    "symbol with a space": (CLAIM, ["class_params", "points"], "2 k + 1"),
    "limited scheme without its limiter": (CLAIM, ["class_family"], "limited_scheme"),
    "limiter-modified scheme without its base": (CLAIM, ["class_family"], "limiter_modified_scheme"),
    "property params on a property without any": (CLAIM, ["property_params"], {"sense": "l2"}),
    "order params incomplete": (ORDER, ["property_params"], {"order": 2, "bound": "at_least"}),
    "bound outside the list": (ORDER, ["property_params", "bound"], "about"),
    "quantifier key missing": (CLAIM, ["quantifier", "data"], ...),
    "polarity outside the list": (CLAIM, ["polarity"], "no"),
    "direction outside the list": (CLAIM, ["direction"], "iff"),
    "hypothesis outside the list": (CLAIM, ["hypotheses"], ["cfl_bound", "under CFL <= 1"]),
    "premise of an unknown property": (CLAIM, ["hypotheses"], ["cfl_bound", "premise:nice"]),
    "hypotheses unsorted": (CLAIM, ["hypotheses"], ["premise:monotone", "cfl_bound"]),
    "hypotheses duplicated": (CLAIM, ["hypotheses"], ["cfl_bound", "cfl_bound", "premise:monotone"]),
    "universal range without cfl_bound": (CLAIM, ["hypotheses"], ["premise:monotone"]),
    "cfl_some without existential bound": (CLAIM, ["hypotheses"], ["cfl_bound", "cfl_some", "premise:monotone"]),
    "unstated cfl without its flag": (CLAIM, ["quantifier", "cfl"], "unstated"),
    "not_applicable cfl on an explicit TVD claim": (CLAIM, ["quantifier", "cfl"], "not_applicable"),
    "order without the smoothness flag": (ORDER, ["hypotheses"], []),
    "flag the table does not set": (CLAIM, ["hypotheses"], ["cfl_bound", "premise:monotone", "unstated:smoothness"]),
    "direction none with hypotheses": (CLAIM, ["direction"], "none"),
    "direction sufficient without hypotheses": (ORDER, ["direction"], "sufficient"),
    "data restricted without a data hypothesis": (CLAIM, ["quantifier", "data"], "restricted"),
    "alternative not a list": (ORDER, ["alternative"], None),
    "unknown tie": (ORDER, ["alternative"], [{"tie": "T9"}]),
    "listed tie with extra content": (ORDER, ["alternative"], [{"tie": "T1", "changes": {"x": 1}}]),
    "unlisted tie without changes": (ORDER, ["alternative"], [{"tie": "unlisted"}]),
    "T1 on a property without an order": (CLAIM, ["alternative"], [{"tie": "T1"}]),
    "T1b with bound at_least": (ORDER, ["alternative"], [{"tie": "T1b"}]),
    "T2 without an existential bound": (CLAIM, ["alternative"], [{"tie": "T2"}]),
    "T5 on a universal claim": (CLAIM, ["alternative"], [{"tie": "T5"}]),
    "sub-check with an unknown param": (CLAIM, ["sub_checks"], [{"param": "taste", "bears": "necessary"}]),
    "sub-check bearing the wrong way": (CLAIM, ["sub_checks"], [{"param": "flux", "bears": "sufficient"}]),
    "sub-check on an instance": (ORDER, ["sub_checks"], [{"param": "flux", "bears": "necessary"}]),
    "layer B without a hash": (CLAIM, ["layer_b"], {"kind": "tvd_monotone_class", "params": {}}),
    "layer B missing code of the wrong scope": (
        CLAIM, ["layer_b"], {"kind": "claim-kind-missing", "claimkinds_sha256": "0" * 64}),
}


@pytest.mark.parametrize("name", sorted(BAD_CLAIMS))
def test_malformed_claim_fails(name):
    base, path, value = BAD_CLAIMS[name]
    assert S.validate_claim(base) == []
    assert S.validate_claim(_edit(base, path, value)), name


BAD_FILES = {
    "no policy hash": (["policy_sha256"], ...),
    "policy hash not hex": (["policy_sha256"], "latest"),
    "no reader": (["reader"], ...),
    "items not a list": (["items"], {}),
    "claims and reason together": (["items", 0, "reason"], "not-checkable"),
    "neither claims nor reason": (["items", 0, "claims"], ...),
    "empty claims": (["items", 0, "claims"], []),
    "reason outside the layer-A list": (["items", 1, "reason"], "scheme-class"),
    "layer-B code used as a reason": (["items", 1, "reason"], "class_kind_missing"),
    "reason without a note": (["items", 1, "note"], ...),
    "duplicate id": (["items", 1, "id"], "a:01"),
    "unknown item field": (["items", 0, "verdict"], "TRUE"),
}


@pytest.mark.parametrize("name", sorted(BAD_FILES))
def test_malformed_file_fails(name):
    path, value = BAD_FILES[name]
    assert S.validate_file(_edit(FILE, path, value)), name


def test_item_ids_must_match_the_stripped_file():
    assert S.validate_file(FILE, ["a:02", "a:01"])
    assert S.validate_file(FILE, ["a:01"])


def test_a_valid_layer_b_entry_is_accepted():
    ok = {"kind": "tvd_monotone_class", "negated": False, "params": {}, "claimkinds_sha256": "0" * 64, "rule": "B02"}
    assert S.validate_claim(_edit(CLAIM, ["layer_b"], ok)) == []
    gap = {"kind": "class_kind_missing", "why": "no_row", "claimkinds_sha256": "0" * 64}
    assert S.validate_claim(_edit(CLAIM, ["layer_b"], gap)) == []


def test_compared_form_drops_audit_fields_and_layer_b():
    noisy = _edit(_edit(CLAIM, ["quote"], "is TVD under the CFL condition"), ["note"], "x")
    noisy["layer_b"] = {"kind": "class_kind_missing", "why": "no_row", "claimkinds_sha256": "0" * 64}
    assert S.form(noisy) == S.form(CLAIM)
    assert set(S.form(CLAIM)) == set(S.FORM_FIELDS)
    a = {"id": "x", "claims": [CLAIM, ORDER]}
    b = {"id": "x", "claims": [ORDER, CLAIM], "note": "other order"}
    assert S.item_form(a) == S.item_form(b)
    assert S.item_form(FILE["items"][1]) == {"reason": "not-checkable"}


def _policy_examples():
    return [json.loads(block) for block in re.findall(r"```json\n(.*?)```", POLICY.read_text(), flags=re.S)]


def test_policy_worked_examples_are_valid():
    examples = _policy_examples()
    assert len(examples) >= 14
    for item in examples:
        assert S.validate_item(item) == [], item["id"]


def test_every_rule_has_worked_examples_from_v1_and_v2():
    text = POLICY.read_text()
    known = set()
    for rel in ("outside/items.jsonl", "outside_v2/items.jsonl"):
        for line in (ROOT / "benchmark" / rel).read_text().splitlines():
            if line.strip():
                known.add(json.loads(line)["id"])
    for item in _policy_examples():
        assert item["id"] in known, item["id"]
    rules = re.split(r"^### Rule \d\. ", text, flags=re.M)[1:]
    assert len(rules) == 7
    for n, body in enumerate(rules, 1):
        cited = {i for i in known if f"`{i}`" in body}
        assert len(cited) >= 2, f"rule {n} cites {sorted(cited)}"


def test_every_tag_is_defined_in_the_policy():
    text = POLICY.read_text()
    tags = set(S.FAMILIES) | set(S.INSTANCE_NAMES) | set(S.PROPERTIES) | set(S.HYPOTHESIS_TAGS)
    tags |= set(S.UNSTATED_TAGS) | set(S.TIES) | set(S.SUB_CHECK_PARAMS) | set(S.REASONS_A) | set(S.REASONS_B)
    tags |= set(S.POLARITY) | set(S.DIRECTION) | set(S.SCOPE) | set(S.BEARS) | set(S.FORM_FIELDS)
    for allowed in list(S.QUANTIFIER.values()) + list(S.CLASS_PARAMS_REQUIRED.values()):
        tags |= {a for a in allowed if isinstance(a, str)}
    for params in S.PROPERTY_PARAMS.values():
        for key, allowed in params.items():
            tags |= {key} | set(allowed or ())
    tags |= set(S.CLASS_PARAMS_SYMBOLIC) | set(S.CLASS_PARAMS_OPTIONAL) | set(S.CLASS_PARAMS_OPTIONAL["limiter"])
    tags |= set(S.NO_CFL_PROPERTIES) | set(S.NO_CFL_FAMILIES) | set(S.NO_DATA_PROPERTIES)
    missing = sorted(t for t in tags if f"`{t}`" not in text and f'`"{t}"`' not in text
                     and f"`{t}:" not in text and f"`{t} " not in text and f"| {t} |" not in text)
    assert not missing, missing


def test_layer_a_part_of_the_policy_names_no_claim_kind():
    # the policy text must not teach a layer-A reader which kinds exist
    registry = (ROOT / "physverify" / "claimkinds.py").read_text()
    kinds = set(re.findall(r'^    "([a-z_0-9]+)": \{$', registry, flags=re.M))
    assert len(kinds) > 30
    text = POLICY.read_text()
    vocabulary = set(S.PROPERTIES) | set(S.FAMILIES) | set(S.HYPOTHESIS_TAGS)
    # plain English words (conservative, consistent) are fine; a kind name set as code is not
    leaked = sorted(k for k in kinds - vocabulary if f"`{k}`" in text or ("_" in k and k in text))
    assert not leaked, leaked

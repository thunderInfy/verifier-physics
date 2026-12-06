"""SYNTHETIC claim objects for the round-5 stage B tests (not docs-derived; no repository was read to write them).

claim_obj(**over) returns a valid 15.A1 claim object (the default traces every stated field with one evidence line)
with the given fields replaced; evidence lines are regenerated to trace exactly the stated fields unless
doc_evidence is passed."""
from __future__ import annotations

import copy

BASE = {
    "repo": "example-org/Example.jl",
    "function": "ExampleStepper",
    "scheme": "SSPRK33",
    "tableau_source": {"kind": "cited", "text": "Shu and Osher 1988"},
    "order": 3,
    "contract": "STATE",
    "eltype": "Float64",
    "time_dependence": "non-autonomous",
    "method_class": "explicit_rk",
}
_STATED = {"function": lambda v: v is not None, "scheme": lambda v: v is not None,
           "tableau_source": lambda v: not (isinstance(v, dict) and v.get("kind") == "unstated"), "order": lambda v: v is not None,
           "contract": lambda v: v != "unstated", "eltype": lambda v: v != "unstated",
           "time_dependence": lambda v: v != "unstated", "method_class": lambda v: True}


def claim_obj(**over):
    obj = copy.deepcopy(BASE)
    ev = over.pop("doc_evidence", None)
    obj.update(over)
    if ev is None:
        fields = [k for k, f in _STATED.items() if f(obj[k])]
        ev = [{"file": "docs/src/index.md", "lines": [10, 12], "quote": "synthetic quote", "fields": fields}]
    obj["doc_evidence"] = ev
    return obj

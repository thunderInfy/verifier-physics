"""The keys under `pde` and `scheme` that a check reads, and the rule for the others: a named claim about the pde and the
scheme is UNKNOWN when one of the two holds a key that no check reads.

Such a key (`pde.source`) says that the problem is another one than the step we checked, so neither a proof nor a
counterexample for that step answers the claim. The verdict for the step as read goes into the detail; the raw rows, which
are about that step, stay. The claims about a class (schemes.CLASS_ONLY) read neither object and keep their verdicts.

Trusted: a key missing here makes a good spec UNKNOWN, a key too many hides a part of the problem that nothing checks.
The keys under `claims` and `test` are in physverify/spec_keys.py, which only warns."""

from .claims import INCONSISTENT, MALFORMED, UNKNOWN


def keys(names: str, **deeper) -> dict:
    """{key: None (any value is read whole), a table (an object), or [a table] (a list of objects)}"""
    return {**dict.fromkeys(names.split()), **deeper}


PDE = {"scalar": keys("flux"), "system": keys("state flux parameters domain")}
SCHEME = keys("numerical_flux update")


def block(spec: dict, key: str) -> dict:
    """spec[key], or {} when it is absent or no object."""
    return spec[key] if isinstance(spec.get(key), dict) else {}


def step(spec: dict) -> dict:
    """The keys read under `pde` and `scheme`. A system has a list as its flux; `update` is read only without a
    `numerical_flux`: beside one it is a second description of the step, which nothing compares with the first."""
    pde = PDE["system" if isinstance(block(spec, "pde").get("flux"), list) else "scalar"]
    flux_form = block(spec, "scheme").get("numerical_flux") is not None
    return {"pde": pde, "scheme": {k: v for k, v in SCHEME.items() if not (flux_form and k == "update")}}


def unread_step(spec: dict) -> list[str]:
    """The dotted keys under `pde` and `scheme` that no check reads, whatever the spec claims."""
    return [f"{part}.{k}" for part, known in step(spec).items() for k in block(spec, part) if k not in known]


def why(unread: list[str]) -> str:
    return (f"no check reads {', '.join(unread)}: the spec describes more than the step that was checked, so what holds "
            "for that step does not decide the claim")


def withhold(spec: dict, verdicts: list[dict], class_only) -> list[dict]:
    """The verdicts with the rule applied. MALFORMED stays: the spec is ill-posed with or without the key. So does
    INCONSISTENT, the alarm that two of our own checks contradict each other."""
    unread = unread_step(spec)
    if not unread:
        return verdicts
    return [v if v["claim"] in class_only or v["verdict"] in (MALFORMED, INCONSISTENT) else
            {**v, "verdict": UNKNOWN, "guarantee": "", "decided_by": [], "assumes": [],
             "detail": f"{why(unread)}. For the step as read: {v['verdict']}" + (f" ({v['detail']})" if v["detail"] else "")}
            for v in verdicts]

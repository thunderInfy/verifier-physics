"""docs/spec-format.md section 4: every row of the "Raises" and "Does not raise" tables, against the code here.

Each row has at least one case below (`test_every_row_has_a_case` parses both tables from the document, so a new
row without a case fails). A case names its row by a prefix of the row's "Mistake" cell. It runs as the command
line does: the spec is written to a file, read by `schemes.load` and given to `schemes.check`.

- "Raises": the exception type and message are read from the row's "Exception" cell (the case says which of its
  ticked items); `'...'`, `[...]`, `{...}` and `<the ...>` there match anything, or the text the case fills in.
  "a message of 2.1" is one of the messages of the `expr invalid` block of 2.1, with its quoted parts, lists and
  numbers left open.
- "Does not raise": the claim verdicts and the check rows the case states from the row's text.

Only the importable physverify is asked; the pinned commit is `test_true_of_the_pin` in test_spec_format_doc.py.
"""

from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from physverify import schemes as S

DOC = Path(__file__).resolve().parents[1] / "docs/spec-format.md"
TEXT = DOC.read_text()

RAISES_INTRO = "Raises (the message is the exception's text at the pin):"
RAISES_HEADER = "| Mistake | Exception |"
NOT_RAISES_INTRO = "Does not raise:"
NOT_RAISES_HEADER = "| Mistake | What the report shows |"


# ---------------------------------------------------------------- reading the document

def section4(text: str) -> str:
    parts = text.split("\n## 4. ")
    assert len(parts) == 2, "docs/spec-format.md: no single section 4"
    return parts[1].split("\n## 5. ")[0]


def table(section: str, intro: str, header: str) -> list[tuple[str, str]]:
    """(mistake, answer) for each body row of the two-column table that follows the line `intro`."""
    parts = section.split("\n" + intro + "\n")
    assert len(parts) == 2, f"section 4: no single line {intro!r}"
    lines = parts[1].lstrip("\n").splitlines()
    assert lines[:2] == [header, "|---|---|"], f"section 4: the table after {intro!r} has another header"
    out = []
    for line in lines[2:]:
        if not line.startswith("|"):
            break
        cells = line.removeprefix("| ").removesuffix(" |").split(" | ")
        assert line.startswith("| ") and line.endswith(" |") and len(cells) == 2, f"not a two-cell row: {line!r}"
        out.append((cells[0], cells[1]))
    assert out, f"section 4: the table after {intro!r} has no rows"
    return out


SECTION = section4(TEXT)
RAISES = table(SECTION, RAISES_INTRO, RAISES_HEADER)
NOT_RAISES = table(SECTION, NOT_RAISES_INTRO, NOT_RAISES_HEADER)


def row(rows: list[tuple[str, str]], prefix: str) -> tuple[str, str]:
    hits = [r for r in rows if r[0].startswith(prefix)]
    assert len(hits) == 1, f"{len(hits)} rows start with {prefix!r}"
    return hits[0]


def ticked(cell: str) -> list[str]:
    return re.findall(r"`([^`]+)`", cell)


def doc_pattern(message: str, fill: str | None) -> str:
    """The regex of a documented message: `...` matches anything, `<the ...>` the fill (or anything)."""
    out = []
    for part in re.split(r"(\.\.\.|<[^>]+>)", message):
        if part == "...":
            out.append(".*")
        elif part.startswith("<") and part.endswith(">"):
            out.append(re.escape(fill) if fill is not None else ".*")
        else:
            out.append(re.escape(part))
    return "".join(out)


def parse_messages(text: str) -> list[str]:
    """The messages of the `expr invalid` block of 2.1 as regexes: quoted parts, lists and numbers left open."""
    body = text.split("\n### 2.1 ")[1].split("\n### 2.2 ")[0].split("```expr invalid\n")[1].split("```")[0]
    out = set()
    for line in body.splitlines():
        message = line.partition("=>")[2].strip()
        assert message, f"2.1: a line without '=>': {line!r}"
        parts = re.split(r"('[^']*'|\[[^\]]*\]|\d+)", message)
        out.add("".join(r"\d+" if p.isdigit() else r"'.*'" if p.startswith("'") else r"\[.*\]"
                        if p.startswith("[") else re.escape(p) for p in parts))
    return sorted(out)


# ---------------------------------------------------------------- the specs

LIN = {"pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"numerical_flux": "a*uL"}}
LIN_UPDATE = {"pde": {"flux": "a*u"}, "params": {"a": "1"},
              "scheme": {"update": "u0 - lam*a*(u0 - um1)"}}
EULER = json.loads((DOC.parents[1] / "specs/euler-positivity/euler-rusanov-cfl-1.json").read_text())
MAXWELL = json.loads((DOC.parents[1] / "specs/maxwell-energy/maxwell-rusanov-cfl-1.json").read_text())
BURG = {"pde": {"flux": "u^2/2"},
        "scheme": {"numerical_flux": "(uL^2/2 + uR^2/2)/2 - (uR - uL)/(2*lam)"}}
BURG_UPDATE = {"pde": {"flux": "u^2/2"},
               "scheme": {"update": "u0 - lam*(u0^2/2 - um1^2/2)"}}
SW = {"pde": {"state": ["h", "m"], "flux": ["m", "m^2/h + g*h^2/2"], "parameters": {"g": "positive"},
              "domain": {"h": "positive"}},
      "scheme": {"numerical_flux": ["(mL + mR)/2 - (hR - hL)/(2*lam)",
                                    "(mL^2/hL + g*hL^2/2 + mR^2/hR + g*hR^2/2)/2 - (mR - mL)/(2*lam)"]}}
RIEMANN_CASE = {"hL": "2", "uL": "0", "hR": "1", "uR": "0", "T": "1/5"}
SHOCK_CASE = {"uL": "1", "uR": "0", "T": "1", "lam": "4/5"}
SSP_CLASS = {"stages": 1, "c": "1", "conditions": ["alpha_10 = 1", "beta_10 >= 0", "beta_10 <= alpha_10"]}
LIMITER_CLASS = {"nu_max": "1", "zero_for_nonpositive_r": True, "pieces": [{"on": "(0, inf)", "lo": "0", "hi": "2*r/(1 + r)"}]}
MONOTONE_CONDITIONS = ["lam >= 0", "a_lo >= 0", "b_hi <= 0", "lam*(a_hi - b_lo) <= 1"]
# main only (the amendment of 2026-12-16): Murman-Roe and the Godunov flux of Burgers, the fluxes of 1.1
MURMAN = "(uL^2 + uR^2)/4 - sqrt(((uL + uR)/2)^2)*(uR - uL)/2"
GODMAX = "max(max(uL, 0)^2/2, min(uR, 0)^2/2)"
TRANSONIC = {"name": "transonic", "uL": "-1/2", "uR": "1", "T": "1/7"}


def spec(base: dict, named: list[str], claims: dict | None = None, drop: tuple[str, ...] = (), **top) -> dict:
    """`base` with these named claims, `claims` block and top-level fields, without the fields in `drop`."""
    s = copy.deepcopy(base)
    s.update(copy.deepcopy(top))
    s["named_claims"] = named
    if claims is not None:
        s["claims"] = copy.deepcopy(claims)
    for k in drop:
        del s[k]
    return s


def without(d: dict, key: str) -> dict:
    return {k: v for k, v in d.items() if k != key}


def flux_equality(block: dict, flux: str = MURMAN, pde_flux: str = "u^2/2") -> dict:
    """Main only: a scalar spec with this `flux_equality` block of `stated_identity`."""
    return spec({"pde": {"flux": pde_flux}, "scheme": {"numerical_flux": flux}}, ["stated_identity"],
                {"stated_identity": {"form": "flux_equality", **block}})


def scalar_riemann(riemann: dict, flux: str = MURMAN, pde_flux: str = "u^2/2") -> dict:
    """Main only: a scalar spec with this `riemann` block (the study `riemann_l1`)."""
    return spec({"pde": {"flux": pde_flux}, "scheme": {"numerical_flux": flux}}, ["converges_to_riemann_solution"],
                {"riemann": riemann})


def run(tmp_path: Path, s) -> dict:
    """The spec through the command line's path: a file, `schemes.load`, `schemes.check`. A str is the file."""
    f = tmp_path / "spec.json"
    f.write_text(s if isinstance(s, str) else json.dumps(s))
    return S.check(S.load(f))


def rows_of(report: dict, check: str) -> list[dict]:
    return [r for r in report["checks"] if r["check"] == check]


def verdicts(report: dict) -> dict[str, str]:
    return {v["claim"]: v["verdict"] for v in report["claims"]}


# ---------------------------------------------------------------- "Raises"

@dataclass
class Raises:
    id: str
    row: str                 # a prefix of the row's Mistake cell
    spec: object             # a dict, or the text of the file
    item: int = 0            # which ticked item of the Exception cell
    fill: str | None = None  # the text of `<the ...>` in the documented message


RAISES_CASES = [
    Raises("not JSON", "the file is not JSON", "{not json"),
    Raises("unknown claim name", "a name in `named_claims`", spec(LIN, ["positive"])),
    Raises("pde does not parse: 2u", "an expression of `pde` or `scheme`",
           spec(LIN, ["consistent"], pde={"flux": "2u"})),
    Raises("scheme does not parse: |uR - uL|", "an expression of `pde` or `scheme`",
           spec(LIN, ["consistent"], scheme={"numerical_flux": "a*uL + |uR - uL|"})),
    Raises("pde does not parse: a*u +", "an expression of `pde` or `scheme`",
           spec(LIN, ["consistent"], pde={"flux": "a*u +"})),
    Raises("no pde", "no `pde`, or no `scheme`", spec(LIN, ["consistent"], drop=("pde",)), item=0),
    Raises("no scheme", "no `pde`, or no `scheme`", spec(LIN, ["consistent"], drop=("scheme",)), item=1),
    Raises("scheme with neither field", "no `pde`, or no `scheme`", spec(LIN, ["consistent"], scheme={}), item=2),
    Raises("undeclared symbol in an update", "a symbol in a scalar update",
           spec(LIN, ["consistent"], scheme={"update": "u0 - lam*b*(u0 - um1)"}),
           fill="b"),
    Raises("undeclared symbol in an update, default stencil", "a symbol in a scalar update",
           spec(LIN, ["consistent"], scheme={"update": "u0 - lam*b*(u0 - um1)"}), fill="b"),
    Raises("range of one", "a range that is not a list of two", spec(LIN, ["positive_under_cfl"], {"positive_cfl": ["1"]})),
    Raises("no number in a range", "a number that is none",
           spec(LIN, ["positive_under_cfl"], {"positive_cfl": ["0", "x"]}), fill="x"),
    Raises("no number in a shock_speed case", "a number that is none",
           spec(BURG, ["correct_shock_speed"], {"monotone_cfl": "1",
                                                "shock_speed": {"cases": [{**SHOCK_CASE, "uL": "x"}]}}), fill="x"),
    Raises("no number in a riemann case", "a number that is none",
           spec(SW, ["converges_to_riemann_solution"],
                {"riemann": {"g": "1", "cfl": "9/10", "cases": [{**RIEMANN_CASE, "hL": "x"}]}}), fill="x"),
    Raises("consistent_order no integer", "`consistent_order` that is no integer",
           spec(LIN, ["consistent_order_p"], {"consistent_order": "x"}), fill="x"),
    Raises("stated_identity amplification without g", "a required key missing",
           spec(LIN, ["stated_identity"], {"stated_identity": {"form": "amplification"}}), fill="g"),
    Raises("stated_identity entropy_pair without q", "a required key missing",
           spec(BURG, ["stated_identity"], {"stated_identity": {"form": "entropy_pair", "eta": "u^2/2"}}), fill="q"),
    Raises("stated_identity entropy_balance without entropy_flux", "a required key missing",
           spec(BURG, ["stated_identity"], {"stated_identity": {"form": "entropy_balance", "eta": "u^2/2"}}),
           fill="entropy_flux"),
    Raises("stated_identity viscosity_form without Q", "a required key missing",
           spec(BURG, ["stated_identity"], {"stated_identity": {"form": "viscosity_form"}}), fill="Q"),
    Raises("ssp without method", "a required key missing",
           spec(LIN, ["ssp_preserves"], {"ssp": {"property": "tvd", "cfl": "1"}}), fill="method"),
    Raises("ssp without property", "a required key missing",
           spec(LIN, ["ssp_preserves"], {"ssp": {"method": "ssprk33", "cfl": "1"}}), fill="property"),
    Raises("ssp without cfl", "a required key missing",
           spec(LIN, ["ssp_preserves"], {"ssp": {"method": "ssprk33", "property": "tvd"}}), fill="cfl"),
    Raises("shock_speed without cases", "a required key missing",
           spec(BURG, ["correct_shock_speed"], {"monotone_cfl": "1", "shock_speed": {}}), fill="cases"),
    Raises("entropy_rarefaction without cases", "a required key missing",
           spec(BURG, ["selects_entropy_solution"], {"monotone_cfl": "1", "entropy_rarefaction": {}}), fill="cases"),
    Raises("riemann without g", "a required key missing",
           spec(SW, ["positive_depth_under_cfl"], {"riemann": {"cfl": "1", "cases": [RIEMANN_CASE]}}), fill="g"),
    Raises("riemann without cfl", "a required key missing",
           spec(SW, ["positive_depth_under_cfl"], {"riemann": {"g": "1", "cases": [RIEMANN_CASE]}}), fill="cfl"),
    Raises("riemann without cases", "a required key missing",
           spec(SW, ["positive_depth_under_cfl"], {"riemann": {"g": "1", "cfl": "1"}}), fill="cases"),
    Raises("riemann study without g", "a required key missing",
           spec(SW, ["converges_to_riemann_solution"], {"riemann": {"cfl": "1", "cases": [RIEMANN_CASE]}}), fill="g"),
    Raises("smooth_truncation without order", "a required key missing",
           spec(LIN, ["truncation_order_smooth_data"], {"smooth_truncation": {}}), fill="order"),
    Raises("smooth_truncation a number", "`smooth_truncation` given as a number",
           spec(LIN, ["truncation_order_smooth_data"], {"smooth_truncation": 2})),
    # here both raise; at the pin the identity that holds was VERIFIED without reading the domain (the row says so)
    Raises("stated_identity domain without >, identity true", "an entry of `stated_identity.domain`",
           spec(LIN, ["stated_identity"],
                {"stated_identity": {"form": "amplification", "g": "1 - nu*(1 - z^-1)", "domain": ["nu"]}})),
    Raises("stated_identity domain without >, identity false", "an entry of `stated_identity.domain`",
           spec(LIN, ["stated_identity"],
                {"stated_identity": {"form": "amplification", "g": "1 - nu*(1 - z)", "domain": ["nu"]}})),
    Raises("system constraint other than positive", "a system:",
           spec(SW, ["consistent"], pde={**SW["pde"], "domain": {"h": "negative"}}), item=0),
    Raises("system lists of different lengths", "a system:",
           spec(SW, ["consistent"], pde={**SW["pde"], "flux": ["m"]}), item=1),
    Raises("system list flux without state", "a system:",
           spec(SW, ["consistent"], pde=without(SW["pde"], "state")), item=2, fill="state"),
    # main only: the amendment of 2026-12-16
    Raises("flux_equality target does not parse", "an expression of `pde` or `scheme`",
           flux_equality({"target": "uL +"})),
    Raises("flux_equality lhs does not parse", "an expression of `pde` or `scheme`",
           flux_equality({"lhs": "uL +", "target": "uL"})),
    Raises("flux_equality let does not parse", "an expression of `pde` or `scheme`",
           flux_equality({"let": {"w": "uL +"}, "target": "godunov"})),
    Raises("scalar riemann without cases", "a required key missing", scalar_riemann({"cfl": "1"}), fill="cases"),
    Raises("scalar riemann case without uL", "a required key missing",
           scalar_riemann({"cfl": "1", "cases": [without(TRANSONIC, "uL")]}), fill="uL"),
    Raises("scalar riemann case without uR", "a required key missing",
           scalar_riemann({"cfl": "1", "cases": [without(TRANSONIC, "uR")]}), fill="uR"),
    Raises("scalar riemann case without T", "a required key missing",
           scalar_riemann({"cfl": "1", "cases": [without(TRANSONIC, "T")]}), fill="T"),
    Raises("flux_equality domain without >, identity true", "an entry of `stated_identity.domain`",
           flux_equality({"target": "godunov", "domain": ["uL"]}, flux=GODMAX)),
    Raises("flux_equality domain without >, identity false", "an entry of `stated_identity.domain`",
           flux_equality({"target": "godunov", "domain": ["uL"]})),
    Raises("flux_equality domain entry a number", "main only, an entry of a `flux_equality` domain",
           flux_equality({"target": "godunov", "domain": [3]})),
]


def _param(cases, table_name):
    return [pytest.param(c, id=f"{table_name}: {c.id}") for c in cases]


@pytest.mark.parametrize("case", _param(RAISES_CASES, "raises"))
def test_raises_row(case: Raises, tmp_path):
    mistake, cell = row(RAISES, case.row)
    item = ticked(cell)[case.item]
    kind, _, message = item.partition(": ")
    if "a message of 2.1" in cell:
        assert not message
        patterns = parse_messages(TEXT)
    else:
        patterns = [doc_pattern(message, case.fill)] if message else [".*"]
    with pytest.raises(Exception) as info:
        run(tmp_path, case.spec)
    ex = info.value
    names = {type(ex).__name__, f"{type(ex).__module__.split('.')[0]}.{type(ex).__name__}"}
    assert kind in names, f"{mistake}: raises {type(ex).__name__}: {ex}, documented {item}"
    assert any(re.fullmatch(p, str(ex), re.S) for p in patterns), \
        f"{mistake}: message {str(ex)!r}, documented {item}" + (" (2.1)" if len(patterns) > 1 else "")


# ---------------------------------------------------------------- "Does not raise"

@dataclass
class Report:
    id: str
    row: str
    spec: dict
    claims: dict[str, str]                                    # claim -> verdict
    rows: dict[str, tuple[str, ...]] = field(default_factory=dict)   # check -> (status, words of its detail...)
    only_rows: tuple[str, ...] | None = None                   # the report has exactly these checks
    witness: dict | None = None                                # items of the witness of every row in `rows`
    claim_words: dict[str, tuple[str, ...]] = field(default_factory=dict)  # claim -> words of its detail


ANY = "*"   # in Report.rows: at least one row of the report, whatever its check, is like this


def _ill(check: str, *words: str) -> dict:
    return {check: ("MALFORMED", "ill-posed", *words)}


REPORT_CASES = [
    Report("param that is no number", "a value in `params` that is no number",
           spec(LIN, ["consistent", "positive_under_cfl"], {"positive_cfl": ["0", "1"]}, params={"a": "one"}),
           {"consistent": "MALFORMED", "positive_under_cfl": "MALFORMED"},
           _ill("defined", "params.a"), only_rows=("defined",)),
    Report("division by an identically zero expression", "a value in `params` that is no number",
           spec(LIN, ["consistent", "positive_under_cfl"], {"positive_cfl": ["0", "1"]},
                scheme={"numerical_flux": "a*uL/(a - a)"}),
           {"consistent": "MALFORMED", "positive_under_cfl": "MALFORMED"},
           _ill("defined", "scheme.numerical_flux"), only_rows=("defined",)),
    Report("sin outside the exact fragment", "an expression outside the exact fragment",
           spec(LIN, ["consistent"], scheme={"numerical_flux": "a*uL + sin(uL) - sin(uL)"}),
           {"consistent": "UNKNOWN"}, {"consistency": ("UNKNOWN", "outside the polynomial fragment")}),
    Report("denominator in a state variable, 0 at a rational state", "a denominator that involves a state variable",
           spec(LIN, ["consistent", "positive_under_cfl"], {"positive_cfl": ["0", "1"]},
                scheme={"numerical_flux": "a*uL*(uR/uR)"}),
           {"consistent": "MALFORMED", "positive_under_cfl": "MALFORMED"},
           {"consistency": ("MALFORMED", "ill-posed", "divides by uR", "0 at uR = 0")}),
    # uR^2 + 1 has no rational zero. The scalar checks read the flux, so each refuses the sum in its denominator.
    Report("denominator in a state variable, no rational zero, read by the check",
           "a denominator that involves a state variable",
           spec(LIN, ["consistent", "conservative", "positive_under_cfl"], {"positive_cfl": ["0", "1"]},
                scheme={"numerical_flux": "a*uL*(uR^2 + 1)/(uR^2 + 1)"}),
           {"consistent": "UNKNOWN", "conservative": "UNKNOWN", "positive_under_cfl": "UNKNOWN"},
           {c: ("UNKNOWN", "division by a sum is outside the polynomial fragment")
            for c in ("consistency", "conservation", "positivity")}),
    # mL^2 + 1 in the numerical flux of a system: hyperbolicity reads only the PDE flux, so it would be VERIFIED;
    # the row and the claim say that the claim is not decided and what holds where mL^2 + 1 is non-zero.
    Report("denominator in a state variable, no rational zero, not read by the check",
           "a denominator that involves a state variable",
           spec(SW, ["consistent", "hyperbolic"],
                scheme={"numerical_flux": ["((mL + mR)/2 - (hR - hL)/(2*lam))*(mL^2 + 1)/(mL^2 + 1)",
                                           SW["scheme"]["numerical_flux"][1]]}),
           {"consistent": "UNKNOWN", "hyperbolic": "UNKNOWN"},
           {"consistency": ("UNKNOWN", "division by a sum is outside the polynomial fragment"),
            "hyperbolicity": ("UNKNOWN", "the claim as stated is not decided", "What holds: discriminant")},
           claim_words={"hyperbolic": ("the claim as stated is not decided", "where (mL)^(2) + 1 is non-zero")}),
    Report("named claim without its key", "a named claim without its key",
           spec(LIN, ["positive_under_cfl"], {}), {"positive_under_cfl": "UNKNOWN"},
           {"positivity": ("NOT_APPLICABLE",)}),
    Report("misspelt key", "a named claim without its key",
           spec(LIN, ["von_neumann_stable_under_cfl"], {"von_neuman_cfl": ["0", "1"]}),
           {"von_neumann_stable_under_cfl": "UNKNOWN"}, {"von_neumann": ("NOT_APPLICABLE",)}),
    Report("unknown form", "an unknown `form`",
           spec(LIN, ["stated_identity"], {"stated_identity": {"form": "bogus"}}),
           {"stated_identity": "UNKNOWN"}, {"stated_identity": ("UNKNOWN", "bogus")}),
    Report("unknown method", "an unknown `form`",
           spec(LIN, ["ssp_preserves"], {"ssp": {"method": "bogus", "property": "tvd", "cfl": "1"}}),
           {"ssp_preserves": "UNKNOWN"}, {"ssp": ("UNKNOWN", "bogus")}),
    Report("unknown property", "an unknown `form`",
           spec(LIN, ["ssp_preserves"], {"ssp": {"method": "ssprk33", "property": "bogus", "cfl": "1"}}),
           {"ssp_preserves": "UNKNOWN"}, {"ssp": ("UNKNOWN", "property must be one of")}),
    Report("unknown family", "an unknown `form`",
           {"named_claims": ["ssp_class_preserves"], "claims": {"ssp_class": {**SSP_CLASS, "families": ["bogus"]}}},
           {"ssp_class_preserves": "UNKNOWN"}, {"ssp_class": ("UNKNOWN", "bogus")}),
    Report("unknown relation", "an unknown `form`",
           {"named_claims": ["ssp_coefficient"],
            "claims": {"ssp_coefficient": {"method": "ssprk33", "relation": "~", "value": "1"}}},
           {"ssp_coefficient": "UNKNOWN"}, {"ssp_coefficient": ("UNKNOWN", "relation must be one of")}),
    Report("class condition that does not parse", "an unknown `form`",
           {"named_claims": ["tvd_monotone_class"],
            "claims": {"tvd_monotone_class": {"conditions": [*MONOTONE_CONDITIONS[:3], "lam*(a_hi - b_lo) <== 1"]}}},
           {"tvd_monotone_class": "UNKNOWN"}, {"monotone_class": ("UNKNOWN",)}),
    Report("ssp class condition that does not parse", "an unknown `form`",
           {"named_claims": ["ssp_class_preserves"],
            "claims": {"ssp_class": {**SSP_CLASS, "conditions": ["alpha_10 = 1", "beta_10 >= 0", "beta_10 <= "]}}},
           {"ssp_class_preserves": "UNKNOWN"}, {"ssp_class": ("UNKNOWN",)}),
    Report("limiter piece that does not parse", "an unknown `form`",
           {"named_claims": ["tvd_limiter_class"],
            "claims": {"tvd_limiter_class": {**LIMITER_CLASS, "pieces": [{"on": "(0, inf", "lo": "0", "hi": "2"}]}}},
           {"tvd_limiter_class": "UNKNOWN"}, {"limiter_class": ("UNKNOWN",)}),
    Report("ssp_class without stages", "an unknown `form`",
           {"named_claims": ["ssp_class_preserves"], "claims": {"ssp_class": without(SSP_CLASS, "stages")}},
           {"ssp_class_preserves": "UNKNOWN"}, {"ssp_class": ("UNKNOWN", "stages")}),
    Report("ssp_class without c", "an unknown `form`",
           {"named_claims": ["ssp_class_preserves"], "claims": {"ssp_class": without(SSP_CLASS, "c")}},
           {"ssp_class_preserves": "UNKNOWN"}, {"ssp_class": ("UNKNOWN",)}),
    Report("positivity for a nonlinear flux", "a check outside its scope",
           spec(BURG, ["positive_under_cfl"], {"positive_cfl": ["0", "1"]}),
           {"positive_under_cfl": "UNKNOWN"}, {"positivity": ("NOT_APPLICABLE|UNKNOWN",)}),
    Report("Tadmor's check for an update", "a check outside its scope",
           spec(BURG_UPDATE, ["entropy_stable_tadmor"], {"entropy_stability": {}}),
           {"entropy_stable_tadmor": "UNKNOWN"}, {"entropy_stability": ("NOT_APPLICABLE|UNKNOWN",)}),
    Report("Tadmor's check for a four-point flux", "a check outside its scope",
           spec(BURG, ["entropy_stable_tadmor"], {"entropy_stability": {}},
                scheme={"numerical_flux": "(uL^2/2 + uR^2/2)/2 - (uR - uL)/(2*lam) + (uRR - uLL)/100"}),
           {"entropy_stable_tadmor": "UNKNOWN"}, {"entropy_stability": ("NOT_APPLICABLE|UNKNOWN",)}),
]

for key, claim, check in [("positive_cfl", "positive_under_cfl", "positivity"),
                          ("tvd_cfl", "tvd_under_cfl", ANY),
                          ("von_neumann_cfl", "von_neumann_stable_under_cfl", "von_neumann")]:
    for form, base in [("flux", LIN), ("update", LIN_UPDATE)]:
        REPORT_CASES.append(Report(
            f"lo > hi in {key}, {form}", "lo > hi in `positive_cfl`", spec(base, [claim], {key: ["1", "0"]}),
            {claim: "MALFORMED"}, {check: ("MALFORMED", "ill-posed: empty CFL range")}, witness={"range": ["1", "0"]}))

REPORT_CASES += [
    Report("monotone_cfl < 0", "c < 0 in `monotone_cfl`",
           spec(LIN, ["monotone_under_cfl"], {"monotone_cfl": "-1"}), {"monotone_under_cfl": "MALFORMED"},
           {"monotonicity": ("MALFORMED", "ill-posed: empty set of states")}, witness={"bound": "-1"}),
    Report("entropy_stability.cfl < 0", "c < 0 in `monotone_cfl`",
           spec(BURG, ["entropy_stable_tadmor"], {"entropy_stability": {"cfl": "-1"}}),
           {"entropy_stable_tadmor": "MALFORMED"},
           {"entropy_stability": ("MALFORMED", "ill-posed: empty set of states")}, witness={"bound": "-1"}),
    Report("monotone_cfl = 0 is not refused", "c < 0 in `monotone_cfl`",
           spec(LIN, ["monotone_under_cfl"], {"monotone_cfl": "0"}), {"monotone_under_cfl": "UNKNOWN"},
           {"monotonicity": ("UNKNOWN", "no certificate")}),
    Report("ssp.cfl < 0", "c < 0 in `monotone_cfl`",
           spec(LIN, ["ssp_preserves"], {"ssp": {"method": "ssprk33", "property": "tvd", "cfl": "-1"}}),
           {"ssp_preserves": "UNKNOWN"}, {"ssp": ("UNKNOWN", "negative CFL bound")}),
    Report("nu_max = 0", "c < 0 in `monotone_cfl`",
           {"named_claims": ["tvd_limiter_class"], "claims": {"tvd_limiter_class": {**LIMITER_CLASS, "nu_max": "0"}}},
           {"tvd_limiter_class": "UNKNOWN"}, {"limiter_class": ("UNKNOWN", "nu_max must be > 0")}),
    Report("nu_max < 0", "c < 0 in `monotone_cfl`",
           {"named_claims": ["tvd_limiter_class"], "claims": {"tvd_limiter_class": {**LIMITER_CLASS, "nu_max": "-1"}}},
           {"tvd_limiter_class": "UNKNOWN"}, {"limiter_class": ("UNKNOWN", "nu_max must be > 0")}),
    Report("eta without q", "half an entropy pair",
           spec(BURG, ["entropy_stable_tadmor", "selects_entropy_solution_semidiscrete"],
                {"entropy_stability": {"eta": "u^2/2"}}),
           {"entropy_stable_tadmor": "MALFORMED", "selects_entropy_solution_semidiscrete": "MALFORMED"},
           {"entropy_stability": ("MALFORMED", "ill-posed: claims.entropy_stability gives eta without q: ")},
           witness={"missing key": "q", "given": {"eta": "u^2/2"}}),
    Report("q without eta", "half an entropy pair",
           spec(BURG, ["entropy_stable_tadmor"], {"entropy_stability": {"q": "u^3/3"}}),
           {"entropy_stable_tadmor": "MALFORMED"},
           {"entropy_stability": ("MALFORMED", "ill-posed: claims.entropy_stability gives q without eta: ")},
           witness={"missing key": "eta", "given": {"q": "u^3/3"}}),
    Report("monotone_cfl that is no number", "`monotone_cfl` that is no number",
           spec(LIN, ["monotone_under_cfl"], {"monotone_cfl": "x"}), {"monotone_under_cfl": "UNKNOWN"},
           {"monotonicity": ("UNKNOWN", "claims.monotone_cfl = 'x' is no number")}),
]

# main only: the amendment of 2026-12-16
FE_REFUSED = [
    ("both target and branches",
     {"target": "godunov", "branches": [{"when": ["uL > 0"], "target": "uL^2/2"}]},
     "flux_equality needs exactly one of target and branches"),
    ("neither target nor branches", {}, "flux_equality needs exactly one of target and branches"),
    ("branches empty", {"branches": []}, "branches is empty"),
    ("a branch without when", {"branches": [{"target": "uL"}]}, "expected {'when': [conditions], 'target': expression}"),
    ("a branch that is a string", {"branches": ["uL"]}, "expected {'when': [conditions], 'target': expression}"),
    ("a branch condition that is no string", {"branches": [{"when": [3], "target": "uL^2/2"}]},
     "condition 3 is not a string"),
    ("a branch condition without >", {"branches": [{"when": ["uL"], "target": "uL^2/2"}]},
     "condition 'uL' is not 'p > q' or 'p >= q'"),
    ("a target that is no string", {"target": 3}, "3 is not an expression"),
    ("a let named lam", {"let": {"lam": "1"}, "target": "godunov"}, "a let may not be named like a variable or a param"),
    ("a let named uL", {"let": {"uL": "1"}, "target": "godunov"}, "a let may not be named like a variable or a param"),
    ("a domain condition not affine", {"target": "godunov", "domain": ["uL^2 > uR"]}, "not affine"),
    ("a branch condition not affine",
     {"branches": [{"when": ["uL*uR >= 0"], "target": "uL^2/2"}, {"when": ["0 >= uL*uR"], "target": "uR^2/2"}]},
     "not affine"),
]
REPORT_CASES += [
    Report(f"flux_equality: {name}", "main only, in a `flux_equality` block", flux_equality(block),
           {"stated_identity": "UNKNOWN"}, {"stated_identity": ("UNKNOWN", reason)})
    for name, block, reason in FE_REFUSED]
REPORT_CASES += [
    Report("flux_equality: no lhs and no numerical flux", "main only, in a `flux_equality` block",
           spec(BURG_UPDATE, ["stated_identity"], {"stated_identity": {"form": "flux_equality", "target": "godunov"}}),
           {"stated_identity": "UNKNOWN"},
           {"stated_identity": ("UNKNOWN", "no lhs stated and no numerical flux declared (scheme.numerical_flux)")}),
    Report("flux_equality: godunov for a cubic flux", "main only, in a `flux_equality` block",
           flux_equality({"target": "godunov"}, flux="uL^3/3", pde_flux="u^3/3"),
           {"stated_identity": "UNKNOWN"},
           {"stated_identity": ("UNKNOWN", 'target "godunov" is generated only for a quadratic flux')}),
    Report("flux_equality: branches with a gap at uL + uR = 0", "main only, `branches` of `flux_equality`",
           flux_equality({"branches": [{"when": ["uL + uR > 0"], "target": "uL^2/2"},
                                       {"when": ["0 > uL + uR"], "target": "uR^2/2"}]}),
           {"stated_identity": "MALFORMED"},
           {"stated_identity": ("MALFORMED", "ill-posed: the branches do not cover the stated domain")},
           witness={"gap": {"point": {"uR": "0", "uL": "0"}, "LHS": "0"}}),
    Report("flux_equality: a denominator 0 at uL = uR, true off it", "a denominator that involves a state variable",
           flux_equality({"lhs": "(uR - uL)/(uR - uL)", "target": "1"}, flux="(uL^2 + uR^2)/4"),
           {"stated_identity": "VERIFIED"}, {"stated_identity": ("VERIFIED",)}),
    Report("flux_equality: a denominator 0 at uL = uR, false off it", "a denominator that involves a state variable",
           flux_equality({"lhs": "(uR - uL)/(uR - uL)", "target": "uL"}, flux="(uL^2 + uR^2)/4"),
           {"stated_identity": "REFUTED"}, {"stated_identity": ("REFUTED",)}),
    Report("flux_equality: a domain where the denominator is always 0", "a denominator that involves a state variable",
           flux_equality({"lhs": "(uR - uL)/(uR - uL)", "target": "1", "domain": ["uR >= uL", "uL >= uR"]}),
           {"stated_identity": "MALFORMED"},
           {"stated_identity": ("MALFORMED", "ill-posed: empty domain", "uR - uL != 0")}),
    Report("flux_equality: lhs divides by an identically zero expression", "a value in `params` that is no number",
           flux_equality({"lhs": "uL/(uR - uR)", "target": "uL"}),
           {"stated_identity": "MALFORMED"}, _ill("defined", "claims.stated_identity.lhs"), only_rows=("defined",)),
    Report("scalar riemann: a cubic flux", "main only, a scalar `riemann` block",
           scalar_riemann({"cfl": "1", "cases": [{"uL": "1", "uR": "0", "T": "1/7"}]}, flux="uL^3/3", pde_flux="u^3/3"),
           {"converges_to_riemann_solution": "UNKNOWN"},
           {"riemann_l1": ("UNKNOWN", "the exact entropy solution is implemented for Burgers' flux u^2/2 only")}),
    Report("scalar riemann: no cfl", "main only, a scalar `riemann` block", scalar_riemann({"cases": [TRANSONIC]}),
           {"converges_to_riemann_solution": "UNKNOWN"},
           {"riemann_l1": ("UNKNOWN", "no CFL number claimed (claims.riemann.cfl)")}),
    Report("scalar riemann: lam*max|u| above cfl", "main only, a scalar `riemann` block",
           scalar_riemann({"cfl": "1/4", "cases": [TRANSONIC]}),
           {"converges_to_riemann_solution": "UNKNOWN"},
           {"riemann_l1": ("UNKNOWN", "dt/dx = 2/5: needs T > 0", "<= 1/4, the claimed CFL number")}),
    Report("positivity.cfl = 0", "main only, C <= 0 in `claims.positivity.cfl`",
           spec(EULER, ["positive_density_pressure_under_cfl"], {"positivity": {"cfl": "0"}}),
           {"positive_density_pressure_under_cfl": "MALFORMED"}, {"euler_positivity": ("MALFORMED",)}),
    Report("em_energy.cfl = 0", "main only, C <= 0 in `claims.em_energy.cfl`",
           spec(MAXWELL, ["em_energy_nonincreasing_under_cfl"], {"em_energy": {"cfl": "0"}}),
           {"em_energy_nonincreasing_under_cfl": "MALFORMED"}, {"maxwell_energy": ("MALFORMED",)}),
    Report("pde.source", "main only, a key under `pde` or `scheme`",
           spec(LIN, ["consistent"], pde={"flux": "a*u", "source": "-u"}), {"consistent": "UNKNOWN"},
           {"consistency": ("VERIFIED",)}, claim_words={"consistent": ("no check reads pde.source: ", "VERIFIED")}),
    Report("scheme.update beside a numerical flux", "main only, a key under `pde` or `scheme`",
           spec(LIN, ["consistent"], scheme={"numerical_flux": "a*uL", "update": "u0"}), {"consistent": "UNKNOWN"},
           {"consistency": ("VERIFIED",)}, claim_words={"consistent": ("no check reads scheme.update: ", "VERIFIED")}),
]


def _statuses(report: dict) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for r in report["checks"]:
        out.setdefault(r["check"], []).append(r["status"])
    return out


@pytest.mark.parametrize("case", _param(REPORT_CASES, "does not raise"))
def test_does_not_raise_row(case: Report, tmp_path):
    mistake, _ = row(NOT_RAISES, case.row)
    report = run(tmp_path, case.spec)
    assert verdicts(report) == case.claims, f"{mistake}: verdicts {verdicts(report)}"
    if case.only_rows is not None:
        assert [r["check"] for r in report["checks"]] == list(case.only_rows), f"{mistake}: rows {_statuses(report)}"
    for check, (status, *words) in case.rows.items():
        if check == ANY:
            got = [r for r in report["checks"]
                   if re.fullmatch(status, r["status"]) and all(w in str(r.get("detail", "")) for w in words)]
            assert got, f"{mistake}: no row {status} with {words}; rows {_statuses(report)}"
        else:
            got = rows_of(report, check)
            assert got, f"{mistake}: no row {check!r}; rows {_statuses(report)}"
        for r in got:
            if case.witness is not None:
                assert case.witness.items() <= r.get("witness", {}).items(), \
                    f"{mistake}: {r['check']} witness {r.get('witness')}, expected {case.witness}"
            assert re.fullmatch(status, r["status"]), f"{mistake}: {check} is {r['status']}: {r.get('detail')}"
            for w in words:
                assert w in str(r.get("detail", "")), f"{mistake}: {check} detail {r.get('detail')!r} lacks {w!r}"
    details = {v["claim"]: str(v.get("detail", "")) for v in report["claims"]}
    for claim, words in case.claim_words.items():
        for w in words:
            assert w in details[claim], f"{mistake}: claim {claim} detail {details[claim]!r} lacks {w!r}"


def _without_detail(report: dict) -> tuple:
    return [(r["check"], r["status"]) for r in report["checks"]], verdicts(report)


def test_does_not_raise_row_unknown_field(tmp_path):
    """"an unknown top-level field": nothing, the field is ignored (the report is that of the spec without it)."""
    row(NOT_RAISES, "a stencil name inside a numerical flux; an unknown top-level field")
    base = spec(LIN, ["consistent", "positive_under_cfl"], {"positive_cfl": ["0", "1"]})
    assert run(tmp_path, {**base, "colour": "red"}) == run(tmp_path, base)


def test_does_not_raise_row_stencil_name_in_flux(tmp_path):
    """"a stencil name inside a numerical flux": nothing, the name is one more symbol (the report is that of the
    same flux with another free name in its place)."""
    row(NOT_RAISES, "a stencil name inside a numerical flux; an unknown top-level field")
    named = ["consistent", "conservative", "positive_under_cfl"]
    with_stencil = spec(LIN, named, {"positive_cfl": ["0", "1"]}, scheme={"numerical_flux": "a*uL + u0 - u0*um1/um1"})
    with_other = spec(LIN, named, {"positive_cfl": ["0", "1"]}, scheme={"numerical_flux": "a*uL + w - w*v/v"})
    assert _without_detail(run(tmp_path, with_stencil)) == _without_detail(run(tmp_path, with_other))


# ---------------------------------------------------------------- every row has a case

CASE_ROWS = ([("raises", c.row) for c in RAISES_CASES] + [("does not raise", c.row) for c in REPORT_CASES]
             + [("does not raise", "a stencil name inside a numerical flux; an unknown top-level field")])


def test_every_row_has_a_case():
    """Each row of both tables is named by a case, and each case names exactly one row."""
    for name, rows in [("raises", RAISES), ("does not raise", NOT_RAISES)]:
        prefixes = [p for t, p in CASE_ROWS if t == name]
        for p in prefixes:
            row(rows, p)
        bare = [m for m, _ in rows if not any(m.startswith(p) for p in prefixes)]
        assert not bare, f"rows of the {name!r} table of section 4 without a case: {bare}"


def test_the_tables_are_read():
    assert len(RAISES) >= 12 and len(NOT_RAISES) >= 9
    assert len(parse_messages(TEXT)) >= 6

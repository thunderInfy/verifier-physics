"""The output of irk.order and irk_imex.imex_order as it was before 2026-12-10, for tests that compare a rerun with
a stored record written before then (benchmark/imex_s1 results, benchmark/imex_s3 LADDER_run1 and RERUN_TIE).

On 2026-12-10 both checks started listing every failing tree: the certificate gained "failing_all" (the labels of
all trees with a non-zero residual, in residual order) and a REFUTED reason gained a suffix
"; <k> of <n> conditions fail: <labels>". Nothing else moved: verdict, "failing" (the first failing tree), the
residuals and the start of the reason are as before. `older_form(monkeypatch)` wraps both checks so that a rerun
gives the old output; before removing the additions it checks them against the residuals, so a wrong failing_all
or suffix still fails the test that uses it."""
from __future__ import annotations

from physverify import irk, irk_imex


def _strip(v: dict) -> dict:
    cert = v.get("certificate")
    if not isinstance(cert, dict) or cert.get("kind") not in ("order", "imex_order"):
        return v
    fails = [r[0] for r in cert["residuals"] if any(x != "0" for x in r[2])]
    assert cert.pop("failing_all") == fails
    assert cert["failing"] == (fails[0] if fails else None)
    if fails:
        tail = f"; {len(fails)} of {len(cert['residuals'])} conditions fail: {', '.join(fails)}"
        assert v["reason"].endswith(tail), v["reason"]
        v["reason"] = v["reason"][:-len(tail)]
    return v


def older_form(monkeypatch) -> None:
    order, imex_order = irk.order, irk_imex.imex_order
    monkeypatch.setattr(irk, "order", lambda *a, **k: _strip(order(*a, **k)))
    monkeypatch.setattr(irk_imex, "imex_order", lambda *a, **k: _strip(imex_order(*a, **k)))

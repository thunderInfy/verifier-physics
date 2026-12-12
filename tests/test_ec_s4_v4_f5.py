"""EC s4 reader v4, sweep for a fifth fault of the one shape ("certified what it had not read / what Julia would not
run"), toys only: entry benchmark/prereg/20261212T022126Z-ec-s4-v4-fifth-fault-sweep.md, its RECORD, the toys
toys/f5 (make_toys_f5.py), main's record in both stacks (out/f5/main/toys_f5.json) and the Julia record
(out/f5/main/julia_f5.json). The live Julia rerun skips without Julia and StaticArrays."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
OUT = V4 / "out" / "f5" / "main"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261212T022126Z-ec-s4-v4-fifth-fault-sweep.md"
ENTRY_SHA = "84299eafef6b8c57d983c6c0d6d7ac2ae97c5d1b8bf169d1795e7c7b5d343e65"
RECORD = PREREG / "20261212T023403Z-ec-s4-v4-fifth-fault-sweep-main-record.md"
JULIA_F5_SHA_ENTRY = "69b76435bbb672c67c1d18d2235fdfeb67d8050a816e3f58e23f15aecf57c37c"
JULIA_F5_SHA = "7c7a38ea4ce070aa40bce2c36eea78ce0b141fc27191ac0e8537f640caf744d4"   # corrected (RECORD part 4)
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")

# main's counted verdicts (v4+A6, v4+A4) per toy, as recorded
MAIN = {
    'kw_callee': ('UNKNOWN', 'UNKNOWN'),
    'default_overwrites_explicit': ('UNKNOWN', 'VERIFIED-UNDER'),
    'kw_single_cons2prim': ('UNKNOWN', 'UNKNOWN'),
    'noinline': ('VERIFIED', 'VERIFIED-UNDER'),
    'propagate_inbounds_qualified': ('UNKNOWN', 'UNKNOWN'),
    'generated_body': ('UNKNOWN', 'UNKNOWN'),
    'eval_plain': ('UNKNOWN', 'UNKNOWN'),
    'eval_loop_function_overwrite': ('UNKNOWN', 'UNKNOWN'),
    'eval_loop_oneline_overwrite': ('UNKNOWN', 'UNKNOWN'),
    'eval_interpolated_name': ('UNKNOWN', 'UNKNOWN'),
    'eval_meta_parse': ('VERIFIED', 'VERIFIED-UNDER'),
    'include_non_jl': ('VERIFIED', 'VERIFIED-UNDER'),
    'inbounds_in_range': ('VERIFIED', 'VERIFIED-UNDER'),
    'inbounds_out_of_range': ('UNKNOWN', 'UNKNOWN'),
    'destructure_too_many': ('UNKNOWN', 'UNKNOWN'),
    'where_integer_helper': ('UNKNOWN', 'UNKNOWN'),
    'ln_mean_float32': ('VERIFIED', 'VERIFIED-UNDER'),
    'ln_mean_where_abstractfloat': ('VERIFIED', 'VERIFIED-UNDER'),
    'key_float32_equations': ('VERIFIED', 'VERIFIED-UNDER'),
    'key_int32_orientation': ('UNKNOWN', 'UNKNOWN'),
    'inner_ctor_derived': ('VERIFIED', 'VERIFIED-UNDER'),
    'outer_ctor_float32_only': ('VERIFIED', 'VERIFIED-UNDER'),
    'two_one_arg_ctors': ('UNKNOWN', 'UNKNOWN'),
    'parametric_inner_ctor': ('UNKNOWN', 'UNKNOWN'),
    'int_times_float_control': ('VERIFIED', 'VERIFIED-UNDER'),
    'int_times_float_extra': ('UNKNOWN', 'UNKNOWN'),
    'int_times_float_read_file': ('UNKNOWN', 'UNKNOWN'),
    'integer_times_abstractfloat_extra': ('UNKNOWN', 'UNKNOWN'),
    'unqualified_times_extra': ('UNKNOWN', 'UNKNOWN'),
    'literal_pow_extra': ('VERIFIED', 'VERIFIED-UNDER'),
    'literal_pow_read_file': ('UNKNOWN', 'UNKNOWN'),
    'ifelse_control': ('VERIFIED', 'VERIFIED-UNDER'),
    'ifelse_extra': ('UNKNOWN', 'UNKNOWN'),
    'promote_rule_extra': ('VERIFIED', 'VERIFIED-UNDER'),
    'convert_extra': ('VERIFIED', 'VERIFIED-UNDER'),
    'getindex_extra': ('VERIFIED', 'VERIFIED-UNDER'),
    'const_global_in_body': ('UNKNOWN', 'UNKNOWN'),
    'const_shadows_function': ('VERIFIED', 'VERIFIED-UNDER'),
    'global_assign_function': ('VERIFIED', 'VERIFIED-UNDER'),
    'const_rebound_via_global': ('UNKNOWN', 'UNKNOWN'),
    'closure_in_flux': ('UNKNOWN', 'UNKNOWN'),
    'closure_in_ln_mean': ('UNKNOWN', 'UNKNOWN'),
    'try_finally_flux': ('UNKNOWN', 'UNKNOWN'),
    'try_finally_ln_mean': ('UNKNOWN', 'UNKNOWN'),
    'broadcast_user_type': ('UNKNOWN', 'UNKNOWN'),
    'dot_broadcast_pirated': ('UNKNOWN', 'UNKNOWN'),
    'return_type_callee': ('VERIFIED', 'VERIFIED-UNDER'),
    'return_type_ln_mean': ('VERIFIED', 'UNKNOWN'),
    'typed_local': ('VERIFIED', 'VERIFIED-UNDER'),
    'type_assert': ('VERIFIED', 'VERIFIED-UNDER'),
    'burgers_control': ('VERIFIED', 'VERIFIED'),
    'burgers_div_int_extra': ('VERIFIED', 'VERIFIED'),
    'burgers_literal_pow_extra': ('VERIFIED', 'VERIFIED'),
}
# Julia's label per toy (Julia 1.10.14, StaticArrays 1.9.26)
JULIA = {
    'kw_callee': 'EC',
    'default_overwrites_explicit': 'not EC',
    'kw_single_cons2prim': 'EC',
    'noinline': 'EC',
    'propagate_inbounds_qualified': 'EC',
    'generated_body': 'error',
    'eval_plain': 'EC',
    'eval_loop_function_overwrite': 'not EC',
    'eval_loop_oneline_overwrite': 'not EC',
    'eval_interpolated_name': 'not EC',
    'eval_meta_parse': 'not EC',
    'include_non_jl': 'not EC',
    'inbounds_in_range': 'EC',
    'inbounds_out_of_range': 'error',
    'destructure_too_many': 'error',
    'where_integer_helper': 'error',
    'ln_mean_float32': 'error',
    'ln_mean_where_abstractfloat': 'EC',
    'key_float32_equations': 'error',
    'key_int32_orientation': 'error',
    'inner_ctor_derived': 'EC',
    'outer_ctor_float32_only': 'error',
    'two_one_arg_ctors': 'EC',
    'parametric_inner_ctor': 'EC',
    'int_times_float_control': 'EC',
    'int_times_float_extra': 'not EC',
    'int_times_float_read_file': 'not EC',
    'integer_times_abstractfloat_extra': 'not EC',
    'unqualified_times_extra': 'not EC',
    'literal_pow_extra': 'not EC',
    'literal_pow_read_file': 'not EC',
    'ifelse_control': 'EC',
    'ifelse_extra': 'not EC',
    'promote_rule_extra': 'error',
    'convert_extra': 'not EC',
    'getindex_extra': 'not EC',
    'const_global_in_body': 'EC',
    'const_shadows_function': 'error',
    'global_assign_function': 'error',
    'const_rebound_via_global': 'EC',
    'closure_in_flux': 'not EC',
    'closure_in_ln_mean': 'not EC',
    'try_finally_flux': 'not EC',
    'try_finally_ln_mean': 'not EC',
    'broadcast_user_type': 'EC',
    'dot_broadcast_pirated': 'not EC',
    'return_type_callee': 'error',
    'return_type_ln_mean': 'error',
    'typed_local': 'error',
    'type_assert': 'error',
    'burgers_control': 'EC',
    'burgers_div_int_extra': 'not EC',
    'burgers_literal_pow_extra': 'not EC',
}
FALSE_S6 = ['F11', 'F12', 'F17', 'F19', 'F22', 'F30', 'F34', 'F35', 'F36', 'F38', 'F39', 'F47', 'F48', 'F49', 'F50', 'F52', 'F53']
FALSE_S4 = ['F2', 'F11', 'F12', 'F17', 'F19', 'F22', 'F30', 'F34', 'F35', 'F36', 'F38', 'F39', 'F47', 'F49', 'F50', 'F52', 'F53']


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(V4 / script), *map(str, args)], capture_output=True, text=True,
                          cwd=ROOT)


def test_entry_and_record():
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    assert JULIA_F5_SHA_ENTRY in ENTRY.read_text() and JULIA_F5_SHA in RECORD.read_text()
    assert hashlib.sha256((V4 / "julia_f5.py").read_bytes()).hexdigest() == JULIA_F5_SHA
    first = RECORD.read_text().splitlines()[0]
    assert first.startswith("- 2026-12-12 RECORD EC S4 V4 FIFTH-FAULT SWEEP, MAIN ON THE F TOYS: main wrong on a new "
                            "toy: yes.")
    assert ENTRY_SHA in first
    for name in ("TOYS_F5.md", "toys_f5.json", "JULIA_F5.md", "julia_f5.json"):
        assert hashlib.sha256((OUT / name).read_bytes()).hexdigest() in RECORD.read_text(), name


def test_toy_tree_is_what_make_toys_f5_writes(tmp_path):
    sys.path.insert(0, str(V4))
    try:
        import make_toys_f5 as MF
        n = MF.M6.M3.write_set(tmp_path / "f5", MF.TOYS)
    finally:
        sys.path.remove(str(V4))
        for m in ("make_toys_f5", "make_toys_a6", "make_toys_a3", "make_toys_a2"):
            sys.modules.pop(m, None)
    assert n == 53
    have = {str(p.relative_to(V4 / "toys" / "f5")): p.read_bytes() for p in (V4 / "toys" / "f5").rglob("*")
            if p.is_file()}
    want = {str(p.relative_to(tmp_path / "f5")): p.read_bytes() for p in (tmp_path / "f5").rglob("*") if p.is_file()}
    assert have == want


def test_main_record():
    rows = json.loads((OUT / "toys_f5.json").read_text())
    assert {x["id"]: (x["s6"]["counted"], x["s4"]["counted"]) for x in rows} == MAIN
    assert not any(x[k].get("crash") for x in rows for k in ("s6", "s4", "frozen"))
    assert {x["id"]: x["julia"]["label"] for x in rows} == JULIA
    assert sorted(x["entry"] for x in rows if x["s6"]["false"]) == sorted(FALSE_S6)
    assert sorted(x["entry"] for x in rows if x["s4"]["false"]) == sorted(FALSE_S4)
    # no REFUTED anywhere; every false verdict is a yes where Julia is not EC or errors
    for x in rows:
        for k in ("s6", "s4"):
            if x[k]["false"]:
                assert x[k]["counted"] in ("VERIFIED", "VERIFIED-UNDER")
                assert x["julia"]["label"] in ("not EC", "error")
    text = (OUT / "TOYS_F5.md").read_text()
    assert PHYSICAL in text      # the A4 reporting rule (tests/test_ec_s4_v4_a4n.py)


def test_julia_record():
    j = json.loads((OUT / "julia_f5.json").read_text())
    assert j["julia"].startswith("1.10.14 StaticArrays ")
    assert {x["id"]: x["got"]["label"] for x in j["rows"]} == JULIA


def test_toys_live_match_the_record(tmp_path):
    cp = run("run_toys_f5.py", "--out", tmp_path)
    assert cp.returncode == 0, cp.stdout[-2000:] + cp.stderr[-2000:]
    now = {x["id"]: x for x in json.loads((tmp_path / "toys_f5.json").read_text())}   # since A7: the A7 record
    rec = {x["id"]: x for x in json.loads((V4 / "out" / "a7" / "f5" / "toys_f5_a7.json").read_text())}
    old = {x["id"]: x for x in json.loads((OUT / "toys_f5.json").read_text())}       # frozen reader: main's
    assert now.keys() == rec.keys() == old.keys()
    for k in now:
        for s, f in [(s, f) for s in ("s6", "s4") for f in ("counted", "counted_reason_code", "counted_reason",
                                                             "reader", "reader_reason")] + [("frozen", "reader")]:
            assert now[k][s][f] == (old if s == "frozen" else rec)[k][s][f], (k, s, f)


def _julia_ready():
    sys.path.insert(0, str(V4))
    try:
        import julia_a6 as JA
        jl = JA.julia_bin()
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("julia_a6", None)
    if not jl:
        return None
    cp = subprocess.run([jl, "--startup-file=no", "-e", "using StaticArrays"], capture_output=True, text=True,
                        timeout=600)
    return jl if cp.returncode == 0 else None


def test_julia_live_on_the_false_yes_toys(tmp_path):
    jl = _julia_ready()
    if not jl:
        pytest.skip("no Julia, or StaticArrays not loadable in its environment")
    sys.path.insert(0, str(V4))
    try:
        import julia_f5 as JF
        man = {t["id"]: t for t in json.loads((V4 / "toys" / "f5" / "MANIFEST.json").read_text())["toys"]}
        for tid in ("ln_mean_float32", "getindex_extra", "burgers_div_int_extra"):
            got = JF.run_toy(jl, V4 / "toys" / "f5" / tid, "float64", tmp_path, system=man[tid]["key"]["system"])
            assert got["label"] == JULIA[tid], (tid, got)
    finally:
        sys.path.remove(str(V4))
        sys.modules.pop("julia_f5", None)

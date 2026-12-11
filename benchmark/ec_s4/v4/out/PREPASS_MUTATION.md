# A1 pre-pass mutation round (entry 20261211T054301Z, part 10)

Each mutant changes one thing in muladd_prepass.py; the 31 A1 toys run through the mutated copy (tripwire_v4 and the v4 reader unchanged). Killed = some toy fails a check of run_toys_v4.checks (verdict, reason code, tags, absent tags, pre-pass state) or the run crashes. Regenerate: `uv run python benchmark/ec_s4/v4/mutate_prepass.py`.

Unmutated baseline: 0 failing toys.

| mutant | what it breaks | killed | by (entry ids) |
|---|---|---|---|
| shadow_macro_off | (i) a same-source `macro muladd` not seen | yes | M2 |
| shadow_binding_off | (i) a binding `muladd = ...` not seen | yes | M10 |
| shadow_method_off | (i) a same-source method of muladd not seen | yes | M1, M15 |
| shadow_src_only | (i) ext/ not checked for shadowing | yes | M15 |
| import_always | (ii) the import condition always holds | yes | M3, M4 |
| import_module_counts | (ii) plain `import MuladdMacro` accepted | yes | M4 |
| nested_any_ok | (iii) any nested macro admitted | yes | M5, M6 |
| nested_annotations_refused | (iii) the annotations refused too (over-strict) | yes | M7, M8, M14, T1, T2, T3, T5, T6, T7, T8, T9, T11, T12, T13, T14, T15 |
| qualified_ok | a qualified X.@muladd not refused | yes | M11 |
| arg_count_any | explicit muladd with any argument count rewritten | yes | M9 |
| splat_ok | a splat or keyword in muladd's arguments not refused | **no** |  |
| op_swap | muladd(a, b, c) rewritten as (a) + (b) * (c) | yes | M14, T5, T8, T9 |
| sign_flip | muladd(a, b, c) rewritten as a*b - c | yes | T5, T8, T9, T12 |
| first_arg_negated | muladd(a, b, c) rewritten as (-a)*b + c | yes | T5, T8, T9 |
| call_not_rewritten | explicit muladd calls in a scope left as written | yes | * |
| begin_kept | `begin` / `end` of a statement-level @muladd begin kept | yes | M14, T1, T2, T5, T6, T7, T8, T9, T11, T12, T13, T15 |
| macro_kept | the @muladd token itself not deleted | yes | T3, T4, T10, T15 |
| refusal_ignored | a refusal recorded but the rewrite used anyway | yes | M1, M2, M3, M4, M5, M6, M9, M10, M11, M15, M16 |
| never_active | the pre-pass never active | yes | M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M14, M15, M16, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, T11, T12, T13, T14, T15 |
| tag_never | [macro:muladd] never added | yes | M7, M14, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, T11, T12, T13, T15 |
| tag_always | [macro:muladd] on every rewritten source's verdict | yes | M8, T14 |
| tag_key_only | only the key's method counted as read (helpers, reached methods not) | **no** |  |
| tag_first_line_only | a function counted only by its first line (not its body) | yes | T4, T10 |
| g0_off | G0 not applied | yes | M7 |
| g0_untouched_too | G0 applied whether or not the reading touches a scope | yes | M8 |
| scope_one_token | an expression-level scope cut to its first token | **no** |  |
| calls_everywhere | explicit muladd calls rewritten in every active file, inside a scope or not | **no** |  |

23 of 27 killed.

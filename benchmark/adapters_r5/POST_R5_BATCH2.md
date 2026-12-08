# R5 stage B, batch 2: post + smoke of the 7 MOOSE keys

`queue_r5.py post --queue benchmark/adapters_r5/QUEUE.json --root /tmp/r5_adapter_inputs --key K` (README step 3),
run once per key, one key at a time, without `--rewrite`. Every input folder was already present and `post` checked its
MANIFEST sha256 against `inputs_manifest_sha256` in the key's QUEUE entry before unpacking. No key had an adapter file,
so no smoke check ran (the round-4 environments in `/tmp/w0708` were not needed).

| key | status | smoke | note |
|---|---|---|---|
| idaholab__moose__ActuallyExplicitEuler__2a011ed080 | OUT OF DOMAIN | none | resolved to compiled at adapter stage (framework/src/timeintegrators/ActuallyExplicitEuler.C:64, solve) |
| idaholab__moose__ExplicitEuler__03bbe10ff4 | OUT OF DOMAIN | none | resolved to compiled at adapter stage (framework/src/timeintegrators/ExplicitEuler.C:44) |
| idaholab__moose__ExplicitMidpoint__a9763168da | OUT OF DOMAIN | none | resolved to compiled at adapter stage (ExplicitRK2::solve, framework/src/timeintegrators/ExplicitRK2.C:68) |
| idaholab__moose__ExplicitSSPRungeKutta__d106ffcff3 | NOT REACHED | none | required `order` parameter (1, 2 or 3, no default) selects the tableau; the string names no order |
| idaholab__moose__ExplicitTVDRK2__c2fa28ebec | OUT OF DOMAIN | none | resolved to compiled at adapter stage (framework/src/timeintegrators/ExplicitTVDRK2.C:72, solve) |
| idaholab__moose__Heun__e20840b164 | OUT OF DOMAIN | none | resolved to compiled at adapter stage (ExplicitRK2::solve, framework/src/timeintegrators/ExplicitRK2.C:68) |
| idaholab__moose__Ralston__10e38ebe0f | OUT OF DOMAIN | none | resolved to compiled at adapter stage (Ralston.C, via ExplicitRK2::solve) |

Counts (7 keys): resolved 0 with an adapter (smoke pass 0, fail 0, NOT RUN (environment) 0); OUT OF DOMAIN 6 (all
'compiled', C++); NOT REACHED 1. PENDING REWRITE: none.

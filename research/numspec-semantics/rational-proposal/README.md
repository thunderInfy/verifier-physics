# Independent Rusanov CFL proposal

[Proposal.lean](Proposal.lean) decodes the expected bound `c` from its own
argument. The [certificate decoder](../rational-unpack/Unpack.lean) supplies
neither the bound nor its spelling.

`unpackProposal_iff` proves that a list of naturals decodes to `some c`
exactly when `c > 0`, both reduced components are below `10^32`, and the
list equals `proposalBytes c`. The spelling is decimal ASCII `p/q` with
one to 32 digits per field, no leading zeros, signs, whitespace or final LF.
One is `1/1`. The encoder uses the numerator magnitude even outside the
positive domain, where the round trip makes no claim.

The decoder rejects more than 65 entries before decimal conversion.
It appends a temporary slash for the second scan and compares the original
list with the reduced spelling, so character conversion cannot mask invalid
entries. `unpackProposal_proposalBytes` proves the round trip.
`proposalBytes_length` and `proposalBytes_ascii` prove the size and ASCII bounds.

The [checker](../rational-check/check.py) and [exporter](../rational-export/export.py)
parse Python strings from argv. The Lean proof covers lists of naturals.
It does not establish how argv is encoded, prove equivalence to either Python
parser, or check a certificate.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned prebuilt packages](../../../lean/lake-manifest.json)
and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-proposal/replay.py
```

[Replay](replay.py) includes the [unpack checks](../rational-unpack/replay.py)
once and compares the full ordered transcript. Warnings and extra output
fail replay. The kernel checks `[49, 47, 50]` as `1/2`. Evaluations include
two 65-byte fractions with `23p − 8q` equal to `1` and `−1` and rejection
of a 33-digit field even when the whole argument fits.

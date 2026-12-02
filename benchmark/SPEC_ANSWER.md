# Does the pin's parser answer on each spec? (`tools/spec_answer.py`)

The pin's expression parser gives no answer on some inputs (a number literal with a huge exponent, read exactly
as a fraction; `docs/FAULTS.md`). The runner `benchmark/run_later.py` sets no time limit and reads a bundle
whole, so one such spec stops `--validate-specs` and `--run`. This tool finds such a spec before a bundle is
committed at the pin's path. What is done with a bundle it flags is the protocol's rule, in the follow-up lines of
section 11 of `benchmark/READING_POLICY_PREREG.md` (the line of 2026-11-30 on the limit of the pin, and the dated
line that settles it), not this page's.

## What it does

- It reads a specs bundle (or a repair bundle, with the first bundle beside it) from ANY path: the file need not
  be committed or be at the pin's path.
- It checks out the pin once, as the runner does, and for each spec of the bundle starts one isolated
  subprocess that calls the runner's own `validate` at the pin on that one spec, with the kinds the runner's
  `kinds_of` gives it (for a repair bundle: the kinds the first bundle's entries give that name). Every spec of
  `specs` is tried, also one no entry names, because the runner validates those too.
- The limit (default 60 s) is wall time from the moment the subprocess has imported the pin's checker and passed
  the runner's `at_pin` checks to the end of the `validate` call. At the limit the subprocess and its process
  group are killed, and the tool checks they are gone. The spec is then tried ONCE more, alone. It is `no answer`
  only if both tries reach the limit.
- It records per spec only `answered` or `no answer`: an error message from `validate` (a parse error, a
  validation error) IS an answer, and what the answer says is not recorded.

## What it does not do

- It never edits, repairs, substitutes or copies a spec or a bundle, and writes nothing into the repository
  unless `--out` names a path there. The checkout and its scratch directory are removed at the end.
- It does not run the runner's delivery checks (`checks`: order, manifests, coverage of the readings, the rule
  file): the bundle is not delivered yet. A bundle on which every spec answers can still be refused by the runner.
- It says nothing about a check that does not end at the run (`--run` runs the checks; this tool only validates).
  A spec that answers here can still run for ever at `--run`.
- An answer that comes after the limit, twice, counts as none, even if the parser would have answered later.

## Command

    uv run python tools/spec_answer.py --set benchmark/later_readings/V4_PIN.md --bundle /path/to/bundle.json \
        [--first /path/to/first-bundle.json] [--limit 60] [--out report.json]

`--part v3|v4` names the set of the development pin `benchmark/later_readings/DEV_PIN.md` (a pin of two sets),
passed to the runner's `load_pin` as `run_later.py --part` passes it, and recorded in the report as `part`; a
single-set pin refuses it. `--first` is required with a repair bundle. The pin file's key file must have the sha256 the protocol records for
it (the runner's own `load_spec_keys`; without it the runner validates nothing either).

## The report (`--out`)

| field | meaning |
|---|---|
| `bundle`, `bundle_sha256` | the file tried and its sha256 |
| `first`, `first_sha256` | the first bundle, with a repair bundle (else `null`) |
| `tool_sha256`, `run_later_sha256` | sha256 of `tools/spec_answer.py` and of `benchmark/run_later.py` as run |
| `pin_file`, `pin_file_sha256`, `checker_commit` | the pin |
| `limit_seconds`, `setup_limit_seconds` | the limit of a try; the bound on the import at the pin (300 s; over it is an error of the tool) |
| `spec_sha256_of` | how a spec's hash is taken: `json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`, UTF-8 |
| `specs` | per spec name: `status` (`answered`, `no answer`, or `raised`), `kinds`, `spec_sha256`, `seconds` (one per try), `setup_seconds` (the import, per try); `raised` holds the exception if `validate` raised |
| `counts` | the number of specs per status |

Without `--out` only one line per spec and a summary are printed.

## Exit status

- `0`: every spec answered within the limit.
- `3`: at least one spec has no answer (both tries reached the limit). This status wins over every other.
- `2`: an error, with one line beginning `ERROR:`: the bundle is not JSON, not an object with `entries` and
  `specs` (a repair bundle: with `specs`); an entry names a spec the bundle does not hold; a repaired spec is no
  spec of the first bundle; the pin file or the key file cannot be used; the checkout or the import at the pin
  fails; a process survives the kill; or the runner's `validate` raised on a spec (the call ended, so it is no
  `no answer`, but the runner's `--validate-specs` would stop on it).

On this VM (2 CPUs, shared) the import at the pin took 2 to 8 s per subprocess and a normal spec's `validate`
0.01 to 0.2 s, so a bundle of n specs takes about n x 5 s; a spec without an answer adds two limits.

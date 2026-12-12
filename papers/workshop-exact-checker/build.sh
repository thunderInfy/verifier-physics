#!/usr/bin/env bash
# Build main.pdf (SCLIT 2027: acmart sigconf, at most 6 pages IN ALL, references included) with tectonic into a
# directory under /tmp (OUT=... to choose it). Fails if numbers.tex or the copied inputs (here and in the supplement,
# papers/workshop-exact-checker-supplement/) are out of date with the long manuscript (sync_numbers.py rewrites them),
# on undefined references or citations, on an overfull hbox wider than 5pt or an overfull vbox taller than 5pt, or if
# the PDF has more than 6 pages. Reports the pages and the free space after the paper's end (\paperendmark) on the
# last page, which must leave room for the published-claims slot (MIN_FREE, in pages; default 0.4).
# The first build of a new package needs network (tectonic fetches it once, then caches it).
set -euo pipefail
cd "$(dirname "$0")"
python3 -I sync_numbers.py --check
TECTONIC=${TECTONIC:-$(command -v tectonic || echo "$HOME/.local/bin/tectonic")}
OUT=${OUT:-/tmp/workshop-exact-checker-build}
mkdir -p "$OUT"
"$TECTONIC" -X compile main.tex --outdir "$OUT" --keep-logs --keep-intermediates
OUT="$OUT" MIN_FREE="${MIN_FREE:-0.4}" python3 -I - <<'EOF'
import os, re, sys
out = os.environ["OUT"]
log = open(os.path.join(out, "main.log"), encoding="utf-8", errors="replace").read()
bad = [l for l in log.splitlines() if re.search(r"undefined", l)]
for m in re.finditer(r"Overfull \\([hv])box \(([\d.]+)pt too (wide|high)\)[^\n]*", log):
    if float(m.group(2)) > 5:
        bad.append(m.group(0))
if bad:
    print("\n".join(bad))
    sys.exit("build.sh: undefined references or citations, or overfull boxes over 5pt (above)")
pages = int(re.search(r"Output written on \S+ \((\d+) pages?", log).group(1))
aux = open(os.path.join(out, "main.aux"), encoding="utf-8").read()
m = re.search(r"\\paperend\{(\d+)\}" + r"\{(-?[\d.]+)\}" * 2 + r"\{(-?[\d.]+)pt\}" * 6, aux)
if not m:
    sys.exit("build.sh: no \\paperend line in main.aux")
page, x, y = int(m.group(1)), int(m.group(2)) / 65536, int(m.group(3)) / 65536     # sp -> pt
ph, pw, th, tm, hh, hs = (float(m.group(i)) for i in range(4, 10))
top = ph - (72.27 + tm + hh + hs)                  # the text block's top edge, pt from the page's bottom
bottom = top - th
left_column = x < pw / 2
col_free = max(0.0, min(th, y - bottom)) / th      # the rest of the column the paper ends in
free = (col_free + (1.0 if left_column else 0.0)) / 2 + (6 - page)   # in pages (two columns per page)
print(f"build.sh: {pages} pages (limit 6); the paper ends on page {page}, "
      f"{'left' if left_column else 'right'} column, {col_free:.0%} of that column empty; "
      f"free space before the end of page 6: {free:.2f} pages (at least {os.environ['MIN_FREE']} needed)")
if pages > 6 or page > 6:
    sys.exit("build.sh: more than 6 pages")
if free < float(os.environ["MIN_FREE"]):
    sys.exit("build.sh: less free space than the published-claims slot needs")
EOF

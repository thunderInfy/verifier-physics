#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
tex() {
    xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error -file-line-error "$1.tex" > "$1.stdout" || { tail -42 "$1.stdout"; exit 1; }
}
for name in "${@:-paper supplement}"; do
  for f in $name; do
    tex "$f"
    if grep -Fq '\bibdata' "$f.aux"; then bibtex "$f" > "$f.biblog" || { cat "$f.biblog"; exit 1; }; fi
    tex "$f"
    tex "$f"
    for pass in 4 5 6; do
        if ! grep -Eq 'Rerun LaTeX|Rerun to get cross-references right' "$f.log"; then break; fi
        tex "$f"
    done
    if grep -Eq 'There were undefined references|Citation .* undefined|Reference .* undefined|Overfull .hbox|Overfull .vbox|Missing character:' "$f.log"; then
        grep -E 'undefined|Overfull|Missing character:' "$f.log" || true
        exit 1
    fi
    if command -v pdfinfo > /dev/null; then
        pages=$(pdfinfo "$f.pdf" | awk '/^Pages:/{print $2}')
        echo "$f.pdf $pages pages"
        if [ "$f" = paper ] && [ "$pages" -gt 6 ]; then
            echo "Full paper exceeds the six-page limit." >&2
            exit 1
        fi
    fi
  done
done

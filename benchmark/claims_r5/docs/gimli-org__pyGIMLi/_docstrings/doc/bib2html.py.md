# Docstrings from doc/bib2html.py (Python; signature line and docstring only, code bodies not shown)

[docstring: doc.bib2html._parse_bib_v1 (doc/bib2html.py, line 11)]
signature: def _parse_bib_v1(fname):

Read bibtex file with the bibtexparser 1.x API. 

[docstring: doc.bib2html._latex_decoder_v2 (doc/bib2html.py, line 24)]
signature: def _latex_decoder_v2():

Build a LaTeX decoder for bibtexparser 2.x.

Same as the one LatexDecodingMiddleware creates by default, but keeps
stray ampersands intact. Some entries contain a plain (or even HTML
escaped) "&" instead of "\&", which pylatexenc would otherwise swallow
as a tabular alignment character.

[docstring: doc.bib2html._parse_bib_v2 (doc/bib2html.py, line 47)]
signature: def _parse_bib_v2(fname):

Read bibtex file with the bibtexparser 2.x API. 

[docstring: doc.bib2html.parse_bib (doc/bib2html.py, line 64)]
signature: def parse_bib(fname):

Read bibtex file and sort by year. 

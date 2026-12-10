"""The three verdict strings, for re-checkers that must not import the rest of the package.

Equal to schemes/checks.py's (tests/test_recheck_imports.py checks it); importing those would pull in
schemes/__init__.py, schemes/univariate.py, core and expr, which the code being re-checked also uses.
"""

VERIFIED, REFUTED, UNKNOWN = "VERIFIED", "REFUTED", "UNKNOWN"

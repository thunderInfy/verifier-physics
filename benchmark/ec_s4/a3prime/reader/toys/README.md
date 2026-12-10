# Toy Julia sources for the stage 4 reader tests

Written by us for the reader's tests, from the textbook formulas (Tadmor's condition; the Chandrashekar and
Ranocha entropy-conservative Euler fluxes and the Burgers EC flux as published). They are not copies of any
harvested source: no harvested flux body was opened while writing them. Some files are deliberately wrong or
deliberately outside the reader surface (see each file's header comment); they exist to exercise refusals and the
witness search. The struct and function names follow the signatures listed in benchmark/ec_s4/keys/KEYS.md
(which is signatures and docstrings only) so the reader is tested on the call shapes it will meet.

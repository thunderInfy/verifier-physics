# Docstrings from core/python/doxygen.py (Python; signature line and docstring only, code bodies not shown)

[docstring: core.python.doxygen (core/python/doxygen.py, line 1)]
signature: module core.python.doxygen

Fixed and improved version based on "extracting from C++ doxygen documented file Author G.D." and py++ code.

Distributed under the Boost Software License, Version 1.0. (See
accompanying file LICENSE_1_0.txt or copy at
http://www.boost.org/LICENSE_1_0.txt)

modified by CR

[docstring: core.python.doxygen.doxygen_doc_extractor (core/python/doxygen.py, line 16)]
signature: class doxygen_doc_extractor(object):

Extracts Doxygen styled documentation from source or generates it from
description.

[docstring: core.python.doxygen.doxygen_doc_extractor.clear_str (core/python/doxygen.py, line 100)]
signature: def clear_str(self, tmp_str):

Replace */! by space and \brief, @fn, \param, etc

[docstring: core.python.doxygen.doxygen_doc_extractor.is_code (core/python/doxygen.py, line 276)]
signature: def is_code(self, tmp_str):

Detects if tmp_str is code or not

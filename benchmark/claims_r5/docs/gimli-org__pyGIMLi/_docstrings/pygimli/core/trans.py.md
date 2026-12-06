# Docstrings from pygimli/core/trans.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core.trans (pygimli/core/trans.py, line 1)]
signature: module pygimli.core.trans

Some specialization to the trans functions.

[docstring: pygimli.core.trans.__TransCumulative_addForGC_MP__ (pygimli/core/trans.py, line 9)]
signature: def __TransCumulative_addForGC_MP__(self, T, *args):

Don't use directly.

Monkey patch to keep the GC happy until redesign.

[docstring: pygimli.core.trans.__RTransCumulative_str (pygimli/core/trans.py, line 27)]
signature: def __RTransCumulative_str(self):

Return string representation.

[docstring: pygimli.core.trans.__RTransLogLU_str (pygimli/core/trans.py, line 48)]
signature: def __RTransLogLU_str(self):

Return string representation.

[docstring: pygimli.core.trans.__RTransCotLU_str (pygimli/core/trans.py, line 57)]
signature: def __RTransCotLU_str(self):

Return string representation.

[docstring: pygimli.core.trans.__RTrans_str (pygimli/core/trans.py, line 67)]
signature: def __RTrans_str(self):

Return string representation.

[docstring: pygimli.core.trans.TransSymLog (pygimli/core/trans.py, line 85)]
signature: class TransSymLog(pgcore.RTrans):

Transformation using a bilogarithmic scaling.

[docstring: pygimli.core.trans.TransSymLog.__init__ (pygimli/core/trans.py, line 88)]
signature: def __init__(self, tol=1e-12):

Initialize with given tolerance.

[docstring: pygimli.core.trans.TransSymLog.__repr__ (pygimli/core/trans.py, line 93)]
signature: def __repr__(self):

Return string representation.

[docstring: pygimli.core.trans.TransSymLog.trans (pygimli/core/trans.py, line 97)]
signature: def trans(self, x):

Forward transformation.

[docstring: pygimli.core.trans.TransSymLog.invTrans (pygimli/core/trans.py, line 101)]
signature: def invTrans(self, y):

Inverse transformation.

[docstring: pygimli.core.trans.TransSymLog.deriv (pygimli/core/trans.py, line 105)]
signature: def deriv(self, x):

Return derivative of the transformation.

[docstring: pygimli.core.trans.TransArsinh (pygimli/core/trans.py, line 110)]
signature: class TransArsinh(pgcore.RTrans):

Transformation using the arsinh function.

[docstring: pygimli.core.trans.TransArsinh.__init__ (pygimli/core/trans.py, line 113)]
signature: def __init__(self):

Initialize.

[docstring: pygimli.core.trans.TransArsinh.__repr__ (pygimli/core/trans.py, line 117)]
signature: def __repr__(self):

Return string representation.

[docstring: pygimli.core.trans.TransArsinh.trans (pygimli/core/trans.py, line 121)]
signature: def trans(self, x):

Forward transformation.

[docstring: pygimli.core.trans.TransArsinh.invTrans (pygimli/core/trans.py, line 125)]
signature: def invTrans(self, y):

Inverse transformation.

[docstring: pygimli.core.trans.TransArsinh.deriv (pygimli/core/trans.py, line 129)]
signature: def deriv(self, x):

Return derivative of the transformation.

[docstring: pygimli.core.trans.str2Trans (pygimli/core/trans.py, line 134)]
signature: def str2Trans(tr: str):

Convert string to transformation.

Convention
----------
lin : linear
log : logarithmic
logL : log with lower bound
logL-U : log with lower and upper bound
cotL-U : cotangent with lower and upper bound
symlogT : symlog with T as lin-threshold
arsinh : arsinh transformation

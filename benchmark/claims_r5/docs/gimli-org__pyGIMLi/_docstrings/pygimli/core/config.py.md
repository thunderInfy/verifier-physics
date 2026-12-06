# Docstrings from pygimli/core/config.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli.core.config (pygimli/core/config.py, line 1)]
signature: module pygimli.core.config

Management of pygimli user configuration file.

[docstring: pygimli.core.config.getCPUCount (pygimli/core/config.py, line 25)]
signature: def getCPUCount():

Return number of processors on multiple platforms.

[docstring: pygimli.core.config.getConfigPath (pygimli/core/config.py, line 45)]
signature: def getConfigPath():

Return the user space path for configuration files.

- Windows: 'C:\Documents and Settings\username\Appdata\pygimli'
- Linux: '~/.config/pygimli' (if not overwritten by $XDG_CONFIG_HOME)
- Mac: '~/Library/Preferences/pygimli'

See Also
--------
pygimli.getCachePath

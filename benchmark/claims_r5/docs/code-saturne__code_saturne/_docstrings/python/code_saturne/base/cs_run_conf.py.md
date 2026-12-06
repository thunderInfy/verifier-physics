# Docstrings from python/code_saturne/base/cs_run_conf.py (Python; signature line and docstring only, code bodies not shown)

[docstring: python.code_saturne.base.cs_run_conf.get_install_config_info (python/code_saturne/base/cs_run_conf.py, line 37)]
signature: def get_install_config_info(pkg):

Return info based on install configuration:
dictionnary with 'batch', 'submit_command', 'resource', 'compute_builds'

[docstring: python.code_saturne.base.cs_run_conf.get_resource_name (python/code_saturne/base/cs_run_conf.py, line 70)]
signature: def get_resource_name(i_c):

Return name of current resource, based on dictionnary returned
from get_install_config_info.

[docstring: python.code_saturne.base.cs_run_conf.run_conf.__init__ (python/code_saturne/base/cs_run_conf.py, line 95)]
signature: def __init__(self, path, package=None, create_if_missing=True, rebuild=False):

Initialize run configuration info object.

[docstring: python.code_saturne.base.cs_run_conf.run_conf.rebuild_resource (python/code_saturne/base/cs_run_conf.py, line 141)]
signature: def rebuild_resource(self, force_rebuild=False):

Rebuild dictionnary using reference templates

[docstring: python.code_saturne.base.cs_run_conf.run_conf.__strip_extra_lines__ (python/code_saturne/base/cs_run_conf.py, line 186)]
signature: def __strip_extra_lines__(self, value):

Remove start and end empty lines

[docstring: python.code_saturne.base.cs_run_conf.run_conf.__parse__ (python/code_saturne/base/cs_run_conf.py, line 203)]
signature: def __parse__(self, lines):

Parse the file.

[docstring: python.code_saturne.base.cs_run_conf.run_conf.__rebuild_lines__ (python/code_saturne/base/cs_run_conf.py, line 321)]
signature: def __rebuild_lines__(self):

Update lines based on the current dictionnary values.

[docstring: python.code_saturne.base.cs_run_conf.run_conf.get (python/code_saturne/base/cs_run_conf.py, line 484)]
signature: def get(self, section, key):

Get a section:value combination (as a string, or None if not present)

[docstring: python.code_saturne.base.cs_run_conf.run_conf.get_bool (python/code_saturne/base/cs_run_conf.py, line 498)]
signature: def get_bool(self, section, key):

Get a section:value combination as a boolean type, or None if not present

[docstring: python.code_saturne.base.cs_run_conf.run_conf.get_int (python/code_saturne/base/cs_run_conf.py, line 529)]
signature: def get_int(self, section, key):

Get a section:value combination as an integer, or None if not present

[docstring: python.code_saturne.base.cs_run_conf.run_conf.get_expected_time (python/code_saturne/base/cs_run_conf.py, line 557)]
signature: def get_expected_time(self, section, key):

Get the expected time section or None if nor present

[docstring: python.code_saturne.base.cs_run_conf.run_conf.set (python/code_saturne/base/cs_run_conf.py, line 588)]
signature: def set(self, section, key, value):

Set a section:key value combination

[docstring: python.code_saturne.base.cs_run_conf.run_conf.save (python/code_saturne/base/cs_run_conf.py, line 602)]
signature: def save(self, path=None, new=False):

Save run configuration, optionally to a different path.

[docstring: python.code_saturne.base.cs_run_conf.run_conf.get_coupling_parameters (python/code_saturne/base/cs_run_conf.py, line 631)]
signature: def get_coupling_parameters(self):

Return the list of coupled domains defined inside a run.cfg.
Empty list if single-case run.

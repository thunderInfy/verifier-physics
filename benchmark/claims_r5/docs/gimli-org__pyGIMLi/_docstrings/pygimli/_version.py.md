# Docstrings from pygimli/_version.py (Python; signature line and docstring only, code bodies not shown)

[docstring: pygimli._version (pygimli/_version.py, line 1)]
signature: module pygimli._version

Git implementation of _version.py.

[docstring: pygimli._version.get_keywords (pygimli/_version.py, line 23)]
signature: def get_keywords() -> Dict[str, str]:

Get the keywords needed to look up the version information.

[docstring: pygimli._version.VersioneerConfig (pygimli/_version.py, line 36)]
signature: class VersioneerConfig:

Container for Versioneer configuration parameters.

[docstring: pygimli._version.get_config (pygimli/_version.py, line 47)]
signature: def get_config() -> VersioneerConfig:

Create, populate and return the VersioneerConfig() object.

[docstring: pygimli._version.NotThisMethod (pygimli/_version.py, line 61)]
signature: class NotThisMethod(Exception):

Exception raised if a method is not valid for the current scenario.

[docstring: pygimli._version.register_vcs_handler (pygimli/_version.py, line 69)]
signature: def register_vcs_handler(vcs: str, method: str) -> Callable:

Create decorator to mark a method as the handler of a VCS.

[docstring: pygimli._version.run_command (pygimli/_version.py, line 80)]
signature: def run_command(commands: List[str], args: List[str], cwd: Optional[str]=None, verbose: bool=False, hide_stderr: bool=False, env: Optional[Dict[str, str]]=None) -> Tuple[Optional[str], Optional[int]]:

Call the given command(s).

[docstring: pygimli._version.versions_from_parentdir (pygimli/_version.py, line 128)]
signature: def versions_from_parentdir(parentdir_prefix: str, root: str, verbose: bool) -> Dict[str, Any]:

Try to determine the version from the parent directory name.

Source tarballs conventionally unpack into a directory that includes both
the project name and a version string. We will also support searching up
two directory levels for an appropriately named parent directory

[docstring: pygimli._version.git_get_keywords (pygimli/_version.py, line 157)]
signature: def git_get_keywords(versionfile_abs: str) -> Dict[str, str]:

Extract version information from the given file.

[docstring: pygimli._version.git_versions_from_keywords (pygimli/_version.py, line 185)]
signature: def git_versions_from_keywords(keywords: Dict[str, str], tag_prefix: str, verbose: bool) -> Dict[str, Any]:

Get version information from git keywords.

[docstring: pygimli._version.git_pieces_from_vcs (pygimli/_version.py, line 253)]
signature: def git_pieces_from_vcs(tag_prefix: str, root: str, verbose: bool, runner: Callable=run_command) -> Dict[str, Any]:

Get version from 'git describe' in the root of the source tree.

This only gets called if the git-archive 'subst' keywords were *not*
expanded, and _version.py hasn't already been rewritten with a short
version string, meaning we're inside a checked out source tree.

[docstring: pygimli._version.plus_or_dot (pygimli/_version.py, line 390)]
signature: def plus_or_dot(pieces: Dict[str, Any]) -> str:

Return a + if we don't already have one, else return a .

[docstring: pygimli._version.render_pep440 (pygimli/_version.py, line 397)]
signature: def render_pep440(pieces: Dict[str, Any]) -> str:

Build up version string, with post-release "local version identifier".

Our goal: TAG[+DISTANCE.gHEX[.dirty]] . Note that if you
get a tagged build and then dirty it, you'll get TAG+0.gHEX.dirty

Exceptions:
1: no tags. git_describe was just HEX. 0+untagged.DISTANCE.gHEX[.dirty]

[docstring: pygimli._version.render_pep440_branch (pygimli/_version.py, line 422)]
signature: def render_pep440_branch(pieces: Dict[str, Any]) -> str:

TAG[[.dev0]+DISTANCE.gHEX[.dirty]] .

The ".dev0" means not master branch. Note that .dev0 sorts backwards
(a feature branch will appear "older" than the master branch).

Exceptions:
1: no tags. 0[.dev0]+untagged.DISTANCE.gHEX[.dirty]

[docstring: pygimli._version.pep440_split_post (pygimli/_version.py, line 452)]
signature: def pep440_split_post(ver: str) -> Tuple[str, Optional[int]]:

Split pep440 version string at the post-release segment.

Returns the release segments before the post-release and the
post-release version number (or -1 if no post-release segment is present).

[docstring: pygimli._version.render_pep440_pre (pygimli/_version.py, line 462)]
signature: def render_pep440_pre(pieces: Dict[str, Any]) -> str:

TAG[.postN.devDISTANCE] -- No -dirty.

Exceptions:
1: no tags. 0.post0.devDISTANCE

[docstring: pygimli._version.render_pep440_post (pygimli/_version.py, line 486)]
signature: def render_pep440_post(pieces: Dict[str, Any]) -> str:

TAG[.postDISTANCE[.dev0]+gHEX] .

The ".dev0" means dirty. Note that .dev0 sorts backwards
(a dirty tree will appear "older" than the corresponding clean one),
but you shouldn't be releasing software with -dirty anyways.

Exceptions:
1: no tags. 0.postDISTANCE[.dev0]

[docstring: pygimli._version.render_pep440_post_branch (pygimli/_version.py, line 513)]
signature: def render_pep440_post_branch(pieces: Dict[str, Any]) -> str:

TAG[.postDISTANCE[.dev0]+gHEX[.dirty]] .

The ".dev0" means not master branch.

Exceptions:
1: no tags. 0.postDISTANCE[.dev0]+gHEX[.dirty]

[docstring: pygimli._version.render_pep440_old (pygimli/_version.py, line 542)]
signature: def render_pep440_old(pieces: Dict[str, Any]) -> str:

TAG[.postDISTANCE[.dev0]] .

The ".dev0" means dirty.

Exceptions:
1: no tags. 0.postDISTANCE[.dev0]

[docstring: pygimli._version.render_git_describe (pygimli/_version.py, line 564)]
signature: def render_git_describe(pieces: Dict[str, Any]) -> str:

TAG[-DISTANCE-gHEX][-dirty].

Like 'git describe --tags --dirty --always'.

Exceptions:
1: no tags. HEX[-dirty]  (note: no 'g' prefix)

[docstring: pygimli._version.render_git_describe_long (pygimli/_version.py, line 584)]
signature: def render_git_describe_long(pieces: Dict[str, Any]) -> str:

TAG-DISTANCE-gHEX[-dirty].

Like 'git describe --tags --dirty --always -long'.
The distance/hash is unconditional.

Exceptions:
1: no tags. HEX[-dirty]  (note: no 'g' prefix)

[docstring: pygimli._version.render (pygimli/_version.py, line 604)]
signature: def render(pieces: Dict[str, Any], style: str) -> Dict[str, Any]:

Render the given version pieces into the requested style.

[docstring: pygimli._version.get_versions (pygimli/_version.py, line 640)]
signature: def get_versions() -> Dict[str, Any]:

Get version information or return default if unable to do so.

[docstring: pygimli._version.findVersion (pygimli/_version.py, line 687)]
signature: def findVersion() -> str:

Find current version generated by versioneer.

# EXPLORATORY: execution-extraction spike helper (not a round-2 result); run with bash
# Build anuga_core at the pinned commit into its own venv (install step, network on).
cd /tmp/w0644
uv venv --python 3.12 /tmp/w0644/venv-anuga
rm -rf /tmp/w0644/build-anuga && cp -a /tmp/w0644/src/GeoscienceAustralia__anuga_core /tmp/w0644/build-anuga
# setuptools-scm/version may want git metadata; the archive has none
export SETUPTOOLS_SCM_PRETEND_VERSION=0.0.0
VIRTUAL_ENV=/tmp/w0644/venv-anuga /usr/bin/time -v -o /tmp/w0644/time_build_anuga.txt \
  uv pip install -v /tmp/w0644/build-anuga
echo "anuga build exit $?"
du -sh /tmp/w0644/venv-anuga

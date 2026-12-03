# EXPLORATORY: execution-extraction spike helper (not a round-2 result); run with bash
# Python venv for the exec spike (network on; install step only)
cd /tmp/w0644
/usr/bin/time -v -o /tmp/w0644/time_venv_py.txt uv venv --python 3.12 /tmp/w0644/venv-py
echo "venv exit $?"
VIRTUAL_ENV=/tmp/w0644/venv-py /usr/bin/time -v -o /tmp/w0644/time_pip_py.txt \
  uv pip install pgcore scooby "numpy>=2.4.0" setuptools matplotlib scipy
echo "pip exit $?"
du -sh /tmp/w0644/venv-py

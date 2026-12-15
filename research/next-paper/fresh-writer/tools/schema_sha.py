"""PREREG-S section 12: the sha256 of the schema.md the stager stages at a given commit (harness/stage_writer.py's
SCHEMA constant, encoded as the stager writes it), read from git without checking anything out or importing the stager.
Usage: uv run python research/next-paper/fresh-writer/tools/schema_sha.py <commit>"""
import ast
import hashlib
import subprocess
import sys

PATH = "research/next-paper/fresh-writer/harness/stage_writer.py"

src = subprocess.run(["git", "show", f"{sys.argv[1]}:{PATH}"], check=True, capture_output=True, text=True).stdout
values = [ast.literal_eval(node.value) for node in ast.parse(src).body
          if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "SCHEMA" for t in node.targets)]
assert len(values) == 1 and isinstance(values[0], str), "expected one string assignment SCHEMA = ..."
print(hashlib.sha256(values[0].encode()).hexdigest())

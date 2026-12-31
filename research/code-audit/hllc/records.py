"""The files that the judge writes, whole at every moment, and the refusal of those that are not finished (PROPERTIES.md)."""
import json
import os


class Incomplete(Exception):
    """The run that wrote this record is not finished, or it died."""


def write(path, record):
    """The file is replaced at once: who reads it finds the old record or the new one, also after a kill."""
    beside = f"{path}.part"
    with open(beside, "w") as f:
        f.write(json.dumps(record, indent=1, default=str) + "\n")
    os.replace(beside, path)


def check(record, name="the record"):
    """The record, if its run came to the end. One without the key "complete" is from before there were partial ones."""
    if record.get("complete", True) is not True:
        raise Incomplete(f"{name} is not complete: its run died or still goes on. Open: {', '.join(map(str, record.get('open', [])))}")
    return record


def read(path):
    with open(path) as f:
        return check(json.load(f), path)


def provisional(x):
    """x with each "verdict" called "provisional verdict": what comes later in the run can still withdraw it."""
    if isinstance(x, dict):
        return {"provisional verdict" if k == "verdict" else k: provisional(v) for k, v in x.items()}
    return [provisional(v) for v in x] if isinstance(x, (list, tuple)) else x

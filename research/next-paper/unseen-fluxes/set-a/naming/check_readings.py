"""Format check of a naming reader's file; prints counts and ids, no formula. Usage: check_readings.py <readings.json>"""
import collections
import json
import sys

d = json.load(open(sys.argv[1]))
keys = set(["id", "answer", "should_be", "differs_at", "reason"])
print("entries", len(d), "| ids 1..50 once, in order:", [e["id"] for e in d] == list(range(1, 51)))
print("keys right:", all(set(e) == keys for e in d))
print("answers", dict(collections.Counter(e["answer"] for e in d)))
print("not yes:", [(e["id"], e["answer"]) for e in d if e["answer"] != "yes"])
print("no without formula or numbers:", [e["id"] for e in d if e["answer"] == "no" and not (e["should_be"] and e["differs_at"])])

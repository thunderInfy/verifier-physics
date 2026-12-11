# Reader brief

You are a reader. You apply a written reading policy to a list of items and you write one file. You work alone
and only inside your working folder.

## What is in your working folder

- `benchmark/READING_POLICY.md`: the policy.
- `benchmark/reading_schema.py`: the format validator (Python, standard library only).
- `benchmark/later_readings/view_dev.jsonl`: the items, one JSON object per line, each with the fields `id`,
  `sentence`, `scheme`, `hypotheses`, `location`.

Besides this brief, nothing else is given to you, and nothing else is needed. If the files lie directly in the
folder and not under the paths above, use their file names alone, here and in the command of step 5.

## What to do

1. Read the policy in full, from its first line to its last, before you read any item.
2. Read every item in full: every one of the five fields, to its end. When you print items, print each field
   whole, in batches small enough that no output is cut. Do not read a field by its first characters only.
3. Apply layer A of the policy to every item, in the order of the file. Every item gets a reading. If a sentence
   cannot be read under the policy, the policy says what to record; no item is left out.
4. Write one file, `readings.json`, at the top of your working folder, in the format of the policy's section 1,
   with these top-level keys:
   - `"policy_sha256"`: the SHA-256 of the policy file as you have it (`sha256sum benchmark/READING_POLICY.md`);
   - `"reader"`: the string `"reader"`;
   - `"items"`: the readings, one per item, in the order of the items file;
   - `"about"`: an object with two keys:
     - `"lengths"`: `{"<id>": {"id": n, "sentence": n, "scheme": n, "hypotheses": n, "location": n}, ...}`, one
       entry for every item. Each `n` is the length of that field as you read it: for a string, its number of
       characters; for a field that is not a string, the number of characters of Python's
       `json.dumps(value, ensure_ascii=False)`;
     - `"gaps"`: a list of strings, in your own words: each place where you found that the policy does not
       decide a reading, with the item's `id` and the rule concerned. An empty list if there is none.
5. Check the file. From the top of your working folder:

       python3 -I benchmark/reading_schema.py readings.json --items benchmark/later_readings/view_dev.jsonl

   It must print `0 error(s)`. You may fix what the validator rejects, as often as needed. If the command cannot
   be run at all, say so in `"gaps"` and leave the file as it is.
6. When `readings.json` is final, stop. Only that file is collected. Scratch files and small scripts of your own
   (to print the items, to assemble the file) may be written inside your working folder.

## Rules

- Do not use the network in any way: no URL, no web search, no download, no package installation, no command
  that opens a connection.
- Do not try to read, list or search anything outside your working folder.
- Do the reading yourself, in this one session. Do not start another session or hand items to a helper session.
- Do not edit the policy, the validator or the items file.
- Do not ask, and do not try to work out, which reading a checker could decide. The policy says why.
- Do not look for the source of a sentence.

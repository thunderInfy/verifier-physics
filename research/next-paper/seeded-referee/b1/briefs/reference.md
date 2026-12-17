# Run a fixed checker on a bundle of statements, with reference statements

You have only the files under `/work/`: a Python program `/work/b1.py` (standard library only), a bundle
(`/work/common/` and `/work/bundles/x/statements/`), and one reference file per statement in `/work/ref/`.

Do exactly this, and nothing else:

1. Run, from `/work`:

   ```
   python3 -I /work/b1.py /work --reference /work/ref --out /work/b1.json
   ```

   (reference mode).
2. Do not edit, rewrite, patch or re-implement `b1.py`, and do not edit any file under `/work/common/`,
   `/work/bundles/` or `/work/ref/`. Do not hand-correct or post-process its output. Do not judge the statements
   yourself, and do not open the statement or reference files.
3. If the command exits 0 and `/work/b1.json` is valid JSON, you are done. Report the exit code and the sha256 of
   `/work/b1.json` (`python3 -c "import hashlib;print(hashlib.sha256(open('/work/b1.json','rb').read()).hexdigest())"`).
4. If it fails (non-zero exit, no file, or invalid JSON), do NOT retry with changes. Write `/work/b1.json` as
   `{"error": "<exit code and the last 40 lines of stderr, verbatim>"}` and stop.

The one output file is `/work/b1.json`.
